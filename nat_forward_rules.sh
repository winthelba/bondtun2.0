#!/bin/sh
echo "=== iptables nat PREROUTING DNAT ==="
iptables -t nat -nL PREROUTING 2>/dev/null | grep -E "2258|DNAT" | head -40
echo "=== iptables nat all rules mentioning 2258 ==="
iptables -t nat -nL 2>/dev/null | grep -E "2258" | head -40
echo "=== nftables rules ==="
nft list ruleset 2>/dev/null | grep -E "2258|dnat" | head -40
echo "=== all LISTEN ports (ss) ==="
ss -lntp 2>/dev/null | grep LISTEN | head -40
echo "=== established sshd sessions ==="
ss -tnp 2>/dev/null | grep -E ":22" | head -20
echo "=== DONE ==="
