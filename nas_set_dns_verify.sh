echo '===STEP1 backup resolv===' 
cp -f /etc/resolv.conf /etc/resolv.conf.rt-bak 2>/dev/null && echo BACKUP_OK
echo '===STEP2 set DNS to r66s gateway===' 
cat > /etc/resolv.conf <<'EOF'
nameserver 192.168.31.1
nameserver 114.114.114.114
domain lan
EOF
cat /etc/resolv.conf
echo '===STEP3 resolve synology from NAS===' 
for d in www.synology.com pkgupdate.synology.com archive.synology.com; do
  printf '%-30s ' "$d"
  timeout 8 python3 -c "import socket; print(socket.getaddrinfo('$d',443)[0][4][0])" 2>/dev/null || echo FAIL
done
echo '===STEP4 curl package center (NAS native, no proxy)==='
curl -sS -o /dev/null -w 'pkgupdate http=%{http_code} time=%{time_total}\n' --max-time 15 https://pkgupdate.synology.com/ 2>&1 | tail -2
echo '===STEP5 CN domain still OK===' 
timeout 6 python3 -c "import socket; print('baidu ->', socket.getaddrinfo('www.baidu.com',443)[0][4][0])" 2>/dev/null
echo '===DONE==='
