import unittest
from pathlib import Path

from hockey_analytics.dashboard import render_team_dashboard, write_dashboard
from hockey_analytics.chaos_recovery import ChaosRecoveryConfig, build_chaos_recovery_finding
from hockey_analytics.demo_data import avalanche_demo_games, avalanche_demo_play_by_play
from hockey_analytics.insights import build_team_insights
from hockey_analytics.models import (
    CloserEvidenceRow,
    CloserFinding,
    GroupCostEvidenceRow,
    GroupCostFinding,
    PlayerCostEvidenceRow,
    PlayerCostFinding,
    PlayerValueEvidenceRow,
    PlayerValueFinding,
    QuietWeightEvidenceRow,
    QuietWeightFinding,
    TeamSegmentEvidenceRow,
    TeamSegmentFinding,
    TeamPressureEvidenceRow,
    TeamPressureFinding,
    TroubleResponseEvidenceRow,
    TroubleResponseFinding,
)


class DashboardTests(unittest.TestCase):
    def test_render_team_dashboard_contains_cards_and_evidence_table(self) -> None:
        games = avalanche_demo_games()
        html = render_team_dashboard(
            team_name="Colorado Avalanche",
            season="2025-2026",
            generated_at="2026-05-19 12:00 UTC",
            games=games,
            insights=build_team_insights(games),
            chaos_recovery=build_chaos_recovery_finding(
                avalanche_demo_play_by_play(),
                team="COL",
                config=ChaosRecoveryConfig(min_windows=5),
            ),
            player_value=PlayerValueFinding(
                title="Who Is Doing The Most With Their Ice?",
                value="B. Spark: 12.0 useful plays per 20",
                detail="B. Spark is squeezing the most visible impact out of his minutes.",
                evidence="Useful plays count points, shots, blocks, takeaways, and some physical play.",
                evidence_rows=[
                    PlayerValueEvidenceRow("B. Spark", "W", 3, 45.0, 4, 9, 3, 2, 5, 27.0, 12.0),
                ],
            ),
            salary_value=PlayerCostFinding(
                title="Who Is The Best Bargain?",
                value="Parker Kelly is the best bargain in this sample",
                detail="Parker Kelly has 17.0 useful plays against a $1.70M cap hit.",
                evidence="Uses the same useful-play score joined to an optional local salary CSV.",
                evidence_rows=[
                    PlayerCostEvidenceRow("Parker Kelly", 1700000, 60.0, 17.0, 10.0),
                ],
            ),
            group_cost=GroupCostFinding(
                title="Cheap Line, Expensive Results",
                value="Middle-minute trio is the best value proxy",
                detail="Parker Kelly, Nicolas Roy, Logan O'Connor combined for 80.0 useful plays.",
                evidence="This groups forwards by recent ice-time tier, not true shift line combinations.",
                evidence_rows=[
                    GroupCostEvidenceRow(
                        "Middle-minute trio",
                        "Parker Kelly, Nicolas Roy, Logan O'Connor",
                        7200000,
                        300.0,
                        80.0,
                        11.1,
                    ),
                ],
            ),
            quiet_weight=QuietWeightFinding(
                title="Who Is Carrying Quiet Weight?",
                value="Parker Kelly is doing the dirty work",
                detail="Parker Kelly has 20.0 non-point useful plays.",
                evidence="Quiet plays count shots, blocks, takeaways, and some physical play.",
                evidence_rows=[
                    QuietWeightEvidenceRow("Parker Kelly", "C", 4, 60.0, 1, 8, 4, 2, 12, 20.0, 6.7),
                ],
            ),
            trouble_response=TroubleResponseFinding(
                title="The Shift After Trouble",
                value="2 settled in 5 trouble bursts",
                detail="This checks after two quick opponent pressure plays whether Colorado got the next pressure event.",
                evidence="A trouble burst is two opponent pressure plays within 45 seconds.",
                evidence_rows=[
                    TroubleResponseEvidenceRow(
                        2025020001,
                        2,
                        "05:25",
                        "DAL shot; DAL missed shot",
                        "COL shot",
                        35,
                        "Avs settled it",
                    ),
                ],
            ),
            team_segments=TeamSegmentFinding(
                title="Where Do Things Swing?",
                value="Best: P2; wobbliest: P1",
                detail="Compared with their own baseline, Colorado looks strongest in P2.",
                evidence="Pressure plays are goals, shots, missed/blocked shots, and penalties drawn.",
                evidence_rows=[
                    TeamSegmentEvidenceRow("P2", 10, 5, 0.67, 0.12),
                    TeamSegmentEvidenceRow("P1", 4, 9, 0.31, -0.24),
                ],
            ),
            team_pressure=TeamPressureFinding(
                title="What Is Popping, What Is Dragging?",
                value="Finishing is popping; drawing calls is dragging",
                detail="Compared with their own pressure baseline, Colorado is finishing well.",
                evidence="This is not an expected-goals model.",
                evidence_rows=[
                    TeamPressureEvidenceRow("Finishing", 10, 4, 0.71, 0.15),
                    TeamPressureEvidenceRow("Drawing calls", 4, 8, 0.33, -0.23),
                ],
            ),
            closer=CloserFinding(
                title="Who's The Closer?",
                value="Makar is Colorado's late-pressure closer",
                detail="Across 8 games, 3 players consistently generated pressure in the final five minutes.",
                evidence="Crunch time is the last 5 minutes of the third period at 5-on-5.",
                evidence_rows=[
                    CloserEvidenceRow("Makar", 5, 5, 0.31),
                    CloserEvidenceRow("Rantanen", 4, 4, 0.25),
                    CloserEvidenceRow("Nagler", 3, 3, 0.19),
                ],
            ),
        )

        self.assertIn("Colorado Avalanche", html)
        self.assertIn('class="insight-grid"', html)
        self.assertIn('class="insight-summary"', html)
        self.assertIn("<details", html)
        self.assertNotIn('<section class="deep-insight"', html)
        self.assertIn("Who Is Doing The Most With Their Ice?", html)
        self.assertIn("Who Is The Best Bargain?", html)
        self.assertIn("Cheap Line, Expensive Results", html)
        self.assertIn("Who Is Carrying Quiet Weight?", html)
        self.assertIn("The Shift After Trouble", html)
        self.assertIn("Forward group value proxy", html)
        self.assertIn("Non-point work check", html)
        self.assertIn("Trouble-burst examples", html)
        self.assertIn("Where Do Things Swing?", html)
        self.assertIn("What Is Popping, What Is Dragging?", html)
        self.assertIn("Pressure type check", html)
        self.assertIn("<th>Area</th>", html)
        self.assertIn("<th>Segment</th>", html)
        self.assertIn("<th>Vs usual</th>", html)
        self.assertIn("<th>Cap hit</th>", html)
        self.assertIn("<th>Useful plays per $1M</th>", html)
        self.assertIn("<th>Player</th>", html)
        self.assertIn("<th>Pts</th>", html)
        self.assertIn("<th>Blocks</th>", html)
        self.assertIn("<th>Takeaways</th>", html)
        self.assertIn("<th>Useful / 20</th>", html)
        self.assertIn("Do They Answer Back?", html)
        self.assertIn("After getting scored on, Colorado", html)
        self.assertIn("Examples from the games", html)
        self.assertIn("Who&#x27;s The Closer?", html)
        self.assertIn("Makar is Colorado&#x27;s late-pressure closer", html)
        self.assertIn("Crunch-time closer check", html)
        self.assertIn("<th>Crunch-time events</th>", html)
        self.assertIn("<th>Clutch ratio</th>", html)
        self.assertIn("<th>What happened</th>", html)
        self.assertIn("<th>What came next</th>", html)
        self.assertIn("Recent form", html)
        self.assertIn("Shot volume did not tell the whole story", html)
        self.assertIn("<table>", html)
        self.assertIn("Demo fixture; not official NHL data.", html)

    def test_write_dashboard_creates_parent_directory(self) -> None:
        output = Path(self._testMethodName) / "nested" / "dashboard.html"
        try:
            write_dashboard(output, "<html></html>")
            self.assertEqual(output.read_text(encoding="utf-8"), "<html></html>")
        finally:
            if output.exists():
                output.unlink()
            if output.parent.exists():
                output.parent.rmdir()
            if output.parent.parent.exists():
                output.parent.parent.rmdir()


if __name__ == "__main__":
    unittest.main()
