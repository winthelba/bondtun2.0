echo '===1083 -> synology repo access==='
timeout 18 curl -sS -x socks5h://127.0.0.1:1083 -o /dev/null -w 'pkgupdate http=%{http_code} time=%{time_total}\n' https://pkgupdate.synology.com/ 2>&1 | tail -2
echo '===1083 -> DoH resolve synology (via proxy)==='
timeout 18 curl -sS -x socks5h://127.0.0.1:1083 -H 'accept: application/dns-json' 'https://1.1.1.1/dns-query?name=www.synology.com&type=A' 2>&1 | head -c 700
echo ''
echo '===1083 -> resolve repo through proxy (getent via curl verbose)==='
timeout 18 curl -sS -x socks5h://127.0.0.1:1083 -v -o /dev/null https://www.synology.com/ 2>&1 | grep -iE 'connected to|CONNECT|http/' | head -6
echo '===1083 config identity===' 
grep -oE '"port"[ ]*:[ ]*[0-9]+|"address"[ ]*:[ ]*"[^"]*"' /tmp/etc/passwall/socks_0vav3.json 2>/dev/null | head -8
echo '===DONE==='
