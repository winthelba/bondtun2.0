#!/bin/sh
echo "=== curl via local socks 22581 -> router ==="
curl -sS --max-time 12 -x socks5h://<USERNAME>:<REDACTED_PASSWORD>@127.0.0.1:22581 -o /dev/null -w "  22581->192.168.31.1 http=%{http_code}\n" http://192.168.31.1/ 2>&1 | head -3
echo "=== python3 ports HTTP probe (管理界面?) ==="
for p in 12582 12583 21581; do
  echo "--- port $p ---"
  curl -sS -i --max-time 6 http://127.0.0.1:$p/ 2>&1 | head -12
done
echo "=== sshd-session 756 detail (反向隧道来自路由器) ==="
tr '\0' ' ' < /proc/756/cmdline 2>/dev/null; echo
echo "=== all sshd fd sockets ==="
ls -l /proc/756/fd 2>/dev/null | grep socket | head
echo "=== python3 pid596 cmdline ==="
tr '\0' ' ' < /proc/596/cmdline 2>/dev/null; echo
echo "=== who is 119.135.39.138 / 113.95.144.44 ==="
ss -tnp 2>/dev/null | grep -E "119.135.39.138|113.95.144.44" | head
echo "=== DONE ==="
