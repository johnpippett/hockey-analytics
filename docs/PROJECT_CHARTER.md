# Project Charter

## Purpose

Hockey Analytics is a fun, open-source NHL insight toy. It exists to find
surprising, evidence-backed hockey observations that are more interesting than
standard box-score tables or generic xG dashboards.

The desired output is a "did you know X?" moment: a finding that a hockey fan
can understand quickly and that feels non-obvious enough to be worth sharing.

## Audience

Primary audience:

- John, using the tool locally in bursts.
- Hockey fans who want to explore unusual team and player stories.

Secondary audience:

- Agents working in the repo.
- Developers who want to inspect or extend the methods.

## Product Direction

The first product is a clean local dashboard, not a hosted website or full SaaS
product. The app should help explain a selected team and surface surprising
insights from available public data.

Initial focus:

- Colorado Avalanche first.
- Current NHL season first.
- Include playoffs.
- Expand to other teams through the same page and data flow, not bespoke pages.

## Non-Goals

- Do not build a full product site.
- Do not build a dashboard per team.
- Do not recreate MoneyPuck, NHL Edge, or standard xG views as the main value.
- Do not build a master score for MVP.
- Do not rely on LLMs for MVP correctness.
- Do not redistribute NHL-owned datasets, logos, video, photos, or raw API responses.

## Success Criteria

The MVP is useful when it can load one selected team and surface several
surprising, evidence-backed insights about that team or its players.

The first impressive demo should make a hockey fan say something like:

> I would not have thought to look at that, but that is actually interesting.

## Design Defaults

- Prefer simple contracts over flexible frameworks.
- Prefer one local command and one local URL.
- Prefer deterministic metrics first, LLM assistance later.
- Prefer docs and templates that make agent work repeatable.
- Prefer adding new insight modules one at a time.
