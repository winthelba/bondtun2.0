echo '===NAS -> r66s:1083 socks5 reachability===' 
python3 -c "
import socks,socket
s=socks.socksocket(); s.set_proxy(socks.SOCKS5,'192.168.31.1',1083); s.settimeout(10)
try:
    s.connect(('www.google.com',443)); print('1083 CONNECT google: OK')
except Exception as e: print('1083 FAIL',type(e).__name__,str(e)[:80])
finally: s.close()
"
echo '===NAS curl via 1083 -> synology pkg===' 
curl -sS -x socks5h://192.168.31.1:1083 -o /dev/null -w 'pkgupdate http=%{http_code} time=%{time_total}\n' --max-time 15 https://pkgupdate.synology.com/ 2>&1 | tail -2
echo '===syno proxy config keys===' 
grep -riE 'proxy' /etc/synoinfo.conf 2>/dev/null | head -20
echo '===DSM proxy setting location===' 
ls -l /etc/proxy* /usr/syno/etc/proxy* 2>/dev/null || echo none
echo '===DONE==='
