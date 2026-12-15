echo '===DSM proxy effective? check env of a fresh syno cgi===' 
grep -rE 'proxy_enabled|192.168.31.1' /etc/proxy.conf
echo '===synopkg list available (talks to package center)===' 
timeout 40 synopkg list --temp 2>&1 | head -20
echo '===synopkg refresh repo===' 
timeout 40 synopkg refresh 2>&1 | tail -10
echo '===search WebDAV in repo===' 
timeout 30 synopkg query WebDAV 2>&1 | head -10 || echo 'query syntax differs'
echo '===DONE==='
