#!/usr/bin/env python3
"""Upload a local file to a host reachable only via SOCKS5, chunked base64 over exec.
Usage: python socks_upload.py <host> <user> <pass> <local_path> <remote_path> [chunk]
SOCKS proxy from env SOCKS_HOST/SOCKS_PORT/SOCKS_USER/SOCKS_PASS.
"""
import sys, os, base64, time, select
import socks, paramiko

SOCKS_HOST = os.environ.get("SOCKS_HOST", "203.0.113.13")
SOCKS_PORT = int(os.environ.get("SOCKS_PORT", "22586"))
SOCKS_USER = os.environ.get("SOCKS_USER", "<USERNAME>")
SOCKS_PASS = os.environ.get("SOCKS_PASS", "<REDACTED_PASSWORD>")

def run(chan, cmd, timeout=40):
    chan.exec_command(cmd)
    out, err = b"", b""
    deadline = time.time() + timeout
    while True:
        r, _, _ = select.select([chan], [], [], 0.5)
        if chan.recv_ready(): out += chan.recv(65536)
        if chan.recv_stderr_ready(): err += chan.recv(65536)
        if chan.exit_status_ready() and not chan.recv_ready() and not chan.recv_stderr_ready(): break
        if time.time() > deadline: break
    return out.decode("utf-8", "replace"), err.decode("utf-8", "replace")

def main():
    host, user, pw = sys.argv[1], sys.argv[2], sys.argv[3]
    local, remote = sys.argv[4], sys.argv[5]
    chunk = int(sys.argv[6]) if len(sys.argv) > 6 else 1800
    data = open(local, "rb").read()
    b64 = base64.b64encode(data).decode()
    parts = [b64[i:i+chunk] for i in range(0, len(b64), chunk)]
    sock = socks.socksocket(); sock.set_proxy(socks.SOCKS5, SOCKS_HOST, SOCKS_PORT,
                                               username=SOCKS_USER, password=SOCKS_PASS)
    sock.settimeout(30); sock.connect((host, 22))
    cli = paramiko.SSHClient(); cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=22, username=user, password=pw, sock=sock,
                allow_agent=False, look_for_keys=False, timeout=30)
    tran = cli.get_transport(); tmp = "/tmp/.su_b64"
    for i, p in enumerate(parts):
        op = ">" if i == 0 else ">>"
        chan = tran.open_session(); chan.settimeout(40)
        out, err = run(chan, f"printf '%s' '{p}' {op} {tmp}")
        if "Permission" in err or "error" in err.lower():
            print(f"CHUNK {i} ERR {err}"); sys.exit(1)
    chan = tran.open_session(); chan.settimeout(60)
    out, err = run(chan, f"base64 -d {tmp} > {remote} && wc -c {remote} && rm -f {tmp} && echo OK")
    print(out.strip() or f"decode err={err}")
    cli.close()

if __name__ == "__main__":
    main()
