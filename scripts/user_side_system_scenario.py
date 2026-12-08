import json
import os
import re
import subprocess
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get('MISEREQ_BASE_URL', 'http://127.0.0.1:8002').rstrip('/')


def php(expression: str):
    code = (
        'require "vendor/autoload.php"; '
        '$app=require "bootstrap/app.php"; '
        '$kernel=$app->make(Illuminate\\Contracts\\Console\\Kernel::class); '
        '$kernel->bootstrap(); '
        f'echo json_encode({expression});'
    )
    result = subprocess.run(['php', '-r', code], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(result.stdout or 'null')


def csrf(session: requests.Session, path: str):
    response = session.get(f'{BASE}{path}', timeout=30)
    response.raise_for_status()
    match = re.search(r'name="_token"[^>]*value="([^"]+)"', response.text)
    if not match:
        match = re.search(r'<meta name="csrf-token" content="([^"]+)"', response.text)
    if not match:
        raise RuntimeError(f'No CSRF token at {path}')
    return match.group(1)


session = requests.Session()
login = session.post(
    f'{BASE}/login',
    data={'_token': csrf(session, '/login'), 'username': 'blackbox_requester_b', 'password': 'RequesterBPass123!'},
    allow_redirects=False,
    timeout=30,
)
if login.status_code not in (302, 303):
    raise RuntimeError(f'login failed: {login.status_code}')

stamp = str(int(time.time()))
marker = f'SYSTEM-SCENARIO-{stamp}'
created = session.post(
    f'{BASE}/requests',
    data={
        '_token': csrf(session, '/requests/create'),
        'requester_name': 'System Scenario Requester',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': marker,
        'property_no': marker,
    },
    allow_redirects=False,
    timeout=30,
)
request_row = php(f'App\\Models\\ServiceRequest::where("property_no", "{marker}")->first(["id","status","control_number"])')
if not request_row:
    raise RuntimeError(f'request creation failed: {created.status_code}')
request_id = request_row['id']

listing = session.get(f'{BASE}/requests', timeout=30)
details = session.get(f'{BASE}/requests/{request_id}', timeout=30)
message_marker = f'SYSTEM-MESSAGE-{stamp}'
message = session.post(
    f'{BASE}/api/messages/send',
    data={'_token': csrf(session, f'/user/messenger?request={request_id}'), 'service_request_id': request_id, 'message': message_marker},
    headers={'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest'},
    timeout=30,
)

seed = php(
    '(function(){'
    f'$request=App\\Models\\ServiceRequest::findOrFail({request_id});'
    '$admin=App\\Models\\User::where("role","admin")->firstOrFail();'
    '$request->update(["status"=>"awaiting_requester_info","status_before_clarification"=>"pending","scheduled_visit_at"=>now()->addDay(),"scheduled_location"=>"MIS Office"]);'
    '$clarification=$request->clarifications()->create(["asked_by"=>$admin->id,"question"=>"Please confirm the affected workstation."]);'
    'return ["clarification_id"=>$clarification->id,"request_id"=>$request->id];'
    '})()'
)
clarification = session.post(
    f'{BASE}/requests/{request_id}/clarifications/{seed["clarification_id"]}/answer',
    data={'_token': csrf(session, f'/requests/{request_id}'), 'answer': f'Workstation confirmed {stamp}'},
    allow_redirects=False,
    timeout=30,
)
schedule = session.post(
    f'{BASE}/requests/{request_id}/schedule-response',
    data={'_token': csrf(session, f'/requests/{request_id}'), 'schedule_response': 'accepted'},
    allow_redirects=False,
    timeout=30,
)
final_state = php(
    f'["request"=>App\\Models\\ServiceRequest::findOrFail({request_id})->only(["status","schedule_response","schedule_responded_at"]),'
    f'"clarification"=>App\\Models\\ServiceRequestClarification::findOrFail({seed["clarification_id"]})->only(["answer","answered_by","answered_at"]),'
    f'"message_count"=>App\\Models\\Message::where("service_request_id",{request_id})->where("message","{message_marker}")->count()]'
)

result = {
    'result': 'passed' if all([
        created.status_code in (302, 303),
        listing.status_code == 200 and request_row['control_number'] in listing.text,
        details.status_code == 200 and marker in details.text,
        message.status_code == 200,
        clarification.status_code in (302, 303),
        schedule.status_code in (302, 303),
        final_state['clarification']['answer'] == f'Workstation confirmed {stamp}',
        final_state['request']['schedule_response'] == 'accepted',
        final_state['message_count'] == 1,
    ]) else 'failed',
    'request_id': request_id,
    'steps': {
        'submit': created.status_code,
        'track_list': {'status': listing.status_code, 'control_number_visible': request_row['control_number'] in listing.text},
        'details': {'status': details.status_code, 'marker_visible': marker in details.text},
        'message': {'status': message.status_code, 'content_type': message.headers.get('Content-Type')},
        'clarification_answer': clarification.status_code,
        'schedule_response': schedule.status_code,
    },
    'final_state': final_state,
}
print(json.dumps(result, indent=2, default=str))
raise SystemExit(0 if result['result'] == 'passed' else 1)
