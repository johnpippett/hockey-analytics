# Data Source Contract

## Name

NHL public schedule and GameCenter JSON.

## Purpose

Fetch the minimum local game data needed to build Avalanche-first team detail
insights.

## Access

- Schedule path: `https://api-web.nhle.com/v1/club-schedule-season/COL/20252026`
- Boxscore path: `https://api-web.nhle.com/v1/gamecenter/{game_id}/boxscore`
- Play-by-play path:
  `https://api-web.nhle.com/v1/gamecenter/{game_id}/play-by-play`
- Access method: local unauthenticated HTTP requests with a local user agent.

## Legal Review

- Terms need review again before publishing redistributed data.
- Raw response dumps are not committed.
- Repo stores code, schemas, tests, contracts, and small synthetic fixtures only.

## Raw Storage

- Raw cache path: `data/raw/nhl/`.
- Ignored by git: yes.

## Processed Output

- Local processed dashboard output: `data/processed/avalanche-dashboard.html`.
- Future normalized tables should include source endpoint, game id, fetched time,
  team abbreviation, season, and transform version.

## Failure Behavior

- Cache hit is used when fresh.
- If the network fetch fails and an older cache file exists, the client falls
  back to that local cache so the MVP dashboard can still launch.
- HTTP, timeout, and JSON parse failures raise `NHLApiError` with the path that
  failed when no cache file exists.
- Dashboard demo command does not require network.

## Tests

- Schedule normalization is tested with a small synthetic payload.
- GameCenter play-by-play normalization is tested with representative synthetic
  raw payloads shaped like the public endpoint.
- Live endpoint smoke test was run intentionally for a small COL sample and
  cached raw responses under ignored `data/raw/nhl/`.

## Implementation Status

- `NHLApiClient` can fetch schedule, boxscore, and play-by-play JSON with local
  cache files.
- `normalize_gamecenter_play_by_play` converts GameCenter play-by-play into the
  repo's normalized `PlayByPlayEvent` shape.
- `normalize_gamecenter_boxscore_skater_stats` converts GameCenter boxscore
  skater rows into normalized `PlayerGameStat` rows.
- `live-dashboard` can build the local dashboard from fetched/cached GameCenter
  play-by-play.
- Next refinement: inspect more real games and harden event typing for penalties,
  faceoffs, coordinates, and zone-based pressure.
