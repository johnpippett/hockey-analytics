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
- `docs/`: public project contracts, plans, and agent workflow.

## Open Source and Data

Code is MIT licensed. Data is not bundled.

See `DATA.md` before fetching, storing, sharing, or publishing NHL-derived
data. This project should publish methods and reproducible scripts, not raw NHL
datasets or NHL-owned media.

## Planning Docs

- `docs/PROJECT_CHARTER.md`: what this project is and is not.
- `docs/MVP_PLAN.md`: first useful dashboard target.
- `docs/DATA_POLICY.md`: data, cache, legal, and storage rules.
- `docs/AGENT_WORKFLOW.md`: how agents should plan, build, verify, and document work.

## Launch Current MVP

Build the current Avalanche dashboard from cached/fetched NHL GameCenter data:

```bash
PYTHONPATH=src python3 -m hockey_analytics live-dashboard --team COL --season 20252026 --games 12
```

To include salary-aware cards, pass a local user-provided CSV:

```bash
PYTHONPATH=src python3 -m hockey_analytics live-dashboard --team COL --season 20252026 --games 12 --salary-csv data/raw/salary/avalanche-2025-26-cap-hits.csv
```

Then serve the generated file:

```bash
python3 -m http.server 8767 --bind 127.0.0.1 -d data/processed
```

Open `http://127.0.0.1:8767/avalanche-dashboard.html`.

This writes `data/processed/avalanche-dashboard.html`. Raw GameCenter responses
stay under ignored `data/raw/nhl/`. If a cached NHL response exists but the
network is unavailable, the command falls back to the local cache.

Salary CSVs are optional, local-only, and ignored by git. If `--salary-csv` is
not supplied, salary-aware cards are hidden.

The live dashboard currently includes:

- `Who Is Doing The Most With Their Ice?` from GameCenter boxscore skater rows.
- Optional cap-hit cards from the same skater rows joined to a user-provided
  local salary CSV.
- `Do They Answer Back?` from GameCenter play-by-play event windows.
- `Who's The Closer?` from GameCenter play-by-play crunch-time (last 5 minutes
  of period 3) pressure event counts.
- Group value, quiet-weight, trouble-response, team-segment, and pressure-mix
  insight cards.

## Demo Fixture

The old synthetic dashboard is still available for fixture-only development:

```bash
PYTHONPATH=src python3 -m hockey_analytics demo-dashboard
```

Do not use this command to review the current MVP experience. It intentionally
renders simpler demo data.


---

**🔒 Related:** [iscooked.com](https://github.com/johnpippett/iscooked) — One-command local AI security scanner. Find out if your Ollama, LM Studio, or self-hosted LLM setup is leaking. `curl -fsSL https://iscooked.com/iscooked.com | bash`
