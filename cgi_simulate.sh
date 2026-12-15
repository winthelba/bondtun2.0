FRESH=$(ubus -t 5 call session login '{"username":"root","password":"<REDACTED_PASSWORD>"}' 2>/dev/null | sed -n 's/.*"ubus_rpc_session"[[:space:]]*:[[:space:]]*"\([0-9a-f]*\)".*/\1/p')
echo "fresh sid = [$FRESH]"

echo "=== A. run CGI with sysauth cookie (fresh sid) ==="
HTTP_COOKIE="sysauth=$FRESH" REQUEST_METHOD=GET QUERY_STRING='action=state' /www/cgi-bin/rtunnel 2>&1 | head -6

echo "=== B. run CGI with luci-session cookie (fresh sid) ==="
HTTP_COOKIE="luci-session=$FRESH" REQUEST_METHOD=GET QUERY_STRING='action=state' /www/cgi-bin/rtunnel 2>&1 | head -6

echo "=== C. what does CGI check_auth see? manual reproduce ==="
cookie="sysauth=$FRESH"
sid=$(printf '%s' "$cookie" | sed -n 's/.*luci-session=\([^;]*\).*/\1/p')
[ -z "$sid" ] && sid=$(printf '%s' "$cookie" | sed -n 's/.*sysauth_http=\([^;]*\).*/\1/p')
[ -z "$sid" ] && sid=$(printf '%s' "$cookie" | sed -n 's/.*sysauth_https=\([^;]*\).*/\1/p')
[ -z "$sid" ] && sid=$(printf '%s' "$cookie" | sed -n 's/.*sysauth=\([^;]*\).*/\1/p')
echo "parsed sid = [$sid]"
r=$(ubus -t 2 call session get "{\"ubus_rpc_session\":\"$sid\"}" 2>/dev/null)
echo "session get = [$r]"
echo "$r" | grep -q 'ubus_rpc_session\|username\|"data"\|acls\|values' && echo "grep => OK" || echo "grep => FAIL"

echo "=== D. uhttpd CGI env: does it pass HTTP_COOKIE? check cgi script head ==="
head -3 /www/cgi-bin/rtunnel
echo "=== DONE ==="
