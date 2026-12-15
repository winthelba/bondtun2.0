import socket, struct, time

PORTS = [22581, 13582, 13583, 12582, 12583, 21581, 22588]

def probe(port):
    # 1) banner (SSH sends text immediately)
    s = socket.socket(); s.settimeout(3)
    t = time.time()
    try:
        s.connect(('127.0.0.1', port))
        try:
            b = s.recv(120)
            if b:
                return f'banner={b.decode("utf-8","replace").strip()[:70]}'
        except socket.timeout:
            pass
    except Exception as e:
        return f'{type(e).__name__}: {e}'
    finally:
        s.close()
    # 2) try SOCKS5
    U, P = b'<USERNAME>', b'<REDACTED_PASSWORD>'
    s = socket.socket(); s.settimeout(4)
    try:
        s.connect(('127.0.0.1', port))
        s.sendall(bytes([5, 1, 2])); g = s.recv(2)
        if g == bytes([5, 2]):
            s.sendall(bytes([1, len(U)]) + U + bytes([len(P)]) + P); a = s.recv(2)
            if a == bytes([1, 0]):
                return f'SOCKS5(auth ok) greet={g.hex()} auth={a.hex()}'
            return f'SOCKS5 auth={a.hex()}'
        elif len(g) >= 2:
            return f'greet={g.hex()}'
    except Exception as e:
        return f'no-banner / SOCKS err {type(e).__name__}: {e} ({time.time()-t:.1f}s)'
    finally:
        s.close()
    return 'OPEN but silent'

for p in PORTS:
    print(f'{p:6d}  {probe(p)}')
