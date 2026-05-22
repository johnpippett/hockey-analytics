from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GameSummary:
    game_id: int
    date: str
    opponent: str
    home_away: str
    result: str
    goals_for: int | None = None
    goals_against: int | None = None
    shots_for: int | None = None
    shots_against: int | None = None
    power_play_goals_for: int | None = None
    power_play_opportunities_for: int | None = None

    @property
    def is_completed(self) -> bool:
        return self.result in {"W", "L", "OTL", "SOL"}

    @property
    def points_earned(self) -> int:
        if self.result == "W":
            return 2
        if self.result in {"OTL", "SOL"}:
            return 1
        return 0

    @property
    def goal_differential(self) -> int | None:
        if self.goals_for is None or self.goals_against is None:
            return None
        return self.goals_for - self.goals_against


@dataclass(frozen=True)
class InsightCard:
    title: str
    value: str
    detail: str
    evidence: str


@dataclass(frozen=True)
class PlayByPlayEvent:
    game_id: int
    event_id: int
    period: int
    seconds_elapsed: int
    team: str
    event_type: str
    description: str
    player_id: int | None = None
    player_name: str | None = None


@dataclass(frozen=True)
class RecoveryEvidenceRow:
    game_id: int
    period: int
    trigger_time: str
    trigger: str
    next_event: str
    seconds_to_next_pressure: int | None
    classification: str


@dataclass(frozen=True)
class ChaosRecoveryFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[RecoveryEvidenceRow]


@dataclass(frozen=True)
class PlayerGameStat:
    game_id: int
    player_id: int
    player_name: str
    team: str
    position: str
    toi_seconds: int
    points: int
    shots_on_goal: int
    blocked_shots: int
    hits: int
    takeaways: int
    plus_minus: int


@dataclass(frozen=True)
class PlayerValueEvidenceRow:
    player_name: str
    position: str
    games: int
    minutes: float
    points: int
    shots_on_goal: int
    blocked_shots: int
    takeaways: int
    hits: int
    useful_actions: float
    useful_actions_per_20: float


@dataclass(frozen=True)
class PlayerValueFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[PlayerValueEvidenceRow]


@dataclass(frozen=True)
class SalaryCapHit:
    player_name: str
    position: str
    cap_hit_usd: int
    season: str
    source: str
    source_url: str


@dataclass(frozen=True)
class PlayerCostEvidenceRow:
    player_name: str
    cap_hit_usd: int
    minutes: float
    useful_actions: float
    useful_actions_per_million: float


@dataclass(frozen=True)
class PlayerCostFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[PlayerCostEvidenceRow]


@dataclass(frozen=True)
class TeamSegmentEvidenceRow:
    segment: str
    pressure_for: int
    pressure_against: int
    pressure_share: float
    share_delta: float


@dataclass(frozen=True)
class TeamSegmentFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[TeamSegmentEvidenceRow]


@dataclass(frozen=True)
class TeamPressureEvidenceRow:
    label: str
    pressure_for: int
    pressure_against: int
    pressure_share: float
    share_delta: float


@dataclass(frozen=True)
class TeamPressureFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[TeamPressureEvidenceRow]


@dataclass(frozen=True)
class QuietWeightEvidenceRow:
    player_name: str
    position: str
    games: int
    minutes: float
    points: int
    shots_on_goal: int
    blocked_shots: int
    takeaways: int
    hits: int
    quiet_plays: float
    quiet_plays_per_20: float


@dataclass(frozen=True)
class QuietWeightFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[QuietWeightEvidenceRow]


@dataclass(frozen=True)
class GroupCostEvidenceRow:
    group_name: str
    players: str
    cap_hit_usd: int
    minutes: float
    useful_actions: float
    useful_actions_per_million: float


@dataclass(frozen=True)
class GroupCostFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[GroupCostEvidenceRow]


@dataclass(frozen=True)
class TroubleResponseEvidenceRow:
    game_id: int
    period: int
    trigger_time: str
    trigger: str
    next_event: str
    seconds_to_next_pressure: int | None
    classification: str


@dataclass(frozen=True)
class TroubleResponseFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[TroubleResponseEvidenceRow]


@dataclass(frozen=True)
class CloserEvidenceRow:
    player_name: str
    crunch_time_events: int
    total_events: int
    clutch_ratio: float


@dataclass(frozen=True)
class CloserFinding:
    title: str
    value: str
    detail: str
    evidence: str
    evidence_rows: list[CloserEvidenceRow]
