import socket, struct, json, urllib.parse

PROXY = ('203.0.113.13', 22581)

def connect(target_ip, target_port, timeout=10):
    s = socket.socket(); s.settimeout(timeout)
    s.connect(PROXY)
    s.sendall(bytes([5,1,2])); s.recv(2)
    U,P=b'<USERNAME>',b'<REDACTED_PASSWORD>'
    s.sendall(bytes([1,len(U)])+U+bytes([len(P)])+P); a=s.recv(2)
    if a != bytes([1,0]): raise RuntimeError('auth '+a.hex())
    s.sendall(bytes([5,1,0,1])+socket.inet_aton(target_ip)+struct.pack('>H',target_port))
    c = s.recv(10)
    if c[1] != 0: raise RuntimeError('connect REP='+c[1].hex())
    return s

def post(path, payload, sid=None, host='127.0.0.1'):
    s = connect(host, 80)
    body = json.dumps(payload).encode()
    cookie = f'Cookie: sysauth={sid}\r\n' if sid else ''
    req = (f'POST {path} HTTP/1.1\r\nHost: {host}\r\nContent-Type: application/json\r\n'
           f'{cookie}Content-Length: {len(body)}\r\nConnection: close\r\n\r\n').encode() + body
    s.sendall(req)
    data=b''
    try:
        while True:
            d=s.recv(8192)
            if not d: break
            data+=d
            if len(data)>500000: break
    except: pass
    s.close()
    head, _, body = data.partition(b'\r\n\r\n')
    return head.decode('utf-8','replace'), body.decode('utf-8','replace')

# login
head, body = post('/cgi-bin/luci/rpc/auth', {"id":1,"method":"login","params":["root","<REDACTED_PASSWORD>"]})
print('=== auth ==='); print(head.split('\r\n')[0]); print(body[:200])
sid = None
try:
    j = json.loads(body.strip())
    sid = j.get('result')
except Exception as e:
    print('parse err', e)
print('SID:', sid)
if not sid:
    raise SystemExit('login failed')

# ubus call system board
def ubus(cmd):
    h,b = post('/cgi-bin/luci/rpc/ubus', {"id":2,"method":"call","params":[sid,"system","board",{}]}, sid=sid)
    return h,b

h,b = ubus('board')
print('=== ubus system board ==='); print(b[:800])
