P="-x http://192.168.31.1:1083"
echo '===1. WebDAV package preinstalled?===' 
ls /var/packages/WebDAV* /var/packages/webdav* -d 2>/dev/null || echo 'WebDAV not installed yet'
echo '===2. package center API via proxy (list packages)===' 
timeout 30 curl -sS $P -o /dev/null -w 'pkg API http=%{http_code} time=%{time_total}\n' --max-time 25 'https://pkgupdate.synology.com/webapi/entry.cgi?api=SYNO.PackageCenter.List&version=1&method=list' 2>&1 | tail -2
echo '===3. main synology site via proxy===' 
timeout 25 curl -sS $P -o /dev/null -w 'synology.com http=%{http_code}\n' --max-time 20 https://www.synology.com/ 2>&1 | tail -1
echo '===4. proxy.conf final===' 
grep -E 'proxy_enabled|http_host|http_port|https_host|https_port|bypass_enabled' /etc/proxy.conf
echo '===5. NTP still healthy===' 
date; grep '^ntpdate_server=' /etc/synoinfo.conf
echo '===DONE==='
