# Insight Contract

## Name

Chaos Recovery.

## Question

After disruptive events, does Colorado regain control quickly, or do the next
events tilt against them?

## Why It Is Interesting

This gets closer to the story beneath the box score. A team can win the shot
count and still repeatedly lose the moments after goals against, failed clears,
penalties, or high-event pressure. The module should expose those small
game-state response patterns.

## Inputs

- Team-perspective NHL GameCenter play-by-play events.
- Game id, period, clock time, event type, team, zone or coordinates where
  available.
- Trigger events, starting with goals against.
- Window settings: next two minutes or next six events, whichever is reached
  first.

## Method

1. Identify trigger events from Colorado's perspective.
2. Collect the next events inside the configured window.
3. Classify pressure-for events: Colorado shot, missed shot, blocked shot,
   goal, drawn penalty, offensive-zone faceoff where available.
4. Classify pressure-against events: opponent shot, missed shot, blocked shot,
   goal, Colorado penalty, defensive-zone faceoff where available.
5. Mark the window as pressure for, pressure against, neutral, or unclear.
6. Aggregate windows, but always retain the evidence rows that created the
   finding.

## Output

- Plain-English finding such as:
  `After goals against, Colorado allowed the next pressure event in 7 of 10
  windows, usually within 41 seconds.`
- Evidence table with trigger and next-event sequence.
- Low-sample note when trigger count is small.

## Evidence

- Game id.
- Period and clock.
- Trigger event.
- Next pressure event.
- Seconds after trigger.
- Window classification.

## Display Rules

- Hide when fewer than five trigger windows are available.
- Show sample size next to every claim.
- Show this as independent analysis, not official NHL statistics.
- Avoid player blame until on-ice attribution is reliable.

## Caveats

- NHL play-by-play may not include enough context for every desired mechanism.
- Coordinate and zone fields need inspection before zone-based pressure claims.
- Shift-level claims require a separate source or reliable on-ice fields.

## Tests

- Synthetic fixture detects goals-against triggers.
- Window extractor stops at time limit or event-count limit.
- Classifier separates pressure-for, pressure-against, neutral, and unclear.
- Low-sample result hides instead of creating filler.
