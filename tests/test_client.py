import socket
import threading

import pytest

from client import parse_messages, receiver


@pytest.mark.parametrize(
    "data, expected_messages, expected_buffer",
    [
        (b"Hello\n", ["Hello"], b""),
        (b"Hello", [], b"Hello"),
        (b"A\nB\n", ["A", "B"], b""),
        (b"Hello\nWorld", ["Hello"], b"World"),
        (b"", [], b""),
        (b"\n\n",["",""],b"")
    ]
)
def test_parse_messages(data, expected_messages, expected_buffer):
    buffer = bytearray()

    messages = parse_messages(buffer, data)

    assert messages == expected_messages
    assert buffer == expected_buffer

def test_fragmented_message():
    buffer = bytearray()
    
    messages = parse_messages(buffer, b"Hel")

    assert messages == []
    assert buffer == bytearray(b"Hel")

    messages = parse_messages(buffer, b"lo\n")
    
    assert messages == ["Hello"]
    assert buffer == bytearray()

def test_utf8_message():
    buffer = bytearray()
    data = "שלום\n".encode()

    first_chunk = data[:1]
    second_chunk = data[1:]

    messages = parse_messages(buffer, first_chunk)
    assert messages == []
    assert buffer == first_chunk

    messages = parse_messages(buffer, second_chunk)

    assert messages == ["שלום"]
    assert buffer == bytearray()

def test_invalid_utf8():
    buffer = bytearray()

    with pytest.raises(UnicodeDecodeError):
        parse_messages(buffer, b"\xff\n")

def test_connection(capsys):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        server.listen()

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(2)
            client.connect(server.getsockname())
    
            conn, _addr = server.accept()

            with conn:
                conn.sendall(b"Hello\n")
                conn.shutdown(socket.SHUT_WR)

                stop_event = threading.Event()
                receiver(client, stop_event)

                assert capsys.readouterr().out == "Hello\n"
                assert stop_event.is_set()
                