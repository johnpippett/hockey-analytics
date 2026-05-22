import tempfile
import unittest
from pathlib import Path

from hockey_analytics.group_cost_value import build_group_cost_value_finding
from hockey_analytics.models import PlayerGameStat
from hockey_analytics.salary_value import load_salary_snapshot


class GroupCostValueTests(unittest.TestCase):
    def test_build_group_cost_value_finding_ranks_forward_groups_by_cap_value(self) -> None:
        stats = [
            PlayerGameStat(1, 1, "A. Star", "COL", "C", 1400, 3, 6, 0, 1, 1, 1),
            PlayerGameStat(1, 2, "B. Star", "COL", "L", 1350, 2, 5, 0, 1, 1, 1),
            PlayerGameStat(1, 3, "C. Star", "COL", "R", 1300, 2, 4, 0, 1, 1, 1),
            PlayerGameStat(1, 4, "D. Value", "COL", "C", 900, 2, 5, 2, 4, 2, 1),
            PlayerGameStat(1, 5, "E. Value", "COL", "L", 850, 1, 4, 2, 4, 2, 1),
            PlayerGameStat(1, 6, "F. Value", "COL", "R", 800, 1, 4, 2, 4, 2, 1),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "salary.csv"
            path.write_text(
                "player_name,position,cap_hit_usd,season,source,source_url\n"
                "Alpha Star,C,9000000,20252026,Test fixture,https://example.com\n"
                "Bravo Star,L,8500000,20252026,Test fixture,https://example.com\n"
                "Charlie Star,R,8000000,20252026,Test fixture,https://example.com\n"
                "Delta Value,C,1500000,20252026,Test fixture,https://example.com\n"
                "Echo Value,L,1200000,20252026,Test fixture,https://example.com\n"
                "Foxtrot Value,R,1000000,20252026,Test fixture,https://example.com\n",
                encoding="utf-8",
            )
            salaries = load_salary_snapshot(path)

        finding = build_group_cost_value_finding(stats, salaries, min_group_minutes=30)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Cheap Line, Expensive Results")
        self.assertIn("real work from a cheaper forward group", finding.value)
        self.assertIn("depth-line money with real shift-to-shift impact", finding.detail)
        self.assertIn("first-pass line proxy", finding.detail)
        self.assertIn("proxy", finding.evidence)
        self.assertEqual(finding.evidence_rows[0].group_name, "Middle-minute trio")
        self.assertIn("Delta Value", finding.evidence_rows[0].players)
        self.assertGreater(
            finding.evidence_rows[0].useful_actions_per_million,
            finding.evidence_rows[1].useful_actions_per_million,
        )

    def test_build_group_cost_value_finding_hides_without_two_groups(self) -> None:
        stats = [
            PlayerGameStat(1, 1, "A. Star", "COL", "C", 1400, 3, 6, 0, 1, 1, 1),
            PlayerGameStat(1, 2, "B. Star", "COL", "L", 1350, 2, 5, 0, 1, 1, 1),
            PlayerGameStat(1, 3, "C. Star", "COL", "R", 1300, 2, 4, 0, 1, 1, 1),
        ]

        finding = build_group_cost_value_finding(stats, {}, min_group_minutes=30)

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
