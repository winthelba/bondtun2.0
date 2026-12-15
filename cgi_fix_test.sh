# Backup original first
[ -f /www/cgi-bin/rtunnel ] && cp -f /www/cgi-bin/rtunnel /www/cgi-bin/rtunnel.bak-rtfix 2>/dev/null

# Patch check_auth: after cookie sid extraction, fall back to BODY/QUERY sid param.
# We do it by inserting a line right before the "command -v ubus" line.
python3 - <<'PY' 2>/dev/null || /usr/bin/python3 - <<'PY2' 2>/dev/null
PY
import re
p='/www/cgi-bin/rtunnel'
s=open(p).read()
needle='\t[ -z "$sid" ] && return 1\n'
add=('\t# Fallback: sid passed explicitly by the UI (cookie path may not cover /cgi-bin/rtunnel\n'
     '\t# on classic uhttpd where sysauth is scoped to /cgi-bin/luci/). Trusted because the\n'
     '\t# session is still verified against ubus below.\n'
     '\t[ -z "$sid" ] && sid=$(printf "%s" "$QUERY_STRING" | tr "&" "\\n" | sed -n "s/^__sid=\\([0-9a-fA-F]*\\).*/\\1/p")\n'
     '\t[ -z "$sid" ] && sid=$(printf "%s" "$QUERY_STRING" | tr "&" "\\n" | sed -n "s/^sid=\\([0-9a-fA-F]*\\).*/\\1/p")\n'
     '\t[ -z "$sid" ] && sid=$(printf "%s" "$BODY" | tr "&" "\\n" | sed -n "s/^__sid=\\([0-9a-fA-F]*\\).*/\\1/p")\n'
     '\t[ -z "$sid" ] && sid=$(printf "%s" "$BODY" | tr "&" "\\n" | sed -n "s/^sid=\\([0-9a-fA-F]*\\).*/\\1/p")\n')
if add not in s and needle in s:
    s=s.replace(needle, add+needle, 1)
    open(p,'w').write(s)
    print("PATCHED via python3")
else:
    print("python3 needle not found or already patched")
PY2
# busybox likely has no python; do it with sed if python failed
if ! grep -q '__sid=' /www/cgi-bin/rtunnel; then
  sed -i '/\[ -z "$sid" \] && return 1/i\
\	[ -z "$sid" ] \&\& sid=$(printf "%s" "$QUERY_STRING" | tr "&" "\\n" | sed -n "s/^__sid=\\([0-9a-fA-F]*\\).*/\\1/p")\
\	[ -z "$sid" ] \&\& sid=$(printf "%s" "$BODY" | tr "&" "\\n" | sed -n "s/^__sid=\\([0-9a-fA-F]*\\).*/\\1/p")' /www/cgi-bin/rtunnel
  echo "PATCHED via sed"
fi
echo "=== check_auth now ==="
sed -n '11,32p' /www/cgi-bin/rtunnel

FRESH=$(ubus -t 5 call session login '{"username":"root","password":"<REDACTED_PASSWORD>"}' 2>/dev/null | sed -n 's/.*"ubus_rpc_session"[[:space:]]*:[[:space:]]*"\([0-9a-f]*\)".*/\1/p')
echo "=== CGI state via __sid param (no cookie) ==="
HTTP_COOKIE="" REQUEST_METHOD=GET QUERY_STRING="action=state&__sid=$FRESH" /www/cgi-bin/rtunnel 2>&1 | head -4
echo "=== restore original ==="
mv -f /www/cgi-bin/rtunnel.bak-rtfix /www/cgi-bin/rtunnel 2>/dev/null && echo restored
