import tempfile
import unittest
from pathlib import Path

from hockey_analytics.models import PlayerGameStat
from hockey_analytics.salary_value import build_player_cost_value_finding, load_salary_snapshot


class SalaryValueTests(unittest.TestCase):
    def test_load_salary_snapshot_matches_abbreviated_boxscore_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "salary.csv"
            path.write_text(
                "player_name,position,cap_hit_usd,season,source,source_url\n"
                "Gabriel Landeskog,LW,7000000,20252026,Test fixture,https://example.com\n",
                encoding="utf-8",
            )

            salaries = load_salary_snapshot(path)

            self.assertEqual(salaries["g landeskog"].player_name, "Gabriel Landeskog")
            self.assertEqual(salaries["g landeskog"].cap_hit_usd, 7000000)

    def test_build_player_cost_value_finding_ranks_useful_plays_per_million(self) -> None:
        stats = [
            PlayerGameStat(1, 1, "G. Landeskog", "COL", "LW", 1800, 2, 5, 1, 2, 1, 1),
            PlayerGameStat(1, 2, "P. Kelly", "COL", "C", 1800, 1, 4, 2, 4, 1, 1),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "salary.csv"
            path.write_text(
                "player_name,position,cap_hit_usd,season,source,source_url\n"
                "Gabriel Landeskog,LW,7000000,20252026,Test fixture,https://example.com\n"
                "Parker Kelly,C,1700000,20252026,Test fixture,https://example.com\n",
                encoding="utf-8",
            )
            salaries = load_salary_snapshot(path)

        finding = build_player_cost_value_finding(stats, salaries, min_minutes=20)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Who Is The Best Bargain?")
        self.assertEqual(finding.value, "Parker Kelly is giving Colorado real value on a light cap hit")
        self.assertIn("useful plays against a $1.70M cap hit", finding.detail)
        self.assertIn("useful plays per $1M", finding.detail)
        self.assertIn("cost-adjusted view", finding.detail)
        self.assertIn("optional local salary CSV", finding.evidence)
        self.assertEqual(finding.evidence_rows[0].player_name, "Parker Kelly")
        self.assertGreater(
            finding.evidence_rows[0].useful_actions_per_million,
            finding.evidence_rows[1].useful_actions_per_million,
        )

    def test_build_player_cost_value_finding_hides_without_salary_matches(self) -> None:
        finding = build_player_cost_value_finding(
            [PlayerGameStat(1, 1, "G. Landeskog", "COL", "LW", 1800, 2, 5, 1, 2, 1, 1)],
            {},
            min_minutes=20,
        )

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
