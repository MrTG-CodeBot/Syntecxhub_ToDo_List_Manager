"""Unit tests for todo_logic and storage modules."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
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


class TestTodoLogic(unittest.TestCase):
    """Tests for pure task business logic."""

    def test_add_task_assigns_incremental_ids(self) -> None:
        tasks: list[Task] = []
        first = add_task(tasks, "Write report", due_date="2026-12-20", tags=["work", "urgent"])
        second = add_task(tasks, "Buy groceries")

        self.assertEqual(first.id, 1)
        self.assertEqual(second.id, 2)
        self.assertEqual(first.due_date, "2026-12-20")
        self.assertEqual(first.tags, ["work", "urgent"])
        self.assertFalse(first.completed)

    def test_add_task_rejects_empty_title(self) -> None:
        tasks: list[Task] = []
        with self.assertRaises(ValueError):
            add_task(tasks, "   ")

    def test_validate_due_date_rejects_invalid_format(self) -> None:
        self.assertEqual(validate_due_date("2026-12-15"), "2026-12-15")
        with self.assertRaises(ValueError):
            validate_due_date("15-12-2026")

    def test_parse_tags_normalizes_and_deduplicates(self) -> None:
        self.assertEqual(parse_tags(" Work, python, work , "), ["work", "python"])
        self.assertEqual(parse_tags("   "), [])

    def test_mark_task_done_and_missing_id(self) -> None:
        tasks: list[Task] = []
        add_task(tasks, "Complete Task 1")
        updated = mark_task_done(tasks, 1)
        self.assertTrue(updated.completed)

        with self.assertRaises(LookupError):
            mark_task_done(tasks, 99)

    def test_delete_task_removes_entry(self) -> None:
        tasks: list[Task] = []
        add_task(tasks, "Task A")
        add_task(tasks, "Task B")

        removed = delete_task(tasks, 1)
        self.assertEqual(removed.title, "Task A")
        self.assertEqual([t.id for t in tasks], [2])

        with self.assertRaises(LookupError):
            delete_task(tasks, 1)

    def test_filter_tasks_by_status_and_tag(self) -> None:
        tasks: list[Task] = []
        add_task(tasks, "Study Python", tags=["learning"])
        t2 = add_task(tasks, "Submit form", tags=["internship", "learning"])
        mark_task_done(tasks, t2.id)

        self.assertEqual(len(filter_tasks(tasks, completed=False)), 1)
        self.assertEqual(len(filter_tasks(tasks, completed=True)), 1)
        self.assertEqual(len(filter_tasks(tasks, tag="LEARNING")), 2)
        self.assertEqual(len(filter_tasks(tasks, completed=True, tag="internship")), 1)

    def test_is_overdue(self) -> None:
        today = date(2026, 12, 8)
        overdue_task = Task(id=1, title="Old task", due_date="2026-12-01")
        future_task = Task(id=2, title="Future task", due_date="2026-12-15")
        done_task = Task(id=3, title="Done task", completed=True, due_date="2026-12-01")

        self.assertTrue(is_overdue(overdue_task, today=today))
        self.assertFalse(is_overdue(future_task, today=today))
        self.assertFalse(is_overdue(done_task, today=today))


class TestStorage(unittest.TestCase):
    """Tests for JSON file persistence."""

    def test_load_missing_file_returns_empty_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "missing.json"
            self.assertEqual(load_tasks(missing_path), [])

    def test_save_and_load_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_path = Path(tmp_dir) / "tasks.json"
            tasks: list[Task] = []
            add_task(tasks, "Build CLI", due_date="2026-12-10", tags=["python"])
            mark_task_done(tasks, 1)

            save_tasks(data_path, tasks)
            reloaded = load_tasks(data_path)

            self.assertEqual(len(reloaded), 1)
            self.assertEqual(reloaded[0].title, "Build CLI")
            self.assertTrue(reloaded[0].completed)
            self.assertEqual(reloaded[0].due_date, "2026-12-10")
            self.assertEqual(reloaded[0].tags, ["python"])

    def test_load_corrupted_json_raises_storage_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_path = Path(tmp_dir) / "bad.json"
            bad_path.write_text("{not valid json", encoding="utf-8")

            with self.assertRaises(StorageError):
                load_tasks(bad_path)

    def test_load_non_list_json_raises_storage_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_path = Path(tmp_dir) / "object.json"
            bad_path.write_text('{"id": 1}', encoding="utf-8")

            with self.assertRaises(StorageError):
                load_tasks(bad_path)


if __name__ == "__main__":
    unittest.main()
