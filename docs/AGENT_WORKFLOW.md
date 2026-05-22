# Agent Workflow

## Start Here

1. Read `AGENTS.md`.
2. Read `docs/PROJECT_CHARTER.md`.
3. Read `docs/MVP_PLAN.md`.
4. Read `docs/DATA_POLICY.md`.
5. Check `git status --short --ignored`.
6. Check recent local notes under `wiki/_local/` if present.

## Feature Process

Before code:

1. Create a feature plan from `docs/templates/FEATURE_PLAN.md`.
2. If the feature adds a data source, create a data-source contract.
3. If the feature adds an insight, create an insight contract.
4. If behavior changes, define tests from intended behavior before implementation when practical.

During code:

1. Keep data fetching, transforms, metrics, API, and UI separate.
2. Do not let UI code become the source of metric truth.
3. Do not let LLM output become the source of metric truth.
4. Keep storage local and ignored unless explicitly approved.

Before done:

1. Run relevant tests/checks.
2. Verify no raw data, secrets, or NHL media are staged.
3. Update public docs for stable changes.
4. Update `wiki/_local/` for session notes.
5. Report changed files, verification, and any remaining risk.

## Documentation Split

Public docs:

- Stable rules.
- Setup.
- Architecture.
- Data policies.
- Reusable templates.
- Approved insight/data-source contracts.

Local ignored notes:

- Messy reasoning.
- Session summaries.
- User preferences not ready for public docs.
- Temporary research notes.

## Agent Behavior

- Be conservative with abstractions.
- Prefer small files and clear boundaries.
- Prefer explicit contracts over hidden conventions.
- Ask before legal-risky data changes, credential handling, destructive git, commits, pushes, or releases.
- Keep the project useful for a hockey fan first.
