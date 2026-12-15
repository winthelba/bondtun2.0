echo '===WHERE_GOOGLE_NTP==='
grep -rIl 'time[12].google.com' /etc /usr/syno/etc 2>/dev/null | head -20
echo '===SYNO_TIME_CONF==='
grep -riE 'ntpdate_server|time.server|timeserver' /etc/synoinfo.conf /usr/syno/etc 2>/dev/null | head -20
echo '===DNS_TEST==='
for d in time2.google.com pool.ntp.org ntp.aliyun.com cn.pool.ntp.org ntp.tencent.com; do
  ip=$(nslookup "$d" 127.0.0.1 2>/dev/null | grep -i 'Address' | grep -v '127.0.0.1' | awk '{print $NF}' | head -1)
  echo "$d -> ${ip:-FAIL}"
done
echo '===NTPDATE_QUERY_ALIYUN==='
timeout 15 ntpdate -q -u ntp.aliyun.com 2>&1 | tail -5
echo '===NTPDATE_QUERY_GOOGLE==='
timeout 15 ntpdate -q -u time2.google.com 2>&1 | tail -5
echo '===STUCK_PROC==='
ps aux | grep -iE 'ntpdate|NTP_1_sync' | grep -v grep
echo '===SYNCSVC_STATUS==='
synoservice --status ntpsync 2>/dev/null || echo 'no ntpsync service'
