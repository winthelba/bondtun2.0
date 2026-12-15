#!/usr/bin/env python3
import requests, urllib3
urllib3.disable_warnings()
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
targets = [
    'https://jx.17222328.xyz:444/cgi-bin/luci',
    'https://jx.17222328.xyz/cgi-bin/luci',
    'http://jx.17222328.xyz/cgi-bin/luci',
    'http://jx.17222328.xyz:81/cgi-bin/luci',
]
for u in targets:
    for method in ['GET','POST']:
        try:
            s = requests.Session()
            if method=='GET':
                r = s.get(u, headers=UA, timeout=15, verify=False, allow_redirects=False)
            else:
                r = s.post(u, headers=UA, data={'luci_username':'root','luci_password':'<REDACTED_PASSWORD>'},
                           timeout=15, verify=False, allow_redirects=False)
            body = r.text.replace('\n',' ')[:80]
            print(f'{method:4} {u:46} -> {r.status_code} loc={r.headers.get("Location")} body={body!r}')
        except Exception as e:
            print(f'{method:4} {u:46} -> ERR {type(e).__name__}: {str(e)[:80]}')
