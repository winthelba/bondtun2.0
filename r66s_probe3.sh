echo '===TEST each local socks port -> google + synology==='
for p in 1070 1080 1081 1082 1083 2004 2006 2008 48800; do
  g=$(timeout 12 curl -sS -x socks5h://127.0.0.1:$p -o /dev/null -w '%{http_code}' https://www.google.com 2>/dev/null)
  echo "port $p -> google http=$g"
done
echo '===TEST node socks with auth guess (passwall node_socks 1070)==='
echo '===DONE==='
