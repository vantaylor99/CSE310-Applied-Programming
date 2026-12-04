# Overview

I built this project to learn how to use Python sockets to send files between programs. It has a sender (the client) and a receiver (the server).

The sender can check the connection, upload a file, or ask for a list of received files. The receiver saves copies in a `received` folder. The original files stay in place. Although I tested photos and videos, the code can transfer other file types too.

Eventually, I want to connect this with my scanner and analysis projects. My goal is to scan an SD card, make a CSV inventory, analyze the files, and copy them over a network. That connection between the projects is still planned work.

## How to Run

Use Python 3.10 or newer. No extra packages are needed.

1. Open two terminals in the repository's `modules/module-3` folder.
2. Start the receiver in the first terminal:

   ```sh
   python receiver.py
   ```

3. Open `sender.py` and choose a `request_type`:
   * `"ping"` checks the connection.
   * `"upload"` copies a file. Set `file_path` to the file you want to send.
   * `"list_received"` lists files in the receiver's folder.
4. Run the sender in the second terminal:

   ```sh
   python sender.py
   ```

5. Read the result in the sender's terminal. Run it again to make another request. Press Ctrl+C in the receiver's terminal to stop the server.

Both programs currently use `127.0.0.1`, which means they run on the same computer. To use two computers, change the receiver's `HOST` to its local network IP address and the sender's `HOST` to that same address. The receiver's firewall must also allow the connection.

If a filename already exists, the receiver checks its size and, when the sizes match, compares hashes. Identical files are skipped. Different files are saved with a numbered name so the existing file is preserved.

[Software Demo Video](https://youtu.be/3oAJDFM9sYo)

# Network Communication

This project uses a client/server setup. The sender makes a request, and the receiver handles it and sends back a response. The receiver handles one connection at a time.

The programs use TCP, and the receiver listens on port 5001. To change that port, update `PORT` in both files. The sender's own local port is chosen automatically.

Requests and replies use JSON, which stores information as named values. The JSON is converted to UTF-8 bytes before sending. Each request ends with a newline so the receiver knows where it ends.

For an upload, the sender first sends the filename and file size. Once the receiver says it is ready, the sender sends the file in small chunks. The file size tells the receiver how many bytes to expect.

After saving the file, the receiver replies with a SHA-256 hash, a fingerprint of the saved contents. The sender compares it with the original file's hash to check that the contents match. For the other requests, the sender displays the connection reply or the list of filenames. The receiver closes the connection after its final reply.

# Development Environment

I wrote the project in Python using VS Code. It uses these built-in Python modules:

* `socket` to connect the programs and send data.
* `json` to format requests and replies.
* `pathlib` to work with files and folders.
* `hashlib` to compare file contents using SHA-256 hashes.

# Useful Websites

* [Python Online Multiplayer Game Development — Tech With Tim / freeCodeCamp](https://www.youtube.com/watch?v=McoDjOCb2Zo) — creating clients and servers and sending messages.
* [Python Socket Course — ProgrammingKnowledge](https://www.youtube.com/watch?v=7pGuwV4rwH0) — socket basics and TCP clients and servers.
* [Sockets with Python 3 — sentdex](https://www.classcentral.com/course/youtube-sockets-with-python-3-45699) — receiving data across multiple reads.
* [Python Networking Course — MartinY Tech](https://www.youtube.com/watch?v=wlOpGx-FwJ8) — addresses, ports, sockets, and TCP versus UDP.
* [Single-File Transfer — Turtle Code](https://www.youtube.com/watch?v=wsS1tG8uwTk) — sending a file between programs.
* [Large-File Transfer — Turtle Code](https://www.youtube.com/watch?v=A3doU9CJZ1M) — transferring files in chunks.

# Future Work

* Connect the scanner, analysis, and networking projects so I can copy files from an SD card and keep their folder structure.
* Let users choose a file or folder without editing the code.
* Check numbered copies for matching contents too, so repeated uploads do not create extra copies of a previously renamed file.
* Split some of the code into smaller functions and files to make it easier to read.
