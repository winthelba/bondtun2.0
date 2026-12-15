echo '===RAW nslookup via 114==='
nslookup www.synology.com 114.114.114.114 2>&1 | head -15
echo '===RAW nslookup aliyun (known good)==='
nslookup ntp.aliyun.com 114.114.114.114 2>&1 | head -12
echo '===python on NAS?==='
command -v python3 || command -v python || echo NO_PYTHON
echo '===dig?==='
command -v dig || echo NO_DIG
echo '===test DNS via gateway using getent==='
for dns in 192.168.31.1 223.5.5.5; do
  cp /etc/resolv.conf /tmp/rc.bak
  echo "nameserver $dns" > /etc/resolv.conf
  echo "--- using $dns ---"
  timeout 8 nslookup www.synology.com 2>&1 | tail -4
  cp /tmp/rc.bak /etc/resolv.conf
done
echo '===RESTORED RESOLV==='; cat /etc/resolv.conf
echo '===DONE==='
