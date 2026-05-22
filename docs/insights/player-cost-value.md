# Insight Contract

## Name

Player Cost Value.

## Question

Who is giving Colorado the most useful visible impact for the cap hit?

## Why It Is Interesting

The player-value card shows impact per minute. This card adds the money layer:
which players are returning the most useful plays per $1M of cap hit in the
current sample.

## Inputs

- Normalized `PlayerGameStat` rows from NHL GameCenter boxscores.
- Optional user-provided local salary CSV passed with `--salary-csv`.

## Method

- Use the same useful-play score as Player Value Per Minute.
- Join boxscore player names to salary rows by first initial and last name.
- Calculate useful plays per $1M of cap hit.
- Hide unmatched players.

## Output

- Fan-readable card:
  `Who Is The Best Bargain?`
- Evidence table with player, cap hit, minutes, useful plays, and useful plays
  per $1M.

## Evidence

- The salary source column should remain available in evidence/provenance.
- The cap-hit table is user-provided local data, not a permanent feed.

## Display Rules

- Hide if `--salary-csv` is not supplied or the salary CSV is missing.
- Hide if no matched player clears the minimum minutes threshold.
- Do not present this as line value until line-combination data exists.

## Caveats

- Salary data is a one-off snapshot.
- Current matching is name-based and should be reviewed before publishing.
- This does not include contract term, age curve, role difficulty, quality of
  competition, or playoff-specific value.

## Tests

- Salary CSV loading.
- Abbreviated boxscore-name matching.
- Useful plays per $1M ranking.
