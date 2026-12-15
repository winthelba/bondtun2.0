import socket, struct, sys

PROXY = ('203.0.113.13', 22581)
U, P = b'<USERNAME>', b'<REDACTED_PASSWORD>'

def connect(target_ip, target_port, timeout=8):
    s = socket.socket(); s.settimeout(timeout)
    s.connect(PROXY)
    s.sendall(bytes([5,1,2])); g = s.recv(2)
    s.sendall(bytes([1,len(U)])+U+bytes([len(P)])+P); a = s.recv(2)
    if a != bytes([1,0]): raise RuntimeError('auth '+a.hex())
    s.sendall(bytes([5,1,0,1])+socket.inet_aton(target_ip)+struct.pack('>H',target_port))
    c = s.recv(10)
    if c[1] != 0: raise RuntimeError('connect REP='+c[1].hex())
    return s

def http_get(ip, port, path):
    s = connect(ip, port)
    req = f'GET {path} HTTP/1.1\r\nHost: {ip}:{port}\r\nUser-Agent: probe\r\nConnection: close\r\n\r\n'
    s.sendall(req.encode())
    data = b''
    try:
        while True:
            d = s.recv(8192)
            if not d: break
            data += d
            if len(data) > 200000: break
    except Exception:
        pass
    s.close()
    return data

for attempt in range(2):
    try:
        data = http_get('127.0.0.1', 80, '/')
        print(f'=== attempt {attempt+1}: LuCI root, {len(data)} bytes ===')
        print(data[:1500].decode('utf-8','replace'))
        break
    except Exception as e:
        print(f'attempt {attempt+1} ERR: {type(e).__name__}: {e}')
