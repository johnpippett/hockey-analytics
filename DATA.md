# Data Use

This project is intended to publish code, schemas, and analysis methods. It is
not intended to redistribute NHL data, NHL content, team logos, player images,
or other NHL-owned materials.

## Source Data

Users should fetch source data themselves from public sources they are allowed
to access. Raw downloaded data belongs in `data/raw/`, which is ignored by git.
Processed local tables belong in `data/processed/`, which is also ignored by
git.

## NHL Terms

Before using NHL services or data, review the current NHL terms:

- https://www.nhl.com/info/terms-of-service

As of review on 2026-05-19, the public terms include restrictions around
unauthorized automated scraping or harvesting, excessive load, intellectual
property, trademarks, logos, and use of NHL content. Those terms can change.

## Project Rules

- Do not commit raw NHL API responses or bulk NHL datasets.
- Do not commit private API keys, tokens, cookies, or account data.
- Do not include NHL or team logos, jersey art, player photos, broadcasts, or
  other protected media.
- Do not imply endorsement, affiliation, sponsorship, or approval by the NHL,
  its teams, or the NHLPA.
- Keep API access polite: cache locally, avoid unnecessary repeat downloads,
  and rate-limit fetch scripts.
- Treat published findings as independent analysis, not official statistics.

## Legal Note

This repository is not legal advice. If the project becomes commercial,
high-traffic, or redistributes datasets, get legal review first.
