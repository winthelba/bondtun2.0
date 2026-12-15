#!/usr/bin/env python3
import requests, urllib3
urllib3.disable_warnings()
SOCKS = 'socks5h://<USERNAME>:<REDACTED_PASSWORD>@203.0.113.13:22586'
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36',
      'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}

def sess():
    s=requests.Session(); s.proxies.update({'http':SOCKS,'https':SOCKS}); s.verify=False; s.headers.update(UA)
    return s

print("=== 1. https://10.0.0.1/cgi-bin/luci (browser HSTS upgrade scenario) ===")
for m in ['GET','POST']:
    try:
        s=sess()
        if m=='GET': r=s.get('https://10.0.0.1/cgi-bin/luci',timeout=15,allow_redirects=False)
        else: r=s.post('https://10.0.0.1/cgi-bin/luci',data={'luci_username':'root','luci_password':'<REDACTED_PASSWORD>'},timeout=15,allow_redirects=False)
        print(f'  {m} -> {r.status_code} loc={r.headers.get("Location")} body={r.text[:100]!r}')
    except Exception as e:
        print(f'  {m} -> ERR {type(e).__name__}: {str(e)[:100]}')

print("=== 2. uhttpd 405 body format (PUT static) ===")
try:
    s=sess(); r=s.put('http://10.0.0.1/rtunnel/index.html',timeout=15,allow_redirects=False)
    print(f'  PUT -> {r.status_code} body={r.text[:200]!r}')
except Exception as e: print('  ERR',e)

print("=== 3. full browser-style login via socks5, follow redirects ===")
try:
    s=sess()
    g=s.get('http://10.0.0.1/cgi-bin/luci',timeout=15,allow_redirects=False)
    print(f'  GET  -> {g.status_code}')
    p=s.post('http://10.0.0.1/cgi-bin/luci',data={'luci_username':'root','luci_password':'<REDACTED_PASSWORD>'},timeout=15,allow_redirects=False)
    print(f'  POST -> {p.status_code} loc={p.headers.get("Location")}')
    if p.headers.get('Location'):
        loc=p.headers['Location']
        url='http://10.0.0.1'+loc if loc.startswith('/') else loc
        f=s.get(url,timeout=15,allow_redirects=False)
        print(f'  FOLLOW -> {f.status_code} body-head={f.text[:80]!r}')
except Exception as e: print('  ERR',e)
