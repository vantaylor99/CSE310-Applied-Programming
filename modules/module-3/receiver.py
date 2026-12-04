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


def choose_available_path(destination_file_path: Path):
    original_path = destination_file_path
    counter = 1

    while destination_file_path.exists():
                    # {photo} + ({counter}) + {suffix} = photo(1).jpg 
        new_name = (f"{original_path.stem}({counter}){original_path.suffix}")

        destination_file_path = original_path.with_name(new_name)
        counter += 1
    return destination_file_path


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
                receipt = {
                    "status": "ok",
                    "type": "ping",
                    "message": "pong"
                }
            case "upload":
                filename = request["filename"]
                size = request["size"]

                destination_folder = Path(__file__).parent / "received"
                destination_folder.mkdir(exist_ok=True)

                destination_file_path = destination_folder / Path(filename).name

                if destination_file_path.exists():
                    print(f'Destination already exists: {destination_file_path.name}')
                    existing_size = destination_file_path.stat().st_size
                    if existing_size == size:
                        print("File size matches, check hash.")
                        hash_response = {
                            "status": "hash_required",
                            "filename": destination_file_path.name
                        }

                        hash_message = json.dumps(hash_response) + "\n"
                        hash_bytes = hash_message.encode('utf-8')
                        connection.sendall(hash_bytes)

                        source_hash_bytes = b""

                        while b"\n" not in source_hash_bytes:
                            chunk = receive_chunk(connection, 1024)

                            if chunk == b"":
                                raise ConnectionError("Sender disconnected before supplying its hash.")
                            
                            source_hash_bytes += chunk

                        hash_message_bytes, leftover_hash_bytes = source_hash_bytes.split(b"\n", 1)
                        hash_message_text = hash_message_bytes.decode("utf-8")
                        source_hash_response = json.loads(hash_message_text)

                        source_hash = source_hash_response["sha256"]
                        existing_file_hash = hashlib.sha256()

                        with destination_file_path.open("rb") as existing_file:
                            chunk = existing_file.read(4096)

                            while chunk != b"":
                                existing_file_hash.update(chunk)
                                chunk = existing_file.read(4096)

                        existing_hash = existing_file_hash.hexdigest()
                        print(f"Source hash:   {source_hash}")
                        print(f"Existing hash: {existing_hash}")

                        if source_hash == existing_hash:
                            skip_response = {
                                "status": "skipped",
                                "filename": destination_file_path.name
                            }

                            skip_message = json.dumps(skip_response) + "\n"
                            skip_bytes = skip_message.encode('utf-8')
                            connection.sendall(skip_bytes)

                            connection.close()
                            continue
                        else:
                            destination_file_path = choose_available_path(destination_file_path)

                    else:
                        print("File sizes differ, we need a different destination name")
                        destination_file_path = choose_available_path(destination_file_path)
                else:
                    print(f'Destination name is available: {destination_file_path.name}')



                with destination_file_path.open("xb") as output:
                    ready_response = {
                        "status": "ready",
                        "filename": destination_file_path.name
                    }
                    
                    ready_messsage = json.dumps(ready_response) + "\n"
                    ready_bytes = ready_messsage.encode('utf-8')
                    connection.sendall(ready_bytes)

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

                        # Optional delay so each receiving step is visible.
                        time.sleep(0.01)

                received_hash = hashlib.sha256()

                with destination_file_path.open("rb") as saved_file:
                    chunk = saved_file.read(4096)

                    while chunk != b"":
                        received_hash.update(chunk)
                        chunk = saved_file.read(4096)

                actual_hash = received_hash.hexdigest()
                print(f'Saved file SHA-256: {actual_hash}')

                receipt = {
                    "status": "saved",
                    "filename": destination_file_path.name,
                    "sha256": actual_hash
                }
            case "list_received":
                destination_folder = Path(__file__).parent / "received"
                destination_folder.mkdir(exist_ok=True)

                filenames = []

                for item in destination_folder.iterdir():
                    if item.is_file():
                        filenames.append(item.name)

                receipt = {
                    "status": "ok",
                    "type": "list_received",
                    "files": filenames
                }
            case _:
                receipt = {
                    "status": "error",
                    "message": "Unknown request"
                }

        reply = json.dumps(receipt)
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
