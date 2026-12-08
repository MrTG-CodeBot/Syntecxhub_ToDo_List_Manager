"""JSON file persistence layer for the To-Do List Manager."""

from __future__ import annotations

import json
from pathlib import Path

from todo_logic import Task


class StorageError(Exception):
    """Raised when reading from or writing to the task storage file fails."""


def load_tasks(filepath: Path) -> list[Task]:
    """Load tasks from a JSON file.

    Returns an empty list if the file does not exist yet or is empty.
    Raises StorageError if the file cannot be read or contains invalid data.
    """
    if not filepath.exists():
        return []

    try:
        raw_content = filepath.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise StorageError(f"Failed to read tasks file '{filepath}': {exc}") from exc

    if not raw_content:
        return []

    try:
        payload = json.loads(raw_content)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"Tasks file '{filepath}' contains invalid JSON (line {exc.lineno}): {exc.msg}"
        ) from exc

    if not isinstance(payload, list):
        raise StorageError(
            f"Tasks file '{filepath}' has invalid format: expected a JSON array."
        )

    tasks: list[Task] = []
    for idx, item in enumerate(payload, start=1):
        try:
            tasks.append(Task.from_dict(item))
        except ValueError as exc:
            raise StorageError(
                f"Invalid task entry #{idx} in '{filepath}': {exc}"
            ) from exc
    return tasks


def save_tasks(filepath: Path, tasks: list[Task]) -> None:
    """Persist tasks to a JSON file using a temporary file for safe replacement."""
    serialized = json.dumps([task.to_dict() for task in tasks], indent=2)
    temp_path = filepath.with_suffix(f"{filepath.suffix}.tmp")

    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        temp_path.write_text(serialized + "\n", encoding="utf-8")
        temp_path.replace(filepath)
    except OSError as exc:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)
        raise StorageError(f"Failed to save tasks to '{filepath}': {exc}") from exc
