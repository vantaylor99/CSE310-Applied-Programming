import socket
import json
from pathlib import Path
import hashlib

HOST = "127.0.0.1"
PORT = 5001

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f'Connecting to {HOST}:{PORT}...')

client_socket.connect((HOST, PORT))
print("Sender's address:", client_socket.getsockname())
print("Receiver's address:", client_socket.getpeername())

print("Connected to the receiver.")

photo_path = Path(__file__).parent / "test-photo.jpg"
video_path = Path(__file__).parent / "test-video.mp4"

file_path = video_path

file_hash = hashlib.sha256()

request = {
    "type": "upload",
    "filename": file_path.name,
    "size": file_path.stat().st_size
}

message = json.dumps(request) + "\n"
message_bytes = message.encode("utf-8")
client_socket.sendall(message_bytes)

with file_path.open("rb") as source_file:
    chunk = source_file.read(4096)

    while chunk != b"":
        file_hash.update(chunk)
        client_socket.sendall(chunk)
        chunk = source_file.read(4096)

expected_hash = file_hash.hexdigest()
print(f'Source SHA-256: {expected_hash}')

print(f'Sent: {message}')

reply_bytes = b""

while True:
    chunk = client_socket.recv(1024)

    if chunk == b"":
        break

    reply_bytes += chunk

reply = reply_bytes.decode("utf-8")
receipt = json.loads(reply)

if receipt["sha256"] == expected_hash:
    print("Verified: the saved file matches the source.")
    print(f'Source hash: {expected_hash}')
    print(f'Saved hash:  {receipt["sha256"]}')
else:
    print("Verification failed: the hashes differ.")
    print(f'Source hash: {expected_hash}')
    print(f'Saved hash:  {receipt["sha256"]}')
    
client_socket.close()
