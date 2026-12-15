echo '===WHY ALIYUN RESOLVED (hosts/cache)===' 
grep -iE 'ntp.aliyun|synology|google' /etc/hosts 2>/dev/null || echo 'no hosts entries'
echo '===TEST MULTIPLE DNS for www.synology.com==='
for dns in 223.5.5.5 119.29.29.29 114.114.114.114 192.168.31.1 180.76.76.76 8.8.8.8; do
  echo "--- via $dns ---"
  timeout 8 nslookup www.synology.com "$dns" 2>&1 | grep -iE 'Address|timed out' | tail -2
done
echo '===CURRENT RESOLV==='
cat /etc/resolv.conf
echo '===DONE==='
