import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

BASE = 'http://127.0.0.1:8000'
USERNAME = 'live_requester'
PASSWORD = 'RequesterPass123!'
ATTEMPTS = 40
PREFIX = 'CONC-'


def fetch_token(html: str) -> str:
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', html)
    if not m:
        raise RuntimeError('CSRF token not found in page HTML')
    return m.group(1)


def php_query(code: str):
    out = subprocess.check_output(['php', '-r', code], cwd=str(Path(__file__).resolve().parent.parent), text=True)
    return out.strip()


def login(session: requests.Session):
    r = session.get(f'{BASE}/login', timeout=20)
    r.raise_for_status()
    token = fetch_token(r.text)
    login_resp = session.post(
        f'{BASE}/login',
        data={'username': USERNAME, 'password': PASSWORD, '_token': token, 'remember': '1'},
        allow_redirects=False,
        timeout=20,
    )
    if login_resp.status_code not in (200, 302, 303):
        raise RuntimeError(f'Login failed: HTTP {login_resp.status_code}: {login_resp.text[:200]}')
    return login_resp


def create_request(index: int, session: requests.Session):
    create_page = session.get(f'{BASE}/requests/create', timeout=20)
    create_page.raise_for_status()
    token = fetch_token(create_page.text)

    property_no = f'{PREFIX}{time.strftime("%Y%m%d%H%M%S")}-{index:02d}'
    payload = {
        '_token': token,
        'requester_name': 'Concurrency Test User',
        'requester_office': 'MIS Office',
        'services[]': 'troubleshoot_pc',
        'description': f'Concurrency sanity check request #{index + 1}',
        'property_no': property_no,
        'date_of_request': time.strftime('%Y-%m-%d'),
        'time_of_request': time.strftime('%H:%M'),
    }
    resp = session.post(f'{BASE}/requests', data=payload, allow_redirects=False, timeout=30)
    location = resp.headers.get('Location')
    req_id = None
    if location:
        m = re.search(r'/requests/(\d+)', location)
        if m:
            req_id = int(m.group(1))
    return {'index': index, 'status': resp.status_code, 'location': location, 'request_id': req_id, 'property_no': property_no}


def main():
    print('=== Concurrency sanity test starting ===')
    session = requests.Session()
    login(session)

    barrier = threading.Barrier(ATTEMPTS)
    results = []

    def worker(i):
        barrier.wait(timeout=30)
        return create_request(i, session)

    with ThreadPoolExecutor(max_workers=ATTEMPTS) as pool:
        futures = [pool.submit(worker, i) for i in range(ATTEMPTS)]
        for future in futures:
            results.append(future.result())

    request_ids = [r['request_id'] for r in results if r['request_id'] is not None]
    db_rows = php_query(
        "require \"vendor/autoload.php\"; $app = require \"bootstrap/app.php\"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $rows = App\\Models\\ServiceRequest::where('property_no', 'like', 'CONC-%')->orderBy('id','desc')->get(['id','control_number','property_no']); echo $rows->toJson();"
    )
    print('results=' + str(results))
    print('request_ids=' + str(request_ids))
    print('db_rows=' + db_rows[:1000])

    control_numbers = php_query(
        "require \"vendor/autoload.php\"; $app = require \"bootstrap/app.php\"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); $codes = App\\Models\\ServiceRequest::where('property_no', 'like', 'CONC-%')->pluck('control_number')->all(); echo json_encode($codes);"
    )
    duplicate_count = len(control_numbers) - len(set(control_numbers)) if isinstance(control_numbers, list) else 0
    print('duplicate_control_number_count=' + str(duplicate_count))

    bad_statuses = [r for r in results if r['status'] >= 400]
    if bad_statuses:
        print('bad_statuses=' + str(bad_statuses))
        print('=== Concurrency sanity test failed ===')
        return 1

    if duplicate_count > 0:
        print('=== Duplicate control numbers found ===')
        return 1

    php_query(
        "require \"vendor/autoload.php\"; $app = require \"bootstrap/app.php\"; $kernel = $app->make(Illuminate\\Contracts\\Console\\Kernel::class); $kernel->bootstrap(); App\\Models\\ServiceRequest::where('property_no', 'like', 'CONC-%')->delete(); echo 'cleanup_done';"
    )
    print('cleanup_done=true')

    print('=== Concurrency sanity test passed ===')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
