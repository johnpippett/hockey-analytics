# AGENTS.md

## Operating Manual

This repo is agent-forward and harness-agnostic. Any agent should be able to
open the repo, read these instructions, and continue work without private chat
context.

Codex Desktop remains standalone. Do not route Codex through `agentctl`,
`~/.config/agents`, agent wrappers, agent MCP profiles, or generated system
prompts unless the user explicitly asks for that integration.

## Read Order

1. `AGENTS.md`
2. `docs/PROJECT_CHARTER.md`
3. `docs/MVP_PLAN.md`
4. `docs/DATA_POLICY.md`
5. `docs/AGENT_WORKFLOW.md`
6. Relevant templates under `docs/templates/`
7. Recent local notes under `wiki/_local/` when present

## Hard Rules

- Read before editing.
- Keep changes scoped.
- Prefer one boring path over two clever paths.
- Do not print secrets.
- Do not commit, push, reset, release, or rewrite history unless explicitly asked.
- Ask before machine-level changes, destructive git, backup deletion, or credential handling.
- Do not add broad frameworks, plugin systems, master scores, or multi-dashboard product structure without an approved plan.

## Project Shape

- Fun hockey insight toy first, general analytics platform never by default.
- Primary user: John and hockey fans.
- First target: Colorado Avalanche, current season plus playoffs.
- First product: one clean, mobile-friendly team-detail dashboard with surprising evidence-backed insight cards.
- Data lands in `data/raw/` first and repeatable outputs in `data/processed/`; both are ignored except README files.
- Reusable Python belongs in `src/hockey_analytics/`.
- Exploratory notebooks belong in `notebooks/`, but reusable logic must move into `src/hockey_analytics/`.

## Feature Workflow

- Every feature starts with a short plan based on `docs/templates/FEATURE_PLAN.md`.
- Every new data source starts with `docs/templates/DATA_SOURCE_CONTRACT.md`.
- Every new insight starts with `docs/templates/INSIGHT_CONTRACT.md`.
- Every behavior change should have tests written from intended behavior before implementation when practical.
- Use `docs/templates/TEST_CONTRACT.md` for non-trivial testing expectations.
- Update docs before or with code when behavior, architecture, setup, or workflow changes.

## Insight Rules

- Optimize for surprising, explainable hockey findings, not generic stats already available on NHL Edge or MoneyPuck.
- No master score in the MVP.
- Ranks and percentiles are allowed when they make an insight easier to understand.
- Each insight should have evidence: source tables, metric outputs, or chart/table backing.
- Hide weak or uninteresting generated findings rather than forcing filler.
- Keep public findings framed as independent analysis, not official NHL statistics.

## LLM Rules

- The app must work without an LLM key.
- LLM features are post-MVP.
- LLM output may summarize, explain, or query approved views; it must not invent truth.
- LLM-generated claims must cite metrics/tables when LLM support exists.
- API keys stay local through environment variables or ignored local config only.

## Data and Legal Hygiene

- Review `DATA.md` before adding data-source code or publishing results.
- Do not commit raw NHL API responses, bulk derived datasets, logos, images, broadcasts, player photos, or other NHL-owned media.
- Keep fetch scripts rate-limited and cache-aware.
- Default local storage target: stay under 1GB unless the user approves expansion.
- Salary/value analysis is allowed later, but MVP should use an optional user-provided salary CSV until a clean source is approved.

## Documentation

- Public stable docs: `docs/`
- Public wiki index: `wiki/README.md`
- Local ignored notes: `wiki/_local/`
- Decision log: `wiki/10-19 Conversations & Decisions/11 Key Decisions/`
- Session log index: `wiki/10-19 Conversations & Decisions/12 Session Logs/12.01 Session Log Index.md`

Use public docs for stable rules and local notes for messy working context.
