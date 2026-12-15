#!/usr/bin/env python3
"""Login probe with correct legacy+modern LuCI field names."""
import requests, sys, urllib3
urllib3.disable_warnings()
host = sys.argv[1]; user = sys.argv[2] if len(sys.argv)>2 else 'root'; pw = sys.argv[3] if len(sys.argv)>3 else '<REDACTED_PASSWORD>'
SOCKS = 'socks5h://<USERNAME>:<REDACTED_PASSWORD>@203.0.113.13:22586'
s = requests.Session(); s.proxies.update({'http':SOCKS,'https':SOCKS}); s.verify=False
s.headers.update({'User-Agent':'Mozilla/5.0'})
base = f'http://{host}'
url = base + '/cgi-bin/luci'

r = s.get(url, timeout=25)
print(f'[GET] {r.status_code}')
# try both field naming schemes
for fields in [ {'luci_username':user,'luci_password':pw}, {'username':user,'password':pw} ]:
    s2 = requests.Session(); s2.proxies.update({'http':SOCKS,'https':SOCKS}); s2.verify=False
    s2.headers.update({'User-Agent':'Mozilla/5.0'})
    s2.get(url, timeout=25)
    p = s2.post(url, data=fields, timeout=25, allow_redirects=False)
    print(f'[POST {list(fields.keys())}] status={p.status_code} loc={p.headers.get("Location")} cookie={p.headers.get("Set-Cookie")}')
    if p.status_code in (200,302) and p.headers.get('Set-Cookie'):
        print('  >>> LOGIN OK with these fields')
        # probe admin + rtunnel page + CGI
        loc = p.headers.get('Location') or '/cgi-bin/luci/admin/status/overview'
        if loc.startswith('/'): loc = base + loc
        a = s2.get(loc, timeout=25, allow_redirects=False)
        print(f'  [admin] {a.status_code} len={len(a.text)}')
        c = s2.get(base+'/cgi-bin/rtunnel?action=state', timeout=25, allow_redirects=False)
        print(f'  [CGI state] {c.status_code} body={c.text[:400]}')
        break
