#!/usr/bin/env python3
"""Probe a LuCI login flow through the RTunnel SOCKS5 proxy.
Usage: python probe_luci_login.py <host> [http|https] [user] [password]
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
s.headers.update({'User-Agent': 'Mozilla/5.0 (probe)'})
base = f'{scheme}://{host}'
url = base + '/cgi-bin/luci'

try:
    r = s.get(url, timeout=25)
except Exception as e:
    print('GET ERROR', repr(e)); sys.exit(1)
print(f'[GET {url}] status={r.status_code} len={len(r.text)} final={r.url}')
if r.status_code != 200:
    print('BODY:', r.text[:800]); sys.exit(0)

m = re.search(r'<form[^>]*>', r.text, re.I)
print('FORM:', m.group(0) if m else 'NO FORM')
tok = re.search(r'name=["\']token["\'][^>]*value=["\']([^"\']*)', r.text, re.I)
if not tok:
    tok = re.search(r'value=["\']([^"\']*)["\'][^>]*name=["\']token', r.text, re.I)
token = tok.group(1) if tok else ''
print('TOKEN:', token or '(none)')
if not token:
    print('NO LOGIN TOKEN. body head:', r.text[:600]); sys.exit(0)

data = {'username': user, 'password': pw, 'token': token}
try:
    p = s.post(url, data=data, timeout=25, allow_redirects=False,
               headers={'Referer': url})
except Exception as e:
    print('POST ERROR', repr(e)); sys.exit(1)
print(f'[POST] status={p.status_code} location={p.headers.get("Location")}')
print('set-cookie=', p.headers.get('Set-Cookie'))
print('BODY:', p.text[:600])

# follow up: try to fetch admin page with whatever cookies we now have
try:
    a = s.get(base + '/cgi-bin/luci/admin/network/rtunnel', timeout=25, allow_redirects=False)
    print(f'[GET admin] status={a.status_code} location={a.headers.get("Location")} len={len(a.text)}')
except Exception as e:
    print('ADMIN ERROR', repr(e))
