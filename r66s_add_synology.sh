DOMAINS="synology.com www.synology.com pkgupdate.synology.com archive.synology.com global.download.synology.com cndl.synology.cn synology.cn www.synology.cn"
echo '===STEP1 backup===' 
cp -f /usr/share/passwall/rules/proxy_host /usr/share/passwall/rules/proxy_host.rt-bak 2>/dev/null && echo SYS_BACKUP_OK
cp -f /tmp/etc/passwall_tmp/user_rules/proxy_host /tmp/etc/passwall_tmp/user_rules/proxy_host.rt-bak 2>/dev/null && echo USER_BACKUP_OK
echo '===STEP2 append domains to both sources (idempotent)===' 
for f in /usr/share/passwall/rules/proxy_host /tmp/etc/passwall_tmp/user_rules/proxy_host; do
  [ -f "$f" ] || continue
  for d in $DOMAINS; do
    grep -qxF "$d" "$f" || echo "$d" >> "$f"
  done
  echo "--- $f tail ---"; tail -8 "$f"
done
echo '===STEP3 restart passwall===' 
/etc/init.d/passwall restart >/dev/null 2>&1 && echo RESTART_OK || echo RESTART_FAIL
sleep 8
echo '===STEP4 r66s resolve synology after restart===' 
for d in www.synology.com pkgupdate.synology.com; do
  printf '%-28s ' "$d"
  nslookup "$d" 192.168.31.1 2>/dev/null | grep -i Address | grep -v '192.168.31.1' | awk '{print $NF}' | head -1 || echo FAIL
done
echo '===STEP5 chinadns group file check===' 
grep -c synology /tmp/etc/passwall_tmp/user_rules/proxy_host 2>/dev/null
echo '===DONE==='
