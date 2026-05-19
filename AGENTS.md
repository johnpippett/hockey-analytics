# AGENTS.md

## Repo Instructions

- Read before editing.
- Keep changes scoped.
- Do not print secrets.
- Do not commit, push, reset, release, or rewrite history unless explicitly asked.
- Update the repo wiki when decisions, architecture, setup, or workflow changes.

## Documentation

- Wiki root: `wiki/README.md`
- Decision log: `wiki/10-19 Conversations & Decisions/11 Key Decisions/`
- Session log index: `wiki/10-19 Conversations & Decisions/12 Session Logs/12.01 Session Log Index.md`

## Current Stack

- Python analytics project.
- Data lands in `data/raw/` first, then repeatable outputs in `data/processed/`.
- Notebooks are exploratory; reusable logic belongs in `src/hockey_analytics/`.
- Setup/test commands are TODO until dependencies and first scripts exist.

## Data and Legal Hygiene

- Do not commit raw NHL API responses, bulk derived datasets, logos, images, or other NHL-owned media.
- Keep fetch scripts rate-limited and cache-aware.
- Keep public findings framed as independent analysis, not official NHL statistics.
- Review `DATA.md` before adding data-source code or publishing results.
