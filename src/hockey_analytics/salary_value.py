from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

from hockey_analytics.models import (
    PlayerCostEvidenceRow,
    PlayerCostFinding,
    PlayerGameStat,
    SalaryCapHit,
)
from hockey_analytics.player_value import _useful_actions


DEFAULT_SALARY_SNAPSHOT = Path("data/raw/salary/avalanche-2025-26-cap-hits.csv")


def load_salary_snapshot(path: Path = DEFAULT_SALARY_SNAPSHOT) -> dict[str, SalaryCapHit]:
    salaries: dict[str, SalaryCapHit] = {}
    if not path.exists():
        return salaries
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            salary = SalaryCapHit(
                player_name=row["player_name"],
                position=row["position"],
                cap_hit_usd=int(row["cap_hit_usd"]),
                season=row["season"],
                source=row["source"],
                source_url=row["source_url"],
            )
            salaries[player_key(salary.player_name)] = salary
    return salaries


def build_player_cost_value_finding(
    stats: list[PlayerGameStat],
    salaries: dict[str, SalaryCapHit],
    *,
    min_minutes: int = 60,
) -> PlayerCostFinding | None:
    rows = _aggregate_cost_rows(stats, salaries)
    qualified = [row for row in rows if row.minutes >= min_minutes and row.cap_hit_usd > 0]
    if not qualified:
        return None

    ranked = sorted(qualified, key=lambda row: row.useful_actions_per_million, reverse=True)
    leader = ranked[0]
    cap_hit_millions = leader.cap_hit_usd / 1_000_000
    return PlayerCostFinding(
        title="Who Is The Best Bargain?",
        value=f"{leader.player_name} is giving Colorado real value on a light cap hit",
        detail=(
            f"{leader.player_name} has {leader.useful_actions:.1f} useful plays against a "
            f"${cap_hit_millions:.2f}M cap hit. That works out to "
            f"{leader.useful_actions_per_million:.1f} useful plays per $1M, which is why "
            "he rises above bigger names in this cost-adjusted view."
        ),
        evidence=(
            "Uses the same useful-play score joined to an optional local salary CSV. "
            "This is a user-provided cap-hit snapshot, not a permanent salary feed."
        ),
        evidence_rows=ranked[:6],
    )


def player_key(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z' .-]", "", name).strip()
    parts = cleaned.split()
    if not parts:
        return ""
    first = parts[0].replace(".", "")
    last = parts[-1]
    return f"{first[:1].lower()} {last.lower()}"


def _aggregate_cost_rows(
    stats: list[PlayerGameStat],
    salaries: dict[str, SalaryCapHit],
) -> list[PlayerCostEvidenceRow]:
    grouped: dict[int, list[PlayerGameStat]] = defaultdict(list)
    for stat in stats:
        grouped[stat.player_id].append(stat)

    rows: list[PlayerCostEvidenceRow] = []
    for player_stats in grouped.values():
        first = player_stats[0]
        salary = salaries.get(player_key(first.player_name))
        if salary is None:
            continue
        minutes = sum(item.toi_seconds for item in player_stats) / 60
        useful_actions = sum(_useful_actions(item) for item in player_stats)
        cap_millions = salary.cap_hit_usd / 1_000_000
        per_million = 0.0 if cap_millions == 0 else useful_actions / cap_millions
        rows.append(
            PlayerCostEvidenceRow(
                player_name=salary.player_name,
                cap_hit_usd=salary.cap_hit_usd,
                minutes=minutes,
                useful_actions=useful_actions,
                useful_actions_per_million=per_million,
            )
        )
    return rows
