import re
import time

import requests

BASE = 'http://127.0.0.1:8000'


def token_from(response):
    match = re.search(r'name="_token"[^>]*value="([^"]+)"', response.text)
    return match.group(1) if match else None


def login(session, username, password):
    page = session.get(f'{BASE}/login', timeout=15)
    token = token_from(page)
    if not token:
        raise RuntimeError(f'No CSRF token on login for {username}')
    resp = session.post(
        f'{BASE}/login',
        data={'username': username, 'password': password, '_token': token, 'remember': '1'},
        allow_redirects=False,
        timeout=15,
    )
    return resp


def create_request(session, name='Blackbox Request'):
    page = session.get(f'{BASE}/requests/create', timeout=15)
    token = token_from(page)
    if not token:
        raise RuntimeError('No request CSRF token found')
    payload = {
        '_token': token,
        'requester_name': name,
        'requester_office': 'MIS Office',
        'services': ['troubleshoot_pc'],
        'description': 'Blackbox HTTP test request',
        'property_no': 'BB-HTTP-001',
        'date_request': time.strftime('%Y-%m-%d'),
        'time_request': time.strftime('%H:%M'),
    }
    return session.post(f'{BASE}/requests', data=payload, allow_redirects=False, timeout=15)


print('== SETUP ==')
requester = requests.Session()
req_login = login(requester, 'blackbox_requester', 'RequesterPass123!')
print('requester login ->', req_login.status_code, req_login.headers.get('Location'))
admin = requests.Session()
admin_login = login(admin, 'blackbox_admin', 'AdminPass123!')
print('admin login ->', admin_login.status_code, admin_login.headers.get('Location'))

print('\n== 1) IDOR ==')
idor = requester.get(f'{BASE}/admin/service-requests/1', allow_redirects=False, timeout=15)
print('status:', idor.status_code)
print('location:', idor.headers.get('Location'))
print('snippet:', idor.text[:250].replace('\n', ' '))

print('\n== 2) PRIVILEGE ESCALATION ==')
page = requester.get(f'{BASE}/requests', timeout=15)
token = token_from(page)
priv = requester.post(
    f'{BASE}/admin/service-requests/1/triage',
    data={'_token': token, 'assigned_technician_id': '', 'technician_notes': 'Escalation probe', 'start_processing': '0'},
    allow_redirects=False,
    timeout=15,
)
print('status:', priv.status_code)
print('location:', priv.headers.get('Location'))
print('snippet:', priv.text[:250].replace('\n', ' '))

print('\n== 3) MASS ASSIGNMENT ==')
create_resp = create_request(requester, 'Mass Assignment Target')
print('create status:', create_resp.status_code)
print('create location:', create_resp.headers.get('Location'))
request_id = None
if create_resp.headers.get('Location'):
    match = re.search(r'/requests/(\d+)', create_resp.headers.get('Location'))
    if match:
        request_id = int(match.group(1))
print('request_id:', request_id)
edit_page = requester.get(f'{BASE}/requests/{request_id}/edit', timeout=15)
edit_token = token_from(edit_page)
mass = requester.put(
    f'{BASE}/requests/{request_id}',
    data={
        '_token': edit_token,
        '_method': 'PUT',
        'requester_name': 'Blackbox',
        'requester_office': 'MIS Office',
        'services': ['troubleshoot_pc'],
        'description': 'Mass assignment attempt',
        'property_no': 'BB-MASS-001',
        'role': 'admin',
        'is_admin': '1',
        'status': 'processing',
        'user_id': '9999',
    },
    allow_redirects=False,
    timeout=15,
)
print('status:', mass.status_code)
print('location:', mass.headers.get('Location'))
print('snippet:', mass.text[:250].replace('\n', ' '))

print('\n== 4) UNAUTHENTICATED ACCESS ==')
anon = requests.Session()
for path in ['/requests', '/admin/dashboard', '/admin/service-requests', '/admin/service-requests/1']:
    r = anon.get(f'{BASE}{path}', allow_redirects=False, timeout=15)
    print(path, '->', r.status_code, r.headers.get('Location'))

print('\n== 5) DISGUISED FILE UPLOAD ==')
page = requester.get(f'{BASE}/requests/create', timeout=15)
form_token = token_from(page)
files = {'attachments[]': ('shell.php.jpg', b'<?php echo "owned"; ?>', 'image/jpeg')}
data = {
    '_token': form_token,
    'requester_name': 'Upload Tester',
    'requester_office': 'MIS Office',
    'services': ['troubleshoot_pc'],
    'description': 'Disguised upload probe',
    'property_no': 'BB-UPLOAD-001',
    'date_request': time.strftime('%Y-%m-%d'),
    'time_request': time.strftime('%H:%M'),
}
upload = requester.post(f'{BASE}/requests', data=data, files=files, allow_redirects=False, timeout=15)
print('status:', upload.status_code)
print('location:', upload.headers.get('Location'))
print('snippet:', upload.text[:250].replace('\n', ' '))

print('\n== 6) INJECTION PROBES ==')
for payload_user, payload_password in [("' OR '1'='1", "' OR '1'='1"), ("admin'--", 'anything')]:
    page = requests.get(f'{BASE}/login', timeout=15)
    csrf = token_from(page)
    inj = requests.post(
        f'{BASE}/login',
        data={'username': payload_user, 'password': payload_password, '_token': csrf},
        allow_redirects=False,
        timeout=15,
    )
    print('payload', payload_user, '->', inj.status_code, inj.headers.get('Location'))
    print('snippet:', inj.text[:180].replace('\n', ' '))

print('\n== 7) RATE LIMITING ==')
for i in range(1, 13):
    page = requests.get(f'{BASE}/login', timeout=15)
    token = token_from(page)
    r = requests.post(
        f'{BASE}/login',
        data={'username': 'wronguser', 'password': 'wrongpass', '_token': token},
        allow_redirects=False,
        timeout=15,
    )
    print(f'failed #{i}: status={r.status_code}, location={r.headers.get("Location")}')
    if r.status_code == 429:
        break

print('\n== 8) SECURITY HEADERS ==')
root = requests.get(f'{BASE}/', timeout=15)
for key in ['X-Frame-Options', 'X-Content-Type-Options', 'X-XSS-Protection', 'Content-Security-Policy', 'Referrer-Policy', 'Permissions-Policy', 'Set-Cookie']:
    print(f'{key}: {root.headers.get(key)}')
