import re
import subprocess
import requests

BASE = 'http://127.0.0.1:8000'
ROOT = 'c:/xampp_new/htdocs/mis-service-request/mis-service-request'


def csrf(session, path):
    r = session.get(f'{BASE}{path}', timeout=15)
    match = re.search(r'name="_token"[^>]*value="([^"]+)"', r.text)
    return match.group(1) if match else None


def php_query(code: str):
    result = subprocess.run(['php', '-r', code], cwd=ROOT, capture_output=True, text=True, check=True)
    return result.stdout.strip()

session = requests.Session()
login = session.post(
    f'{BASE}/login',
    data={
        'username': 'live_requester',
        'password': 'RequesterPass123!',
        '_token': csrf(session, '/login'),
        'remember': '1',
    },
    allow_redirects=False,
    timeout=15,
)
print('LOGIN_STATUS', login.status_code, login.headers.get('Location'))
requester_id = php_query('''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); echo App\\Models\\User::where("username", "live_requester")->value("id");''')
other_request_id = php_query(f'''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $requesterId = {requester_id}; $id = App\\Models\\ServiceRequest::query()->whereNotNull("user_id")->where("user_id", "!=", $requesterId)->orderBy("id", "desc")->value("id"); echo ($id ?: "NONE");''')
print('TARGET_REQUEST_ID', other_request_id)
page = session.get(f'{BASE}/requests/create', timeout=15)
print('PAGE_STATUS', page.status_code)
token = csrf(session, '/requests/create')
print('CSRF_TOKEN_PRESENT', bool(token), 'TOKEN_LEN', len(token or ''))
resp = session.post(
    f'{BASE}/admin/service-requests/{other_request_id}/update-status',
    data={'_token': token, 'status': 'processing', 'remarks': 'valid csrf retest'},
    allow_redirects=False,
    timeout=15,
)
print('ADMIN_POST_STATUS', resp.status_code)
print('ADMIN_POST_LOCATION', resp.headers.get('Location'))
print('ADMIN_POST_SNIPPET', resp.text[:240].replace('\n', ' '))
