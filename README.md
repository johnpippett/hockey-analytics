# Hockey Analytics

Local NHL analytics workspace for finding non-obvious patterns in public hockey data.

## Goal

Build a repeatable data spine, then mine for overlooked signals instead of starting with generic prediction models.

Initial questions:

- Which players create value by turning defensive chaos into clean exits?
- Which teams gain or leak danger immediately after line changes?
- Which shot sequences stress goalies beyond ordinary xG features?
- Which forecheckers force poor next decisions without getting credited in box-score events?
- Which teams materially change behavior by score state, period, or fatigue?

## Layout

- `data/raw/`: downloaded source data, ignored by git except this folder's README.
- `data/processed/`: normalized tables, ignored by git except this folder's README.
- `notebooks/`: exploratory analysis.
- `src/hockey_analytics/`: reusable fetch, transform, and metric code.
- `wiki/`: repo-local decisions and session logs.

## Open Source and Data

Code is MIT licensed. Data is not bundled.

See `DATA.md` before fetching, storing, sharing, or publishing NHL-derived
data. This project should publish methods and reproducible scripts, not raw NHL
datasets or NHL-owned media.

## Next Step

Create the first data pull and inventory notebook:

1. Fetch NHL game schedule and play-by-play JSON.
2. Normalize games, teams, players, shifts, events, shots, penalties, and goals.
3. Produce a first anomaly report focused on under-discussed sequence patterns.
