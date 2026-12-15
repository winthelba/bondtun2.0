#!/bin/bash
base="http://jx.17222328.xyz:81"
jar=$(mktemp)
echo "=== 1. GET /cgi-bin/luci over frp ==="
curl -sS -k -m 15 -c "$jar" -b "$jar" -o /dev/null -w 'GET  -> %{http_code}\n' "$base/cgi-bin/luci"
echo "=== 2. POST login (luci_username/luci_password) over frp ==="
curl -sS -k -m 15 -i -c "$jar" -b "$jar" -X POST \
  -d 'luci_username=root&luci_password=<REDACTED_PASSWORD>' \
  "$base/cgi-bin/luci" 2>&1 | head -12
echo "=== 3. POST login (username/password) over frp ==="
jar2=$(mktemp)
curl -sS -k -m 15 -i -c "$jar2" -b "$jar2" -X POST \
  -d 'username=root&password=<REDACTED_PASSWORD>' \
  "$base/cgi-bin/luci" 2>&1 | head -12
echo "=== 4. POST to root path over frp ==="
curl -sS -k -m 15 -o /dev/null -w 'POST / -> %{http_code}\n' -X POST -d 'x=1' "$base/"
echo "=== 5. GET admin with cookie ==="
curl -sS -k -m 15 -b "$jar" -o /dev/null -w 'GET admin -> %{http_code}\n' "$base/cgi-bin/luci/admin/status/overview"
rm -f "$jar" "$jar2"
