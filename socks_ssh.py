#!/usr/bin/env python3
"""Run a command on a host reachable only through a SOCKS5 tunnel.
Usage:
  python socks_ssh.py <host> <port> <user> <pass> <command> [timeout]
SOCKS5 proxy is read from env SOCKS_HOST/SOCKS_PORT/SOCKS_USER/SOCKS_PASS.
"""
import sys, os, socket, time
import socks
import paramiko

SOCKS_HOST = os.environ.get("SOCKS_HOST", "203.0.113.13")
SOCKS_PORT = int(os.environ.get("SOCKS_PORT", "22583"))
SOCKS_USER = os.environ.get("SOCKS_USER", "<USERNAME>")
SOCKS_PASS = os.environ.get("SOCKS_PASS", "<REDACTED_PASSWORD>")


def make_sock():
    s = socks.socksocket()
    s.set_proxy(socks.SOCKS5, SOCKS_HOST, SOCKS_PORT, username=SOCKS_USER, password=SOCKS_PASS)
    s.settimeout(30)
    return s


def main():
    if len(sys.argv) < 6:
        print("need: host port user pass command [timeout]", file=sys.stderr)
        sys.exit(2)
    host, port, user, pw, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    timeout = int(sys.argv[6]) if len(sys.argv) > 6 else 60
    # @file:PATH -> read command from local file
    if cmd.startswith("@file:"):
        with open(cmd[6:], "r", encoding="utf-8") as fh:
            cmd = fh.read()
    # @sudofile:PATH -> base64-encode a root script and run via sudo -S
    if cmd.startswith("@sudofile:"):
        import base64
        with open(cmd[10:], "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        pw_arg = sys.argv[7] if len(sys.argv) > 7 else ""
        cmd = f"echo {b64} | base64 -d > /tmp/.rt_probe.sh; echo '{pw_arg}' | sudo -S -p '' sh /tmp/.rt_probe.sh; rm -f /tmp/.rt_probe.sh"

    sock = make_sock()
    sock.connect((host, port))
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=port, username=user, password=pw, sock=sock,
                allow_agent=False, look_for_keys=False, timeout=30)
    tran = cli.get_transport()
    chan = tran.open_session()
    chan.settimeout(timeout)
    chan.exec_command(cmd)
    out = b""
    err = b""
    deadline = time.time() + timeout
    import select
    while True:
        r, _, _ = select.select([chan], [], [], 1)
        if chan.recv_ready():
            out += chan.recv(65536)
        if chan.recv_stderr_ready():
            err += chan.recv_stderr(65536)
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
