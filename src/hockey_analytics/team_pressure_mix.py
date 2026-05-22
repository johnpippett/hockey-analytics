from __future__ import annotations

from collections import defaultdict

from hockey_analytics.chaos_recovery import PRESSURE_EVENTS
from hockey_analytics.models import PlayByPlayEvent, TeamPressureEvidenceRow, TeamPressureFinding


EVENT_LABELS = {
    "goal": "Finishing",
    "shot": "Shots on net",
    "missed_shot": "Missed chances",
    "blocked_shot": "Blocked attempts",
    "penalty_drawn": "Drawing calls",
}


def build_team_pressure_mix_finding(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    min_events_per_type: int = 20,
    min_interesting_delta: float = 0.04,
) -> TeamPressureFinding | None:
    rows = _build_pressure_mix_rows(events, team=team.upper(), min_events_per_type=min_events_per_type)
    if len(rows) < 2:
        return None

    ranked = sorted(rows, key=lambda row: row.share_delta, reverse=True)
    best = ranked[0]
    worst = ranked[-1]
    if best.share_delta < min_interesting_delta and abs(worst.share_delta) < min_interesting_delta:
        return None

    best_label = best.label.lower()
    worst_label = worst.label.lower()
    return TeamPressureFinding(
        title="What Is Popping, What Is Dragging?",
        value=_pressure_phrase(best.label, worst.label),
        detail=(
            f"Compared with their own pressure baseline, Colorado is getting more of the "
            f"{best_label} share and less of the {worst_label} share. "
            f"The table shows {best.label} running above usual and {worst.label} running below usual."
        ),
        evidence=(
            "This compares each pressure-play type to Colorado's own share of pressure plays "
            "in the sample. It is not an expected-goals model."
        ),
        evidence_rows=ranked,
    )


def _build_pressure_mix_rows(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    min_events_per_type: int,
) -> list[TeamPressureEvidenceRow]:
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"for": 0, "against": 0})
    for item in events:
        if item.event_type not in PRESSURE_EVENTS:
            continue
        direction = "for" if item.team == team else "against"
        counts[item.event_type][direction] += 1

    total_for = sum(value["for"] for value in counts.values())
    total_against = sum(value["against"] for value in counts.values())
    total_pressure = total_for + total_against
    if total_pressure == 0:
        return []

    baseline_share = total_for / total_pressure
    rows: list[TeamPressureEvidenceRow] = []
    for event_type, value in counts.items():
        pressure_for = value["for"]
        pressure_against = value["against"]
        type_total = pressure_for + pressure_against
        if type_total < min_events_per_type:
            continue
        share = pressure_for / type_total
        rows.append(
            TeamPressureEvidenceRow(
                label=EVENT_LABELS.get(event_type, event_type.replace("_", " ").title()),
                pressure_for=pressure_for,
                pressure_against=pressure_against,
                pressure_share=share,
                share_delta=share - baseline_share,
            )
        )
    return rows


def _pressure_phrase(best_label: str, worst_label: str) -> str:
    best = best_label.lower()
    worst = worst_label.lower()
    if best_label == "Finishing" and worst_label == "Drawing calls":
        return "Colorado is turning pressure into goals, but is not drawing many calls"
    if best_label == "Finishing":
        return f"Colorado is turning pressure into goals, but {worst} is lagging"
    if worst_label == "Finishing":
        return f"Colorado is creating {best}, but the finish is not following"
    if worst_label == "Drawing calls":
        return f"Colorado is creating {best}, but is not drawing many calls"
    return f"Colorado is getting extra {best}, but {worst} is lagging"
