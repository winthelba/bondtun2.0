#!/usr/bin/env python3
"""Full LuCI login + RTunnel CGI probe through the RTunnel SOCKS5 proxy.
Usage: python probe_full.py <host> [http|https] [user] [password]
"""
import requests, re, sys, urllib3
urllib3.disable_warnings()

host = sys.argv[1]
scheme = sys.argv[2] if len(sys.argv) > 2 else 'http'
user = sys.argv[3] if len(sys.argv) > 3 else 'root'
pw = sys.argv[4] if len(sys.argv) > 4 else '<REDACTED_PASSWORD>'
SOCKS = 'socks5h://<USERNAME>:<REDACTED_PASSWORD>@203.0.113.13:22586'

s = requests.Session()
s.proxies.update({'http': SOCKS, 'https': SOCKS})
s.verify = False
s.headers.update({'User-Agent': 'Mozilla/5.0'})
base = f'{scheme}://{host}'
url = base + '/cgi-bin/luci'

r = s.get(url, timeout=25)
print(f'[GET login] status={r.status_code} len={len(r.text)}')
html = r.text
tok = None
for pat in [r'name=["\']token["\'][^>]*?value=["\']([^"\']+)',
            r'value=["\']([^"\']+)["\'][^>]*?name=["\']token["\']']:
    m = re.search(pat, html, re.I)
    if m:
        tok = m.group(1); break
print('token =', tok)
if not tok:
    print('NO TOKEN. body head:', html[:500]); sys.exit(0)

data = {'username': user, 'password': pw, 'token': tok}
p = s.post(url, data=data, timeout=25, allow_redirects=False)
print(f'[POST login] status={p.status_code} loc={p.headers.get("Location")}')
print('  set-cookie =', p.headers.get('Set-Cookie'))
print('  body head  =', p.text[:200])
print('  cookies now =', s.cookies.get_dict())

for method in ['GET', 'POST']:
    try:
        if method == 'GET':
            g = s.get(base + '/cgi-bin/rtunnel?action=state', timeout=25, allow_redirects=False)
        else:
            g = s.post(base + '/cgi-bin/rtunnel', data={'action': 'state'}, timeout=25, allow_redirects=False)
        print(f'[CGI {method}] status={g.status_code} len={len(g.text)} body={g.text[:300]}')
    except Exception as e:
        print(f'[CGI {method}] ERROR {e!r}')
