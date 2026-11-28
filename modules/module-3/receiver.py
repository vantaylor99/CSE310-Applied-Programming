import socket
import json
import time
from pathlib import Path
import hashlib

def receive_chunk(connection, amount):
    # Wake periodically so Python can process Ctrl+C while waiting for data.
    while True:
        try:
            return connection.recv(amount)
        except socket.timeout:
            continue


HOST = "127.0.0.1"
PORT = 5001

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server_socket.bind((HOST, PORT))
server_socket.listen()
server_socket.settimeout(0.5)

print(f'Waiting for connection on {HOST}:{PORT}...')

connection = None
try:
    while True:
        try:
            connection, address = server_socket.accept()
        except socket.timeout:
            continue
        connection.settimeout(0.5)
        print(f'Connected to: {address}')

        buffer = b""

        while b"\n" not in buffer:
            chunk = receive_chunk(connection, 1024)

            if chunk == b"":
                raise ConnectionError("Sender disconnected before finishing the header.")

            buffer += chunk

        header_bytes, file_bytes = buffer.split(b"\n", 1)

        message = header_bytes.decode("utf-8")
        request = json.loads(message)

        print(f'Request type: {request["type"]}')

        match request["type"]:
            case "ping":
                reply = "pong"
            case "upload":
                filename = request["filename"]
                size = request["size"]

                destination_folder = Path(__file__).parent / "received"
                destination_folder.mkdir(exist_ok=True)

                destination = destination_folder / Path(filename).name

                with destination.open("xb") as output:
                    output.write(file_bytes)
                    bytes_received = len(file_bytes)

                    while bytes_received < size:
                        remaining = size - bytes_received
                        chunk = receive_chunk(connection, min(4096, remaining))

                        if chunk == b"":
                            raise ConnectionError(
                                "Sender disconnected before the photo finished."
                            )

                        output.write(chunk)
                        bytes_received += len(chunk)

                        percent = bytes_received / size * 100
                        print(
                            f"Read {len(chunk)} bytes | "
                            f"Saved {bytes_received}/{size} bytes | "
                            f"{percent:.1f}%"
                        )

                        # Temporary delay so each receiving step is visible.
                        # time.sleep(0.01)
                received_hash = hashlib.sha256()

                with destination.open("rb") as saved_file:
                    chunk = saved_file.read(4096)

                    while chunk != b"":
                        received_hash.update(chunk)
                        chunk = saved_file.read(4096)

                actual_hash = received_hash.hexdigest()
                print(f'Saved file SHA-256: {actual_hash}')

                receipt = {
                    "status": "saved",
                    "filename": filename,
                    "sha256": actual_hash
                }
                reply = json.dumps(receipt)
            case _:
                reply = "Unknown request"

        reply_bytes = reply.encode("utf-8")
        connection.sendall(reply_bytes)
        print(f'Sent message: {reply}')

        connection.close()

except KeyboardInterrupt:
    print("\nStopping receiver...")
finally:
    if connection is not None:
        connection.close()
    server_socket.close()
    print("Receiver stopped.")
