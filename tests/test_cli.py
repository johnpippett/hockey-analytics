import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hockey_analytics import cli


class FakeNHLApiClient:
    def club_schedule_season(self, team: str, season: int) -> dict:
        return {
            "games": [
                {
                    "id": 2025020001 + index,
                    "gameDate": "2026-04-01",
                    "gameState": "OFF",
                    "homeTeam": {"abbrev": team, "score": 2},
                    "awayTeam": {"abbrev": "DAL", "score": 1},
                }
                for index in range(24)
            ]
        }

    def gamecenter_play_by_play(self, game_id: int) -> dict:
        return {
            "id": game_id,
            "homeTeam": {"id": 21, "abbrev": "COL"},
            "awayTeam": {"id": 25, "abbrev": "DAL"},
            "plays": [
                {
                    "eventId": 1,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "01:00",
                    "typeDescKey": "goal",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 2,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "01:30",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 21},
                },
                {
                    "eventId": 3,
                    "periodDescriptor": {"number": 1},
                    "timeInPeriod": "02:00",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 4,
                    "periodDescriptor": {"number": 2},
                    "timeInPeriod": "03:00",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 21},
                },
                {
                    "eventId": 5,
                    "periodDescriptor": {"number": 2},
                    "timeInPeriod": "03:30",
                    "typeDescKey": "missed-shot",
                    "details": {"eventOwnerTeamId": 21},
                },
                {
                    "eventId": 6,
                    "periodDescriptor": {"number": 2},
                    "timeInPeriod": "04:00",
                    "typeDescKey": "penalty",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 7,
                    "periodDescriptor": {"number": 2},
                    "timeInPeriod": "04:30",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 8,
                    "periodDescriptor": {"number": 3},
                    "timeInPeriod": "05:00",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 21},
                },
                {
                    "eventId": 9,
                    "periodDescriptor": {"number": 3},
                    "timeInPeriod": "05:30",
                    "typeDescKey": "shot-on-goal",
                    "details": {"eventOwnerTeamId": 25},
                },
                {
                    "eventId": 10,
                    "periodDescriptor": {"number": 3},
                    "timeInPeriod": "05:50",
                    "typeDescKey": "missed-shot",
                    "details": {"eventOwnerTeamId": 25},
                },
            ],
        }

    def gamecenter_boxscore(self, game_id: int) -> dict:
        return {
            "id": game_id,
            "homeTeam": {"abbrev": "COL"},
            "awayTeam": {"abbrev": "DAL"},
            "playerByGameStats": {
                "homeTeam": {
                    "forwards": [
                        {
                            "playerId": 1,
                            "name": {"default": "P. Kelly"},
                            "position": "C",
                            "toi": "15:00",
                            "points": 1,
                            "sog": 3,
                            "blockedShots": 1,
                            "hits": 2,
                            "takeaways": 1,
                            "plusMinus": 1,
                        },
                        {
                            "playerId": 2,
                            "name": {"default": "N. Roy"},
                            "position": "C",
                            "toi": "14:00",
                            "points": 1,
                            "sog": 2,
                            "blockedShots": 1,
                            "hits": 2,
                            "takeaways": 0,
                            "plusMinus": 0,
                        },
                        {
                            "playerId": 3,
                            "name": {"default": "L. O'Connor"},
                            "position": "C",
                            "toi": "13:00",
                            "points": 0,
                            "sog": 2,
                            "blockedShots": 1,
                            "hits": 3,
                            "takeaways": 1,
                            "plusMinus": 0,
                        },
                        {
                            "playerId": 4,
                            "name": {"default": "N. MacKinnon"},
                            "position": "C",
                            "toi": "20:00",
                            "points": 2,
                            "sog": 4,
                            "blockedShots": 0,
                            "hits": 1,
                            "takeaways": 1,
                            "plusMinus": 1,
                        },
                        {
                            "playerId": 5,
                            "name": {"default": "G. Landeskog"},
                            "position": "L",
                            "toi": "18:00",
                            "points": 1,
                            "sog": 3,
                            "blockedShots": 1,
                            "hits": 3,
                            "takeaways": 0,
                            "plusMinus": 1,
                        },
                        {
                            "playerId": 6,
                            "name": {"default": "A. Lehkonen"},
                            "position": "L",
                            "toi": "17:00",
                            "points": 1,
                            "sog": 3,
                            "blockedShots": 1,
                            "hits": 2,
                            "takeaways": 1,
                            "plusMinus": 1,
                        },
                    ],
                    "defense": [],
                    "goalies": [],
                },
                "awayTeam": {"forwards": [], "defense": [], "goalies": []},
            },
        }


class CLITests(unittest.TestCase):
    def test_live_dashboard_uses_nhl_adapter_without_requiring_network(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output = Path(tmp_dir) / "dashboard.html"
            salary_csv = Path(tmp_dir) / "salary.csv"
            salary_csv.write_text(
                "player_name,position,cap_hit_usd,season,source,source_url\n"
                "Parker Kelly,C,1700000,20252026,Test fixture,https://example.com\n"
                "Nicolas Roy,C,3000000,20252026,Test fixture,https://example.com\n"
                "Logan O'Connor,C,2500000,20252026,Test fixture,https://example.com\n"
                "Nathan MacKinnon,C,12600000,20252026,Test fixture,https://example.com\n"
                "Gabriel Landeskog,LW,7000000,20252026,Test fixture,https://example.com\n"
                "Artturi Lehkonen,LW,4500000,20252026,Test fixture,https://example.com\n",
                encoding="utf-8",
            )

            with patch.object(cli, "NHLApiClient", return_value=FakeNHLApiClient()):
                exit_code = cli.main(
                    [
                        "live-dashboard",
                        "--team",
                        "COL",
                        "--season",
                        "20252026",
                        "--games",
                        "24",
                        "--output",
                        str(output),
                        "--salary-csv",
                        str(salary_csv),
                    ]
                )

            html = output.read_text(encoding="utf-8")
            self.assertEqual(exit_code, 0)
            self.assertIn("Do They Answer Back?", html)
            self.assertIn("Who Is Doing The Most With Their Ice?", html)
            self.assertIn("Who Is The Best Bargain?", html)
            self.assertIn("Cheap Line, Expensive Results", html)
            self.assertIn("Who Is Carrying Quiet Weight?", html)
            self.assertIn("The Shift After Trouble", html)
            self.assertIn("Where Do Things Swing?", html)
            self.assertIn("What Is Popping, What Is Dragging?", html)
            self.assertIn("After getting scored on, Colorado", html)
            self.assertIn("Fetched NHL GameCenter data cached locally", html)
            self.assertNotIn("Recent form", html)
            self.assertNotIn("Thin-margin games", html)

    def test_live_dashboard_hides_salary_cards_without_salary_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output = Path(tmp_dir) / "dashboard.html"

            with patch.object(cli, "NHLApiClient", return_value=FakeNHLApiClient()):
                exit_code = cli.main(
                    [
                        "live-dashboard",
                        "--team",
                        "COL",
                        "--season",
                        "20252026",
                        "--games",
                        "24",
                        "--output",
                        str(output),
                    ]
                )

            html = output.read_text(encoding="utf-8")
            self.assertEqual(exit_code, 0)
            self.assertIn("Who Is Doing The Most With Their Ice?", html)
            self.assertNotIn("Who Is The Best Bargain?", html)
            self.assertNotIn("Cheap Line, Expensive Results", html)


if __name__ == "__main__":
    unittest.main()
