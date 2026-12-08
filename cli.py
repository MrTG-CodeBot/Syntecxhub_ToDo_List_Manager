"""Menu-driven command-line interface for the To-Do List Manager.

All user prompts and console output live in this module, keeping
business logic (todo_logic.py) and persistence (storage.py) decoupled.
"""

from __future__ import annotations

from pathlib import Path

from storage import StorageError, load_tasks, save_tasks
from todo_logic import (
    Task,
    add_task,
    delete_task,
    filter_tasks,
    is_overdue,
    mark_task_done,
    parse_tags,
    validate_due_date,
)

MENU_TEXT = """
=== To-Do List Manager ===
1. View all tasks
2. View pending tasks
3. View completed tasks
4. Filter tasks by tag
5. Add a task
6. Mark task as done
7. Delete a task
8. Exit
""".strip()


def format_task_line(task: Task) -> str:
    """Format a single task as a readable CLI line."""
    checkbox = "[x]" if task.completed else "[ ]"
    parts = [f"{task.id:>3}. {checkbox} {task.title}"]
    if task.due_date:
        overdue_tag = " [OVERDUE]" if is_overdue(task) else ""
        parts.append(f"(due: {task.due_date}{overdue_tag})")
    if task.tags:
        tag_list = ", ".join(f"#{tag}" for tag in task.tags)
        parts.append(f"[{tag_list}]")
    return " ".join(parts)


def display_tasks(tasks: list[Task], heading: str) -> None:
    """Print a formatted list of tasks or a friendly empty-state message."""
    print(f"\n--- {heading} ({len(tasks)}) ---")
    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print(format_task_line(task))


def prompt_task_id(action_label: str) -> int | None:
    """Prompt the user for a valid integer task ID."""
    raw = input(f"Enter task ID to {action_label}: ").strip()
    if not raw:
        print("Cancelled: no task ID entered.")
        return None
    try:
        task_id = int(raw)
    except ValueError:
        print(f"Invalid ID '{raw}'. Please enter a numeric task ID.")
        return None
    if task_id <= 0:
        print("Task ID must be a positive number.")
        return None
    return task_id


def prompt_due_date() -> str | None:
    """Prompt for an optional due date in YYYY-MM-DD format."""
    while True:
        raw = input("Due date (YYYY-MM-DD, leave blank for none): ").strip()
        if not raw:
            return None
        try:
            return validate_due_date(raw)
        except ValueError as exc:
            print(f"Error: {exc}")


def handle_add_task(tasks: list[Task], filepath: Path) -> None:
    """Prompt for task details, add the task, and persist changes."""
    title = input("Task title: ").strip()
    if not title:
        print("Error: Task title cannot be empty.")
        return

    due_date = prompt_due_date()
    raw_tags = input("Tags (comma-separated, leave blank for none): ")
    tags = parse_tags(raw_tags)

    task = add_task(tasks, title=title, due_date=due_date, tags=tags)
    save_tasks(filepath, tasks)
    print(f"Added task #{task.id}: '{task.title}'.")


def handle_mark_done(tasks: list[Task], filepath: Path) -> None:
    """Prompt for a task ID, mark it completed, and persist changes."""
    if not tasks:
        print("No tasks available.")
        return
    task_id = prompt_task_id("mark as done")
    if task_id is None:
        return
    try:
        task = mark_task_done(tasks, task_id)
    except LookupError as exc:
        print(f"Error: {exc}")
        return
    save_tasks(filepath, tasks)
    print(f"Marked task #{task.id} ('{task.title}') as done.")


def handle_delete_task(tasks: list[Task], filepath: Path) -> None:
    """Prompt for a task ID, confirm deletion, and persist changes."""
    if not tasks:
        print("No tasks available.")
        return
    task_id = prompt_task_id("delete")
    if task_id is None:
        return

    confirm = input(f"Delete task #{task_id}? (y/N): ").strip().lower()
    if confirm not in {"y", "yes"}:
        print("Deletion cancelled.")
        return

    try:
        removed = delete_task(tasks, task_id)
    except LookupError as exc:
        print(f"Error: {exc}")
        return
    save_tasks(filepath, tasks)
    print(f"Deleted task #{removed.id}: '{removed.title}'.")


def handle_filter_by_tag(tasks: list[Task]) -> None:
    """Prompt for a tag and display matching tasks."""
    tag = input("Enter tag to filter by (without #): ").strip()
    if not tag:
        print("No tag entered.")
        return
    matched = filter_tasks(tasks, tag=tag)
    display_tasks(matched, f"Tasks tagged #{tag.lower()}")


def dispatch_choice(choice: str, tasks: list[Task], filepath: Path) -> bool:
    """Execute the selected menu action. Returns False to exit the loop."""
    if choice == "1":
        display_tasks(tasks, "All Tasks")
    elif choice == "2":
        display_tasks(filter_tasks(tasks, completed=False), "Pending Tasks")
    elif choice == "3":
        display_tasks(filter_tasks(tasks, completed=True), "Completed Tasks")
    elif choice == "4":
        handle_filter_by_tag(tasks)
    elif choice == "5":
        handle_add_task(tasks, filepath)
    elif choice == "6":
        handle_mark_done(tasks, filepath)
    elif choice == "7":
        handle_delete_task(tasks, filepath)
    elif choice == "8":
        print("Goodbye!")
        return False
    else:
        print("Invalid choice. Please select an option from 1 to 8.")
    return True


def run_cli(filepath: Path) -> int:
    """Run the interactive To-Do List Manager CLI loop."""
    try:
        tasks = load_tasks(filepath)
    except StorageError as exc:
        print(f"Storage error: {exc}")
        return 1

    print(f"Loaded {len(tasks)} task(s) from '{filepath.name}'.")
    running = True
    while running:
        print(f"\n{MENU_TEXT}")
        try:
            choice = input("Choose an option (1-8): ").strip()
            running = dispatch_choice(choice, tasks, filepath)
        except StorageError as exc:
            print(f"Storage error: {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting To-Do List Manager. Goodbye!")
            break
    return 0
