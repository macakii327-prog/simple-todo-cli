import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODO = ROOT / "todo.py"
DATA = ROOT / "tasks.json"


def run_todo(*args):
    return subprocess.run(
        [sys.executable, str(TODO), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


class TodoAddValidationTest(unittest.TestCase):
    def setUp(self):
        if DATA.exists():
            DATA.unlink()

    def tearDown(self):
        if DATA.exists():
            DATA.unlink()

    def test_add_rejects_empty_task_without_creating_file(self):
        result = run_todo("add", "")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Task description cannot be empty.", result.stdout)
        self.assertFalse(DATA.exists())

    def test_add_rejects_whitespace_only_task_without_changing_existing_tasks(self):
        DATA.write_text(json.dumps([{"description": "Keep me", "done": False}]))

        result = run_todo("add", "   ")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Task description cannot be empty.", result.stdout)
        self.assertEqual(
            json.loads(DATA.read_text()),
            [{"description": "Keep me", "done": False}],
        )

    def test_add_accepts_non_empty_task(self):
        result = run_todo("add", "Buy milk")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Added task: Buy milk", result.stdout)
        self.assertEqual(
            json.loads(DATA.read_text()),
            [{"description": "Buy milk", "done": False}],
        )


if __name__ == "__main__":
    unittest.main()
