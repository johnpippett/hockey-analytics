import unittest

from hockey_analytics.demo_data import avalanche_demo_games
from hockey_analytics.insights import build_team_insights
from hockey_analytics.models import GameSummary


class InsightTests(unittest.TestCase):
    def test_build_team_insights_returns_evidence_backed_cards(self) -> None:
        cards = build_team_insights(avalanche_demo_games())

        self.assertEqual(
            [card.title for card in cards],
            [
                "Recent form",
                "Shot volume did not tell the whole story",
                "Power play leverage",
                "Thin-margin games",
            ],
        )
        self.assertTrue(all(card.evidence for card in cards))

    def test_build_team_insights_hides_empty_findings(self) -> None:
        cards = build_team_insights(
            [
                GameSummary(
                    game_id=10,
                    date="2026-04-01",
                    opponent="DAL",
                    home_away="home",
                    result="TBD",
                )
            ]
        )

        self.assertEqual(cards, [])


if __name__ == "__main__":
    unittest.main()
