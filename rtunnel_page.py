import socket, struct, re

PROXY = ('203.0.113.13', 22581)

def connect(ip, port, timeout=8):
    s = socket.socket(); s.settimeout(timeout)
    s.connect(PROXY); s.sendall(bytes([5,1,2])); s.recv(2)
    U,P=b'<USERNAME>',b'<REDACTED_PASSWORD>'
    s.sendall(bytes([1,len(U)])+U+bytes([len(P)])+P); s.recv(2)
    s.sendall(bytes([5,1,0,1])+socket.inet_aton(ip)+struct.pack('>H',port))
    c=s.recv(10)
    if c[1]!=0: raise RuntimeError('REP='+c[1].hex())
    return s

def get(path, host='127.0.0.1'):
    s=connect(host,80)
    s.sendall(f'GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: probe\r\nConnection: close\r\n\r\n'.encode())
    d=b''
    try:
        while True:
            x=s.recv(8192)
            if not x: break
            d+=x
            if len(d)>500000: break
    except: pass
    s.close()
    return d

def dechunk(raw):
    head,_,body = raw.partition(b'\r\n\r\n')
    if b'chunked' not in head.lower(): return head, body
    out=b''; rest=body
    while rest:
        m=re.match(rb'^([0-9a-fA-F]+)\r\n', rest)
        if not m: break
        n=int(m.group(1),16)
        rest=rest[m.end():]
        if n==0: break
        out+=rest[:n]; rest=rest[n+2:]
    return head,out

for path in ['/rtunnel/index.html','/cgi-bin/luci/rtunnel','/r/rtunnel/index.html']:
    raw=get(path)
    head,body=dechunk(raw)
    status=head.split(b'\r\n')[0].decode('utf-8','replace')
    print(f'=== {path} -> {status} ({len(body)}b) ===')
    if b'rtunnel' in body.lower() or b'RTunnel' in body:
        txt=body.decode('utf-8','replace')
        for kw in [' tunnel','未连接','已连接','rtunnel','server','sid','microsocks']:
            idx=txt.lower().find(kw.lower())
            if idx>=0: print(f'   [{kw}] ...{txt[max(0,idx-40):idx+80].replace(chr(10)," ")}...')
