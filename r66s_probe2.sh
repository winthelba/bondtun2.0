echo '===ALL LISTEN PORTS (proxy related)===' 
netstat -lntp 2>/dev/null | grep -E 'xray|sing-box|chinadns|dnsmasq' | head -25
echo '===TEST 1081 -> google==='
timeout 15 curl -sS -x socks5h://127.0.0.1:1081 -o /dev/null -w 'google http=%{http_code}\n' https://www.google.com 2>&1 | tail -2
echo '===TEST 1081 -> DoH resolve synology (via proxy)==='
timeout 18 curl -sS -x socks5h://127.0.0.1:1081 -H 'accept: application/dns-json' 'https://1.1.1.1/dns-query?name=www.synology.com&type=A' 2>&1 | head -c 500
echo ''
echo '===TEST main xray socks port from config==='
for cfg in /tmp/etc/passwall/socks_B0aJ4.json /tmp/etc/passwall/socks_0vav3.json; do
  echo "--- $cfg ---"
  grep -oE '"port"[ ]*:[ ]*[0-9]+|"listen"[ ]*:[ ]*"[^"]*"' "$cfg" 2>/dev/null | head -6
done
echo '===PASSWALL listen port uci==='
uci show passwall 2>/dev/null | grep -iE 'socks_port|http_port|mixed_port|listen_port' | head
echo '===LOCAL 15353 xray-dns resolve synology?==='
nslookup www.synology.com 127.0.0.1 -port=15353 2>&1 | tail -5 || echo nslookup-no-port-support
echo '===DONE==='
