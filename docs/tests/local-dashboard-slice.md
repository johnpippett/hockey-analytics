# Test Contract

## Behavior Under Test

The local dashboard slice produces evidence-backed cards and a mobile-friendly
HTML output without network access.

## Pre-Implementation Test

- `tests/test_insights.py` checks card titles and evidence strings.
- `tests/test_dashboard.py` checks rendered HTML and output writing.
- `tests/test_nhl_api.py` checks season derivation and schedule normalization.

## Fixtures

- `src/hockey_analytics/demo_data.py` contains a small synthetic game list for
  local development.

## Acceptance Criteria

- Insight logic returns no cards for incomplete-only schedules.
- Dashboard HTML contains the team name, insight cards, evidence table, and
  sample-data disclaimer.
- NHL season for May 19, 2026 resolves to `20252026`.

## Commands

- `PYTHONPATH=src python3 -m unittest discover -s tests`
- Expected result: all tests pass.

## Manual Check

- Run `PYTHONPATH=src python3 -m hockey_analytics demo-dashboard`.
- Open `data/processed/avalanche-dashboard.html` locally and confirm the page
  renders with insight cards and the game evidence table.
