echo "===== 1. WEB/RPCD PROCESSES ====="
ps | grep -E 'uhttpd|nginx|lighttpd|rpcd|uwsgi|fcgi' | grep -v grep

echo "===== 2. UHTTPD CONFIG ====="
cat /etc/config/uhttpd 2>/dev/null

echo "===== 3. NGINX ====="
ls -la /etc/nginx/ 2>/dev/null
echo "--- nginx.conf ---"
cat /etc/nginx.conf 2>/dev/null | head -120
echo "--- nginx site files ---"
for f in /etc/nginx/conf.d/* /etc/nginx/sites-enabled/*; do [ -f "$f" ] && echo "### $f" && cat "$f"; done 2>/dev/null

echo "===== 4. LIGHTTPD ====="
ls -la /etc/lighttpd/ 2>/dev/null

echo "===== 5. RTUNNEL FILES ====="
find / -iname '*rtunnel*' 2>/dev/null | head -80

echo "===== 6. RTUNNEL ACL ====="
echo "--- /usr/share/rpcd/acl.d/ ---"
ls -la /usr/share/rpcd/acl.d/ 2>/dev/null
echo "--- luci-app-rtunnel.json ---"
cat /usr/share/rpcd/acl.d/luci-app-rtunnel.json 2>/dev/null

echo "===== 7. CGI DIR ====="
ls -la /www/cgi-bin/ 2>/dev/null

echo "===== 8. LUCI CONTROLLER ====="
cat /usr/lib/lua/luci/controller/rtunnel.lua 2>/dev/null

echo "===== 9. UBUS OBJECTS ====="
ubus list 2>/dev/null | grep -iE 'file|luci|rtunnel|session'

echo "===== 10. rpcd-mod-file present? ====="
opkg list-installed 2>/dev/null | grep -iE 'rpcd|luci|uhttpd|nginx|rtunnel'

echo "===== 11. RECENT LOG (web/luci/rpcd/405) ====="
logread 2>/dev/null | grep -iE 'uhttpd|nginx|lighttpd|luci|rpcd|rtunnel|405|method' | tail -50
echo "===== DONE ====="
