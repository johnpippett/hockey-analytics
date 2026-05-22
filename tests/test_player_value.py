import unittest

from hockey_analytics.models import PlayerGameStat
from hockey_analytics.nhl_api import normalize_gamecenter_boxscore_skater_stats
from hockey_analytics.player_value import build_player_value_per_minute_finding


class PlayerValueTests(unittest.TestCase):
    def test_normalize_gamecenter_boxscore_skater_stats_reads_team_skaters(self) -> None:
        payload = {
            "id": 2025020001,
            "homeTeam": {"abbrev": "COL"},
            "awayTeam": {"abbrev": "DAL"},
            "playerByGameStats": {
                "homeTeam": {
                    "forwards": [
                        {
                            "playerId": 1,
                            "name": {"default": "A. Fast"},
                            "position": "C",
                            "toi": "12:30",
                            "points": 1,
                            "sog": 3,
                            "blockedShots": 1,
                            "hits": 2,
                            "takeaways": 1,
                            "plusMinus": 1,
                        }
                    ],
                    "defense": [],
                    "goalies": [{"playerId": 2, "name": {"default": "G. Net"}, "toi": "60:00"}],
                },
                "awayTeam": {"forwards": [], "defense": [], "goalies": []},
            },
        }

        stats = normalize_gamecenter_boxscore_skater_stats(payload, team="COL")

        self.assertEqual(len(stats), 1)
        self.assertEqual(stats[0].player_name, "A. Fast")
        self.assertEqual(stats[0].team, "COL")
        self.assertEqual(stats[0].toi_seconds, 750)
        self.assertEqual(stats[0].shots_on_goal, 3)

    def test_build_player_value_per_minute_finding_picks_useful_output_per_ice_time(self) -> None:
        stats = [
            PlayerGameStat(
                game_id=1,
                player_id=1,
                player_name="A. Star",
                team="COL",
                position="C",
                toi_seconds=3600,
                points=3,
                shots_on_goal=8,
                blocked_shots=1,
                hits=2,
                takeaways=1,
                plus_minus=2,
            ),
            PlayerGameStat(
                game_id=1,
                player_id=2,
                player_name="B. Spark",
                team="COL",
                position="W",
                toi_seconds=1800,
                points=2,
                shots_on_goal=7,
                blocked_shots=2,
                hits=4,
                takeaways=2,
                plus_minus=1,
            ),
        ]

        finding = build_player_value_per_minute_finding(stats, min_minutes=20)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Who Is Doing The Most With Their Ice?")
        self.assertIn("B. Spark", finding.value)
        self.assertIn("turning limited ice into a lot of action", finding.value)
        self.assertIn("Every 20 minutes", finding.detail)
        self.assertIn("before you sort by raw points", finding.detail)
        self.assertIn("Useful plays count points, shots, blocks, takeaways, and some physical play", finding.evidence)
        self.assertEqual(finding.evidence_rows[0].player_name, "B. Spark")
        self.assertEqual(finding.evidence_rows[0].points, 2)
        self.assertEqual(finding.evidence_rows[0].shots_on_goal, 7)
        self.assertEqual(finding.evidence_rows[0].blocked_shots, 2)
        self.assertEqual(finding.evidence_rows[0].takeaways, 2)
        self.assertEqual(finding.evidence_rows[0].hits, 4)
        self.assertGreater(finding.evidence_rows[0].useful_actions_per_20, finding.evidence_rows[1].useful_actions_per_20)

    def test_build_player_value_per_minute_finding_hides_low_minutes(self) -> None:
        finding = build_player_value_per_minute_finding(
            [
                PlayerGameStat(
                    game_id=1,
                    player_id=1,
                    player_name="A. Cameo",
                    team="COL",
                    position="C",
                    toi_seconds=120,
                    points=1,
                    shots_on_goal=1,
                    blocked_shots=0,
                    hits=0,
                    takeaways=0,
                    plus_minus=1,
                )
            ],
            min_minutes=20,
        )

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
