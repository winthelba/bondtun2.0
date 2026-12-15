cp /etc/resolv.conf /tmp/rt_resolv.bak
echo '===PYTHON DNS TEST for www.synology.com===' 
for dns in 223.5.5.5 119.29.29.29 180.76.76.76 114.114.114.114 8.8.8.8 192.168.31.1; do
  printf 'nameserver %s\n' "$dns" > /etc/resolv.conf
  result=$(timeout 8 python3 -c "
import socket
try:
    print(socket.getaddrinfo('www.synology.com',443)[0][4][0])
except Exception as e:
    print('FAIL:'+type(e).__name__)
" 2>/dev/null)
  echo "$dns -> $result"
done
cp /tmp/rt_resolv.bak /etc/resolv.conf
echo '===RESTORED==='; cat /etc/resolv.conf
echo '===DONE==='
