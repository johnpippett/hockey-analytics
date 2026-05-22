# Insight Contract

## Name

Quiet Weight.

## Question

Who is helping without needing points to make the leaderboard?

## Why It Is Interesting

Points are easy to notice. This card surfaces players who are still showing up
through shots, blocks, takeaways, and physical work.

## Inputs

- Normalized `PlayerGameStat` rows from NHL GameCenter boxscores.

## Method

- Aggregate player rows across the selected sample.
- Calculate quiet plays as shots on goal, blocked shots, takeaways, and half
  credit for hits.
- Rank by quiet plays per 20 minutes.
- Show points only as context, not as part of the ranking.

## Output

- Fan-readable card:
  `Who Is Carrying Quiet Weight?`
- Evidence table with points, shots, blocks, takeaways, hits, quiet plays, and
  quiet plays per 20 minutes.

## Evidence

- The table shows the component counts that created the ranking.

## Display Rules

- Hide players below the minimum minutes threshold.
- Hide the card if no player qualifies.

## Caveats

- This is visible boxscore work only.
- It does not capture screens, defensive positioning, retrievals, zone exits, or
  on-ice effects.

## Tests

- Finds a player with high non-point impact.
- Hides low-minute samples.
