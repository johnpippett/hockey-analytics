# Insight Contract

## Name

Player Value Per Minute.

## Question

Who is giving Colorado the most useful hockey for the ice time they get?

## Why It Is Interesting

Raw points favor stars with huge minutes. This view tries to find players who
turn smaller or normal minutes into visible impact: points, shots, blocks,
takeaways, and some physical play.

## Inputs

- NHL GameCenter boxscore skater rows.
- Player id, name, position, team, time on ice, points, shots on goal, blocked
  shots, hits, takeaways, plus/minus.

## Method

- Normalize skater boxscore rows into `PlayerGameStat`.
- Aggregate by player over the selected sample.
- Calculate a transparent first-pass useful-play score:
  - points x 3
  - shots on goal
  - blocked shots
  - takeaways
  - hits x 0.5
- Divide by minutes and display per 20 minutes.

## Output

- Fan-readable card:
  `Who Is Doing The Most With Their Ice?`
- Value line with the top player and useful plays per 20 minutes.
- Evidence table showing player, position, games, minutes, useful plays, and
  useful plays per 20.

## Evidence

- Keep the formula visible in the card.
- Show the top evidence rows, not only the winner.

## Display Rules

- Hide when no player clears the minimum minutes threshold.
- Do not call this a full player value model.
- Do not use salary/cost wording until salary data is explicitly added.

## Caveats

- This is visible boxscore impact only.
- It does not yet include on-ice goal share, matchups, zone starts, quality of
  competition, shift context, penalties drawn/taken, or salary.
- It is useful as a first ranking, not a final answer.

## Tests

- Boxscore skater normalization.
- Per-minute ranking.
- Low-minute hiding.
