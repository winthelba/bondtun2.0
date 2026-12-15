#!/usr/bin/env python3
"""Run a command on a host reachable directly (no SOCKS proxy).
Usage:
  python direct_ssh.py <host> <port> <user> <pass> <command> [timeout]
  command can be @file:PATH or @sudofile:PATH <sudo_pass>
"""
import sys, time, select, base64
import paramiko

def main():
    if len(sys.argv) < 6:
        print("need: host port user pass command [timeout]", file=sys.stderr)
        sys.exit(2)
    host, port, user, pw, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    timeout = int(sys.argv[6]) if len(sys.argv) > 6 else 60
    if cmd.startswith("@file:"):
        with open(cmd[6:], "r", encoding="utf-8") as fh:
            cmd = fh.read()
    if cmd.startswith("@sudofile:"):
        with open(cmd[10:], "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        pw_arg = sys.argv[7] if len(sys.argv) > 7 else ""
        cmd = f"echo {b64} | base64 -d > /tmp/.rt_probe.sh; echo '{pw_arg}' | sudo -S -p '' sh /tmp/.rt_probe.sh; rm -f /tmp/.rt_probe.sh"

    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=port, username=user, password=pw,
                allow_agent=False, look_for_keys=False, timeout=25)
    tran = cli.get_transport()
    chan = tran.open_session()
    chan.settimeout(timeout)
    chan.exec_command(cmd)
    out, err = b"", b""
    deadline = time.time() + timeout
    while True:
        r, _, _ = select.select([chan], [], [], 1)
        if chan.recv_ready():
            out += chan.recv(65536)
        if chan.recv_stderr_ready():
            err += chan.recv(65536)
        if chan.exit_status_ready() and not chan.recv_ready() and not chan.recv_stderr_ready():
            break
        if time.time() > deadline:
            err += b"\n[TIMEOUT]\n"
            break
    rc = chan.recv_exit_status()
    sys.stdout.write(out.decode("utf-8", "replace"))
    if err:
        sys.stdout.write("\n---STDERR---\n" + err.decode("utf-8", "replace"))
    sys.stdout.write(f"\n---RC={rc}---\n")
    cli.close()

if __name__ == "__main__":
    main()
