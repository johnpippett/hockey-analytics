# Insight Contract

## Name

Team dashboard first cards.

## Question

What recent team patterns are visible enough to show as evidence-backed cards
without pretending to be a master score?

## Why It Is Interesting

The MVP should surface hockey texture that is easier to scan than a standings
table: form, shot-volume traps, special-teams leverage, and close-game points.

## Inputs

- Completed team-perspective game summaries.
- Goals for and against.
- Shots for and against when available.
- Power-play goals and opportunities when available.

## Method

- Recent form: sum points and goal differential over the latest completed games.
- Shot-volume reversal: count wins while outshot and losses while outshooting.
- Power-play leverage: calculate goals per opportunity and split goals in wins.
- Thin-margin games: isolate one-goal results and show points earned.

## Output

- `InsightCard` records with title, value, detail, and evidence.

## Evidence

- Each card includes an evidence string with supporting counts, opponent/date
  references, or span totals.

## Display Rules

- Hide all cards when there are no completed games.
- Hide optional cards when the needed metric columns are missing.
- Label fixture-generated dashboards as non-official sample data.

## Caveats

- Current slice uses a synthetic fixture for local UI development.
- These cards are baseline dashboard context, not the final insight standard.
  Recent record, shot totals, power-play percentage, and one-goal records should
  not be treated as sufficient MVP insights unless paired with event-sequence or
  role-based explanation.
- Live values must not be published until source terms and transforms are
  reviewed.

## Tests

- Insight tests verify expected cards appear for the fixture and disappear for
  incomplete-only schedules.
