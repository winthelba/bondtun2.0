echo '===resolv.conf now==='; cat /etc/resolv.conf
echo '===resolv symlink?==='; ls -l /etc/resolv.conf
echo '===systemd-resolved?==='; ps aux | grep -iE 'resolved|dnsmasq|named' | grep -v grep | head
echo '===nscd?==='; ps aux | grep -i nscd | grep -v grep
echo '===DNS via explicit server (bypass resolv)===' 
timeout 8 nslookup www.synology.com 192.168.31.1 2>&1 | tail -6
echo '===getent hosts==='; getent hosts www.synology.com 2>&1 | head -2 || echo getent-fail
echo '===check syno network config keys==='; grep -riE 'dns|nameserver' /etc/synoinfo.conf 2>/dev/null | head
echo '===DONE==='
