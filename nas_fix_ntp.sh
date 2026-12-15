echo '===STEP1: backup synoinfo==='
cp -f /etc/synoinfo.conf /etc/synoinfo.conf.rtunnel-bak 2>/dev/null && echo BACKUP_OK || echo BACKUP_FAIL
echo '===STEP2: sync now via aliyun (step)==='
timeout 20 ntpdate -u -b ntp.aliyun.com 2>&1 | tail -4
echo '===STEP3: verify time after sync==='
date
echo '===STEP4: rewrite ntp server to reachable CN sources==='
sed -i 's/^ntpdate_server=.*/ntpdate_server="ntp.aliyun.com"/' /etc/synoinfo.conf
sed -i 's/^ntpdate_server_backup=.*/ntpdate_server_backup="cn.pool.ntp.org"/' /etc/synoinfo.conf
grep -E 'ntpdate_server|ntpdate_run_client|ntpdate_period' /etc/synoinfo.conf
echo '===STEP5: confirm sync query clean with new source==='
timeout 15 ntpdate -q -u ntp.aliyun.com 2>&1 | tail -3
echo '===STEP6: hwclock sync==='
hwclock -w 2>/dev/null && echo HWCLOCK_OK || echo HWCLOCK_SKIP
echo '===DONE==='
