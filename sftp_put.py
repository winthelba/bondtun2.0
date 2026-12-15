#!/usr/bin/env python3
"""Upload a local file to a remote host via SFTP.
Usage: python sftp_put.py <host> <port> <user> <pass> <local_path> <remote_path>
"""
import sys
import paramiko

def main():
    host, port, user, pw, local, remote = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=port, username=user, password=pw,
                allow_agent=False, look_for_keys=False, timeout=25)
    sftp = cli.open_sftp()
    sftp.put(local, remote)
    st = sftp.stat(remote)
    print(f"UPLOAD_OK remote={remote} size={st.st_size}")
    sftp.close()
    cli.close()

if __name__ == "__main__":
    main()
