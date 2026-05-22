import unittest

from hockey_analytics.chaos_recovery import (
    ChaosRecoveryConfig,
    build_chaos_recovery_finding,
    classify_recovery_windows,
    extract_goal_against_windows,
)
from hockey_analytics.models import PlayByPlayEvent


def event(
    event_id: int,
    period: int,
    seconds_elapsed: int,
    team: str,
    event_type: str,
    description: str = "",
) -> PlayByPlayEvent:
    return PlayByPlayEvent(
        game_id=2025020001,
        event_id=event_id,
        period=period,
        seconds_elapsed=seconds_elapsed,
        team=team,
        event_type=event_type,
        description=description or f"{team} {event_type}",
    )


class ChaosRecoveryTests(unittest.TestCase):
    def test_extract_goal_against_windows_uses_team_perspective(self) -> None:
        events = [
            event(1, 1, 100, "DAL", "goal", "Dallas scores"),
            event(2, 1, 130, "COL", "shot", "Colorado answers"),
            event(3, 1, 170, "DAL", "shot", "Dallas shot"),
            event(4, 1, 500, "COL", "goal", "Colorado scores"),
            event(5, 1, 540, "DAL", "shot", "Dallas response"),
        ]

        windows = extract_goal_against_windows(events, team="COL", config=ChaosRecoveryConfig())

        self.assertEqual(len(windows), 1)
        self.assertEqual(windows[0].trigger.description, "Dallas scores")
        self.assertEqual([item.description for item in windows[0].events], ["Colorado answers", "Dallas shot"])

    def test_classify_recovery_windows_separates_pressure_direction(self) -> None:
        windows = extract_goal_against_windows(
            [
                event(1, 1, 100, "DAL", "goal"),
                event(2, 1, 130, "COL", "shot"),
                event(3, 1, 400, "DAL", "goal"),
                event(4, 1, 430, "DAL", "shot"),
                event(5, 1, 700, "DAL", "goal"),
                event(6, 1, 725, "COL", "hit"),
            ],
            team="COL",
            config=ChaosRecoveryConfig(max_events=2, max_seconds=120),
        )

        classified = classify_recovery_windows(windows, team="COL")

        self.assertEqual([window.classification for window in classified], ["for", "against", "neutral"])
        self.assertEqual(classified[0].next_pressure_event.description, "COL shot")
        self.assertEqual(classified[1].seconds_to_next_pressure, 30)
        self.assertIsNone(classified[2].next_pressure_event)

    def test_build_chaos_recovery_finding_hides_low_sample(self) -> None:
        finding = build_chaos_recovery_finding(
            [
                event(1, 1, 100, "DAL", "goal"),
                event(2, 1, 130, "COL", "shot"),
            ],
            team="COL",
            config=ChaosRecoveryConfig(min_windows=5),
        )

        self.assertIsNone(finding)

    def test_build_chaos_recovery_finding_returns_fan_readable_story_with_evidence(self) -> None:
        events = [
            event(1, 1, 100, "DAL", "goal", "DAL goal"),
            event(2, 1, 125, "COL", "shot", "COL rush shot"),
            event(3, 1, 400, "MIN", "goal", "MIN goal"),
            event(4, 1, 445, "MIN", "shot", "MIN slot shot"),
            event(5, 2, 50, "VGK", "goal", "VGK goal"),
            event(6, 2, 82, "COL", "blocked_shot", "COL point shot blocked"),
            event(7, 2, 300, "LAK", "goal", "LAK goal"),
            event(8, 2, 335, "COL", "penalty_drawn", "COL draws penalty"),
            event(9, 3, 60, "STL", "goal", "STL goal"),
            event(10, 3, 92, "STL", "shot", "STL rebound chance"),
            event(11, 3, 500, "WPG", "goal", "WPG goal"),
            event(12, 3, 530, "COL", "hit", "COL hit"),
        ]

        finding = build_chaos_recovery_finding(
            events,
            team="COL",
            config=ChaosRecoveryConfig(min_windows=5, max_events=2, max_seconds=120),
        )

        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Do They Answer Back?")
        self.assertEqual(finding.value, "After getting scored on, Colorado usually punches back first")
        self.assertIn("After 6 goals against", finding.detail)
        self.assertIn("Colorado created the next dangerous moment 3 times", finding.detail)
        self.assertIn("did not let one goal against turn into the next opponent wave", finding.detail)
        self.assertIn("After 6 goals against", finding.evidence)
        self.assertIn("the Avs answered first 3 times", finding.evidence)
        self.assertEqual(len(finding.evidence_rows), 6)
        self.assertEqual(finding.evidence_rows[0].classification, "Avs pushed back")
        self.assertEqual(finding.evidence_rows[1].classification, "Other team kept coming")


if __name__ == "__main__":
    unittest.main()
