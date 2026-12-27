import socket
import subprocess
import sys
import time

image = sys.argv[1]

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 0))
    server.listen()
    server.settimeout(15)

    host, port = server.getsockname()

    process = subprocess.Popen(
        [
            "docker",
            "run",
            "--rm",
            "-i",
            "--network",
            "host",
            "-e",
            f"SERVER_IP={host}",
            "-e",
            f"SERVER_PORT={port}",
            image,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    conn, _addr = server.accept()

    with conn:
        conn.settimeout(5)

        process.stdin.write("Hello\n")
        process.stdin.flush()

        with conn.makefile("rb") as stream:
            received = stream.readline()

        assert received == b"Hello\n"

        conn.sendall(b"World\n")
        conn.shutdown(socket.SHUT_WR)

        process.wait(timeout=10)

        stdout, stderr = process.communicate()

        assert process.returncode == 0
        assert "World" in stdout.splitlines()
