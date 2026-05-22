import unittest

from hockey_analytics.models import PlayerGameStat
from hockey_analytics.quiet_weight import build_quiet_weight_finding


class QuietWeightTests(unittest.TestCase):
    def test_build_quiet_weight_finding_finds_non_point_impact(self) -> None:
        stats = [
            PlayerGameStat(1, 1, "A. Shooter", "COL", "W", 1800, 5, 6, 1, 1, 1, 1),
            PlayerGameStat(1, 2, "B. Worker", "COL", "C", 1800, 0, 6, 5, 8, 3, 0),
        ]

        finding = build_quiet_weight_finding(stats, min_minutes=20)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Who Is Carrying Quiet Weight?")
        self.assertIn("B. Worker", finding.value)
        self.assertIn("does not hit the scoresheet", finding.value)
        self.assertIn("not points", finding.detail)
        self.assertIn("turn a loose shift into an Avs shift", finding.detail)
        self.assertEqual(finding.evidence_rows[0].player_name, "B. Worker")
        self.assertEqual(finding.evidence_rows[0].points, 0)
        self.assertGreater(
            finding.evidence_rows[0].quiet_plays_per_20,
            finding.evidence_rows[1].quiet_plays_per_20,
        )

    def test_build_quiet_weight_finding_hides_low_minutes(self) -> None:
        finding = build_quiet_weight_finding(
            [PlayerGameStat(1, 1, "A. Cameo", "COL", "W", 120, 0, 3, 2, 4, 1, 0)],
            min_minutes=20,
        )

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
