FRESH=$(ubus -t 5 call session login '{"username":"root","password":"<REDACTED_PASSWORD>"}' 2>/dev/null | sed -n 's/.*"ubus_rpc_session"[[:space:]]*:[[:space:]]*"\([0-9a-f]*\)".*/\1/p')
echo "fresh sid = [$FRESH]"
echo "=== CGI with NO cookie, but QUERY_STRING has sid param ==="
HTTP_COOKIE="" REQUEST_METHOD=GET QUERY_STRING="action=state&sid=$FRESH" /www/cgi-bin/rtunnel 2>&1 | head -5
echo "=== CGI with WRONG cookie path, but POST body has sid param ==="
HTTP_COOKIE="" REQUEST_METHOD=POST CONTENT_LENGTH=${#FRESH} sh -c "printf 'action=state&sid=$FRESH' | HTTP_COOKIE='' REQUEST_METHOD=POST CONTENT_LENGTH=$(printf 'action=state&sid=%s' "$FRESH" | wc -c) /www/cgi-bin/rtunnel" 2>&1 | head -5
echo "=== DONE ==="
