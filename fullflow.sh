#!/bin/bash
# $1 = base url, $2 = proxy (optional)
base="$1"; proxy="$2"
P=(); [ -n "$proxy" ] && P=(-x "$proxy")
jar=$(mktemp 2>/dev/null || echo /tmp/ffjar_$$)
c(){ curl -sS -k -m 20 "${P[@]}" -b "$jar" -c "$jar" "$@"; }

echo "### BASE=$base PROXY=${proxy:-none}"
echo "-- 1 GET login --"
c -o /dev/null -w '%{http_code}\n' "$base/cgi-bin/luci"
echo "-- 2 POST login (headers) --"
c -i -X POST -d 'luci_username=root&luci_password=<REDACTED_PASSWORD>' "$base/cgi-bin/luci" 2>&1 | grep -iE '^HTTP|^location|^set-cookie' | head -6
echo "-- 3 GET admin/overview after login --"
c -o /dev/null -w '%{http_code}\n' "$base/cgi-bin/luci/admin/status/overview"
echo "-- 4 GET rtunnel menu node (triggers controller redirect) --"
c -i "$base/cgi-bin/luci/admin/network/rtunnel" 2>&1 | grep -iE '^HTTP|^location' | head -4
echo "-- 5 GET /rtunnel/index.html --"
c -o /dev/null -w '%{http_code}\n' "$base/rtunnel/index.html"
echo "-- 6 GET get_sid --"
c -o /dev/null -w '%{http_code}\n' "$base/cgi-bin/luci/admin/network/rtunnel/get_sid"
echo "-- 7 POST /cgi-bin/luci/admin/ubus (what JS does) --"
c -o /dev/null -w '%{http_code}\n' -X POST -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"call","params":["00000000000000000000000000000000","session","get",{}]}' "$base/cgi-bin/luci/admin/ubus"
echo "-- 8 POST /cgi-bin/rtunnel (what JS fallback does) --"
c -o /dev/null -w '%{http_code}\n' -X POST -d 'action=state' "$base/cgi-bin/rtunnel"
rm -f "$jar" 2>/dev/null
