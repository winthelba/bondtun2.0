#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LuCI 登录 -> sysauth cookie -> 读插件 state/diag + 网络配置"""
import socket, struct, json, re, urllib.parse

PROXY = ('203.0.113.13', 22581)
U, PW = b'<USERNAME>', b'<REDACTED_PASSWORD>'
TARGET = ('127.0.0.1', 80)
LUCI_USER, LUCI_PASS = 'root', '<REDACTED_PASSWORD>'


def socks_conn():
    s = socket.socket(); s.settimeout(12)
    s.connect(PROXY)
    s.sendall(bytes([5, 1, 2])); s.recv(2)
    s.sendall(bytes([1, len(U)]) + U + bytes([len(PW)]) + PW)
    if s.recv(2) != bytes([1, 0]): raise RuntimeError('socks auth fail')
    s.sendall(bytes([5, 1, 0, 1]) + socket.inet_aton(TARGET[0]) + struct.pack('>H', TARGET[1]))
    r = s.recv(10)
    if len(r) < 2 or r[1] != 0: raise RuntimeError('socks conn fail ' + r.hex())
    return s


def http(s, method, path, body=None, cookie=None, host='127.0.0.1', ctype=None):
    h = {'Host': host, 'Connection': 'close'}
    if cookie: h['Cookie'] = cookie
    if ctype: h['Content-Type'] = ctype
    if body is not None: h['Content-Length'] = str(len(body))
    req = f'{method} {path} HTTP/1.1\r\n' + ''.join(f'{k}: {v}\r\n' for k, v in h.items()) + '\r\n'
    s.sendall(req.encode() + (body or b''))
    d = b''
    try:
        while True:
            x = s.recv(8192)
            if not x: break
            d += x
    except Exception: pass
    head, _, b = d.partition(b'\r\n\r\n')
    status = head.split(b'\r\n')[0].decode('utf-8', 'replace')
    setcookie = b''
    for ln in head.split(b'\r\n'):
        if ln.lower().startswith(b'set-cookie:'): setcookie = ln.split(b':', 1)[1].strip()
    if b'chunked' in head.lower():
        o = b''; r = b
        while r:
            m = re.match(rb'^([0-9a-fA-F]+)\r\n', r)
            if not m: break
            n = int(m.group(1), 16); r = r[m.end():]
            if n == 0: break
            o += r[:n]; r = r[n+2:]
        b = o
    return status, b, setcookie


def login():
    body = urllib.parse.urlencode({'username': LUCI_USER, 'password': LUCI_PASS}).encode()
    s = socks_conn()
    st, b, sc = http(s, 'POST', '/cgi-bin/luci', body, ctype='application/x-www-form-urlencoded')
    s.close()
    print('[login]', st, '| setcookie:', sc.decode('utf-8', 'replace')[:200])
    print('[login] body:', b[:160].decode('utf-8', 'replace'))
    m = re.search(rb'sysauth=([^;\s]+)', sc)
    if m:
        return 'sysauth=' + m.group(1).decode(), st
    # 有些版本 set-cookie 在 302 的 location 之后，body 里也可能有
    return None, st


def rpc(cookie, method, params):
    payload = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'call', 'method': method, 'params': params}).encode()
    # correct structure
    payload = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'call',
                          'params': params}).encode()
    s = socks_conn()
    st, b, _ = http(s, 'POST', '/cgi-bin/luci/admin/ubus', payload, cookie=cookie,
                    ctype='application/json')
    s.close()
    return st, b


def call_exec(cookie, sid, command):
    payload = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'call',
        'params': [sid, 'file', 'exec', {'command': command}]}).encode()
    s = socks_conn()
    st, b, _ = http(s, 'POST', '/cgi-bin/luci/admin/ubus', payload, cookie=cookie, ctype='application/json')
    s.close()
    return st, b


def get_sid(cookie):
    s = socks_conn()
    st, b, _ = http(s, 'GET', '/cgi-bin/luci/admin/network/rtunnel/get_sid', cookie=cookie)
    s.close()
    m = re.search(rb'"sid"\s*:\s*"([0-9a-f]+)"', b)
    sid = m.group(1).decode() if m else None
    print('[get_sid]', st, '| sid=', sid, '|', b[:120].decode('utf-8', 'replace'))
    return sid


if __name__ == '__main__':
    cookie, st = login()
    if not cookie:
        print('!! 登录未拿到 sysauth cookie，停止')
        raise SystemExit(0)
    print('[cookie]', cookie)
    sid = get_sid(cookie)
    if not sid:
        sid = '0' * 32
    # 用 file.exec 直接跑 diagnostics 命令，绕开插件鉴权
    cmds = {
        'network': "cat /etc/config/network 2>/dev/null | head -60",
        'hostname': "cat /proc/sys/kernel/hostname; uci get system.@system[0].hostname 2>/dev/null",
        'procs': "ps w | grep -iE 'ssh -N|microsocks|rtunnel' | grep -v grep | head -20",
        'listen': "(ss -lntp 2>/dev/null || netstat -lntp 2>/dev/null) | head -40",
        'state': "/usr/sbin/rtunnel-api state 2>&1 | head -c 3000",
    }
    for name, cmd in cmds.items():
        st, b = call_exec(cookie, sid, cmd)
        print(f'\n===== {name} ({st}) =====')
        try:
            j = json.loads(b)
            if 'result' in j and len(j['result']) >= 2:
                o = j['result'][1]
                print((o.get('stdout', '') if isinstance(o, dict) else str(o))[:3000])
            else:
                print(b[:500].decode('utf-8', 'replace'))
        except Exception:
            print(b[:500].decode('utf-8', 'replace'))
