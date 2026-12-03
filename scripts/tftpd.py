#!/usr/bin/env python3
import socket
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "tftp"

def serve(req, addr):
    name = req[2:].split(b"\x00", 1)[0].decode("ascii", "replace")
    path = ROOT / Path(name).name
    print("RRQ", addr, name, flush=True)
    if not path.is_file():
        return False
    blob = path.read_bytes()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 0))
    sock.settimeout(2)
    block = 1
    offset = 0
    try:
        while True:
            chunk = blob[offset:offset + 512]
            pkt = b"\x00\x03" + (block & 0xFFFF).to_bytes(2, "big") + chunk
            ok = False
            for _ in range(8):
                sock.sendto(pkt, addr)
                try:
                    ack, _ = sock.recvfrom(2048)
                except socket.timeout:
                    print("retransmit", name, block, flush=True)
                    continue
                if ack[:4] == b"\x00\x04" + (block & 0xFFFF).to_bytes(2, "big"):
                    ok = True
                    break
            if not ok:
                print("give up", name, block, flush=True)
                return True
            offset += 512
            if len(chunk) < 512:
                print("sent", name, len(blob), flush=True)
                return True
            block += 1
    finally:
        sock.close()

def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("0.0.0.0", 69))
    print("TFTP ready", ROOT, flush=True)
    while True:
        data, addr = srv.recvfrom(4096)
        if len(data) < 4 or data[0] != 0 or data[1] != 1:
            continue
        found = serve(data, addr)
        if not found:
            name = data[2:].split(b"\x00", 1)[0]
            print("missing", name, flush=True)
            srv.sendto(b"\x00\x05\x00\x01not found\x00", addr)

if __name__ == "__main__":
    main()
