from __future__ import annotations

from pathlib import Path

from .config import TaskosConfig


START = "<!-- TASKOS:START -->"
END = "<!-- TASKOS:END -->"


def render_agents_block(config: TaskosConfig) -> str:
    docs = "\n".join(f"- `{path}`" for path in config.canonical_docs)
    docs_section = (
        "\nCanonical docs to read when relevant:\n\n" + docs + "\n" if config.canonical_docs else ""
    )
    return f"""{START}
## Codex TaskOS Loop

When this project uses the TaskOS implementation loop:

- Treat `{config.tasks_file}` as the source of truth for task status and dependencies.
- Run `{config.command_name} claim` before implementation changes.
- Implement exactly one claimed task.
- Use `{config.command_name} done <TASK_ID> --summary "..." --check "..."` after completion.
- Use `{config.command_name} block <TASK_ID> --reason "..."` when credentials, services, or decisions are missing.
- Use `{config.command_name} release <TASK_ID> --reason "..."` if abandoning a claim.
- Do not manually edit generated views such as `{config.generated_kanban}` or `{config.generated_dashboard}`.
- Run relevant checks before marking a task done.
{docs_section}{END}
"""


def ensure_agents_block(root: Path, config: TaskosConfig) -> bool:
    path = root / "AGENTS.md"
    block = render_agents_block(config)
    if path.exists():
        existing = path.read_text(encoding="utf-8")
    else:
        existing = "# AGENTS.md\n\n"

    if START in existing and END in existing:
        before, rest = existing.split(START, 1)
        _, after = rest.split(END, 1)
        updated = before.rstrip() + "\n\n" + block.rstrip() + "\n" + after.lstrip()
    else:
        updated = existing.rstrip() + "\n\n" + block

    if existing == updated:
        return False
    path.write_text(updated, encoding="utf-8", newline="\n")
    return True
