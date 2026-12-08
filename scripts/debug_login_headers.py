import re
import requests

s = requests.Session()
r = s.get('http://127.0.0.1:8000/login', timeout=15)
print('GET_STATUS', r.status_code)
print('COOKIE_DICT', r.cookies.get_dict())
print('SET_COOKIE', r.headers.get('Set-Cookie'))
match = re.search(r'name="_token"[^>]*value="([^"]+)"', r.text)
print('TOKEN_FOUND', bool(match))
if match:
    print('TOKEN_PREFIX', match.group(1)[:20])

login = s.post(
    'http://127.0.0.1:8000/login',
    data={'username':'live_requester','password':'RequesterPass123!','_token': match.group(1) if match else '', 'remember':'1'},
    allow_redirects=False,
    timeout=15,
)
print('POST_STATUS', login.status_code)
print('POST_SET_COOKIE', login.headers.get('Set-Cookie'))
print('LOCATION', login.headers.get('Location'))
print('BODY_PREFIX', login.text[:250].replace('\n',' '))
