import socket
import json
from pathlib import Path
import hashlib


# 1. Settings: choose the receiver, request, and file to upload.
HOST = "127.0.0.1"
PORT = 5001

# Choose what to send, 'list_received', 'ping' or 'upload' (so far)
# request_type = "list_received"  
# request_type = "ping"  
request_type = "upload"  



photo_path = Path(__file__).parent / "test-photo.jpg"
video_path = Path(__file__).parent / "test-video.mp4"
test_path =  Path(__file__).parent / "test-assets/source/identical.txt"
file_path = video_path
# file_path = photo_path
# file_path = test_path


# 2. Build the request dictionary. Nothing is sent in this section.
match request_type:
    case "ping":
        request = {
            "type": "ping"
        }
    case "upload":
        request = {
            "type": "upload",
            "filename": file_path.name,
            "size": file_path.stat().st_size
        }
    case "list_received":
        request = {
            "type": "list_received"
        }


# 3. Connect to the receiver.
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f'Connecting to {HOST}:{PORT}...')
client_socket.connect((HOST, PORT))
print("Sender's address:", client_socket.getsockname())
print("Receiver's address:", client_socket.getpeername())
print("Connected to the receiver.")


# 4. Send the JSON header. Every request uses this section.
message = json.dumps(request) + "\n"
message_bytes = message.encode("utf-8")
client_socket.sendall(message_bytes)


# 5. For uploads only: send file bytes and calculate the source hash.
if request_type == "upload":

    ready_bytes = b""
    while b"\n" not in ready_bytes:
        chunk = client_socket.recv(1024)
        if chunk == b"":
            raise ConnectionError("The connection ended ebfore the response finished.")
        else:
            ready_bytes += chunk
    ready_message, leftover_bytes = ready_bytes.split(b"\n", 1)
    ready_text = ready_message.decode('utf-8')
    ready_response = json.loads(ready_text)

    
    if ready_response["status"] == "hash_required":
        source_file_hash = hashlib.sha256()
        
        with file_path.open("rb") as source_file:
            chunk = source_file.read(4096)

            while chunk != b"":
                source_file_hash.update(chunk)
                chunk = source_file.read(4096)

        source_hash = source_file_hash.hexdigest()

        hash_response = {
            "sha256": source_hash
        }

        hash_message = json.dumps(hash_response) + "\n"
        hash_bytes = hash_message.encode('utf-8')
        client_socket.sendall(hash_bytes)

        ready_bytes = leftover_bytes

        while b"\n" not in ready_bytes:
            chunk = client_socket.recv(1024)

            if chunk == b"":
                raise ConnectionError("Receiver disconnected before sending its decision")

            ready_bytes += chunk

        ready_message, leftover_bytes = ready_bytes.split(b"\n", 1)
        ready_text = ready_message.decode('utf-8')
        ready_response = json.loads(ready_text)
        
    if ready_response["status"] == "skipped":
        print("Skipped: this file already exists with matching contents. (compared hashes)")
        client_socket.close()
        raise SystemExit
    if ready_response["status"] != "ready":
        raise RuntimeError("Ready status not received.")

    file_hash = hashlib.sha256()

    with file_path.open("rb") as source_file:
        chunk = source_file.read(4096)

        while chunk != b"":
            file_hash.update(chunk)
            client_socket.sendall(chunk)
            chunk = source_file.read(4096)

    expected_hash = file_hash.hexdigest()


# 6. Receive the complete reply. The receiver closes its connection when done.
if request_type == "upload":
    reply_bytes = leftover_bytes
else:
    reply_bytes = b""

while True:
    chunk = client_socket.recv(1024)

    if chunk == b"":
        break

    reply_bytes += chunk

reply = reply_bytes.decode("utf-8")
receipt = json.loads(reply)


# 7. Handle the reply. 
match request_type:
    case "ping":
        print(f'Receiver replied: {receipt["message"]}')

    case "upload":
        if receipt["sha256"] == expected_hash:
            print("Verified: the saved file matches the source.")
        else:
            print("Verification failed: the hashes differ.")
        print(f"Source hash: {expected_hash}")
        print(f'Saved hash:  {receipt["sha256"]}')

    case "list_received":
        print(f'Files in received folder:')
        for filename in receipt["files"]:
            print(f"   File: {filename}")

    case _:
        raise ValueError(f"Unknown request type: {request_type}")
        

# 8. Close the sender's socket. The script then finishes.
client_socket.close()
