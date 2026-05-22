from __future__ import annotations

from collections import defaultdict

from hockey_analytics.models import PlayerGameStat, QuietWeightEvidenceRow, QuietWeightFinding


def build_quiet_weight_finding(
    stats: list[PlayerGameStat],
    *,
    min_minutes: int = 60,
) -> QuietWeightFinding | None:
    rows = _aggregate_quiet_rows(stats)
    qualified = [row for row in rows if row.minutes >= min_minutes]
    if not qualified:
        return None

    ranked = sorted(qualified, key=lambda row: row.quiet_plays_per_20, reverse=True)
    leader = ranked[0]
    return QuietWeightFinding(
        title="Who Is Carrying Quiet Weight?",
        value=f"{leader.player_name} is doing the work that does not hit the scoresheet",
        detail=(
            f"{leader.player_name} has {leader.quiet_plays:.1f} useful plays that are not points: "
            "shots, blocks, takeaways, and physical plays. That is the kind of work that can "
            "turn a loose shift into an Avs shift without showing up as a goal or assist."
        ),
        evidence=(
            "Quiet plays count shots, blocks, takeaways, and some physical play. "
            "Points are shown, but they are not part of this ranking."
        ),
        evidence_rows=ranked[:6],
    )


def _aggregate_quiet_rows(stats: list[PlayerGameStat]) -> list[QuietWeightEvidenceRow]:
    grouped: dict[int, list[PlayerGameStat]] = defaultdict(list)
    for stat in stats:
        grouped[stat.player_id].append(stat)

    rows: list[QuietWeightEvidenceRow] = []
    for player_stats in grouped.values():
        minutes = sum(item.toi_seconds for item in player_stats) / 60
        points = sum(item.points for item in player_stats)
        shots_on_goal = sum(item.shots_on_goal for item in player_stats)
        blocked_shots = sum(item.blocked_shots for item in player_stats)
        takeaways = sum(item.takeaways for item in player_stats)
        hits = sum(item.hits for item in player_stats)
        quiet_plays = shots_on_goal + blocked_shots + takeaways + hits * 0.5
        per_20 = 0.0 if minutes == 0 else quiet_plays / minutes * 20
        first = player_stats[0]
        rows.append(
            QuietWeightEvidenceRow(
                player_name=first.player_name,
                position=first.position,
                games=len(player_stats),
                minutes=minutes,
                points=points,
                shots_on_goal=shots_on_goal,
                blocked_shots=blocked_shots,
                takeaways=takeaways,
                hits=hits,
                quiet_plays=quiet_plays,
                quiet_plays_per_20=per_20,
            )
        )
    return rows
