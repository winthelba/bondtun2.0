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

for srv in ["192.168.31.1", "114.114.114.114", "223.5.5.5"]:
    print(srv, "synology:", q("www.synology.com", srv),
          "| baidu:", q("www.baidu.com", srv))
