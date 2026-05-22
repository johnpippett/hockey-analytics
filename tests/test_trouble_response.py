import unittest

from hockey_analytics.models import PlayByPlayEvent
from hockey_analytics.trouble_response import build_trouble_response_finding


def event(event_id: int, seconds: int, team: str, event_type: str) -> PlayByPlayEvent:
    return PlayByPlayEvent(
        game_id=2025020001,
        event_id=event_id,
        period=2,
        seconds_elapsed=seconds,
        team=team,
        event_type=event_type,
        description=f"{team} {event_type}",
    )


class TroubleResponseTests(unittest.TestCase):
    def test_build_trouble_response_finding_counts_settled_pressure_bursts(self) -> None:
        events = [
            event(1, 100, "DAL", "shot"),
            event(2, 125, "DAL", "missed_shot"),
            event(3, 160, "COL", "shot"),
            event(4, 300, "DAL", "shot"),
            event(5, 325, "DAL", "blocked_shot"),
            event(6, 360, "DAL", "shot"),
            event(7, 500, "DAL", "shot"),
            event(8, 525, "DAL", "shot"),
            event(9, 620, "COL", "shot"),
        ]

        finding = build_trouble_response_finding(events, team="COL", min_bursts=3)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "The Shift After Trouble")
        self.assertEqual(finding.value, "When pressure stacks up, Colorado is still getting pinned too often")
        self.assertIn("A trouble burst means", finding.detail)
        self.assertIn("Colorado answered with the next pressure play 1 times in 3 bursts", finding.detail)
        self.assertEqual(len(finding.evidence_rows), 3)
        self.assertEqual(finding.evidence_rows[0].classification, "Avs settled it")
        self.assertEqual(finding.evidence_rows[1].classification, "Still stuck")
        self.assertEqual(finding.evidence_rows[2].classification, "Stayed messy")

    def test_build_trouble_response_finding_hides_low_sample(self) -> None:
        finding = build_trouble_response_finding(
            [
                event(1, 100, "DAL", "shot"),
                event(2, 125, "DAL", "missed_shot"),
                event(3, 160, "COL", "shot"),
            ],
            team="COL",
            min_bursts=3,
        )

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
