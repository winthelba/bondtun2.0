echo '===NTP KEYS IN CONF==='
grep -iE 'ntpdate' /etc/synoinfo.conf
echo '===CONFIG PERSIST CHECK==='
grep -c 'ntp.aliyun.com' /etc/synoinfo.conf
echo '===SIMULATE DSM SYNC (what control panel does)==='
srv=$(grep '^ntpdate_server=' /etc/synoinfo.conf | cut -d'"' -f2)
echo "server from conf: $srv"
timeout 20 ntpdate -u -b "$srv" 2>&1 | tail -3
echo '===FINAL TIME==='
date '+%Y-%m-%d %H:%M:%S %Z (%z)'
echo '===OFFSET vs realtime==='
timeout 12 ntpdate -q -u ntp.aliyun.com 2>&1 | grep -o 'offset [-0-9.]* sec' | head -1
echo '===APP STORE REACHABILITY==='
for d in pkgupdate.synology.com archive.synology.com; do
  ip=$(getent hosts "$d" 2>/dev/null | awk '{print $1}' | head -1)
  echo "$d -> ${ip:-DNS_FAIL}"
done
echo '===DONE==='
