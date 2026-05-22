# Data Policy

## Core Rule

Publish code, methods, docs, schemas, and small synthetic fixtures. Do not
publish raw NHL data, bulk derived datasets, NHL media, logos, broadcasts, or
private credentials.

## Source Categories

Allowed for MVP:

- NHL schedule endpoint data fetched locally.
- NHL GameCenter play-by-play fetched locally.
- NHL GameCenter boxscore fetched locally.
- NHL Edge aggregate data fetched locally where access and terms allow.

Allowed later with review:

- User-provided salary CSV.
- Approved public or licensed salary source.
- Additional public hockey data sources with a documented data-source contract.

Not allowed without explicit legal/source review:

- Scraped salary datasets committed to the repo.
- Raw NHL API response dumps committed to the repo.
- NHL logos, team marks, player photos, broadcast clips, or other NHL-owned media.
- Data requiring account cookies or private credentials.

## Storage Rules

- `data/raw/` stores local source responses and is ignored by git.
- `data/processed/` stores reproducible local tables and is ignored by git.
- Keep the default local footprint under 1GB.
- Fetch only what the dashboard needs first.
- Cache fetched data to avoid repeated unnecessary requests.
- Prefer deterministic transforms that can be rerun from raw cache.

## Provenance Rules

Every processed table should be able to answer:

- source endpoint or source file
- season
- team or game scope where relevant
- fetched or generated timestamp
- transform version when transforms exist

## Legal Hygiene

- Keep requests polite, rate-limited, and cache-aware.
- Do not imply NHL, team, or NHLPA endorsement.
- Treat published findings as independent fan analysis.
- Re-check source terms before adding a new source or publishing redistributed data.

## Salary Data Rule

Salary/value insights are part of the long-term vision, but not a blocker for
the MVP. The safe first path is an optional user-provided CSV with documented
columns. Do not scrape or redistribute salary datasets until the source and
terms are approved.
