from __future__ import annotations

from collections.abc import Iterable

from hockey_analytics.models import GameSummary, InsightCard


def build_team_insights(games: Iterable[GameSummary], max_cards: int = 4) -> list[InsightCard]:
    completed = [game for game in games if game.is_completed]
    if not completed:
        return []

    cards: list[InsightCard] = []
    recent = completed[-10:]
    points = sum(game.points_earned for game in recent)
    possible_points = len(recent) * 2
    wins = sum(1 for game in recent if game.result == "W")
    goal_diff = sum(game.goal_differential or 0 for game in recent)
    cards.append(
        InsightCard(
            title="Recent form",
            value=f"{points}/{possible_points} pts",
            detail=f"{wins}-{len(recent) - wins} over the latest {len(recent)} completed games.",
            evidence=f"Goal differential in that span: {goal_diff:+d}.",
        )
    )

    shot_games = [
        game for game in completed if game.shots_for is not None and game.shots_against is not None
    ]
    outshot_wins = [
        game for game in shot_games if game.result == "W" and game.shots_for < game.shots_against
    ]
    outshoot_losses = [
        game for game in shot_games if game.result != "W" and game.shots_for > game.shots_against
    ]
    if outshot_wins or outshoot_losses:
        cards.append(
            InsightCard(
                title="Shot volume did not tell the whole story",
                value=f"{len(outshot_wins)} outshot wins",
                detail=f"{len(outshoot_losses)} losses or overtime losses came while winning shot volume.",
                evidence=_opponent_list("Outshot wins", outshot_wins)
                + "; "
                + _opponent_list("shot-volume losses", outshoot_losses),
            )
        )

    power_play_games = [
        game
        for game in completed
        if game.power_play_goals_for is not None and game.power_play_opportunities_for
    ]
    if power_play_games:
        pp_goals = sum(game.power_play_goals_for or 0 for game in power_play_games)
        pp_chances = sum(game.power_play_opportunities_for or 0 for game in power_play_games)
        rate = pp_goals / pp_chances
        win_pp_goals = sum(
            game.power_play_goals_for or 0 for game in power_play_games if game.result == "W"
        )
        cards.append(
            InsightCard(
                title="Power play leverage",
                value=f"{rate:.0%}",
                detail=f"{win_pp_goals} of {pp_goals} power-play goals came in wins.",
                evidence=f"{pp_goals} goals on {pp_chances} opportunities in games with power-play data.",
            )
        )

    one_goal_games = [
        game for game in completed if game.goal_differential is not None and abs(game.goal_differential) == 1
    ]
    if one_goal_games:
        one_goal_points = sum(game.points_earned for game in one_goal_games)
        cards.append(
            InsightCard(
                title="Thin-margin games",
                value=f"{one_goal_points}/{len(one_goal_games) * 2} pts",
                detail="Close games are separated before multi-goal results flatten the story.",
                evidence=_opponent_list("One-goal games", one_goal_games),
            )
        )

    return cards[:max_cards]


def _opponent_list(label: str, games: list[GameSummary]) -> str:
    if not games:
        return f"{label}: none"
    return f"{label}: " + ", ".join(f"{game.opponent} {game.date}" for game in games)
