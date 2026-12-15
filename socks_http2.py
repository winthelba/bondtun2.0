import socket, struct, json

PROXY = ('203.0.113.13', 22581)
U, P = b'<USERNAME>', b'<REDACTED_PASSWORD>'

def connect(target_ip, target_port, timeout=8):
    s = socket.socket(); s.settimeout(timeout)
    s.connect(PROXY)
    s.sendall(bytes([5,1,2])); s.recv(2)
    s.sendall(bytes([1,len(U)])+U+bytes([len(P)])+P); a=s.recv(2)
    if a != bytes([1,0]): raise RuntimeError('auth '+a.hex())
    s.sendall(bytes([5,1,0,1])+socket.inet_aton(target_ip)+struct.pack('>H',target_port))
    c = s.recv(10)
    if c[1] != 0: raise RuntimeError('connect REP='+c[1].hex())
    return s

def req(ip, port, path, extra=''):
    s = connect(ip, port)
    r = f'GET {path} HTTP/1.1\r\nHost: {ip}:{port}\r\nUser-Agent: probe\r\n{extra}Connection: close\r\n\r\n'
    s.sendall(r.encode())
    data=b''
    try:
        while True:
            d=s.recv(8192)
            if not d: break
            data+=d
            if len(data)>300000: break
    except: pass
    s.close()
    body = data.split(b'\r\n\r\n',1)[-1] if b'\r\n\r\n' in data else data
    head = data.split(b'\r\n\r\n',1)[0].decode('utf-8','replace')
    return head, body.decode('utf-8','replace')

# 1) LuCI 登录页（可能泄露主机名/版本）
h,b = req('127.0.0.1',80,'/cgi-bin/luci/')
print('=== LuCI login head ==='); print(h[:300])
print('=== title/host hints ==='); 
import re
for kw in ['<title>','hostname','OpenWrt','LuCI','<h2']:
    m = re.findall(r'.{0,40}'+re.escape(kw)+r'.{0,60}', b, re.I)
    if m: print(f'  [{kw}]', m[:2])

# 2) ubus 通过 rpcd? 需要登录,先试 system board 未授权
print('=== try /cgi-bin/luci/rpc/sys (no auth) ===')
h,b = req('127.0.0.1',80,'/cgi-bin/luci/rpc/sys')
print(h[:200]); print(b[:300])
