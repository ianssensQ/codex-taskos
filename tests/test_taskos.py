from __future__ import annotations

import json
import os
import subprocess
import sys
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
            self.assertTrue((root / "scripts" / "taskctl.py").exists())
            self.assertTrue((root / "docs" / "kanban.md").exists())
            self.assertTrue((root / "docs" / "task-board.html").exists())
            self.assertTrue((root / "docs" / "helpers" / "task-board.html").exists())
            self.assertIn(
                "helpers/task-board.html",
                (root / "docs" / "task-board.html").read_text(encoding="utf-8"),
            )
            self.assertIn("Codex TaskOS Loop", (root / "AGENTS.md").read_text(encoding="utf-8"))

    def test_taskctl_script_defaults_to_own_project_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            root = Path(tmp)
            result = main(["--root", str(root), "init", "--project-name", "Demo"])
            self.assertEqual(result, 0)

            env = os.environ.copy()
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
            completed = subprocess.run(
                [sys.executable, str(root / "scripts" / "taskctl.py"), "validate"],
                check=False,
                capture_output=True,
                cwd=other,
                env=env,
                text=True,
                timeout=10,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("tasks.json is valid", completed.stdout)

    def test_claim_uses_dependency_ready_priority_then_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_tasks(
                root,
                [
                    {
                        "id": "A",
                        "title": "A",
                        "status": "done",
                        "dependencies": [],
                        "priority": "P0",
                    },
                    {
                        "id": "B",
                        "title": "B",
                        "status": "pending",
                        "dependencies": ["A"],
                        "priority": "P1",
                    },
                    {
                        "id": "C",
                        "title": "C",
                        "status": "pending",
                        "dependencies": ["A"],
                        "priority": "P0",
                    },
                ],
            )

            result = main(["--root", str(root), "claim"])

            self.assertEqual(result, 0)
            data = json.loads((root / "tasks.json").read_text(encoding="utf-8"))
            statuses = {task["id"]: task["status"] for task in data["tasks"]}
            self.assertEqual(statuses["C"], "in_progress")
            self.assertEqual(statuses["B"], "pending")

    def test_claim_skips_existing_in_progress_and_logs_coordination_context(self) -> None:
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
                    },
                    {
                        "id": "B",
                        "title": "B",
                        "status": "pending",
                        "dependencies": [],
                        "priority": "P1",
                    },
                ],
            )

            result = main(["--root", str(root), "claim"])

            self.assertEqual(result, 0)
            data = json.loads((root / "tasks.json").read_text(encoding="utf-8"))
            statuses = {task["id"]: task["status"] for task in data["tasks"]}
            self.assertEqual(statuses["A"], "in_progress")
            self.assertEqual(statuses["B"], "in_progress")
            progress = (root / "progress.txt").read_text(encoding="utf-8")
            self.assertIn("already in progress: A - A", progress)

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
