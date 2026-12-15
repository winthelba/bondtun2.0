echo "=== rpcd version & arch ==="
opkg list-installed | grep -E '^rpcd '
cat /etc/openwrt_release 2>/dev/null | grep -E 'ARCH|RELEASE'
echo "=== find rpcd-mod-file anywhere local ==="
find / -name 'rpcd-mod-file*' 2>/dev/null | head
echo "=== opkg configured feeds ==="
grep -v '^#' /etc/opkg/distfeeds.conf 2>/dev/null | grep -v '^$' | head -20
echo "=== try opkg available (no update) ==="
opkg list 2>/dev/null | grep -iE '^rpcd-mod-file|^rpcd ' | head
echo "=== DONE ==="
