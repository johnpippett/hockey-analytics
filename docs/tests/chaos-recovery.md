# Test Contract

## Behavior Under Test

Chaos Recovery turns play-by-play event sequences into a hidden-or-shown insight
with evidence rows.

## Pre-Implementation Test

- Build synthetic play-by-play with at least six goals-against windows.
- Include pressure-for, pressure-against, neutral, and unclear windows.
- Assert the finding includes sample size and evidence rows.

## Fixtures

- Synthetic events only.
- No raw NHL API payloads committed.

## Acceptance Criteria

- Trigger detection uses team perspective, not only home/away labels.
- Window extraction respects both event count and clock duration.
- Low sample size returns no displayable card.
- Evidence rows are deterministic and sorted by game, period, and time.

## Commands

- `PYTHONPATH=src python3 -m unittest discover -s tests`
- Expected result: all tests pass.

## Manual Check

- Dashboard should explain what happened after the trigger, not merely show a
  count or percentage.

## Current Verification

- `PYTHONPATH=src python3 -m unittest discover -s tests`
- `PYTHONPATH=src python3 -m hockey_analytics demo-dashboard`
- `PYTHONPATH=src python3 -m hockey_analytics live-dashboard --team COL --season 20252026 --games 12`
