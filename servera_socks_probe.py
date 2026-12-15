import socket, struct, time

def socks_connect(proxy_port, target_ip, target_port, user=b'<USERNAME>', pwd=b'<REDACTED_PASSWORD>', timeout=8):
    s = socket.socket(); s.settimeout(timeout); t = time.time()
    try:
        s.connect(('127.0.0.1', proxy_port))
        s.sendall(bytes([5, 1, 2]))
        g = s.recv(2)
        if len(g) < 2: return f'greeting EMPTY {g.hex()}'
        s.sendall(bytes([1, len(user)]) + user + bytes([len(pwd)]) + pwd)
        a = s.recv(2)
        if a != bytes([1, 0]): return f'auth={a.hex()} (FAIL)'
        s.sendall(bytes([5, 1, 0, 1]) + socket.inet_aton(target_ip) + struct.pack('>H', target_port))
        c = s.recv(10)
        dt = time.time() - t
        if len(c) >= 2 and c[1] == 0:
            return f'OK connect={c.hex()} ({dt:.1f}s)'
        return f'REP={c.hex()} ({dt:.1f}s)'
    except Exception as e:
        return f'{type(e).__name__}: {e} ({time.time()-t:.1f}s)'
    finally:
        s.close()

print('=== 22581 socks5 -> router 192.168.31.1:22 ===')
print('  ', socks_connect(22581, '192.168.31.1', 22))
print('=== 22581 socks5 -> router 192.168.31.1:80 ===')
print('  ', socks_connect(22581, '192.168.31.1', 80))
print('=== 22581 socks5 -> external 1.1.1.1:443 ===')
print('  ', socks_connect(22581, '1.1.1.1', 443))
print('=== 13582 raw (is it ssh -R to router?) ===')
s = socket.socket(); s.settimeout(5)
try:
    s.connect(('127.0.0.1', 13582)); print('  banner:', s.recv(80).decode('utf-8','replace').strip())
except Exception as e: print('  ', type(e).__name__, e)
finally: s.close()
print('=== 13583 raw ===')
s = socket.socket(); s.settimeout(5)
try:
    s.connect(('127.0.0.1', 13583)); print('  banner:', s.recv(80).decode('utf-8','replace').strip())
except Exception as e: print('  ', type(e).__name__, e)
finally: s.close()
