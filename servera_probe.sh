#!/bin/sh
echo "=== HOSTNAME ==="; hostname; date
echo "=== OS ==="; cat /etc/os-release 2>/dev/null | head -3
echo "=== LISTEN PORTS (all) ==="
(ss -lntp 2>/dev/null || netstat -lntp 2>/dev/null) | head -50
echo "=== SSHD PROCS / SESSIONS ==="
ps aux | grep -iE "sshd|autossh|rtunnel" | grep -v grep | head -30
echo "=== ESTABLISHED SSH ==="
ss -tnp 2>/dev/null | grep -E ":22" | head -20
echo "=== GATEWAYPORTS ==="
sshd -T 2>/dev/null | grep -iE "gatewayports|clientalive|tcpkeepalive" || grep -riE "GatewayPorts|ClientAlive" /etc/ssh/sshd_config /etc/ssh/sshd_config.d/ 2>/dev/null
echo "=== RTUNNEL FILES ==="
ls -la /usr/share/rtunnel/ 2>/dev/null | head; ls -la /var/log/rtunnel* 2>/dev/null | head
echo "=== RECENT SSHD AUTH LOG ==="
(journalctl -u ssh --no-pager -n 30 2>/dev/null || tail -n 30 /var/log/auth.log 2>/dev/null || tail -n 30 /var/log/secure 2>/dev/null) | tail -30
echo "=== DONE ==="
