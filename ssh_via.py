#!/usr/bin/env python3
import sys, socket, socks, paramiko, time
proxy_host, proxy_port = sys.argv[1], int(sys.argv[2])
tgt_host, tgt_port = sys.argv[3], int(sys.argv[4])
user, pw = sys.argv[5], sys.argv[6]
cmd = sys.argv[7] if len(sys.argv) > 7 else 'echo SSH_OK'
try:
    sock = socks.socksocket()
    sock.set_proxy(socks.SOCKS5, proxy_host, proxy_port, username='<USERNAME>', password='<REDACTED_PASSWORD>')
    sock.settimeout(20)
    t = time.time()
    sock.connect((tgt_host, tgt_port))
    print(f'[{proxy_host}:{proxy_port}] SOCKS CONNECT {tgt_host}:{tgt_port} OK ({time.time()-t:.1f}s)')
    cl = paramiko.SSHClient(); cl.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cl.connect(hostname=tgt_host, port=tgt_port, username=user, password=pw, sock=sock, timeout=20, allow_agent=False, look_for_keys=False)
    stdin, stdout, stderr = cl.exec_command(cmd, timeout=15)
    print('STDOUT:', stdout.read().decode('utf-8','replace')[:500])
    e = stderr.read().decode('utf-8','replace')
    if e: print('STDERR:', e[:300])
    cl.close()
    print(f'=== LOGIN VIA {proxy_host}:{proxy_port} SUCCESS ===')
except Exception as ex:
    print(f'[{proxy_host}:{proxy_port}] FAIL: {type(ex).__name__}: {ex}')
