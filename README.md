# Codex TaskOS

Portable task loop manager for Codex-driven implementation work.

Codex TaskOS turns a plain `tasks.json` file into a repeatable project workflow:

1. keep `tasks.json` as the source of truth;
2. atomically claim one dependency-ready task;
3. implement exactly that task;
4. mark it done, blocked, or released;
5. regenerate a Markdown kanban and a local HTML dashboard.

It is intentionally small: no server, no database, no vendor lock-in.

## Install For Development

```powershell
python -m pip install -e .
```

After installation, the CLI is available as:

```powershell
taskos --help
```

You can also run it directly from the repo:

```powershell
python -m taskos --help
```

## Add To A Project

From any project root:

```powershell
taskos init
```

This creates or updates:

- `taskos.toml`
- `tasks.json`
- `progress.txt`
- `docs/kanban.md`
- `docs/task-board.html`
- a guarded Codex TaskOS block in `AGENTS.md`

Existing task and progress files are not overwritten unless you pass `--force`.

## Daily Loop

```powershell
taskos ready
taskos claim
taskos done TASK-001 --summary "Implemented the task." --check "python -m unittest"
taskos block TASK-002 --reason "Missing API credentials."
taskos release TASK-003 --reason "Handing back to the queue."
taskos sync
taskos doctor
```

The next task is selected from `pending` tasks whose dependencies are all `done`.
Selection uses priority first, then original order in `tasks.json`.

## Configure

`taskos.toml` keeps project-specific paths and labels:

```toml
project_name = "My Project"
tasks_file = "tasks.json"
progress_file = "progress.txt"
lock_file = ".taskos.lock"
generated_kanban = "docs/kanban.md"
generated_dashboard = "docs/task-board.html"
canonical_docs = ["docs/PRD.md", "docs/architecture.md", "docs/roadmap.md"]
priority_order = ["P0", "P1", "P2", "P3"]
command_name = "taskos"
```

## Task Shape

`tasks.json` can be either a plain array or an object with a `tasks` array.

```json
{
  "project": {
    "name": "My Project"
  },
  "tasks": [
    {
      "id": "TASK-001",
      "title": "Create the first slice",
      "description": "Small, verifiable implementation step.",
      "status": "pending",
      "priority": "P0",
      "category": "setup",
      "dependencies": [],
      "scope": [],
      "acceptance_criteria": [],
      "test_steps": [],
      "notes": ""
    }
  ]
}
```

Persisted statuses are:

- `pending`
- `in_progress`
- `blocked`
- `done`

`ready` is derived at runtime and is not stored.

## Why This Exists

Codex is strongest when the work unit is explicit, dependency-aware, and
verifiable. This package gives any repo the same lightweight loop without
copying a project-specific `taskctl.py` around.
