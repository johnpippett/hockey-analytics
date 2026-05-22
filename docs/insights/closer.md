# Insight Contract

## Name

Who's The Closer?

## Question

Which player most reliably generates pressure in the last 5 minutes of
third-period play?

## Why It Is Interesting

Points and box-score stats don't always show who creates pressure when the
clock is winding down. A "closer" should be a single named player in the current
sample, not a generic leaderboard of everyone who had late pressure.

## Inputs

- Normalized `PlayByPlayEvent` rows from NHL GameCenter play-by-play.
- Events are filtered to period 3 and `seconds_elapsed >= 900` (last 5 minutes
  of a 20-minute period).

## Method

- Define pressure plays as goals, shots, missed shots, blocked shots, and
  penalties drawn (same `PRESSURE_EVENTS` set used by chaos recovery and
  trouble response).
- Filter play-by-play to period 3, last 5 minutes, target team, pressure event types.
- Count pressure events per player across all games.
- Exclude unresolved `Unknown` player rows from the closer call.
- Rank named players by crunch-time event count, then clutch ratio, then total
  pressure events.
- Calculate a clutch ratio: player's crunch-time events / total crunch-time
  events across all players.
- Name the top player as the closer if he has 2+ crunch-time pressure events.

## Output

- Fan-readable card:
  `Who's The Closer?`
- Value line naming one closer and the rule behind the call.
- Evidence table showing player, crunch-time events, total events, and clutch
  ratio for the top named candidates.

## Evidence

- Show per-player crunch-time event counts for context.
- Keep the crunch-time definition visible in the card.

## Display Rules

- Hide when fewer than 3 games have crunch-time data.
- Hide when no named player has 2+ crunch-time pressure events.
- Limit evidence rows to top 5 named players.

## Caveats

- This uses play-by-play events which may not always have player names from
  the NHL API. Player names are resolved via `player_id`/`player_name` fields
  on `PlayByPlayEvent`.
- It does not yet know score context (leading, trailing, tied).
- It does not know actual on-ice strength yet.
- Crunch ratio is relative to the sample, not a calibrated metric.

## Tests

- Filters last 5 minutes of period 3 only.
- Filters by target team only.
- Hides with insufficient games.
- Hides with no named player meeting minimum event threshold.
- Excludes unresolved `Unknown` rows from the closer call.
- Names a single closer while keeping comparison rows as context.
- Ranks by crunch-time event count, then clutch ratio.
- Calculates clutch ratio.
