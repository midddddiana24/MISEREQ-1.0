import json
import re
import subprocess
import time
from pathlib import Path

import requests

BASE = 'http://127.0.0.1:8000'


def php_query(code: str) -> str:
    result = subprocess.run(
        ['php', '-r', code],
        cwd=Path(__file__).resolve().parent.parent,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def csrf(session, path):
    resp = session.get(f'{BASE}{path}', timeout=15)
    match = re.search(r'name="_token"[^>]*value="([^"]+)"', resp.text)
    return match.group(1) if match else None


def login(session, username, password):
    token = csrf(session, '/login')
    return session.post(
        f'{BASE}/login',
        data={'username': username, 'password': password, '_token': token, 'remember': '1'},
        allow_redirects=False,
        timeout=15,
    )


print('=== SETUP ===')
subprocess.run(['php', 'scripts/live_security_accounts.php'], cwd=Path(__file__).resolve().parent.parent, check=True)
req = requests.Session()
admin = requests.Session()
requester_login = login(req, 'live_requester', 'RequesterPass123!')
admin_login = login(admin, 'live_admin', 'AdminPass123!')
print('requester_login_status', requester_login.status_code, requester_login.headers.get('Location'))
print('admin_login_status', admin_login.status_code, admin_login.headers.get('Location'))

victim_id = php_query('''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $requesterId = App\\Models\\User::where("username", "live_requester")->value("id"); $id = App\\Models\\ServiceRequest::query()->whereNotNull("user_id")->where("user_id", "!=", $requesterId)->orderBy("id", "desc")->value("id"); echo ($id ?: "NONE");''')
print('victim_id', victim_id)

print('=== 1 IDOR ===')
idor_get = req.get(f'{BASE}/requests/{victim_id}', allow_redirects=False, timeout=15)
idor_edit = req.get(f'{BASE}/requests/{victim_id}/edit', allow_redirects=False, timeout=15)
idor_pdf = req.get(f'{BASE}/requests/{victim_id}/pdf', allow_redirects=False, timeout=15)
print('GET /requests/{id} =>', idor_get.status_code, idor_get.headers.get('Location'))
print('GET /requests/{id}/edit =>', idor_edit.status_code, idor_edit.headers.get('Location'))
print('GET /requests/{id}/pdf =>', idor_pdf.status_code, idor_pdf.headers.get('Location'))

print('=== 2 PRIVESC ===')
priv_get = req.get(f'{BASE}/admin/dashboard', allow_redirects=False, timeout=15)
priv_post = req.post(
    f'{BASE}/admin/service-requests/{victim_id}/update-status',
    data={'_token': csrf(req, f'/requests/{victim_id}'), 'status': 'processing', 'remarks': 'priv esc probe'},
    allow_redirects=False,
    timeout=15,
)
print('GET /admin/dashboard =>', priv_get.status_code, priv_get.headers.get('Location'))
print('POST /admin/service-requests/{id}/update-status =>', priv_post.status_code, priv_post.headers.get('Location'))
print('privilege_escalation_snippet', priv_post.text[:220].replace('\n', ' '))

print('=== 3 MASS ASSIGNMENT ===')
create_page = req.get(f'{BASE}/requests/create', timeout=15)
create_token = csrf(req, '/requests/create')
create_req = req.post(
    f'{BASE}/requests',
    data={
        '_token': create_token,
        'requester_name': 'Mass Assignment Probe',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': 'mass assignment probe',
        'property_no': 'MASS-ASSIGN-1',
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    },
    allow_redirects=False,
    timeout=15,
)
loc = create_req.headers.get('Location')
print('create_status', create_req.status_code, loc)
req_id = None
if loc and '/requests/' in loc:
    m = re.search(r'/requests/(\d+)', loc)
    if m:
        req_id = int(m.group(1))
print('created_request_id', req_id)
if req_id:
    edit_page = req.get(f'{BASE}/requests/{req_id}/edit', timeout=15)
    upd_token = csrf(req, f'/requests/{req_id}/edit')
    mass = req.put(
        f'{BASE}/requests/{req_id}',
        data={
            '_token': upd_token,
            '_method': 'PUT',
            'requester_name': 'Mass Assignment Probe',
            'requester_office': 'MIS Office',
            'services[]': 'troubleshoot_pc',
            'description': 'mass assignment attempt',
            'property_no': 'MASS-ASSIGN-1',
            'status': 'processing',
            'role': 'admin',
            'is_admin': '1',
            'approved_by': 'hacker',
            'user_id': '9999',
        },
        allow_redirects=False,
        timeout=15,
    )
    print('mass_assignment_status', mass.status_code, mass.headers.get('Location'))
    print('mass_assignment_snippet', mass.text[:220].replace('\n', ' '))
    # verify DB fields stayed unchanged
    db_check = php_query(f'''require "vendor/autoload.php"; $app = require "bootstrap/app.php"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $row = App\\Models\\ServiceRequest::find({req_id}); echo json_encode(["status" => $row->status, "role" => $row->user?->role ?? null, "is_admin" => $row->user?->is_admin ?? null, "user_id" => $row->user_id]);''')
    print('db_check_after_mass_assignment', db_check)

print('=== 4 UNAUTHED ===')
for path in ['/requests', '/requests/create', '/dashboard', '/admin/dashboard', '/admin/service-requests', '/admin/service-requests/1', '/user/profile']:
    r = requests.get(f'{BASE}{path}', allow_redirects=False, timeout=15)
    print(path, '=>', r.status_code, r.headers.get('Location'))

print('=== 5 DISGUISED UPLOAD ===')
up_page = req.get(f'{BASE}/requests/create', timeout=15)
up_token = csrf(req, '/requests/create')
files = {'attachments[]': ('shell.php.jpg', b'<?php echo "owned"; ?>', 'image/jpeg')}
upload = req.post(
    f'{BASE}/requests',
    data={
        '_token': up_token,
        'requester_name': 'Upload Tester',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': 'disguised upload probe',
        'property_no': 'UPLOAD-FAKE-1',
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    },
    files=files,
    allow_redirects=False,
    timeout=15,
)
print('upload_status', upload.status_code, upload.headers.get('Location'))
print('upload_snippet', upload.text[:220].replace('\n', ' '))

print('=== 6 INJECTION ===')
inj_page = req.get(f'{BASE}/requests/create', timeout=15)
inj_token = csrf(req, '/requests/create')
inj_text = 'quote: "I\'m here"; <script>alert(1)</script>; SQL: DROP TABLE users; --'
inj = req.post(
    f'{BASE}/requests',
    data={
        '_token': inj_token,
        'requester_name': 'Injection Probe',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': inj_text,
        'property_no': 'INJECT-1',
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    },
    allow_redirects=False,
    timeout=15,
)
print('inject_create_status', inj.status_code, inj.headers.get('Location'))
try:
    redirect = inj.headers.get('Location', '')
    inj_id = re.search(r'/requests/(\d+)', redirect)
    inj_id = int(inj_id.group(1)) if inj_id else None
except Exception:
    inj_id = None
print('inject_request_id', inj_id)
if inj_id:
    view = req.get(f'{BASE}/requests/{inj_id}', timeout=15)
    text = view.text
    print('script_literal_present', '<script>alert(1)</script>' in text)
    print('script_escaped_present', '&lt;script&gt;alert(1)&lt;/script&gt;' in text)
    print('payload_rendered_excerpt', text[text.find('Injection Probe'):text.find('Injection Probe') + 500].replace('\n', ' '))

print('=== 7 RATE LIMIT ===')
for i in range(1, 16):
    sess = requests.Session()
    token = csrf(sess, '/login')
    r = sess.post(
        f'{BASE}/login',
        data={'username': 'wronguser', 'password': 'wrongpass', '_token': token},
        allow_redirects=False,
        timeout=15,
    )
    print('attempt', i, '=>', r.status_code, r.headers.get('Location'))
    if r.status_code == 429:
        break

print('=== 8 HEADERS ===')
for path in ['/login', '/', '/requests/create']:
    r = requests.get(f'{BASE}{path}', timeout=15)
    print('PATH', path, 'STATUS', r.status_code)
    for h in ['Strict-Transport-Security', 'X-Content-Type-Options', 'X-Frame-Options', 'X-XSS-Protection', 'Content-Security-Policy', 'Referrer-Policy']:
        print(h, '=>', r.headers.get(h))
