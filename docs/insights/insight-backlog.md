# Insight Backlog

## Insight Bar

The dashboard should feel like a fan finding something worth telling another
fan, not a table of stats rewritten as sentences.

Good insight shape:

- names a concrete hockey question
- compares output to opportunity, cost, expectation, or role
- explains why the finding is surprising
- shows the few rows that made the claim
- hides when the evidence is weak

## Priority Module Families

### Player Value Per Minute

Fan question:

> Who gives Colorado the most useful hockey per minute?

Possible display:

> `Player X is squeezing top-line impact out of middle-six minutes.`

Core idea:

- Compare useful events created or prevented against ice time.
- Prefer role-aware value over raw points.
- Use per-minute or per-60 framing only as supporting math; the headline should
  describe the hockey story.

Needed data:

- Player game logs or boxscore skater TOI.
- Play-by-play event involvement where available.
- Optional later: on-ice shift data or richer event attribution.

MVP feasibility:

- First live version exists with GameCenter boxscore visible-impact stats.
- Better later with shift/on-ice context.

### Line Value For Cost

Fan question:

> Which line gives Colorado the best production for the money?

Possible display:

> `The third line is doing second-line work for depth-line money.`

Core idea:

- Combine line/pair production with salary burden.
- Compare points, shot attempts, goal share, or event tilt to cap cost.
- Avoid presenting this without salary source clarity.

Needed data:

- Line combinations or inferred common player groups.
- Player salaries/cap hits from user-provided CSV or approved source.
- Player production and ice-time context.

MVP feasibility:

- Not first live module unless the user provides salary CSV.
- Player-level cost value now exists only when a documented local salary CSV is supplied.
- Forward-group cost proxy now exists from ice-time tiers.
- True line-level cost value still needs line-combination data.

### Struggling Above/Below Expected

Fan question:

> Where are the Avs quietly better or worse than they look?

Possible display:

> `The Avs are winning the scoreboard but losing the first minute after failed clears.`

Core idea:

- Compare observed outcomes to a baseline expectation.
- Expectations can be simple at first: team season average, score-state average,
  opponent/game segment average, or league/team-relative baseline when available.
- Better/worse-than-expected must name the context, not imply a model that does
  not exist.

Needed data:

- Play-by-play event windows.
- Game state: score, period, manpower where available.
- Baseline calculation for the same event type or segment.

MVP feasibility:

- First live version exists as Team Segment Pressure, using period-level
  pressure-play share against Colorado's own sample baseline.
- First live pressure-type version exists as Team Pressure Mix, using event-type
  share against Colorado's own pressure baseline.
- Better later with score state, manpower, opponent quality, and expected-goals
  context.

## Candidate Next Cards

- `Who Makes The Most Of Their Minutes?`
- `Best Bang For The Buck`
- `Where It Gets Messy`
- `Quietly Overperforming`
- `The Shift After Trouble`
- `Cheap Line, Expensive Results`
- `Doing More With Less Ice`
- `Who Is Carrying Quiet Weight?`

## First Practical Sequence

1. Harden GameCenter boxscore normalization for player TOI and basic skater
   lines.
2. Build `Player Value Per Minute` from boxscore plus event involvement.
3. Add optional salary CSV contract before any cost-based claim.
4. Build `Best Bang For The Buck` only after salary data is explicit and local.
5. Extend team pressure into score-state or trigger-specific above/below
   baseline once those fields are normalized.
6. Replace the forward-group cost proxy with true line-combination value when
   shift or line-combo data is available.
