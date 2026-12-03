import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import app


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.data = {"next_id": 1, "tasks": []}

    def test_add_and_list(self):
        self.assertEqual(app.format_tasks(self.data), "Список порожній.")
        self.assertEqual(app.add_task(self.data, " Лабораторна "), {"id": 1, "title": "Лабораторна", "done": False})
        self.assertEqual(app.format_tasks(self.data), "1. [ ] Лабораторна")

    def test_invalid_title(self):
        for title in (" ", "x" * 121):
            with self.assertRaises(ValueError):
                app.add_task(self.data, title)
        self.assertEqual(self.data, {"next_id": 1, "tasks": []})

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.json"
            self.assertEqual(app.load(path), self.data)
            app.add_task(self.data, "Завдання")
            app.save(path, self.data)
            self.assertEqual(app.load(path), self.data)

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.json"
            path.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError):
                app.load(path)
            self.assertEqual(path.read_text(encoding="utf-8"), "{broken")


if __name__ == "__main__":
    unittest.main()
