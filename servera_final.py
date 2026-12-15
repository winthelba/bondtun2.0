import socket, struct, time, subprocess

def socks(port, target_ip, target_port, timeout=6):
    U, P = b'<USERNAME>', b'<REDACTED_PASSWORD>'
    s = socket.socket(); s.settimeout(timeout); t = time.time()
    try:
        s.connect(('127.0.0.1', port))
        s.sendall(bytes([5,1,2])); s.recv(2)
        s.sendall(bytes([1,len(U)])+U+bytes([len(P)])+P); a=s.recv(2)
        s.sendall(bytes([5,1,0,1])+socket.inet_aton(target_ip)+struct.pack('>H',target_port))
        c=s.recv(10)
        return f'{c.hex()} ({time.time()-t:.1f}s)'
    except Exception as e:
        return f'{type(e).__name__} ({time.time()-t:.1f}s)'
    finally: s.close()

print('=== 本机是否跑 microsocks / 1080 监听 ===')
print(subprocess.run(['bash','-lc','ps aux | grep -iE microsocks | grep -v grep; echo ---; ss -lntp | grep -E ":1080|:1081" '],capture_output=True,text=True).stdout)
print('=== 22581 CONNECT 目标判断 microsocks 位置 ===')
for tip,tp,label in [('127.0.0.1',22,'servera-self-22'),('172.16.0.5',22,'servera-lan-22'),
                     ('192.168.31.1',22,'router-22'),('192.168.31.1',80,'router-80'),
                     ('8.8.8.8',53,'external-53')]:
    print(f'  ->{label:22s} {socks(22581,tip,tp)}')
print('=== sshd 日志中的转发记录 ===')
print(subprocess.run(['bash','-lc',"journalctl -u ssh --no-pager 2>/dev/null | grep -iE 'forward|listen|22581' | tail -20 || grep -iE 'forward|22581' /var/log/auth.log | tail -20"],capture_output=True,text=True).stdout)
