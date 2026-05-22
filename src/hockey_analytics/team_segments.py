from __future__ import annotations

from collections import defaultdict

from hockey_analytics.chaos_recovery import PRESSURE_EVENTS
from hockey_analytics.models import PlayByPlayEvent, TeamSegmentEvidenceRow, TeamSegmentFinding


def build_team_segment_finding(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    min_pressure_events: int = 8,
    min_interesting_delta: float = 0.12,
) -> TeamSegmentFinding | None:
    rows = _build_segment_rows(events, team=team.upper(), min_pressure_events=min_pressure_events)
    if len(rows) < 2:
        return None

    ranked = sorted(rows, key=lambda row: row.share_delta, reverse=True)
    best = ranked[0]
    worst = ranked[-1]
    if best.share_delta < min_interesting_delta and abs(worst.share_delta) < min_interesting_delta:
        return None

    return TeamSegmentFinding(
        title="Where Do Things Swing?",
        value=f"Best: {best.segment}; wobbliest: {worst.segment}",
        detail=(
            f"Compared with their own baseline, Colorado looks strongest in {best.segment} "
            f"and gets pushed around most in {worst.segment}."
        ),
        evidence=(
            "Pressure plays are goals, shots, missed/blocked shots, and penalties drawn. "
            "The table compares each period with Colorado's own pressure-play share in this sample."
        ),
        evidence_rows=ranked,
    )


def _build_segment_rows(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    min_pressure_events: int,
) -> list[TeamSegmentEvidenceRow]:
    counts: dict[int, dict[str, int]] = defaultdict(lambda: {"for": 0, "against": 0})
    for item in events:
        if item.event_type not in PRESSURE_EVENTS:
            continue
        direction = "for" if item.team == team else "against"
        counts[item.period][direction] += 1

    total_for = sum(value["for"] for value in counts.values())
    total_against = sum(value["against"] for value in counts.values())
    total_pressure = total_for + total_against
    if total_pressure == 0:
        return []

    baseline_share = total_for / total_pressure
    rows: list[TeamSegmentEvidenceRow] = []
    for period, value in counts.items():
        pressure_for = value["for"]
        pressure_against = value["against"]
        segment_total = pressure_for + pressure_against
        if segment_total < min_pressure_events:
            continue
        share = pressure_for / segment_total
        rows.append(
            TeamSegmentEvidenceRow(
                segment=_segment_label(period),
                pressure_for=pressure_for,
                pressure_against=pressure_against,
                pressure_share=share,
                share_delta=share - baseline_share,
            )
        )
    return rows


def _segment_label(period: int) -> str:
    if period <= 3:
        return f"P{period}"
    return "OT"
