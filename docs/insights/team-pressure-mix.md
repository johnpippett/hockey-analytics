# Insight Contract

## Name

Team Pressure Mix.

## Question

Where are the Avs outperforming or lagging compared with their own pressure
baseline?

## Why It Is Interesting

This separates "the Avs had pressure" from what kind of pressure actually
turned into an edge. A fan can see whether Colorado's advantage is showing up in
finishing, shot volume, blocked attempts, or drawing calls.

## Inputs

- Normalized `PlayByPlayEvent` rows from NHL GameCenter play-by-play.
- Required fields: team and event type.

## Method

- Count pressure plays by type for Colorado and the opponent.
- Pressure plays are goals, shots on goal, missed shots, blocked shots, and
  penalties drawn.
- Calculate Colorado's overall pressure-play share in the selected sample.
- Compare each pressure-play type to that baseline.

## Output

- Fan-readable card:
  `What Is Popping, What Is Dragging?`
- Evidence table with area, Avs count, opponent count, Avs share, and
  percentage-point difference from Colorado's usual pressure share.

## Evidence

- The card shows the raw event-type counts and baseline comparison.
- The copy states that this is not expected goals.

## Display Rules

- Hide if fewer than two event types clear the minimum sample.
- Hide if every event type is too close to the baseline.
- Keep labels fan-readable: finishing, shots on net, drawing calls, and similar.

## Caveats

- This is a team-relative pressure baseline, not an xG model.
- It does not yet adjust for manpower, score state, venue, or opponent quality.
- Penalty events depend on the current normalization rule that credits the team
  drawing the call.

## Tests

- Positive case names the strongest and weakest pressure type.
- Flat event-type case hides the finding.
