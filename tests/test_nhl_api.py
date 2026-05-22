import unittest
from datetime import date

from hockey_analytics.nhl_api import (
    current_nhl_season,
    normalize_gamecenter_play_by_play,
    normalize_schedule_games,
)


class NHLApiTests(unittest.TestCase):
    def test_current_nhl_season_uses_hockey_year_boundary(self) -> None:
        self.assertEqual(current_nhl_season(date(2026, 5, 19)), 20252026)
        self.assertEqual(current_nhl_season(date(2026, 10, 1)), 20262027)

    def test_normalize_schedule_games_keeps_team_perspective(self) -> None:
        payload = {
            "games": [
                {
                    "id": 2025020001,
                    "gameDate": "2026-04-01",
                    "gameState": "OFF",
                    "homeTeam": {"abbrev": "COL", "score": 4},
                    "awayTeam": {"abbrev": "DAL", "score": 2},
                },
                {
                    "id": 2025020002,
                    "gameDate": "2026-04-02",
                    "gameState": "FUT",
                    "homeTeam": {"abbrev": "MIN"},
                    "awayTeam": {"abbrev": "COL"},
                },
            ]
        }

        games = normalize_schedule_games(payload, "COL")

        self.assertEqual(games[0].opponent, "DAL")
        self.assertEqual(games[0].home_away, "home")
        self.assertEqual(games[0].result, "W")
        self.assertEqual(games[1].opponent, "MIN")
        self.assertEqual(games[1].home_away, "away")
        self.assertEqual(games[1].result, "TBD")

    def test_normalize_gamecenter_play_by_play_maps_event_owner_to_abbrev(self) -> None:
        payload = {
            "id": 2025020001,
            "homeTeam": {"id": 21, "abbrev": "COL"},
            "awayTeam": {"id": 25, "abbrev": "DAL"},
            "plays": [
                {
                    "eventId": 10,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "01:40",
                    "typeDescKey": "goal",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 11,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "02:05",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 21},
                },
                {
                    "eventId": 12,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "02:25",
                    "typeDescKey": "blocked-shot",
                    "details": {"eventOwnerTeamId": 21},
                },
            ],
        }

        events = normalize_gamecenter_play_by_play(payload)

        self.assertEqual([event.team for event in events], ["DAL", "COL", "COL"])
        self.assertEqual([event.event_type for event in events], ["goal", "shot", "blocked_shot"])
        self.assertEqual(events[0].seconds_elapsed, 100)
        self.assertEqual(events[0].description, "DAL goal P1 01:40")

    def test_normalize_gamecenter_play_by_play_treats_opponent_penalty_as_drawn(self) -> None:
        payload = {
            "id": 2025020001,
            "homeTeam": {"id": 21, "abbrev": "COL"},
            "awayTeam": {"id": 25, "abbrev": "DAL"},
            "plays": [
                {
                    "eventId": 20,
                    "periodDescriptor": {"number": 2},
                    "timeInPeriod": "05:00",
                    "typeDescKey": "penalty",
                    "details": {"eventOwnerTeamId": 25},
                }
            ],
        }

        events = normalize_gamecenter_play_by_play(payload)

        self.assertEqual(events[0].team, "COL")
        self.assertEqual(events[0].event_type, "penalty_drawn")
        self.assertEqual(events[0].description, "COL penalty drawn P2 05:00")


if __name__ == "__main__":
    unittest.main()
