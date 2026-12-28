"""Run an isolated loopback interoperability check against a compiled server."""
import socket
import struct
import subprocess
import sys
import time

address = ("127.0.0.1", 8123)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
    probe.bind(address)

with subprocess.Popen(sys.argv[1:]) as server, socket.socket(
    socket.AF_INET, socket.SOCK_DGRAM
) as client:
    try:
        time.sleep(0.25)
        assert server.poll() is None
        client.connect(address)
        client.settimeout(0.2)
        for packet in (b"", bytes(47), b"#" + bytes(48), bytes(48)):
            client.send(packet)
            try:
                client.recv(1024)
            except TimeoutError:
                continue
            raise AssertionError("unexpected response")
        for version in (3, 4):
            request = bytes([version * 8 + 3, 0, 6]) + bytes(37) + b"abcdefgh"
            start = time.time()
            client.send(request)
            response = client.recv(1024)
            end = time.time()
            assert len(response) == 48
            assert response[:3] == bytes([196 + version * 8, 16, 6])
            assert response[24:32] == request[40:]
            for stamp in struct.unpack_from("!QQ", response, 32):
                delta = (stamp / 2**32 - 2208988800 - start + 2**31) % 2**32 - 2**31
                assert -0.01 <= delta <= end - start + 0.01
        print("PASS: four invalid requests ignored, v3/v4 headers, origin and clocks")
    finally:
        server.terminate()
