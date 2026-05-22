# Insight Contract

## Name

Trouble Response.

## Question

After the other team creates a quick pressure burst, do the Avs settle the next
sequence or stay stuck?

## Why It Is Interesting

This is closer to how games feel in real time: the dangerous part is often not
one shot, but two fast events that make the next shift feel unstable.

## Inputs

- Normalized `PlayByPlayEvent` rows from NHL GameCenter play-by-play.

## Method

- Define pressure plays as goals, shots, missed shots, blocked shots, and
  penalties drawn.
- Find trouble bursts: two opponent pressure plays within 45 seconds.
- Look 90 seconds after the second pressure play.
- Classify the next pressure event as Colorado settled it, the opponent kept
  them stuck, or the window stayed messy.

## Output

- Fan-readable card:
  `The Shift After Trouble`
- Evidence table with game, period/time, trigger, next pressure event, wait, and
  classification.

## Evidence

- Show concrete play-by-play windows for the claim.

## Display Rules

- Hide below the minimum trouble-burst sample.
- Limit evidence rows so the card does not become a raw event dump.

## Caveats

- This is team-level until player attribution and shift data are added.
- It does not know the actual players on the ice for the response.

## Tests

- Counts settled, stuck, and messy trouble bursts.
- Hides low-sample results.
