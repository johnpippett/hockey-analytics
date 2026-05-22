import unittest

from hockey_analytics.models import PlayByPlayEvent
from hockey_analytics.team_pressure_mix import build_team_pressure_mix_finding


def event(event_id: int, team: str, event_type: str) -> PlayByPlayEvent:
    return PlayByPlayEvent(
        game_id=2025020001,
        event_id=event_id,
        period=1,
        seconds_elapsed=event_id * 10,
        team=team,
        event_type=event_type,
        description=f"{team} {event_type}",
    )


class TeamPressureMixTests(unittest.TestCase):
    def test_build_team_pressure_mix_finding_names_hot_and_dragging_areas(self) -> None:
        events = []
        event_id = 1
        for _ in range(8):
            events.append(event(event_id, "COL", "goal"))
            event_id += 1
        for _ in range(2):
            events.append(event(event_id, "DAL", "goal"))
            event_id += 1
        for _ in range(3):
            events.append(event(event_id, "COL", "penalty_drawn"))
            event_id += 1
        for _ in range(7):
            events.append(event(event_id, "DAL", "penalty_drawn"))
            event_id += 1
        for _ in range(6):
            events.append(event(event_id, "COL", "shot"))
            event_id += 1
            events.append(event(event_id, "DAL", "shot"))
            event_id += 1

        finding = build_team_pressure_mix_finding(events, team="COL", min_events_per_type=10)

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "What Is Popping, What Is Dragging?")
        self.assertIn("Colorado is turning pressure into goals", finding.value)
        self.assertIn("but is not drawing many calls", finding.value)
        self.assertIn("Compared with their own pressure baseline", finding.detail)
        self.assertIn("Finishing", finding.detail)
        self.assertIn("Drawing calls", finding.detail)
        self.assertIn("not an expected-goals model", finding.evidence)
        self.assertEqual(finding.evidence_rows[0].label, "Finishing")
        self.assertEqual(finding.evidence_rows[-1].label, "Drawing calls")
        self.assertGreater(finding.evidence_rows[0].share_delta, 0)
        self.assertLess(finding.evidence_rows[-1].share_delta, 0)

    def test_build_team_pressure_mix_finding_hides_flat_samples(self) -> None:
        events = []
        event_id = 1
        for event_type in ("goal", "shot", "penalty_drawn"):
            for _ in range(4):
                events.append(event(event_id, "COL", event_type))
                event_id += 1
                events.append(event(event_id, "DAL", event_type))
                event_id += 1

        finding = build_team_pressure_mix_finding(events, team="COL", min_events_per_type=8)

        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
