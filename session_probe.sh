echo "=== 1. session login ==="
LOGIN=$(ubus -t 5 call session login '{"username":"root","password":"<REDACTED_PASSWORD>"}' 2>&1)
echo "$LOGIN"
SID=$(echo "$LOGIN" | sed -n 's/.*"ubus_rpc_session"[[:space:]]*:[[:space:]]*"\([0-9a-f]*\)".*/\1/p')
echo "SID=[$SID]"

echo "=== 2. session get with fresh sid ==="
GET=$(ubus -t 5 call session get "{\"ubus_rpc_session\":\"$SID\"}" 2>&1)
echo "$GET"

echo "=== 3. simulate CGI check_auth grep ==="
echo "$GET" | grep -q 'ubus_rpc_session\|username\|"data"\|acls\|values' && echo "MATCH => auth OK" || echo "NO MATCH => auth FAIL (this is why CGI 401)"

echo "=== 4. session list method? ==="
ubus -t 5 list session 2>&1

echo "=== 5. rpcd version detail ==="
ubus -t 5 call session get '{"ubus_rpc_session":"00000000000000000000000000000000"}' 2>&1 | head -5
echo "=== DONE ==="
