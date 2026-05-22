import unittest

from hockey_analytics.models import PlayByPlayEvent
from hockey_analytics.team_segments import build_team_segment_finding


def event(
    event_id: int,
    period: int,
    seconds_elapsed: int,
    team: str,
    event_type: str,
) -> PlayByPlayEvent:
    return PlayByPlayEvent(
        game_id=2025020001,
        event_id=event_id,
        period=period,
        seconds_elapsed=seconds_elapsed,
        team=team,
        event_type=event_type,
        description=f"{team} {event_type}",
    )


class TeamSegmentTests(unittest.TestCase):
    def test_build_team_segment_finding_names_best_and_wobbliest_periods(self) -> None:
        events = [
            event(1, 1, 60, "COL", "shot"),
            event(2, 1, 90, "DAL", "shot"),
            event(3, 1, 120, "DAL", "missed_shot"),
            event(4, 1, 150, "DAL", "blocked_shot"),
            event(5, 1, 180, "DAL", "goal"),
            event(6, 1, 210, "COL", "hit"),
            event(7, 2, 60, "COL", "shot"),
            event(8, 2, 90, "COL", "missed_shot"),
            event(9, 2, 120, "COL", "blocked_shot"),
            event(10, 2, 150, "COL", "penalty_drawn"),
            event(11, 2, 180, "DAL", "shot"),
            event(12, 3, 60, "COL", "shot"),
            event(13, 3, 90, "COL", "blocked_shot"),
            event(14, 3, 120, "DAL", "shot"),
            event(15, 3, 150, "DAL", "missed_shot"),
        ]

        finding = build_team_segment_finding(events, team="COL", min_pressure_events=4)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Where Do Things Swing?")
        self.assertIn("Best: P2", finding.value)
        self.assertIn("wobbliest: P1", finding.value)
        self.assertIn("Compared with their own baseline", finding.detail)
        self.assertIn("Pressure plays are goals, shots, missed/blocked shots, and penalties drawn", finding.evidence)
        self.assertEqual(finding.evidence_rows[0].segment, "P2")
        self.assertEqual(finding.evidence_rows[-1].segment, "P1")
        self.assertGreater(finding.evidence_rows[0].share_delta, 0)
        self.assertLess(finding.evidence_rows[-1].share_delta, 0)

    def test_build_team_segment_finding_hides_when_segments_are_too_flat(self) -> None:
        events = [
            event(1, 1, 60, "COL", "shot"),
            event(2, 1, 90, "DAL", "shot"),
            event(3, 2, 60, "COL", "shot"),
            event(4, 2, 90, "DAL", "shot"),
            event(5, 3, 60, "COL", "shot"),
            event(6, 3, 90, "DAL", "shot"),
        ]

        finding = build_team_segment_finding(events, team="COL", min_pressure_events=2)

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
