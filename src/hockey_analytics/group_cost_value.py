from __future__ import annotations

from hockey_analytics.models import (
    GroupCostEvidenceRow,
    GroupCostFinding,
    PlayerGameStat,
    PlayerValueEvidenceRow,
    SalaryCapHit,
)
from hockey_analytics.player_value import _aggregate_player_rows
from hockey_analytics.salary_value import player_key

FORWARD_POSITIONS = {"C", "L", "R", "LW", "RW", "W"}
GROUP_NAMES = ("Heavy-minute trio", "Middle-minute trio", "Depth-minute trio", "Extra forward trio")


def build_group_cost_value_finding(
    stats: list[PlayerGameStat],
    salaries: dict[str, SalaryCapHit],
    *,
    min_group_minutes: int = 90,
) -> GroupCostFinding | None:
    rows = _build_group_rows(stats, salaries, min_group_minutes=min_group_minutes)
    if len(rows) < 2:
        return None

    ranked = sorted(rows, key=lambda row: row.useful_actions_per_million, reverse=True)
    leader = ranked[0]
    return GroupCostFinding(
        title="Cheap Line, Expensive Results",
        value="Colorado is getting real work from a cheaper forward group",
        detail=(
            f"{leader.players} are giving Colorado depth-line money with real shift-to-shift impact: "
            f"{leader.useful_actions:.1f} useful plays on ${leader.cap_hit_usd / 1_000_000:.2f}M "
            "in combined cap hit. This is a first-pass line proxy, not confirmed on-ice line data."
        ),
        evidence=(
            "This groups forwards by recent ice-time tier, not true shift line combinations. "
            "Treat it as a proxy until line-combination data is added."
        ),
        evidence_rows=ranked,
    )


def _build_group_rows(
    stats: list[PlayerGameStat],
    salaries: dict[str, SalaryCapHit],
    *,
    min_group_minutes: int,
) -> list[GroupCostEvidenceRow]:
    player_rows = [
        row
        for row in _aggregate_player_rows(stats)
        if row.position.upper() in FORWARD_POSITIONS and player_key(row.player_name) in salaries
    ]
    player_rows.sort(key=lambda row: row.minutes, reverse=True)

    group_rows: list[GroupCostEvidenceRow] = []
    for index in range(0, len(player_rows), 3):
        group = player_rows[index : index + 3]
        if len(group) < 3:
            continue
        minutes = sum(row.minutes for row in group)
        if minutes < min_group_minutes:
            continue
        cap_hit = sum(salaries[player_key(row.player_name)].cap_hit_usd for row in group)
        useful_actions = sum(row.useful_actions for row in group)
        cap_millions = cap_hit / 1_000_000
        group_rows.append(
            GroupCostEvidenceRow(
                group_name=_group_name(index // 3),
                players=", ".join(_display_name(row, salaries) for row in group),
                cap_hit_usd=cap_hit,
                minutes=minutes,
                useful_actions=useful_actions,
                useful_actions_per_million=0.0 if cap_millions == 0 else useful_actions / cap_millions,
            )
        )
    return group_rows


def _display_name(row: PlayerValueEvidenceRow, salaries: dict[str, SalaryCapHit]) -> str:
    return salaries[player_key(row.player_name)].player_name


def _group_name(index: int) -> str:
    if index < len(GROUP_NAMES):
        return GROUP_NAMES[index]
    return f"Forward trio {index + 1}"
