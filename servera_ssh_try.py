import paramiko, time

for port in [13582, 13583, 22588, 22581]:
    print(f'=== try SSH via 203.0.113.11:{port} ===', flush=True)
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    t = time.time()
    try:
        cli.connect(hostname='203.0.113.11', port=port, username='root', password='<REDACTED_PASSWORD>',
                    allow_agent=False, look_for_keys=False, timeout=12, banner_timeout=12, auth_timeout=12)
        stdin, stdout, stderr = cli.exec_command('echo LOGIN_OK; hostname; cat /proc/sys/kernel/hostname; ifconfig 2>/dev/null | grep -A2 "inet addr\|inet " | head -20')
        print('  SUCCESS:', stdout.read().decode('utf-8','replace')[:500], flush=True)
        cli.close()
    except Exception as e:
        print(f'  {type(e).__name__}: {str(e)[:120]} ({time.time()-t:.1f}s)', flush=True)
    try: cli.close()
    except: pass
