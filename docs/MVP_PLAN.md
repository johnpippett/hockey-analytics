# MVP Plan

## Goal

Build a local Avalanche-first team-detail dashboard that fetches only the data
it needs and surfaces surprising, evidence-backed hockey insights.

## User Experience

- User runs one local command.
- User opens one local URL.
- Dashboard defaults to Colorado Avalanche.
- User can choose season and team from dropdowns.
- Dashboard works on desktop and mobile.
- The first page shows a compact team view with insight cards, charts, and
  supporting tables.

## MVP Data

- NHL schedule and game IDs for the selected season/team.
- NHL GameCenter play-by-play for selected games.
- NHL GameCenter boxscore data for selected games.
- NHL Edge aggregate data where available and legally acceptable.
- Optional user-provided salary CSV is allowed later, but not required for the
  first MVP.

## MVP Insights

The MVP should implement a small set of named insight modules. Each module
answers one plain-English question and may stay hidden when it has no useful
finding.

Insight modules should explain mechanism, not re-label surface stats. Standings
points, shot totals, power-play percentage, and one-goal records may provide
context, but they are not enough to qualify as MVP insights on their own.

Good MVP findings should connect an event trigger to what happens next. Examples:

- after a goal against, does the team stabilize or leak danger?
- after a failed clear, what are the next two events?
- after a controlled entry, does speed become a second chance or die on the wall?
- after a power play ends, does momentum carry into repeat pressure?
- late in shifts, which lines or pairs are surviving versus getting trapped?

Starter insight candidates:

- Speed Without Payoff: does skating pace turn into territory or events?
- Playoff Identity Shift: does the team behave differently in playoffs?
- Quiet Driver: which player appears unusually important without obvious box-score dominance?
- Defenseman Forward Tilt: which defensemen contribute like offensive engines?
- Chaos Recovery: how does the team respond after goals against, penalties, or high-event stretches?

User-aligned module families now live in `docs/insights/insight-backlog.md`.
Prioritize player value per minute, line value for cost, and above/below expected
team struggle areas over generic trend cards.

## Dashboard Content

Each visible insight should include:

- Punchy title.
- One-sentence explanation.
- Small chart, table, or ranked comparison.
- Tooltip explaining the label.
- Evidence reference to the metric/table used.

## Excluded From MVP

- LLM chat or LLM-generated findings.
- Hosted deployment.
- Full historical backfill.
- Automated salary scraping.
- Raw data export.
- Team-specific bespoke pages.
- Master team/player score.

## Post-MVP Ideas

- BYO LLM key for evidence-cited ask-the-data features.
- Optional salary/value analysis through a user-provided or approved source.
- Export charts/tables if legally safe.
- Additional team/player insight modules.
- Broader season history back to 2021-22 where NHL Edge supports it.
