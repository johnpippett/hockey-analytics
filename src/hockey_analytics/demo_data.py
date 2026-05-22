from __future__ import annotations

from hockey_analytics.models import GameSummary, PlayByPlayEvent


def avalanche_demo_games() -> list[GameSummary]:
    """Small synthetic fixture for local UI development, not published team stats."""
    return [
        GameSummary(1, "2026-04-03", "DAL", "home", "W", 4, 2, 28, 35, 1, 3),
        GameSummary(2, "2026-04-05", "MIN", "away", "L", 2, 5, 36, 25, 0, 2),
        GameSummary(3, "2026-04-08", "VGK", "home", "W", 5, 4, 31, 30, 2, 4),
        GameSummary(4, "2026-04-10", "LAK", "away", "OTL", 3, 4, 34, 32, 1, 2),
        GameSummary(5, "2026-04-12", "UTA", "home", "W", 3, 1, 25, 29, 0, 1),
        GameSummary(6, "2026-04-15", "EDM", "away", "W", 6, 3, 38, 33, 2, 5),
        GameSummary(7, "2026-04-18", "WPG", "home", "L", 1, 2, 41, 24, 0, 3),
        GameSummary(8, "2026-04-21", "STL", "away", "W", 4, 3, 27, 31, 1, 2),
    ]


def avalanche_demo_play_by_play() -> list[PlayByPlayEvent]:
    """Synthetic normalized event stream for the first deeper insight module."""
    return [
        PlayByPlayEvent(2025020001, 1, 1, 100, "DAL", "goal", "DAL goal"),
        PlayByPlayEvent(2025020001, 2, 1, 125, "COL", "shot", "COL rush shot"),
        PlayByPlayEvent(2025020002, 1, 1, 400, "MIN", "goal", "MIN goal"),
        PlayByPlayEvent(2025020002, 2, 1, 445, "MIN", "shot", "MIN slot shot"),
        PlayByPlayEvent(2025020003, 1, 2, 50, "VGK", "goal", "VGK goal"),
        PlayByPlayEvent(2025020003, 2, 2, 82, "COL", "blocked_shot", "COL point shot blocked"),
        PlayByPlayEvent(2025020004, 1, 2, 300, "LAK", "goal", "LAK goal"),
        PlayByPlayEvent(2025020004, 2, 2, 335, "COL", "penalty_drawn", "COL draws penalty"),
        PlayByPlayEvent(2025020005, 1, 3, 60, "STL", "goal", "STL goal"),
        PlayByPlayEvent(2025020005, 2, 3, 92, "STL", "shot", "STL rebound chance"),
        PlayByPlayEvent(2025020006, 1, 3, 500, "WPG", "goal", "WPG goal"),
        PlayByPlayEvent(2025020006, 2, 3, 530, "COL", "hit", "COL hit"),
    ]
