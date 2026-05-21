from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from taskos.cli import main


def write_tasks(root: Path, tasks: list[dict[str, object]]) -> None:
    (root / "tasks.json").write_text(
        json.dumps({"project": {"name": "Test Project"}, "tasks": tasks}, indent=2),
        encoding="utf-8",
    )
    (root / "taskos.toml").write_text(
        "\n".join(
            [
                'project_name = "Test Project"',
                'tasks_file = "tasks.json"',
                'progress_file = "progress.txt"',
                'lock_file = ".taskos.lock"',
                'generated_kanban = "docs/kanban.md"',
                'generated_dashboard = "docs/task-board.html"',
                'canonical_docs = []',
                'priority_order = ["P0", "P1", "P2"]',
                'command_name = "taskos"',
                "",
            ]
        ),
        encoding="utf-8",
    )


class TaskosCliTests(unittest.TestCase):
    def test_init_creates_project_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = main(["--root", str(root), "init", "--project-name", "Demo"])
            self.assertEqual(result, 0)
            self.assertTrue((root / "taskos.toml").exists())
            self.assertTrue((root / "tasks.json").exists())
            self.assertTrue((root / "progress.txt").exists())
            self.assertTrue((root / "docs" / "kanban.md").exists())
            self.assertTrue((root / "docs" / "task-board.html").exists())
            self.assertIn("Codex TaskOS Loop", (root / "AGENTS.md").read_text(encoding="utf-8"))

    def test_claim_uses_dependency_ready_priority_then_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tasks(
                root,
                [
                    {"id": "A", "title": "A", "status": "done", "dependencies": [], "priority": "P0"},
                    {"id": "B", "title": "B", "status": "pending", "dependencies": ["A"], "priority": "P1"},
                    {"id": "C", "title": "C", "status": "pending", "dependencies": ["A"], "priority": "P0"},
                ],
            )

            result = main(["--root", str(root), "claim"])

            self.assertEqual(result, 0)
            data = json.loads((root / "tasks.json").read_text(encoding="utf-8"))
            statuses = {task["id"]: task["status"] for task in data["tasks"]}
            self.assertEqual(statuses["C"], "in_progress")
            self.assertEqual(statuses["B"], "pending")

    def test_done_updates_task_and_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tasks(
                root,
                [
                    {
                        "id": "A",
                        "title": "A",
                        "status": "in_progress",
                        "dependencies": [],
                        "priority": "P0",
                    }
                ],
            )

            result = main(
                [
                    "--root",
                    str(root),
                    "done",
                    "A",
                    "--summary",
                    "Finished",
                    "--check",
                    "python -m unittest",
                ]
            )

            self.assertEqual(result, 0)
            data = json.loads((root / "tasks.json").read_text(encoding="utf-8"))
            self.assertEqual(data["tasks"][0]["status"], "done")
            self.assertIn("python -m unittest", data["tasks"][0]["test_steps"])
            self.assertIn("A Done", (root / "progress.txt").read_text(encoding="utf-8"))

    def test_validate_rejects_unknown_dependency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tasks(
                root,
                [
                    {"id": "A", "title": "A", "status": "pending", "dependencies": ["MISSING"]}
                ],
            )

            result = main(["--root", str(root), "validate"])

            self.assertEqual(result, 2)


if __name__ == "__main__":
    unittest.main()
