# Data Source Contract

## Name

User-provided Colorado Avalanche salary CSV.

## Purpose

Prototype salary-aware insight cards using an optional local cap-hit CSV.

## Access

- Source: user-provided local CSV.
- Required columns: `player_name`, `position`, `cap_hit_usd`, `season`,
  `source`, `source_url`.
- Snapshot file: `data/raw/salary/avalanche-2025-26-cap-hits.csv`

## Legal Review

- This is a local experiment only.
- Do not commit or redistribute the snapshot as a durable dataset.
- Before publishing salary-derived outputs, use an approved source or a
  user-provided CSV with clear provenance.

## Raw Storage

- Raw/local snapshot path: `data/raw/salary/`.
- Ignored by git: yes.

## Processed Output

- Salary-aware dashboard cards only.
- No bulk salary table should be published from this snapshot.

## Failure Behavior

- Hide salary-aware cards when `--salary-csv` is not supplied or the file is
  missing.
- Hide rows that cannot be matched by player name.

## Tests

- CSV loading.
- Player name matching from abbreviated NHL boxscore names.
- Useful-plays-per-million ranking.
