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

    def test_complete_twice(self):
        app.add_task(self.data, "Завдання")
        app.complete_task(self.data, 1)
        app.complete_task(self.data, 1)
        self.assertEqual(app.format_tasks(self.data), "1. [x] Завдання")

    def test_delete_and_id(self):
        app.add_task(self.data, "Завдання")
        app.delete_task(self.data, 1)
        self.assertEqual(self.data["tasks"], [])
        self.assertEqual(app.add_task(self.data, "Нове")["id"], 2)

    def test_unknown_id(self):
        for operation in (app.complete_task, app.delete_task):
            with self.assertRaises(ValueError):
                operation(self.data, 42)
        self.assertEqual(self.data, {"next_id": 1, "tasks": []})

    def test_cli_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tasks.json"
            def run(*args):
                return subprocess.run([sys.executable, str(Path(app.__file__).resolve()), "--file", str(path), *args], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            self.assertEqual(run("add", "Лабораторна").returncode, 0)
            self.assertEqual(run("complete", "1").returncode, 0)
            self.assertIn("[x] Лабораторна", run("list").stdout)
            self.assertEqual(run("delete", "1").returncode, 0)
            self.assertIn("Список порожній", run("list").stdout)
            self.assertEqual(run("delete", "99").returncode, 1)


if __name__ == "__main__":
    unittest.main()
