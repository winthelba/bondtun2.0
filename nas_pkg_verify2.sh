SP=/usr/syno/bin/synopkg
echo '===synopkg help===' 
$SP 2>&1 | head -25
echo '===refresh repo (real package center call)===' 
timeout 50 $SP refresh 2>&1 | tail -12
echo '===list all available packages, look for WebDAV===' 
timeout 50 $SP list 2>&1 | grep -iE 'webdav|WebDAV|error|fail' | head -15 || echo 'no webdav match / list failed'
echo '===DONE==='
