echo '===CONTROL: python getaddrinfo on CN domains==='
python3 -c "
import socket
for d in ['www.baidu.com','ntp.aliyun.com','www.synology.com','pkgupdate.synology.com']:
    try:
        ip=socket.getaddrinfo(d,443)[0][4][0]
        print(d,'->',ip)
    except Exception as e:
        print(d,'-> FAIL',type(e).__name__,str(e)[:60])
"
echo '===watch resolv.conf stable==='
cat /etc/resolv.conf
echo '===DNS cache/proxy services==='
ps aux | grep -iE 'dnsmasq|named|unbound|dns' | grep -v grep | head
echo '===direct UDP DNS via python to 223.5.5.5 for synology==='
python3 -c "
import socket,struct,random
def query(name,server):
    q=struct.pack('>HHHHHH',random.randint(0,65535),0x0100,1,0,0,0)
    for part in name.split('.'):
        q+=bytes([len(part)])+part.encode()
    q+=b'\x00'+struct.pack('>HH',1,1)
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(5)
    try:
        s.sendto(q,(server,53)); d,_=s.recvfrom(512)
        ancount=struct.unpack('>H',d[6:8])[0]
        return 'ANSWERS='+str(ancount)
    except Exception as e:
        return 'TIMEOUT/'+type(e).__name__
    finally: s.close()
for srv in ['223.5.5.5','114.114.114.114','8.8.8.8']:
    print(srv,'synology.com',query('www.synology.com',srv))
    print(srv,'baidu.com   ',query('www.baidu.com',srv))
"
echo '===DONE==='
