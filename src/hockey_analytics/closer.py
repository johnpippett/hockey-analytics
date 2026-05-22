from __future__ import annotations

from collections import defaultdict

from hockey_analytics.chaos_recovery import PRESSURE_EVENTS
from hockey_analytics.models import CloserEvidenceRow, CloserFinding, PlayByPlayEvent, PlayerGameStat

# Last 5 minutes of a 20-minute period: 15:00 elapsed = 900 seconds
LAST_FIVE_MINUTES_START = 900

# Minimum games with crunch-time data to show the insight
MIN_GAMES = 3

# Minimum crunch-time events for a player to qualify as a "closer"
MIN_CRUNCH_EVENTS = 2


def build_closer_finding(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    player_stats: list[PlayerGameStat] | None = None,
) -> CloserFinding | None:
    crunch_events = _filter_crunch_time_events(events, team=team)
    all_pressure_events = _filter_pressure_events(events, team=team)

    games_with_data = _games_with_crunch_data(crunch_events)
    if len(games_with_data) < MIN_GAMES:
        return None

    name_lookup = _build_player_name_lookup(player_stats) if player_stats else {}

    player_crunch: dict[str, list[PlayByPlayEvent]] = defaultdict(list)
    for event in crunch_events:
        name = _resolve_player_name(event, name_lookup)
        player_crunch[name].append(event)

    player_total: dict[str, list[PlayByPlayEvent]] = defaultdict(list)
    for event in all_pressure_events:
        name = _resolve_player_name(event, name_lookup)
        player_total[name].append(event)

    rows = _build_evidence_rows(player_crunch, player_total)
    qualified = [
        row
        for row in rows
        if row.player_name != "Unknown" and row.crunch_time_events >= MIN_CRUNCH_EVENTS
    ]
    if not qualified:
        return None

    ranked = _rank_closer_rows(qualified)
    closer = ranked[0]
    context_rows = ranked[:5]

    value = _build_value_line(closer)
    detail = _build_detail(len(games_with_data), closer)
    evidence = (
        "Crunch time is the last 5 minutes of the third period. "
        "Pressure events are goals, shots, missed shots, blocked shots, and penalties drawn. "
        "Clutch ratio is a player's crunch-time events divided by their total pressure events "
        "across all periods, so a higher ratio means more of their pressure comes late. "
        "Rows without a resolved player name are excluded from the closer call."
    )

    return CloserFinding(
        title="Who's The Closer?",
        value=value,
        detail=detail,
        evidence=evidence,
        evidence_rows=context_rows,
    )


def _filter_pressure_events(
    events: list[PlayByPlayEvent],
    *,
    team: str,
) -> list[PlayByPlayEvent]:
    """All pressure events for the target team, any period."""
    return [
        event
        for event in events
        if event.team == team
        and event.event_type in PRESSURE_EVENTS
    ]


def _filter_crunch_time_events(
    events: list[PlayByPlayEvent],
    *,
    team: str,
) -> list[PlayByPlayEvent]:
    return [
        event
        for event in events
        if event.team == team
        and event.period == 3
        and event.seconds_elapsed >= LAST_FIVE_MINUTES_START
        and event.event_type in PRESSURE_EVENTS
    ]


def _games_with_crunch_data(events: list[PlayByPlayEvent]) -> set[int]:
    return {event.game_id for event in events}


def _build_player_name_lookup(stats: list[PlayerGameStat]) -> dict[int, str]:
    """Build a player_id -> player_name mapping from boxscore stats."""
    return {stat.player_id: stat.player_name for stat in stats if stat.player_id is not None}


def _resolve_player_name(
    event: PlayByPlayEvent,
    name_lookup: dict[int, str],
) -> str:
    if event.player_name:
        return event.player_name
    # Try to resolve from player_id via boxscore data
    if event.player_id and event.player_id in name_lookup:
        return name_lookup[event.player_id]
    # Fallback: extract from description (for test fixtures)
    # Live NHL API descriptions look like "COL shot P3 15:00" — no player names
    # Test fixtures may have "Makar shot" or similar
    parts = event.description.split()
    for part in parts:
        # Skip period markers (P1, P2, P3, P4, P5)
        if len(part) == 2 and part[0] == "P" and part[1].isdigit():
            continue
        # Skip time stamps (15:00, 5:30, etc.)
        if ":" in part:
            continue
        # Skip common event words (with/without punctuation)
        if part.rstrip(".") in {
            "shot", "goal", "blocked", "missed", "penalty", "by", "the",
            "draws", "drawn", "block",
        }:
            continue
        # Skip team abbreviations (3-4 uppercase letters)
        if len(part) <= 4 and part.isupper():
            continue
        # First capitalized word that looks like a name
        if part[0].isupper() and len(part) >= 2:
            return part
    return "Unknown"


def _build_evidence_rows(
    player_crunch: dict[str, list[PlayByPlayEvent]],
    player_total: dict[str, list[PlayByPlayEvent]],
) -> list[CloserEvidenceRow]:
    rows: list[CloserEvidenceRow] = []

    for player_name, player_events in player_crunch.items():
        crunch_count = len(player_events)
        total_count = len(player_total.get(player_name, []))
        ratio = crunch_count / total_count if total_count > 0 else 0.0
        rows.append(
            CloserEvidenceRow(
                player_name=player_name,
                crunch_time_events=crunch_count,
                total_events=total_count,
                clutch_ratio=round(ratio, 2),
            )
        )
    return rows


def _rank_closer_rows(rows: list[CloserEvidenceRow]) -> list[CloserEvidenceRow]:
    return sorted(
        rows,
        key=lambda row: (row.crunch_time_events, row.clutch_ratio, row.total_events),
        reverse=True,
    )


def _build_value_line(closer: CloserEvidenceRow) -> str:
    return f"{closer.player_name} is Colorado's late-pressure closer"


def _build_detail(game_count: int, closer: CloserEvidenceRow) -> str:
    return (
        f"Across {game_count} games, {closer.player_name} generated "
        f"{closer.crunch_time_events} resolved Colorado pressure plays in the final five "
        "minutes of the third period. This is not a goal-scoring award; it asks who most "
        "often keeps the puck moving toward danger when the clock is winding down."
    )
