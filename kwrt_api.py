#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 SOCKS5 隧道访问路由器 127.0.0.1:80，调 RTunnel 插件 API 读取诊断。"""
import socket, struct, json, re, sys

PROXY = ('203.0.113.13', 22581)
U, PW = b'<USERNAME>', b'<REDACTED_PASSWORD>'
TARGET = ('127.0.0.1', 80)


def socks_conn():
    s = socket.socket(); s.settimeout(10)
    s.connect(PROXY)
    s.sendall(bytes([5, 1, 2])); s.recv(2)
    s.sendall(bytes([1, len(U)]) + U + bytes([len(PW)]) + PW)
    a = s.recv(2)
    if a != bytes([1, 0]):
        raise RuntimeError('socks auth failed: ' + a.hex())
    s.sendall(bytes([5, 1, 0, 1]) + socket.inet_aton(TARGET[0]) + struct.pack('>H', TARGET[1]))
    r = s.recv(10)
    if len(r) < 2 or r[1] != 0:
        raise RuntimeError('socks connect failed: ' + (r.hex() if r else 'EMPTY'))
    return s


def http(s, method, path, body=None, headers=None, host='127.0.0.1'):
    h = {'Host': host, 'Connection': 'close'}
    if headers: h.update(headers)
    if body is not None:
        h['Content-Length'] = str(len(body))
    req = f'{method} {path} HTTP/1.1\r\n' + ''.join(f'{k}: {v}\r\n' for k, v in h.items()) + '\r\n'
    s.sendall(req.encode() + (body or b''))
    d = b''
    try:
        while True:
            x = s.recv(8192)
            if not x: break
            d += x
    except Exception:
        pass
    head, _, b = d.partition(b'\r\n\r\n')
    status = head.split(b'\r\n')[0].decode('utf-8', 'replace')
    # dechunk
    if b'chunked' in head.lower():
        o = b''; r = b
        while r:
            m = re.match(rb'^([0-9a-fA-F]+)\r\n', r)
            if not m: break
            n = int(m.group(1), 16); r = r[m.end():]
            if n == 0: break
            o += r[:n]; r = r[n+2:]
        b = o
    return status, b


def get_sid():
    s = socks_conn()
    st, b = http(s, 'GET', '/cgi-bin/luci/admin/network/rtunnel/get_sid')
    s.close()
    print('[get_sid]', st, '|', b[:200].decode('utf-8', 'replace'))
    m = re.search(rb'"sid"\s*:\s*"([0-9a-f]+)"', b)
    return m.group(1).decode() if m else '0' * 32


def call_api(sid, action):
    payload = {
        'jsonrpc': '2.0', 'id': 1, 'method': 'call',
        'params': [sid, 'file', 'exec', {
            'command': '/usr/sbin/rtunnel-api',
            'params': {'action': action}
        }]
    }
    for url in ['/cgi-bin/luci/admin/ubus', '/ubus']:
        try:
            s = socks_conn()
            st, b = http(s, 'POST', url, json.dumps(payload).encode(),
                         {'Content-Type': 'application/json'})
            s.close()
            print(f'[ubus {url}]', st, '|', b[:120].decode('utf-8', 'replace'))
            j = json.loads(b)
            if 'result' in j and len(j['result']) >= 2:
                out = j['result'][1]
                if isinstance(out, dict) and 'stdout' in out:
                    return out['stdout']
            # some builds wrap differently
            return b.decode('utf-8', 'replace')
        except Exception as e:
            print(f'[ubus {url}] ERR', e)
    return None


if __name__ == '__main__':
    sid = get_sid()
    print('[SID]', sid)
    for action in ['state', 'diag']:
        print(f'\n===== {action} =====')
        out = call_api(sid, action)
        if out:
            try:
                obj = json.loads(out)
                print(json.dumps(obj, ensure_ascii=False, indent=1)[:4000])
            except Exception:
                print(out[:4000])
