#!/usr/bin/env python3
"""Upload a local file to a remote host over SSH shell (no SFTP), chunked via base64.
Usage: python ssh_upload.py <host> <port> <user> <pass> <local_path> <remote_path> [chunk]
"""
import sys, base64, time
import paramiko

def run(cli, cmd, timeout=30):
    tran = cli.get_transport()
    chan = tran.open_session()
    chan.settimeout(timeout)
    chan.exec_command(cmd)
    out, err = b"", b""
    import select
    deadline = time.time() + timeout
    while True:
        r, _, _ = select.select([chan], [], [], 0.5)
        if chan.recv_ready(): out += chan.recv(65536)
        if chan.recv_stderr_ready(): err += chan.recv_stderr_ready() and chan.recv(65536)
        if chan.exit_status_ready() and not chan.recv_ready() and not chan.recv_stderr_ready(): break
        if time.time() > deadline: break
    rc = chan.recv_exit_status()
    return rc, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")

def main():
    host, port, user, pw = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    local, remote = sys.argv[5], sys.argv[6]
    chunk = int(sys.argv[7]) if len(sys.argv) > 7 else 2000
    data = open(local, "rb").read()
    b64 = base64.b64encode(data).decode()
    parts = [b64[i:i+chunk] for i in range(0, len(b64), chunk)]
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(hostname=host, port=port, username=user, password=pw,
                allow_agent=False, look_for_keys=False, timeout=25)
    tmp = "/tmp/.upload_b64_part"
    # 第一块用 > 覆盖，其余用 >> 追加
    for i, p in enumerate(parts):
        op = ">" if i == 0 else ">>"
        rc, out, err = run(cli, f"printf '%s' '{p}' {op} {tmp}")
        if rc != 0:
            print(f"CHUNK {i} FAIL rc={rc} err={err}"); sys.exit(1)
    # 解码到目标文件
    rc, out, err = run(cli, f"base64 -d {tmp} > {remote} && echo DECODE_OK && wc -c {remote} && rm -f {tmp}")
    print(out.strip() or f"decode rc={rc} err={err}")
    if "DECODE_OK" not in out:
        sys.exit(1)
    cli.close()

if __name__ == "__main__":
    main()
