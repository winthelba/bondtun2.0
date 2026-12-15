echo '===TEST 1081 socks5 -> synology (remote DNS resolve)==='
timeout 18 curl -sS -x socks5h://127.0.0.1:1081 -o /dev/null -w 'pkgupdate http=%{http_code} time=%{time_total}\n' https://pkgupdate.synology.com/ 2>&1 | tail -3
echo '===TEST 1081 socks5 -> resolve synology via python through proxy==='
python3 -c "
import socks,socket
s=socks.socksocket(); s.set_proxy(socks.SOCKS5,'127.0.0.1',1081); s.settimeout(10)
try:
    print('1081 resolves www.synology.com ->', s.getaddrinfo('www.synology.com',443)[0][4][0])
except Exception as e:
    print('1081 resolve FAIL',type(e).__name__,str(e)[:80])
"
echo '===CHINADNS CONFIG===' 
cat /tmp/etc/passwall/acl/default/chinadns_ng.conf 2>/dev/null | grep -vE '^#|^$' | head -40
echo '===PASSWALL DNS MODE (uci)===' 
uci show passwall 2>/dev/null | grep -iE 'dns|chinadns|filter_proxy|remote_dns' | head -30
echo '===SINGBOX 1081 config hint===' 
ps w | grep sing-box | grep -v grep | head -3
echo '===DONE==='
