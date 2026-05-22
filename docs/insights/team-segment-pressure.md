# Insight Contract

## Name

Team Segment Pressure.

## Question

Where do the Avs look better or worse than their own usual game flow?

## Why It Is Interesting

Fans can usually feel when a game gets weird, but the box score often flattens
that into total shots. This card names the period where Colorado tilted play
above its own baseline and the period where the opponent pushed back hardest.

## Inputs

- Normalized `PlayByPlayEvent` rows from NHL GameCenter play-by-play.
- Required fields: game id, period, team, event type.

## Method

- Count pressure plays by period for Colorado and the opponent.
- Pressure plays are goals, shots on goal, missed shots, blocked shots, and
  penalties drawn.
- Calculate Colorado's pressure-play share for each period.
- Compare each period to Colorado's overall pressure-play share in the same
  game sample.

## Output

- Fan-readable card:
  `Where Do Things Swing?`
- Evidence table with segment, Avs pressure, opponent pressure, Avs share, and
  percentage-point difference from Colorado's usual pressure share.

## Evidence

- The card shows the period-level counts and the baseline comparison.
- It should say this is a pressure-play share, not expected goals.

## Display Rules

- Hide if fewer than two segments clear the minimum pressure-play sample.
- Hide if every segment is too close to Colorado's own baseline.
- Include overtime only as `OT` when enough overtime events exist.

## Caveats

- This is a simple team-relative baseline, not a league model or xG model.
- It does not yet account for score effects, venue, manpower, or opponent
  quality.
- It should be treated as a directional "where does the game swing?" card.

## Tests

- Positive case names the strongest and weakest segment.
- Flat-segment case hides the finding.
