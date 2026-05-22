from __future__ import annotations

from dataclasses import dataclass

from hockey_analytics.chaos_recovery import PRESSURE_EVENTS
from hockey_analytics.models import PlayByPlayEvent, TroubleResponseEvidenceRow, TroubleResponseFinding


@dataclass(frozen=True)
class TroubleBurst:
    first_event: PlayByPlayEvent
    second_event: PlayByPlayEvent
    next_pressure_event: PlayByPlayEvent | None


def build_trouble_response_finding(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    burst_seconds: int = 45,
    response_seconds: int = 90,
    min_bursts: int = 5,
) -> TroubleResponseFinding | None:
    bursts = _extract_trouble_bursts(
        events,
        team=team.upper(),
        burst_seconds=burst_seconds,
        response_seconds=response_seconds,
    )
    if len(bursts) < min_bursts:
        return None

    settled = [burst for burst in bursts if burst.next_pressure_event and burst.next_pressure_event.team == team.upper()]
    settled_count = len(settled)
    total = len(bursts)
    if settled_count * 2 >= total:
        value = "Colorado usually stops the next wave after trouble starts"
    else:
        value = "When pressure stacks up, Colorado is still getting pinned too often"
    return TroubleResponseFinding(
        title="The Shift After Trouble",
        value=value,
        detail=(
            f"A trouble burst means the opponent created two pressure plays within 45 seconds. "
            f"Colorado answered with the next pressure play {settled_count} times in {total} bursts; "
            "the rest either stayed messy or tilted back toward the opponent."
        ),
        evidence=(
            "A trouble burst is two opponent pressure plays within 45 seconds. "
            "The response window looks 90 seconds after the second pressure play."
        ),
        evidence_rows=[_evidence_row(burst, team=team.upper()) for burst in bursts[:10]],
    )


def _extract_trouble_bursts(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    burst_seconds: int,
    response_seconds: int,
) -> list[TroubleBurst]:
    ordered = [
        event
        for event in sorted(events, key=lambda item: (item.game_id, item.period, item.seconds_elapsed, item.event_id))
        if event.event_type in PRESSURE_EVENTS
    ]
    bursts: list[TroubleBurst] = []
    used_burst_event_ids: set[tuple[int, int]] = set()
    skip_until: dict[tuple[int, int], int] = {}
    for index, first in enumerate(ordered):
        segment_key = (first.game_id, first.period)
        if first.seconds_elapsed <= skip_until.get(segment_key, -1):
            continue
        first_key = (first.game_id, first.event_id)
        if first_key in used_burst_event_ids:
            continue
        if first.team == team:
            continue
        second = _next_opponent_pressure(ordered[index + 1 :], first, team=team, burst_seconds=burst_seconds)
        if second is None:
            continue
        second_key = (second.game_id, second.event_id)
        if second_key in used_burst_event_ids:
            continue
        used_burst_event_ids.add(first_key)
        used_burst_event_ids.add(second_key)
        next_pressure = _next_pressure_after(ordered, second, response_seconds=response_seconds)
        bursts.append(TroubleBurst(first_event=first, second_event=second, next_pressure_event=next_pressure))
        skip_until[segment_key] = second.seconds_elapsed + response_seconds
    return bursts


def _next_opponent_pressure(
    candidates: list[PlayByPlayEvent],
    first: PlayByPlayEvent,
    *,
    team: str,
    burst_seconds: int,
) -> PlayByPlayEvent | None:
    for item in candidates:
        if item.game_id != first.game_id or item.period != first.period:
            break
        if item.seconds_elapsed - first.seconds_elapsed > burst_seconds:
            break
        if item.team != team:
            return item
    return None


def _next_pressure_after(
    ordered: list[PlayByPlayEvent],
    second: PlayByPlayEvent,
    *,
    response_seconds: int,
) -> PlayByPlayEvent | None:
    for item in ordered:
        if item.game_id != second.game_id or item.period != second.period:
            continue
        if item.seconds_elapsed <= second.seconds_elapsed:
            continue
        if item.seconds_elapsed - second.seconds_elapsed > response_seconds:
            return None
        return item
    return None


def _evidence_row(burst: TroubleBurst, *, team: str) -> TroubleResponseEvidenceRow:
    next_event = burst.next_pressure_event
    if next_event is None:
        classification = "Stayed messy"
        seconds_to_next = None
        next_description = "No answer inside window"
    elif next_event.team == team:
        classification = "Avs settled it"
        seconds_to_next = next_event.seconds_elapsed - burst.second_event.seconds_elapsed
        next_description = next_event.description
    else:
        classification = "Still stuck"
        seconds_to_next = next_event.seconds_elapsed - burst.second_event.seconds_elapsed
        next_description = next_event.description

    return TroubleResponseEvidenceRow(
        game_id=burst.second_event.game_id,
        period=burst.second_event.period,
        trigger_time=_clock(burst.second_event.seconds_elapsed),
        trigger=f"{burst.first_event.description}; {burst.second_event.description}",
        next_event=next_description,
        seconds_to_next_pressure=seconds_to_next,
        classification=classification,
    )


def _clock(seconds_elapsed: int) -> str:
    minutes = seconds_elapsed // 60
    seconds = seconds_elapsed % 60
    return f"{minutes:02d}:{seconds:02d}"
