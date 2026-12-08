# Syntecxhub_ToDo_List_Manager

A clean, menu-driven command-line **To-Do List Manager** built in Python with JSON persistence, due date tracking, and tag filtering. Created for **Syntecxhub Internship Program — Task 1 (Project 3)**.

## Features

- **Add, View, Complete, and Delete Tasks** through an interactive CLI menu
- **JSON File Persistence** (`tasks.json`) with safe temporary-file replacement so tasks survive restarts
- **Due Dates & Overdue Detection** (`YYYY-MM-DD` validation and `[OVERDUE]` indicator)
- **Tag Support & Filtering** (comma-separated tags, case-insensitive tag filtering)
- **Separated Concerns**:
  - `todo_logic.py` — pure business logic and `Task` data model (no I/O)
  - `storage.py` — JSON file reading/writing and error handling (`StorageError`)
  - `cli.py` — interactive menu and console I/O
  - `main.py` — CLI entry point with optional `--file` argument
- **Zero External Dependencies** — uses only the Python standard library

## Project Structure

```text
Syntecxhub/
├── main.py              # Entry point
├── cli.py               # Menu-driven CLI interface
├── todo_logic.py        # Pure task logic & validation
├── storage.py           # JSON persistence layer
├── tests/
│   └── test_todo.py     # Unit tests (unittest)
├── .gitignore
└── README.md
```

## Getting Started

Requires **Python 3.10+**.

Run the application:

```bash
python main.py
```

Optionally specify a custom storage file:

```bash
python main.py --file my_tasks.json
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## GitHub Submission Note

Per Syntecxhub instructions, push this project to a GitHub repository named `Syntecxhub_ToDo_List_Manager`.
#
