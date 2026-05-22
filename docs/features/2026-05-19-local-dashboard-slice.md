# Feature Plan

## Name

Local Avalanche dashboard slice.

## User Value

John can run one local command and open a generated HTML page that shows the
first evidence-backed team-detail shape before live NHL data is wired end to
end.

## Scope

Included:

- Stdlib Python package skeleton for dashboard generation.
- Demo fixture clearly labeled as non-official sample data.
- Insight-card logic for recent form, shot-volume reversals, power-play
  leverage, and one-goal games.
- HTML renderer for a mobile-friendly team detail page.
- NHL API client shell with local ignored cache paths.

Excluded:

- Live GameCenter play-by-play metric extraction.
- Hosted web app or JavaScript dashboard framework.
- LLM features, salary analysis, logos, player images, and NHL media.

## Inputs

- `src/hockey_analytics/demo_data.py` fixture for local rendering.
- Future live source: NHL schedule and GameCenter JSON fetched into
  `data/raw/nhl/`.

## Output

- Default generated file: `data/processed/avalanche-dashboard.html`.
- Command: `python3 -m hockey_analytics demo-dashboard`.

## Behavior Contract

- The app works without an LLM key.
- Generated demo dashboard must label sample data as a fixture, not official NHL
  data.
- Insights must include evidence strings and hide when no completed games exist.
- Raw NHL API responses must stay under `data/raw/`, which is ignored by git.

## Test Contract

- Unit tests cover insight filtering, dashboard rendering, output writing, NHL
  season derivation, and schedule normalization.

## Documentation Updates

- Add data-source, insight, and test contracts for this first slice.
- Update README with the first local command.
- Update session log with files changed and verification.

## Done Criteria

- `PYTHONPATH=src python3 -m unittest discover -s tests` passes.
- `PYTHONPATH=src python3 -m hockey_analytics demo-dashboard` writes the local
  HTML output.
- Git status shows no raw data, secrets, or NHL media added.
