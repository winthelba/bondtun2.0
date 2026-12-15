#!/bin/sh
# 取消 NAS 系统代理：恢复改动前的原始配置（proxy_enabled=no）
# 保留当前开启态配置，方便日后恢复

# 1) 保留当前开启状态的配置
cp -f /etc/proxy.conf /etc/proxy.conf.rt-on-bak 2>/dev/null || true

# 2) 恢复原始配置（代理关闭）
cp -f /etc/proxy.conf.rt-bak /etc/proxy.conf

echo "===PROXY_NOW==="
cat /etc/proxy.conf
echo "===PROXY_BACKUPS==="
ls -l /etc/proxy.conf* 2>/dev/null
echo "===RESOLV_NOW==="
cat /etc/resolv.conf 2>/dev/null
echo "===RESOLV_BACKUP==="
cat /etc/resolv.conf.rt-bak 2>/dev/null || echo "NO_BACKUP"
echo "===DONE==="
