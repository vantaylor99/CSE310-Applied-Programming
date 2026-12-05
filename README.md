# Overview

This repository contains three projects I built to learn TypeScript, Python data analysis, and networking. They focus on understanding and copying files, such as photos and videos from an SD card.

The directory scanner creates a file inventory, and the analysis program uses that inventory to make reports and charts. The networking program can copy individual files between a sender and receiver. Connecting all three into one workflow is planned future work.

# Projects and Demos

| Project | What it does | Documentation | Demo |
| --- | --- | --- | --- |
| Module 1: TypeScript directory scanner | Scans a directory, displays a file tree, and creates a CSV inventory. | [Module 1 README](modules/module-1/README.md) | [Watch demo](https://youtu.be/NJKPVep2HB0) |
| Module 2: Python inventory analysis | Reads the CSV inventory and creates reports and charts showing file sizes and storage use. | [Module 2 README](modules/module-2/README.md) | [Watch demo](https://youtu.be/dUJtQfjngs8) |
| Module 3: Python networking | Uses TCP to copy files, check their contents with hashes, skip identical files, and rename conflicting files. | [Module 3 README](modules/module-3/README.md) | [Watch demo](https://youtu.be/3oAJDFM9sYo) |

Each project's README includes its setup instructions, learning resources, and future improvements.

# Development Environment

* TypeScript and Node.js for the directory scanner.
* Python, Pandas, and Matplotlib for inventory analysis.
* Python's built-in networking and file-handling modules for file transfers.
* VS Code for development.

# Repository Layout

* `modules/module-1/` contains the TypeScript scanner, with source code in `src/`.
* `modules/module-2/` contains the Python analysis program and sample reports.
* `modules/module-3/` contains the sender, receiver, and networking test files.
* The root contains shared TypeScript configuration and the original `hello-world.py` project.

# Future Work

Connect the projects so a user can scan an SD card, analyze its inventory, and copy its files over a network while keeping the folder structure.

See the [integration plan](docs/integration-plan.md) for design decisions and implementation milestones.
