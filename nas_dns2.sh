echo '===NSLOOKUP APP STORE==='
for d in pkgupdate.synology.com archive.synology.com www.synology.com; do
  echo "--- $d ---"
  nslookup "$d" 114.114.114.114 2>&1 | tail -6
done
echo '===PING TEST==='
ping -c 2 -W 2 203.107.6.88 2>&1 | tail -3
echo '===CURL APP STORE (via NAS direct)==='
curl -sS -o /dev/null -w 'pkgupdate http=%{http_code} time=%{time_total}\n' --max-time 12 https://pkgupdate.synology.com/ 2>&1 | tail -2
echo '===DONE==='
