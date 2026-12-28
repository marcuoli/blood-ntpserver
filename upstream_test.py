"""Exercise a controlled NTP peer. No external traffic or host clock changes."""
import os
import socket
import struct
import subprocess
import sys
import time

SERVER = ("127.0.0.1", 8123)
EPOCH = 2208988800


def ask(client):
    query = b"#" + bytes(39) + os.urandom(8)
    client.sendto(query, SERVER)
    reply, peer = client.recvfrom(512)
    assert peer == SERVER and len(reply) == 48 and reply[24:32] == query[40:]
    return reply


def send(sock, target, query, correction):
    stamp = int((time.time() + correction + EPOCH) * 2**32) % 2**64
    packet = bytearray(48)
    packet[:2] = bytes([36, 2])
    packet[24:32] = query[40:]
    struct.pack_into("!QQ", packet, 32, stamp, stamp)
    sock.sendto(packet, target)


def check(client, correction):
    p = ask(client)
    assert p[:2] == bytes([36, 3]) and p[12:16] == socket.inet_aton("127.0.0.1")
    assert any(p[16:24])
    for raw in struct.unpack_from("!QQ", p, 32):
        offset = (raw / 2**32 - EPOCH - time.time() + 2**31) % 2**32 - 2**31
        assert abs(offset - correction) < 0.1, offset


with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as source, socket.socket(
    socket.AF_INET, socket.SOCK_DGRAM
) as client:
    source.bind(("127.0.0.1", 0))
    source.settimeout(19)
    client.settimeout(1)
    env = dict(os.environ, NTP_UPSTREAM=f"127.0.0.1:{source.getsockname()[1]}")
    with subprocess.Popen(sys.argv[1:], env=env) as server:
        try:
            q, addr = source.recvfrom(512)
            assert len(q) == 48 and q[0] == 35 and any(q[40:])
            send(client, addr, q, 1)
            send(source, addr, bytes(48), 1)
            time.sleep(0.1)
            assert ask(client)[:2] == bytes([228, 16])
            send(source, addr, q, 1)
            time.sleep(0.1)
            check(client, 1)
            q2, addr = source.recvfrom(512)
            assert q2 != q
            send(source, addr, q2, -0.5)
            time.sleep(0.1)
            check(client, -0.5)
            source.recvfrom(512)
            time.sleep(2.2)
            check(client, -0.5)
            source.recvfrom(512)
            time.sleep(0.4)
            assert ask(client)[:2] == bytes([228, 16])
            print("PASS: peer/origin rejection, +1s sync, -0.5s refresh, holdover, expiry")
        finally:
            server.terminate()
