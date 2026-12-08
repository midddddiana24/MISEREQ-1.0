import re
import time
import requests

BASE = 'http://127.0.0.1:8000'


def csrf(resp):
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', resp.text)
    return m.group(1) if m else None


def login(session, username, password):
    r = session.get(f'{BASE}/login', timeout=15)
    token = csrf(r)
    return session.post(
        f'{BASE}/login',
        data={'username': username, 'password': password, '_token': token, 'remember': '1'},
        allow_redirects=False,
        timeout=15,
    )

# 00 ensure the live accounts exist and can be used
req_session = requests.Session()
req_login = login(req_session, 'blackbox_requester', 'RequesterPass123!')
admin_session = requests.Session()
admin_login = login(admin_session, 'blackbox_admin', 'AdminPass123!')
print('REQUESTER_LOGIN', req_login.status_code, req_login.headers.get('Location'))
print('ADMIN_LOGIN', admin_login.status_code, admin_login.headers.get('Location'))

# 01 IDOR
idor = req_session.get(f'{BASE}/admin/service-requests/1', allow_redirects=False, timeout=15)
print('IDOR', idor.status_code, idor.headers.get('Location'))
print('IDOR_SNIPPET', idor.text[:220].replace('\n', ' '))

# 02 privilege escalation
p = req_session.get(f'{BASE}/requests', timeout=15)
priv_token = csrf(p)
priv = req_session.post(
    f'{BASE}/admin/service-requests/1/triage',
    data={'_token': priv_token, 'assigned_technician_id': '', 'technician_notes': 'priv esc probe', 'start_processing': '0'},
    allow_redirects=False,
    timeout=15,
)
print('PRIV_ESC', priv.status_code, priv.headers.get('Location'))
print('PRIV_ESC_SNIPPET', priv.text[:220].replace('\n', ' '))

# 03 mass assignment
r = req_session.get(f'{BASE}/requests/create', timeout=15)
form_token = csrf(r)
create = req_session.post(
    f'{BASE}/requests',
    data={'_token': form_token, 'requester_name': 'Mass Target', 'requester_office': 'MIS Office', 'services': ['troubleshoot_pc'], 'description': 'mass assignment probe', 'property_no': 'BB-MASS-1', 'date_request': time.strftime('%Y-%m-%d'), 'time_request': time.strftime('%H:%M')},
    allow_redirects=False,
    timeout=15,
)
print('CREATE_REQ', create.status_code, create.headers.get('Location'))
request_id = None
if create.headers.get('Location'):
    m = re.search(r'/requests/(\d+)', create.headers.get('Location'))
    if m: request_id = int(m.group(1))
print('REQUEST_ID', request_id)
if request_id:
    e = req_session.get(f'{BASE}/requests/{request_id}/edit', timeout=15)
    upd_token = csrf(e)
    mass = req_session.put(
        f'{BASE}/requests/{request_id}',
        data={'_token': upd_token, '_method': 'PUT', 'requester_name': 'Mass Target', 'requester_office': 'MIS Office', 'services': ['troubleshoot_pc'], 'description': 'mass assignment attempt', 'property_no': 'BB-MASS-1', 'role': 'admin', 'is_admin': '1', 'status': 'processing', 'user_id': '9999'},
        allow_redirects=False,
        timeout=15,
    )
    print('MASS_ASSIGN', mass.status_code, mass.headers.get('Location'))
    print('MASS_SNIPPET', mass.text[:220].replace('\n', ' '))

# 04 unauthenticated access
anon = requests.Session()
print('UNAUTH')
for path in ['/requests', '/admin/dashboard', '/admin/service-requests', '/admin/service-requests/1']:
    r = anon.get(f'{BASE}{path}', allow_redirects=False, timeout=15)
    print(path, '->', r.status_code, r.headers.get('Location'))

# 05 disguised file upload
r = req_session.get(f'{BASE}/requests/create', timeout=15)
up_token = csrf(r)
files = {'attachments[]': ('shell.php.jpg', b'<?php echo "owned"; ?>', 'image/jpeg')}
data = {'_token': up_token, 'requester_name': 'Upload Tester', 'requester_office': 'MIS Office', 'services': ['troubleshoot_pc'], 'description': 'upload probe', 'property_no': 'BB-UPLOAD-2', 'date_request': time.strftime('%Y-%m-%d'), 'time_request': time.strftime('%H:%M')}
upload = req_session.post(f'{BASE}/requests', data=data, files=files, allow_redirects=False, timeout=15)
print('UPLOAD', upload.status_code, upload.headers.get('Location'))
print('UPLOAD_SNIPPET', upload.text[:220].replace('\n', ' '))

# 06 injection probes
print('INJECTION')
for user_value, pass_value in [("' OR '1'='1", "' OR '1'='1"), ("admin'--", 'anything')]:
    page = requests.get(f'{BASE}/login', timeout=15)
    token = csrf(page)
    inj = requests.post(f'{BASE}/login', data={'username': user_value, 'password': pass_value, '_token': token}, allow_redirects=False, timeout=15)
    print(user_value, '->', inj.status_code, inj.headers.get('Location'))
    print('INJECTION_SNIPPET', inj.text[:200].replace('\n', ' '))

# 07 rate limiting
print('RATE_LIMIT')
for i in range(1, 13):
    page = requests.get(f'{BASE}/login', timeout=15)
    token = csrf(page)
    r = requests.post(f'{BASE}/login', data={'username': 'wronguser', 'password': 'wrongpass', '_token': token}, allow_redirects=False, timeout=15)
    print('try', i, '->', r.status_code, r.headers.get('Location'))
    if r.status_code == 429:
        break

# 08 headers
root = requests.get(f'{BASE}/', timeout=15)
print('HEADERS')
for key in ['X-Frame-Options', 'X-Content-Type-Options', 'X-XSS-Protection', 'Content-Security-Policy', 'Referrer-Policy', 'Permissions-Policy']:
    print(key, '->', root.headers.get(key))
