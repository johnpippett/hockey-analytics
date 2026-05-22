from __future__ import annotations

import json
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from hockey_analytics.models import GameSummary, PlayerGameStat, PlayByPlayEvent

NHL_API_BASE_URL = "https://api-web.nhle.com/v1"
DEFAULT_TEAM = "COL"
DEFAULT_TIMEOUT_SECONDS = 20


class NHLApiError(RuntimeError):
    pass


class NHLApiClient:
    def __init__(
        self,
        *,
        cache_dir: Path = Path("data/raw/nhl"),
        base_url: str = NHL_API_BASE_URL,
        min_interval_seconds: float = 0.5,
    ) -> None:
        self.cache_dir = cache_dir
        self.base_url = base_url.rstrip("/")
        self.min_interval_seconds = min_interval_seconds
        self._last_request_at = 0.0

    def club_schedule_season(self, team: str, season: int) -> dict[str, Any]:
        path = f"/club-schedule-season/{team.upper()}/{season}"
        return self.fetch_json(path, cache_name=f"{team.upper()}-{season}-schedule.json")

    def gamecenter_boxscore(self, game_id: int) -> dict[str, Any]:
        path = f"/gamecenter/{game_id}/boxscore"
        return self.fetch_json(path, cache_name=f"gamecenter-{game_id}-boxscore.json")

    def gamecenter_play_by_play(self, game_id: int) -> dict[str, Any]:
        path = f"/gamecenter/{game_id}/play-by-play"
        return self.fetch_json(path, cache_name=f"gamecenter-{game_id}-play-by-play.json")

    def fetch_json(
        self,
        path: str,
        *,
        cache_name: str,
        max_age: timedelta = timedelta(hours=24),
    ) -> dict[str, Any]:
        cache_path = self.cache_dir / cache_name
        if _cache_fresh(cache_path, max_age):
            return json.loads(cache_path.read_text(encoding="utf-8"))

        elapsed = time.monotonic() - self._last_request_at
        if elapsed < self.min_interval_seconds:
            time.sleep(self.min_interval_seconds - elapsed)

        url = f"{self.base_url}/{path.lstrip('/')}"
        request = Request(url, headers={"User-Agent": "hockey-analytics-local/0.1"})
        try:
            with urlopen(request, timeout=DEFAULT_TIMEOUT_SECONDS) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            if cache_path.exists():
                return json.loads(cache_path.read_text(encoding="utf-8"))
            raise NHLApiError(f"Failed to fetch NHL API path {path!r}: {exc}") from exc

        self._last_request_at = time.monotonic()
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return payload


def current_nhl_season(today: date | None = None) -> int:
    current = today or date.today()
    start_year = current.year if current.month >= 9 else current.year - 1
    return int(f"{start_year}{start_year + 1}")


def normalize_schedule_games(payload: dict[str, Any], team: str) -> list[GameSummary]:
    team = team.upper()
    games: list[GameSummary] = []
    for item in payload.get("games", []):
        home = item.get("homeTeam", {})
        away = item.get("awayTeam", {})
        home_abbrev = _team_abbrev(home)
        away_abbrev = _team_abbrev(away)
        if team not in {home_abbrev, away_abbrev}:
            continue

        is_home = team == home_abbrev
        team_side = home if is_home else away
        opponent_side = away if is_home else home
        goals_for = team_side.get("score")
        goals_against = opponent_side.get("score")
        result = _result_from_score(goals_for, goals_against, item.get("gameState"))
        games.append(
            GameSummary(
                game_id=int(item["id"]),
                date=str(item.get("gameDate", "")),
                opponent=_team_abbrev(opponent_side),
                home_away="home" if is_home else "away",
                result=result,
                goals_for=goals_for,
                goals_against=goals_against,
            )
        )
    return games


def normalize_gamecenter_play_by_play(payload: dict[str, Any]) -> list[PlayByPlayEvent]:
    game_id = int(payload["id"])
    team_lookup = _team_id_lookup(payload)
    events: list[PlayByPlayEvent] = []
    for item in payload.get("plays", []):
        event_type = _normalize_play_type(item.get("typeDescKey"))
        if event_type is None:
            continue

        details = item.get("details") or {}
        owner_team_id = details.get("eventOwnerTeamId")
        team = team_lookup.get(owner_team_id, "")
        if event_type == "penalty_drawn":
            team = _opponent_abbrev(team_lookup, owner_team_id)

        period = int((item.get("periodDescriptor") or {}).get("number") or 0)
        time_in_period = str(item.get("timeInPeriod") or "00:00")
        player_id, player_name = _extract_event_player(details, event_type, owner_team_id)
        events.append(
            PlayByPlayEvent(
                game_id=game_id,
                event_id=int(item["eventId"]),
                period=period,
                seconds_elapsed=_time_to_seconds(time_in_period),
                team=team,
                event_type=event_type,
                description=_event_description(team, event_type, period, time_in_period, player_name),
                player_id=player_id,
                player_name=player_name,
            )
        )
    return events


def normalize_gamecenter_boxscore_skater_stats(
    payload: dict[str, Any],
    *,
    team: str,
) -> list[PlayerGameStat]:
    game_id = int(payload["id"])
    target_side = _side_for_team(payload, team)
    if target_side is None:
        return []

    side_stats = (payload.get("playerByGameStats") or {}).get(target_side) or {}
    rows = []
    for group in ("forwards", "defense"):
        for item in side_stats.get(group, []):
            rows.append(
                PlayerGameStat(
                    game_id=game_id,
                    player_id=int(item["playerId"]),
                    player_name=_localized_name(item.get("name")),
                    team=team.upper(),
                    position=str(item.get("position") or ""),
                    toi_seconds=_time_to_seconds(str(item.get("toi") or "00:00")),
                    points=int(item.get("points") or 0),
                    shots_on_goal=int(item.get("sog") or 0),
                    blocked_shots=int(item.get("blockedShots") or 0),
                    hits=int(item.get("hits") or 0),
                    takeaways=int(item.get("takeaways") or 0),
                    plus_minus=int(item.get("plusMinus") or 0),
                )
            )
    return rows


def _cache_fresh(path: Path, max_age: timedelta) -> bool:
    if not path.exists():
        return False
    modified_at = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    return datetime.now(timezone.utc) - modified_at <= max_age


def _team_abbrev(team_payload: dict[str, Any]) -> str:
    abbrev = team_payload.get("abbrev")
    if isinstance(abbrev, str):
        return abbrev.upper()
    return ""


def _team_id_lookup(payload: dict[str, Any]) -> dict[Any, str]:
    lookup: dict[Any, str] = {}
    for side in ("homeTeam", "awayTeam"):
        team_payload = payload.get(side) or {}
        team_id = team_payload.get("id")
        abbrev = _team_abbrev(team_payload)
        if team_id is not None and abbrev:
            lookup[team_id] = abbrev
    return lookup


def _side_for_team(payload: dict[str, Any], team: str) -> str | None:
    team = team.upper()
    for side in ("homeTeam", "awayTeam"):
        if _team_abbrev(payload.get(side) or {}) == team:
            return side
    return None


def _localized_name(value: Any) -> str:
    if isinstance(value, dict):
        default = value.get("default")
        if isinstance(default, str):
            return default
    if isinstance(value, str):
        return value
    return ""


def _opponent_abbrev(team_lookup: dict[Any, str], owner_team_id: Any) -> str:
    for team_id, abbrev in team_lookup.items():
        if team_id != owner_team_id:
            return abbrev
    return ""


def _normalize_play_type(raw_type: Any) -> str | None:
    mapping = {
        "goal": "goal",
        "shot-on-goal": "shot",
        "missed-shot": "missed_shot",
        "blocked-shot": "blocked_shot",
        "penalty": "penalty_drawn",
    }
    return mapping.get(raw_type)


def _time_to_seconds(value: str) -> int:
    minutes, seconds = value.split(":", 1)
    return int(minutes) * 60 + int(seconds)


def _extract_event_player(
    details: dict[str, Any],
    event_type: str,
    owner_team_id: int | None,
) -> tuple[int | None, str | None]:
    """Extract the primary player id and name from play-by-play event details."""
    player_id: int | None = None
    if event_type == "penalty_drawn":
        player_id = details.get("drawnByPlayerId")
    elif event_type in {"shot", "missed_shot", "goal", "penalty"}:
        player_id = details.get("shootingPlayerId")
        if player_id is None:
            player_id = details.get("scoringPlayerId")
    elif event_type == "blocked_shot":
        player_id = details.get("blockingPlayerId")
    elif event_type in {"takeaway", "giveaway", "hit"}:
        player_id = details.get("playerId")
        if player_id is None:
            player_id = details.get("hittingPlayerId")
    # We don't have player names in the play-by-play payload itself.
    # Names can be resolved later by joining with boxscore data.
    return (player_id, None)


def _event_description(
    team: str,
    event_type: str,
    period: int,
    time_in_period: str,
    player_name: str | None = None,
) -> str:
    label = event_type.replace("_", " ")
    if player_name:
        return f"{player_name} {label} P{period} {time_in_period}".strip()
    return f"{team} {label} P{period} {time_in_period}".strip()


def _result_from_score(goals_for: Any, goals_against: Any, game_state: Any) -> str:
    if game_state not in {"FINAL", "OFF"} or goals_for is None or goals_against is None:
        return "TBD"
    return "W" if goals_for > goals_against else "L"
