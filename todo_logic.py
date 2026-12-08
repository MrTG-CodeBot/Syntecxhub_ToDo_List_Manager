"""Pure business logic for the To-Do List Manager.

Contains data models, validation helpers, and task manipulation functions
without any console or file I/O side effects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Iterable


@dataclass
class Task:
    """Represents a single to-do item."""

    id: int
    title: str
    completed: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    due_date: str | None = None
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Serialize the task to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at,
            "due_date": self.due_date,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict) -> Task:
        """Deserialize a task from a dictionary, validating required fields."""
        if not isinstance(data, dict):
            raise ValueError("Task record must be a dictionary.")
        if "id" not in data or "title" not in data:
            raise ValueError("Task record is missing required 'id' or 'title' field.")

        task_id = int(data["id"])
        title = str(data["title"]).strip()
        if not title:
            raise ValueError(f"Task {task_id} has an empty title.")

        raw_tags = data.get("tags") or []
        tags = [str(tag).strip() for tag in raw_tags if str(tag).strip()]

        due_date = data.get("due_date")
        if due_date is not None:
            due_date = validate_due_date(str(due_date))

        return cls(
            id=task_id,
            title=title,
            completed=bool(data.get("completed", False)),
            created_at=str(data.get("created_at") or datetime.now().isoformat(timespec="seconds")),
            due_date=due_date,
            tags=tags,
        )


def validate_due_date(date_text: str) -> str:
    """Validate a YYYY-MM-DD date string and return it normalized."""
    cleaned = date_text.strip()
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(
            f"Invalid due date '{date_text}'. Expected format: YYYY-MM-DD."
        ) from exc
    return parsed.isoformat()


def parse_tags(raw_tags: str) -> list[str]:
    """Parse a comma-separated string into unique, normalized lowercase tags."""
    if not raw_tags.strip():
        return []
    seen: set[str] = set()
    result: list[str] = []
    for part in raw_tags.split(","):
        tag = part.strip().lower()
        if tag and tag not in seen:
            seen.add(tag)
            result.append(tag)
    return result


def next_task_id(tasks: Iterable[Task]) -> int:
    """Return the next available positive integer task ID."""
    existing_ids = [task.id for task in tasks]
    return max(existing_ids, default=0) + 1


def add_task(
    tasks: list[Task],
    title: str,
    due_date: str | None = None,
    tags: list[str] | None = None,
) -> Task:
    """Create and append a new task to the task list."""
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Task title cannot be empty.")

    normalized_due = validate_due_date(due_date) if due_date and due_date.strip() else None
    normalized_tags = [t.strip().lower() for t in (tags or []) if t.strip()]

    new_task = Task(
        id=next_task_id(tasks),
        title=cleaned_title,
        due_date=normalized_due,
        tags=list(dict.fromkeys(normalized_tags)),
    )
    tasks.append(new_task)
    return new_task


def get_task_by_id(tasks: Iterable[Task], task_id: int) -> Task | None:
    """Find and return a task by its ID, or None if not found."""
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def filter_tasks(
    tasks: Iterable[Task],
    completed: bool | None = None,
    tag: str | None = None,
) -> list[Task]:
    """Return tasks filtered by completion status and/or tag."""
    normalized_tag = tag.strip().lower() if tag else None
    results: list[Task] = []
    for task in tasks:
        if completed is not None and task.completed != completed:
            continue
        if normalized_tag and normalized_tag not in task.tags:
            continue
        results.append(task)
    return results


def mark_task_done(tasks: list[Task], task_id: int) -> Task:
    """Mark the task with the given ID as completed."""
    task = get_task_by_id(tasks, task_id)
    if task is None:
        raise LookupError(f"Task with ID {task_id} was not found.")
    task.completed = True
    return task


def delete_task(tasks: list[Task], task_id: int) -> Task:
    """Remove and return the task with the given ID."""
    for index, task in enumerate(tasks):
        if task.id == task_id:
            return tasks.pop(index)
    raise LookupError(f"Task with ID {task_id} was not found.")


def is_overdue(task: Task, today: date | None = None) -> bool:
    """Return True if an incomplete task has a due date earlier than today."""
    if task.completed or not task.due_date:
        return False
    reference = today or date.today()
    return date.fromisoformat(task.due_date) < reference
