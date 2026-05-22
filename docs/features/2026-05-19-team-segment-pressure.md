# Feature Plan

## Name

Team Segment Pressure insight.

## Goal

Add deeper team-level cards that answer where Colorado is performing above or
below its own usual pressure flow in the selected game sample.

## Scope

- Add a period-level pressure-share calculator from normalized GameCenter
  play-by-play.
- Add a pressure-type calculator that compares finishing, shots, blocked
  attempts, missed chances, and drawn calls against Colorado's own baseline.
- Render the card and evidence table in the local dashboard.
- Wire the insight into the live dashboard command.
- Document the insight contract and wiki session note.

## Non-Goals

- No expected-goals model.
- No line-combination inference.
- No score-state, opponent-quality, or manpower adjustment yet.

## Data

Uses existing normalized `PlayByPlayEvent` rows. Pressure plays are goals, shots,
missed shots, blocked shots, and penalties drawn.

## Tests

- Unit tests for strongest/weakest segment selection.
- Unit tests for strongest/weakest pressure-type selection.
- Unit test for flat/boring sample hiding.
- Dashboard rendering test for the evidence table.
- CLI smoke test using the fake NHL adapter.
