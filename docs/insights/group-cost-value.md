# Insight Contract

## Name

Group Cost Value.

## Question

Which Colorado forward group is giving the most useful hockey for the cap cost?

## Why It Is Interesting

The fan version of the question is simple: which group feels cheap for how much
it is doing? This is the first step toward line value for cost.

## Inputs

- Normalized `PlayerGameStat` rows from NHL GameCenter boxscores.
- Optional user-provided local salary CSV passed with `--salary-csv`.

## Method

- Aggregate useful plays by player.
- Keep forwards with matched salary rows.
- Sort forwards by recent ice time and group them into trios.
- Sum useful plays and cap hits for each trio.
- Rank by useful plays per $1M.

## Output

- Fan-readable card:
  `Cheap Line, Expensive Results`
- Evidence table with group, players, cap hit, minutes, useful plays, and useful
  plays per $1M.

## Evidence

- Show the three players, total cap hit, total useful plays, and cost-adjusted
  rate.
- State clearly that this is an ice-time-tier proxy, not true line-combination
  data.

## Display Rules

- Hide unless at least two three-player groups can be formed.
- Hide if `--salary-csv` is not supplied.
- Hide unmatched salary players.
- Never call this a true line until line-combination or shift data exists.

## Caveats

- This is a proxy built from recent ice-time tiers.
- It does not know which players were actually on the ice together.
- It does not adjust for opponent, score state, deployment, or zone starts.

## Tests

- Ranks a cheaper middle-minute group above a high-cost top group.
- Hides when fewer than two complete groups are available.
