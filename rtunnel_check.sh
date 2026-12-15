echo "=== UCI config ==="
uci show rtunnel 2>/dev/null | head -80
echo "=== procs (ssh/rtunnel/microsocks) ==="
ps w | grep -iE 'ssh -N|rtunnel|microsocks' | grep -v grep | head -30
echo "=== pidfiles ==="
ls -la /var/run/rtunnel/ 2>/dev/null
echo "=== log tails ==="
for l in /var/run/rtunnel/*.log; do [ -f "$l" ] || continue; echo "--- $l"; tail -n 10 "$l"; done
echo "=== listen ports ==="
(netstat -lntp 2>/dev/null || ss -lntp 2>/dev/null) | grep -E ':1080|:2258|ssh' | head -20
echo "=== rtunnel-api state ==="
/usr/sbin/rtunnel-api state 2>&1 | head -c 2500
echo ""
echo "=== DONE ==="
