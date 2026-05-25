---
name: codex-taskos-testing
description: Plan, implement, and verify serious functionality testing for Codex TaskOS projects with real schemas, realistic data, live or sandbox integrations, code coverage, and business-logic coverage. Use when a user asks for testing strategy, functional verification, acceptance tests, integration tests, coverage, live smoke checks, QA before marking a task done, or when tests must not rely on shallow in-memory mocks.
---

# Codex TaskOS Testing

Use this skill to make testing meaningful enough to trust a TaskOS task or release.

## Testing Stance

- Test the behavior the product actually needs, not just implementation details.
- Prefer real project schemas, repositories, service wiring, migrations, and configured integrations when those are part of the behavior.
- Do not replace persistence, provider APIs, auth, queues, webhooks, or business workflows with in-memory fakes when the task is to verify those surfaces.
- Use mocks only for pure unit logic, deterministic error branches, unavailable paid/external services, or explicitly isolated boundaries.
- If real verification is required but credentials, services, or data are missing, mark the task blocked instead of declaring success with fake tests.
- Keep test data safe: use dev/staging/sandbox systems, unique test identifiers, scoped fixtures, and cleanup for data created by the test.

## Discovery Before Testing

Inspect the repo before writing a plan:

- Read `AGENTS.md`, `tasks.json`, and the claimed task metadata when present.
- Read `docs/PRD.md`, `docs/architecture.md`, and `docs/roadmap.md` when tests touch user-facing behavior, data model, integrations, or architecture.
- Inspect test tooling from project config: `pyproject.toml`, package scripts, CI files, existing test helpers, fixtures, and coverage settings.
- Identify source-of-truth systems: database, migrations, APIs, queues, storage, external providers, and environment variables.

## Coverage Model

Build a small coverage matrix before broad test work:

- Feature or workflow under test.
- Business rules and invariants that must hold.
- Required data states, roles, permissions, and edge cases.
- Integration surfaces involved.
- Existing tests that already cover it.
- New tests needed.
- Verification commands and expected evidence.
- Gaps that must be blocked, deferred, or documented.

Cover both dimensions:

- Code coverage: run the project's coverage tool when available and report the measured result.
- Business-logic coverage: prove that critical user workflows, invariants, permissions, and failure states are exercised, even when line coverage looks good.

## Test Layers

Use the narrowest layer that still verifies the real risk:

- Unit tests for pure functions, validation helpers, parsers, deterministic state transitions, and business-rule calculations.
- Repository/service integration tests against the real schema or a migration-built test database for persistence, constraints, transactions, and query behavior.
- API acceptance tests through real app wiring for auth, request/response contracts, side effects, and error handling.
- Frontend component or browser tests for user-visible flows, forms, navigation, loading/error states, and responsive behavior.
- Live or sandbox smoke tests for provider APIs, webhooks, file/storage flows, LLM calls, and other external integrations when those integrations are the feature.
- Regression tests for previously fixed bugs, using the smallest realistic setup that would have caught the bug.

## Real Data Rules

- Prefer seeded dev/staging data that matches production shape over synthetic toy objects.
- If a test creates data, make it namespaced and identifiable, such as a unique company/user/task prefix.
- Assert persisted side effects by reading back from the real repository/API, not only from returned objects.
- Verify negative cases: forbidden roles, missing data, duplicate requests, invalid transitions, provider failures, and partial failures.
- Avoid destructive actions against shared or production data. If a live smoke requires mutation, use sandbox accounts or explicit disposable records.
- Never commit secrets. Document required `.env` variables without values.

## TaskOS Workflow

- For a claimed implementation task, add or update `test_steps` with the real verification commands/results.
- Use `python scripts/taskctl.py done <TASK_ID> --summary "..." --check "..."` only after the meaningful checks pass.
- Use `python scripts/taskctl.py block <TASK_ID> --reason "..." --check "..."` when real verification is impossible because of missing credentials, services, schema, or decisions.
- Do not mark integration, database, provider, or UI work done based only on in-memory tests unless the task explicitly scoped away those surfaces.

## Reporting

Report testing evidence in plain terms:

- Commands run and pass/fail results.
- Coverage numbers when measured.
- Business workflows covered.
- Real systems or fixtures used.
- Any mocked boundary and why it was acceptable.
- Remaining risk or blocked verification.

When proposing new tests, prefer a short ordered plan that starts with the highest-risk business behavior and ends with coverage/reporting checks.
