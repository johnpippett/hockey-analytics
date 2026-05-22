from __future__ import annotations

from dataclasses import dataclass

from hockey_analytics.models import ChaosRecoveryFinding, PlayByPlayEvent, RecoveryEvidenceRow

PRESSURE_EVENTS = {"shot", "missed_shot", "blocked_shot", "goal", "penalty_drawn"}


@dataclass(frozen=True)
class ChaosRecoveryConfig:
    max_seconds: int = 120
    max_events: int = 6
    min_windows: int = 5


@dataclass(frozen=True)
class RecoveryWindow:
    trigger: PlayByPlayEvent
    events: list[PlayByPlayEvent]


@dataclass(frozen=True)
class ClassifiedRecoveryWindow:
    trigger: PlayByPlayEvent
    events: list[PlayByPlayEvent]
    classification: str
    next_pressure_event: PlayByPlayEvent | None
    seconds_to_next_pressure: int | None


def extract_goal_against_windows(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    config: ChaosRecoveryConfig,
) -> list[RecoveryWindow]:
    ordered = sorted(events, key=lambda item: (item.game_id, item.period, item.seconds_elapsed, item.event_id))
    windows: list[RecoveryWindow] = []
    for index, trigger in enumerate(ordered):
        if trigger.event_type != "goal" or trigger.team == team:
            continue
        window_events: list[PlayByPlayEvent] = []
        for item in ordered[index + 1 :]:
            if item.game_id != trigger.game_id or item.period != trigger.period:
                break
            if item.seconds_elapsed - trigger.seconds_elapsed > config.max_seconds:
                break
            if len(window_events) >= config.max_events:
                break
            window_events.append(item)
        windows.append(RecoveryWindow(trigger=trigger, events=window_events))
    return windows


def classify_recovery_windows(
    windows: list[RecoveryWindow],
    *,
    team: str,
) -> list[ClassifiedRecoveryWindow]:
    return [_classify_window(window, team=team) for window in windows]


def build_chaos_recovery_finding(
    events: list[PlayByPlayEvent],
    *,
    team: str,
    config: ChaosRecoveryConfig,
) -> ChaosRecoveryFinding | None:
    windows = extract_goal_against_windows(events, team=team, config=config)
    if len(windows) < config.min_windows:
        return None

    classified = classify_recovery_windows(windows, team=team)
    pressure_for = [window for window in classified if window.classification == "for"]
    pressure_against = [window for window in classified if window.classification == "against"]
    neutral = [window for window in classified if window.classification == "neutral"]
    total = len(classified)

    if len(pressure_for) >= len(pressure_against):
        value = "After getting scored on, Colorado usually punches back first"
        detail = (
            f"After {total} goals against, Colorado created the next dangerous moment "
            f"{len(pressure_for)} times. In plain English: they usually did not let one "
            "goal against turn into the next opponent wave."
        )
    else:
        value = "After getting scored on, Colorado is still getting stuck too often"
        detail = (
            f"After {total} goals against, the opponent created the next dangerous moment "
            f"{len(pressure_against)} times. That means the Avs often needed longer to stop "
            "the game from snowballing."
        )

    evidence = (
        f"After {total} goals against, the Avs answered first {len(pressure_for)} times. "
        f"The other team kept coming {len(pressure_against)} times; {len(neutral)} went quiet."
    )
    return ChaosRecoveryFinding(
        title="Do They Answer Back?",
        value=value,
        detail=detail,
        evidence=evidence,
        evidence_rows=[_evidence_row(window) for window in classified],
    )


def _classify_window(window: RecoveryWindow, *, team: str) -> ClassifiedRecoveryWindow:
    for item in window.events:
        if item.event_type not in PRESSURE_EVENTS:
            continue
        classification = "for" if item.team == team else "against"
        return ClassifiedRecoveryWindow(
            trigger=window.trigger,
            events=window.events,
            classification=classification,
            next_pressure_event=item,
            seconds_to_next_pressure=item.seconds_elapsed - window.trigger.seconds_elapsed,
        )
    return ClassifiedRecoveryWindow(
        trigger=window.trigger,
        events=window.events,
        classification="neutral",
        next_pressure_event=None,
        seconds_to_next_pressure=None,
    )


def _evidence_row(window: ClassifiedRecoveryWindow) -> RecoveryEvidenceRow:
    next_event = window.next_pressure_event.description if window.next_pressure_event else "No pressure event"
    return RecoveryEvidenceRow(
        game_id=window.trigger.game_id,
        period=window.trigger.period,
        trigger_time=_clock(window.trigger.seconds_elapsed),
        trigger=window.trigger.description,
        next_event=next_event,
        seconds_to_next_pressure=window.seconds_to_next_pressure,
        classification=_classification_label(window.classification),
    )


def _classification_label(classification: str) -> str:
    if classification == "for":
        return "Avs pushed back"
    if classification == "against":
        return "Other team kept coming"
    return "Nothing really happened"


def _clock(seconds_elapsed: int) -> str:
    minutes = seconds_elapsed // 60
    seconds = seconds_elapsed % 60
    return f"{minutes:02d}:{seconds:02d}"
