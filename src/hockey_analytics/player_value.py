from __future__ import annotations

from collections import defaultdict

from hockey_analytics.models import PlayerGameStat, PlayerValueEvidenceRow, PlayerValueFinding


def build_player_value_per_minute_finding(
    stats: list[PlayerGameStat],
    *,
    min_minutes: int = 60,
) -> PlayerValueFinding | None:
    rows = _aggregate_player_rows(stats)
    qualified = [row for row in rows if row.minutes >= min_minutes]
    if not qualified:
        return None

    ranked = sorted(qualified, key=lambda row: row.useful_actions_per_20, reverse=True)
    leader = ranked[0]
    return PlayerValueFinding(
        title="Who Is Doing The Most With Their Ice?",
        value=f"{leader.player_name} is turning limited ice into a lot of action",
        detail=(
            f"Every 20 minutes, {leader.player_name} is showing up for "
            f"{leader.useful_actions_per_20:.1f} useful plays in this sample. "
            "That is why he jumps out even before you sort by raw points."
        ),
        evidence=(
            "Useful plays count points, shots, blocks, takeaways, and some physical play. "
            "This is a first-pass visible-impact read, not a full player value model."
        ),
        evidence_rows=ranked[:6],
    )


def _aggregate_player_rows(stats: list[PlayerGameStat]) -> list[PlayerValueEvidenceRow]:
    grouped: dict[int, list[PlayerGameStat]] = defaultdict(list)
    for stat in stats:
        grouped[stat.player_id].append(stat)

    rows: list[PlayerValueEvidenceRow] = []
    for player_stats in grouped.values():
        minutes = sum(item.toi_seconds for item in player_stats) / 60
        points = sum(item.points for item in player_stats)
        shots_on_goal = sum(item.shots_on_goal for item in player_stats)
        blocked_shots = sum(item.blocked_shots for item in player_stats)
        takeaways = sum(item.takeaways for item in player_stats)
        hits = sum(item.hits for item in player_stats)
        useful_actions = sum(_useful_actions(item) for item in player_stats)
        per_20 = 0.0 if minutes == 0 else useful_actions / minutes * 20
        first = player_stats[0]
        rows.append(
            PlayerValueEvidenceRow(
                player_name=first.player_name,
                position=first.position,
                games=len(player_stats),
                minutes=minutes,
                points=points,
                shots_on_goal=shots_on_goal,
                blocked_shots=blocked_shots,
                takeaways=takeaways,
                hits=hits,
                useful_actions=useful_actions,
                useful_actions_per_20=per_20,
            )
        )
    return rows


def _useful_actions(stat: PlayerGameStat) -> float:
    return (
        stat.points * 3
        + stat.shots_on_goal
        + stat.blocked_shots
        + stat.takeaways
        + stat.hits * 0.5
    )
