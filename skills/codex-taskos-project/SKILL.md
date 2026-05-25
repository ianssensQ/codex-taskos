---
name: codex-taskos-project
description: Bootstrap or update a project to use Codex TaskOS with product discovery, technical discovery, canonical planning docs, dependency-aware tasks.json, generated kanban/dashboard views, scripts/taskctl.py, and a direct one-task Codex implementation loop. Use when a user asks to set up TaskOS, create the first dashboard, fill PRD/architecture/roadmap/task docs, convert a repo into a Codex task queue, clarify product and technical scope before implementation, or plan implementation work before running Codex agents.
---

# Codex TaskOS Project

Use this skill to turn a repository into a TaskOS-managed implementation project.

## Workflow

1. Inspect the target repo first:
   - Read `AGENTS.md` if present.
   - Check for `docs/PRD.md`, `docs/architecture.md`, `docs/roadmap.md`, `tasks.json`, `taskos.toml`, and `scripts/taskctl.py`.
   - Preserve existing project-specific rules and user edits.

2. Run a planning pass before writing tasks when product or technical inputs are missing:
   - Separate product questions from technical questions.
   - Ask only questions whose answers materially change the docs, architecture, task graph, or MVP boundary.
   - If the user cannot answer yet, write explicit assumptions and open questions in the relevant doc instead of inventing certainty.
   - Do not generate final `tasks.json` until the product brief and technical brief are coherent enough to define verifiable work.

3. Produce or update the canonical docs:
   - Use the product brief to create or update `docs/PRD.md`.
   - Use the technical brief to create or update `docs/architecture.md`.
   - Use both briefs to create or update `docs/roadmap.md`.
   - Keep docs concise, decision-oriented, and specific enough for another Codex chat to implement from them.

4. Initialize TaskOS:
   - Prefer `taskos init --project-name "<Project Name>"` when the package is installed.
   - If running from the TaskOS repository during development, use `python -m taskos init --root <target> --project-name "<Project Name>"`.
   - Keep `scripts/taskctl.py` as the project-local command Codex agents can run.

5. Create the task queue:
   - Put real implementation tasks in `tasks.json`; do not use mock tasks as final output.
   - Use `pending`, `in_progress`, `blocked`, or `done` only; `ready` is derived.
   - Give each task a stable `id`, `title`, `priority`, `category`, `dependencies`, `scope`, `acceptance_criteria`, and `test_steps`.
   - Keep tasks small enough for one Codex chat to implement and verify.
   - Encode dependencies explicitly so `taskctl.py claim` can choose the next dependency-ready task.

6. Generate and verify views:
   - Run `python scripts/taskctl.py validate`.
   - Run `python scripts/taskctl.py sync`.
   - Confirm `docs/kanban.md`, the helper dashboard, and the dashboard entrypoint were generated.
   - Mention the dashboard HTML path the user can open locally.

7. Update project instructions:
   - Ensure `AGENTS.md` says `tasks.json` is the status source of truth.
   - Tell agents to claim exactly one task with `python scripts/taskctl.py claim`.
   - Tell agents not to edit generated kanban/dashboard files manually.
   - Tell agents not to commit unless the user explicitly asks.

## Product Discovery

Capture enough product context to make the PRD and roadmap useful:

- Product goal: what outcome the product must create and why it matters now.
- Target users: primary user, secondary users, buyer/operator roles, and their current workflow.
- Core jobs: the user jobs or business process the MVP must support.
- MVP boundary: what is explicitly in scope, out of scope, and deferred.
- Success criteria: user-visible behavior, measurable outcomes, and acceptance signals.
- Data and content: domain entities, user-owned data, external data, privacy or retention expectations.
- Experience constraints: required screens, channels, tone, permissions, onboarding, notifications, and failure states.
- Operational constraints: launch context, manual processes that may remain manual, support needs, and non-goals.

Ask product clarification questions before planning tasks when missing answers would change:

- the MVP scope or first vertical slice;
- the main data model or user roles;
- the acceptance criteria for core workflows;
- whether a task is product work, setup work, or a deferred enhancement.

## Technical Discovery

Capture enough implementation context to make architecture and tasks executable:

- Existing stack: frontend, backend, database, hosting, package managers, test tools, and local server rules.
- Repo shape: important modules, generated files, existing docs, code ownership boundaries, and AGENTS rules.
- Integrations: APIs, auth providers, webhooks, LLM/provider dependencies, rate limits, and required credentials.
- Data architecture: schemas, migrations, seed data, storage, indexing, background jobs, and source-of-truth systems.
- Runtime architecture: services, queues, workers, event flow, caching, retries, observability, and failure handling.
- Security and secrets: `.env` requirements, secret boundaries, permission model, and risky external actions.
- Verification: unit, integration, e2e, browser QA, live smoke checks, and what cannot be faked.
- Deployment assumptions: environments, build commands, health checks, rollback expectations, and platform limits.

Ask technical clarification questions before planning tasks when missing answers would change:

- the architecture doc or service boundaries;
- whether real integrations can be tested or must be blocked;
- dependency order between schema, backend, frontend, and verification tasks;
- the commands needed in each task's `test_steps`.

## Planning Output Rules

- Write assumptions plainly in docs when continuing without an answer.
- Keep open questions grouped separately from decisions.
- Make `docs/roadmap.md` connect product milestones to technical enabling work.
- Make `tasks.json` depend on decisions in `docs/PRD.md`, `docs/architecture.md`, and `docs/roadmap.md`.
- Avoid tasks that say only "research", "polish", "improve", or "set up" without acceptance criteria.
- Prefer tasks that produce a user-visible behavior, a real integration, a schema-backed capability, or a verified platform capability.

## First Task Breakdown Guidance

- Start with documentation/setup tasks only when they unblock implementation.
- Prefer vertical slices over broad infrastructure chores.
- Mark tasks that need credentials or external services with concrete acceptance and test steps.
- Keep generated views out of the source-of-truth discussion; they are regenerated from `tasks.json`.
- If multiple agents may work in parallel, rely on `claim`, `done`, `block`, and `release` instead of manual status edits.

## Done Criteria

A bootstrap is complete when:

- Canonical docs exist or known gaps are explicitly listed.
- Product assumptions, technical assumptions, and open questions are visible in the docs.
- `tasks.json` validates and has at least one dependency-ready pending task unless the project is intentionally complete or blocked.
- `python scripts/taskctl.py sync` refreshes generated views.
- The user knows the next command to continue implementation, usually `python scripts/taskctl.py claim`.
