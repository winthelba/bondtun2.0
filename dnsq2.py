import socket, struct, random

def q(name, server, port=53):
    p = struct.pack(">HHHHHH", random.randint(0, 65535), 0x0100, 1, 0, 0, 0)
    for x in name.split("."):
        p += bytes([len(x)]) + x.encode()
    p += b"\x00" + struct.pack(">HH", 1, 1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(6)
    try:
        s.sendto(p, (server, port))
        d, _ = s.recvfrom(1024)
        anc = struct.unpack(">H", d[6:8])[0]
        return "ANS=" + str(anc)
    except Exception:
        return "TIMEOUT"
    finally:
        s.close()

targets = [
    ("192.168.31.1", 53),
    ("192.168.31.1", 11400),
    ("127.0.0.1", 15355),
    ("127.0.0.1", 15353),
]
for srv, port in targets:
    print(f"{srv}:{port} synology:", q("www.synology.com", srv, port),
          "| baidu:", q("www.baidu.com", srv, port))
