import json
import re
import subprocess
from pathlib import Path
import time
import requests

BASE = 'http://127.0.0.1:8000'
ROOT = Path('c:/xampp_new/htdocs/mis-service-request/mis-service-request')


def php_query(sql: str):
    result = subprocess.run(['php', '-r', sql], cwd=str(ROOT), capture_output=True, text=True, check=True)
    return result.stdout.strip()


def csrf(session, path):
    r = session.get(f'{BASE}{path}', timeout=15)
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', r.text)
    return m.group(1) if m else None


def login(session, username, password):
    token = csrf(session, '/login')
    return session.post(
        f'{BASE}/login',
        data={'username': username, 'password': password, '_token': token, 'remember': '1'},
        allow_redirects=False,
        timeout=15,
    )

req = requests.Session()
print('LOGIN', login(req, 'live_requester', 'RequesterPass123!').status_code)

# mass assignment check
page = req.get(f'{BASE}/requests/create', timeout=15)
token = csrf(req, '/requests/create')
create = req.post(
    f'{BASE}/requests',
    data={
        '_token': token,
        'requester_name': 'Mass Confirmation',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': 'mass assignment check',
        'property_no': 'MASS-CONFIRM-1',
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    },
    allow_redirects=False,
    timeout=15,
)
print('CREATE', create.status_code, create.headers.get('Location'))
php = '''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $user = App\\Models\\User::where("username", "live_requester")->first(); $row = App\\Models\\ServiceRequest::where("user_id", $user->id)->latest("id")->first(); echo json_encode(["id" => $row->id, "status" => $row->status, "description" => $row->description]);'''
latest = php_query(php)
print('LATEST_BEFORE_UPDATE', latest)
row_id = json.loads(latest)['id']
edit_page = req.get(f'{BASE}/requests/{row_id}/edit', timeout=15)
edit_token = csrf(req, f'/requests/{row_id}/edit')
update = req.put(
    f'{BASE}/requests/{row_id}',
    data={
        '_token': edit_token,
        '_method': 'PUT',
        'requester_name': 'Mass Confirmation',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': 'mass assignment attempt',
        'property_no': 'MASS-CONFIRM-1',
        'status': 'processing',
        'role': 'admin',
        'is_admin': '1',
        'approved_by': 'hacker',
        'user_id': '9999',
    },
    allow_redirects=False,
    timeout=15,
)
print('UPDATE', update.status_code, update.headers.get('Location'))
print('LATEST_AFTER_UPDATE', php_query(php))

# injection check
page2 = req.get(f'{BASE}/requests/create', timeout=15)
token2 = csrf(req, '/requests/create')
payload = 'quote: "I\'m here"; <script>alert(1)</script>; SQL: DROP TABLE users; --'
create2 = req.post(
    f'{BASE}/requests',
    data={
        '_token': token2,
        'requester_name': 'Injection Confirmation',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': payload,
        'property_no': 'INJECT-CONFIRM-1',
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    },
    allow_redirects=False,
    timeout=15,
)
print('CREATE_INJECTION', create2.status_code, create2.headers.get('Location'))
php_inj = '''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $user = App\\Models\\User::where("username", "live_requester")->first(); $row = App\\Models\\ServiceRequest::where("user_id", $user->id)->latest("id")->first(); echo json_encode(["id" => $row->id, "description" => $row->description]);'''
print('LATEST_INJECTION_STORE', php_query(php_inj))
row_id2 = json.loads(php_query(php_inj))['id']
view = req.get(f'{BASE}/requests/{row_id2}', timeout=15)
text = view.text
print('SCRIPT_LITERAL_IN_RESPONSE', '<script>alert(1)</script>' in text)
print('SCRIPT_ESCAPED_IN_RESPONSE', '&lt;script&gt;alert(1)&lt;/script&gt;' in text)
print('RENDER_SNIPPET', text[text.find('Injection Confirmation')-60:text.find('Injection Confirmation')+500].replace('\n', ' '))
