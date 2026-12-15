echo '===STEP1 backup===' 
cp -f /etc/proxy.conf /etc/proxy.conf.rt-bak 2>/dev/null && echo BACKUP_OK
echo '===STEP2 write proxy config -> r66s:1083===' 
cat > /etc/proxy.conf <<'EOF'
proxy_user=
proxy_pwd=
proxy_enabled=yes
adv_enabled=no
bypass_enabled=no
auth_enabled=no
https_host=192.168.31.1
https_port=1083
http_host=192.168.31.1
http_port=1083
EOF
cat /etc/proxy.conf
echo '===STEP3 verify proxy env for DSM processes===' 
echo 'http_proxy should be picked by syno pkg app on next action'
echo '===STEP4 test pkg center via configured proxy===' 
curl -sS -x socks5h://192.168.31.1:1083 -o /dev/null -w 'pkgupdate http=%{http_code}\n' --max-time 15 https://pkgupdate.synology.com/ 2>&1 | tail -1
echo '===STEP5 DNS restored to default?===' 
cat /etc/resolv.conf
echo '===DONE==='
