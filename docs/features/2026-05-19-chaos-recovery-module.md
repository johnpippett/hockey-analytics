# Feature Plan

## Name

Chaos Recovery module.

## User Value

John can see whether Colorado settles games down or leaks danger immediately
after disruptive events, instead of only seeing final shot totals or game
results.

## Scope

Included:

- Build a normalized event window model from NHL GameCenter play-by-play.
- Start with team-level recovery windows after goals against.
- Count the next N events and next two minutes after the trigger.
- Classify recovery as pressure for, pressure against, neutral, or no useful
  sample.
- Show evidence rows: game, period, time, trigger, next events, and resulting
  pressure direction.

Excluded:

- Player shift attribution unless the play-by-play payload exposes reliable
  on-ice data.
- NHL Edge speed/skating joins.
- League-wide percentile claims.
- LLM summarization.

## Inputs

- NHL schedule for team/season to identify game IDs.
- NHL GameCenter play-by-play for selected games.
- Team abbreviation, season, trigger type, event window duration, and max event
  count.

## Output

- A `ChaosRecoveryFinding` or equivalent structured record with:
  - title
  - plain-English finding
  - confidence/sample note
  - trigger count
  - pressure-for count
  - pressure-against count
  - neutral count
  - evidence rows

## Behavior Contract

- Hide the module when fewer than five trigger windows exist.
- Never claim causality; describe observed post-trigger pattern.
- Avoid generic “team responded well” text unless backed by event windows.
- Keep raw API payloads in `data/raw/nhl/`; keep repeatable local outputs in
  `data/processed/`.

## Test Contract

- Unit tests use synthetic play-by-play fixtures.
- Tests cover trigger detection, window extraction, pressure classification,
  low-sample hiding, and evidence row creation.

## Documentation Updates

- Maintain `docs/insights/chaos-recovery.md`.
- Update `docs/data-sources/nhl-gamecenter.md` if payload field assumptions
  change.
- Update README when the dashboard can render this module from real fetched
  data.

## Done Criteria

- Synthetic fixture tests pass.
- One local command can fetch/cache a small game sample or run from checked-in
  synthetic fixtures.
- Dashboard shows the Chaos Recovery card only when evidence is meaningful.

## Implementation Status

- Synthetic normalized-event implementation exists in
  `src/hockey_analytics/chaos_recovery.py`.
- Demo fixture exists in `src/hockey_analytics/demo_data.py`.
- Dashboard renders the finding and evidence rows when the module produces a
  finding.
- Real GameCenter adapter exists for play-by-play normalization.
- `live-dashboard` can fetch/cache a small NHL sample and render Chaos Recovery
  from normalized real events.
- Next: harden the raw-event mapping across more games and add zone/coordinate
  context.
