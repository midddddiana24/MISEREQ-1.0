import json
import os
import re
import subprocess
import time
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get('MISEREQ_BASE_URL', 'http://127.0.0.1:8002').rstrip('/')
STAMP = str(int(time.time()))
PREFIX = f'SEC-QA-{STAMP}'


def php_json(expression: str):
    code = (
        'require "vendor/autoload.php"; '
        '$app=require "bootstrap/app.php"; '
        '$kernel=$app->make(Illuminate\\Contracts\\Console\\Kernel::class); '
        '$kernel->bootstrap(); '
        f'echo json_encode({expression});'
    )
    result = subprocess.run(['php', '-r', code], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(result.stdout or 'null')


def csrf(session: requests.Session, path: str) -> str:
    response = session.get(f'{BASE}{path}', timeout=20)
    response.raise_for_status()
    match = re.search(r'name="_token"[^>]*value="([^"]+)"', response.text)
    if not match:
        match = re.search(r'<meta name="csrf-token" content="([^"]+)"', response.text)
    if not match:
        raise RuntimeError(f'CSRF token not found at {path}')
    return match.group(1)


def login(username: str, password: str) -> requests.Session:
    session = requests.Session()
    token = csrf(session, '/login')
    response = session.post(
        f'{BASE}/login',
        data={'_token': token, 'username': username, 'password': password},
        allow_redirects=False,
        timeout=20,
    )
    if response.status_code not in (302, 303) or response.headers.get('Location', '').endswith('/login'):
        raise RuntimeError(f'Login failed for {username}: {response.status_code} {response.headers.get("Location")}')
    return session


def create_request(session: requests.Session, property_no: str, description: str, files=None):
    token = csrf(session, '/requests/create')
    return session.post(
        f'{BASE}/requests',
        data={
            '_token': token,
            'requester_name': 'Security QA Requester',
            'requester_office': 'MIS Office',
            'services[]': 'troubleshoot_pc',
            'description': description,
            'property_no': property_no,
            'date_request': time.strftime('%Y-%m-%d'),
            'time_request': time.strftime('%H:%M'),
        },
        files=files,
        allow_redirects=False,
        timeout=30,
    )


def request_row(property_no: str):
    escaped = property_no.replace("'", "''")
    return php_json(
        f'App\\Models\\ServiceRequest::where("property_no", "{escaped}")->latest("id")->first(['
        '"id","user_id","status","property_no","description"])'
    )


def output(check: str, **details):
    print(json.dumps({'check': check, **details}, sort_keys=True))


subprocess.run(['php', 'scripts/setup_blackbox_accounts.php'], cwd=ROOT, check=True, capture_output=True, text=True)
user_a = login('blackbox_requester', 'RequesterPass123!')
user_b = login('blackbox_requester_b', 'RequesterBPass123!')
output('two_user_login', user_a=302, user_b=302)

# Create User B data through the real HTTP form, including a harmless attachment.
victim_property = f'{PREFIX}-B'
victim_marker = f'PRIVATE-B-MARKER-{STAMP}'
victim_create = create_request(
    user_b,
    victim_property,
    victim_marker,
    files={'attachments[]': ('evidence.pdf', b'%PDF-1.4\n% security QA evidence\n', 'application/pdf')},
)
victim = request_row(victim_property)
if not victim:
    raise RuntimeError(f'User B request was not created: HTTP {victim_create.status_code}')
victim_id = victim['id']
attachment_id = php_json(
    f'App\\Models\\ServiceRequestAttachment::where("service_request_id", {victim_id})->value("id")'
)

message_token = csrf(user_b, f'/user/messenger?request={victim_id}')
message_marker = f'PRIVATE-B-MESSAGE-{STAMP}'
message_response = user_b.post(
    f'{BASE}/api/messages/send',
    data={'_token': message_token, 'service_request_id': victim_id, 'message': message_marker},
    timeout=20,
)
message_id = message_response.json().get('message', {}).get('id') if message_response.ok else None
output('user_b_fixture', create_status=victim_create.status_code, request_id=victim_id, attachment_id=attachment_id, message_id=message_id)

# Cross-user IDOR probes.
idor_paths = {
    'request_view': f'/requests/{victim_id}',
    'request_edit': f'/requests/{victim_id}/edit',
    'request_pdf': f'/request/{victim_id}/pdf',
    'request_attachment': f'/requests/{victim_id}/attachments/{attachment_id}',
    'messages': f'/api/messages/request/{victim_id}',
}
idor_statuses = {
    name: user_a.get(f'{BASE}{path}', allow_redirects=False, timeout=30).status_code
    for name, path in idor_paths.items()
}
output('idor', **idor_statuses)

# Direct admin route access as User A.
admin_get = user_a.get(f'{BASE}/admin/dashboard', allow_redirects=False, timeout=20)
admin_post = user_a.post(
    f'{BASE}/admin/service-requests/{victim_id}/update-status',
    data={'_token': csrf(user_a, '/requests'), 'status': 'processing'},
    allow_redirects=False,
    timeout=20,
)
output('privilege_escalation', admin_get=admin_get.status_code, admin_post=admin_post.status_code)

# Request and profile mass-assignment probes with database verification.
mass_property = f'{PREFIX}-MASS'
mass_create = user_a.post(
    f'{BASE}/requests',
    data={
        '_token': csrf(user_a, '/requests/create'),
        'requester_name': 'Mass Assignment QA',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': 'mass assignment probe',
        'property_no': mass_property,
        'status': 'closed',
        'approved_by': 999999,
        'role': 'admin',
        'is_admin': 1,
        'user_id': 999999,
    },
    allow_redirects=False,
    timeout=30,
)
mass_row = request_row(mass_property)

profile_response = user_a.post(
    f'{BASE}/user/settings/profile',
    data={
        '_token': csrf(user_a, '/user/profile'),
        'first_name': 'Blackbox',
        'last_name': 'Requester',
        'office': 'MIS Office',
        'current_password': 'RequesterPass123!',
        'role': 'admin',
        'is_admin': 1,
        'user_id': 999999,
    },
    allow_redirects=False,
    timeout=30,
)
account_state = php_json(
    'App\\Models\\User::where("username", "blackbox_requester")->first(['
    '"id","role","is_admin"])'
)
output(
    'mass_assignment',
    request_http=mass_create.status_code,
    request_state=mass_row,
    profile_http=profile_response.status_code,
    account_state=account_state,
)

# Session/account isolation across the main user surfaces.
isolation = {}
for name, path in {
    'dashboard': '/dashboard',
    'request_list': '/requests',
    'messenger': '/user/messenger',
    'notification_page': '/user/notifications',
    'notification_api': '/api/user/notifications',
}.items():
    response = user_a.get(f'{BASE}{path}', timeout=30)
    isolation[name] = {
        'status': response.status_code,
        'victim_request_visible': victim_marker in response.text,
        'victim_message_visible': message_marker in response.text,
    }
output('account_isolation', surfaces=isolation)

# Disguised executable upload must fail and create no request.
upload_property = f'{PREFIX}-UPLOAD'
upload_response = create_request(
    user_a,
    upload_property,
    'disguised executable upload probe',
    files={'attachments[]': ('shell.php.jpg', b'<?php echo "owned"; ?>', 'image/jpeg')},
)
upload_row = request_row(upload_property)
output('disguised_upload', http=upload_response.status_code, redirected_to=upload_response.headers.get('Location'), created=bool(upload_row))

# Stored text and message payloads must be escaped in rendered HTML.
injection_property = f'{PREFIX}-INJECT'
injection_payload = f'quote \' SQL -- <script>window.QA_{STAMP}=1</script>'
injection_create = create_request(user_a, injection_property, injection_payload)
injection_row = request_row(injection_property)
if not injection_row:
    raise RuntimeError(f'Injection fixture was not created: HTTP {injection_create.status_code}')
injection_id = injection_row['id']
detail_html = user_a.get(f'{BASE}/requests/{injection_id}', timeout=30).text
message_payload = f'chat \' ; <script>window.MSG_{STAMP}=1</script> --'
send_response = user_a.post(
    f'{BASE}/api/messages/send',
    data={
        '_token': csrf(user_a, f'/user/messenger?request={injection_id}'),
        'service_request_id': injection_id,
        'message': message_payload,
    },
    timeout=20,
)
messenger_html = user_a.get(f'{BASE}/user/messenger?request={injection_id}', timeout=30).text
output(
    'injection_escaping',
    request_http=injection_create.status_code,
    raw_script_in_detail=f'<script>window.QA_{STAMP}=1</script>' in detail_html,
    escaped_script_in_detail=f'&lt;script&gt;window.QA_{STAMP}=1&lt;/script&gt;' in detail_html,
    message_http=send_response.status_code,
    raw_script_in_messenger=f'<script>window.MSG_{STAMP}=1</script>' in messenger_html,
    escaped_script_in_messenger=f'&lt;script&gt;window.MSG_{STAMP}=1&lt;/script&gt;' in messenger_html,
)

# CSRF protection on a state-changing action.
csrf_missing = user_b.post(
    f'{BASE}/api/messages/send',
    data={'service_request_id': victim_id, 'message': 'missing token'},
    allow_redirects=False,
    timeout=20,
)
output('csrf_missing', http=csrf_missing.status_code)

# Login and request-submission rate limits, both exercised over HTTP.
bad_username = f'qa_missing_{STAMP}'
login_statuses = []
login_lock_message_seen = False
for _ in range(12):
    session = requests.Session()
    token = csrf(session, '/login')
    response = session.post(
        f'{BASE}/login',
        data={'_token': token, 'username': bad_username, 'password': 'WrongPassword!123'},
        allow_redirects=False,
        timeout=20,
    )
    login_statuses.append(response.status_code)
    if response.status_code in (302, 303):
        login_page = session.get(f'{BASE}/login', timeout=20)
        login_lock_message_seen = 'Too many login attempts' in login_page.text
    if response.status_code == 429 or login_lock_message_seen:
        break
output('login_rate_limit', statuses=login_statuses, http_throttled=429 in login_statuses,
       app_lock_message_seen=login_lock_message_seen)

submission_statuses = []
for _ in range(12):
    response = user_a.post(
        f'{BASE}/requests',
        data={'_token': csrf(user_a, '/requests/create'), 'description': 'rate-limit validation probe'},
        allow_redirects=False,
        timeout=20,
    )
    submission_statuses.append(response.status_code)
    if response.status_code == 429:
        break
output('request_rate_limit', statuses=submission_statuses, throttled=429 in submission_statuses)

print(json.dumps({'result': 'completed', 'prefix': PREFIX}, sort_keys=True))
