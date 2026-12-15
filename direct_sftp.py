#!/usr/bin/env python3
"""get/put a single file over direct SSH (paramiko SFTP), no proxy.
Usage:
  python direct_sftp.py get <host> <port> <user> <pass> <remote> <local>
  python direct_sftp.py put <host> <port> <user> <pass> <local> <remote>
"""
import sys
import paramiko

def main():
    if len(sys.argv) < 7:
        print("usage: direct_sftp.py get|put host port user pass A B", file=sys.stderr)
        sys.exit(2)
    action, host, port, user, pw, a, b = sys.argv[1:8]
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=int(port), username=user, password=pw,
                allow_agent=False, look_for_keys=False, timeout=25)
    sftp = cli.open_sftp()
    if action == "get":
        sftp.get(a, b)
        print(f"downloaded {a} -> {b}")
    elif action == "put":
        sftp.put(a, b)
        print(f"uploaded {a} -> {b}")
    sftp.close()
    cli.close()

if __name__ == "__main__":
    main()
