echo '===chinadns-ng 15355 resolve synology (client-facing port)==='
nslookup www.synology.com 127.0.0.1 -port=15355 2>&1 | tail -6
echo '===15353 xray dns resolve synology (via dig-like nslookup)==='
nslookup www.synology.com 127.0.0.1 -port=15353 2>&1 | tail -6
echo '===portable nslookup supports -port?===' 
nslookup 2>&1 | head -12
echo '===main dnsmasq config ( dhcp ) relevant===' 
grep -iE 'address|server|synology|rebind|domain' /etc/config/dhcp | head -30
echo '===is 192.168.31.1:53 (main dnsmasq) resolving synology?===' 
nslookup www.synology.com 192.168.31.1 2>&1 | tail -6
echo '===DONE==='
