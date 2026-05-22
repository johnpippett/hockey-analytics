import unittest

from hockey_analytics.closer import (
    PRESSURE_EVENTS,
    build_closer_finding,
)
from hockey_analytics.models import PlayByPlayEvent


def event(
    game_id: int,
    event_id: int,
    period: int,
    seconds_elapsed: int,
    team: str,
    event_type: str,
    description: str = "",
    player_name: str = "",
) -> PlayByPlayEvent:
    return PlayByPlayEvent(
        game_id=game_id,
        event_id=event_id,
        period=period,
        seconds_elapsed=seconds_elapsed,
        team=team,
        event_type=event_type,
        description=description or f"{team} {event_type} by {player_name}",
    )


class CloserTests(unittest.TestCase):
    def test_pressure_events_set(self) -> None:
        self.assertIn("shot", PRESSURE_EVENTS)
        self.assertIn("goal", PRESSURE_EVENTS)
        self.assertIn("blocked_shot", PRESSURE_EVENTS)
        self.assertIn("missed_shot", PRESSURE_EVENTS)
        self.assertIn("penalty_drawn", PRESSURE_EVENTS)

    def test_build_closer_finding_hides_low_game_count(self) -> None:
        """Need at least 3 games with crunch-time data."""
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "Makar shot", "Makar"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNone(finding)

    def test_build_closer_finding_hides_when_no_closer_threshold(self) -> None:
        """Need at least one player with 2+ crunch-time events."""
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "Makar shot", "Makar"),
            event(2, 2, 3, 1100, "COL", "shot", "Rantanen shot", "Rantanen"),
            event(3, 3, 3, 1100, "COL", "shot", "Nagler shot", "Nagler"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNone(finding)

    def test_build_closer_finding_filters_last_five_minutes(self) -> None:
        """Events before the last 5 minutes should not count."""
        # seconds_elapsed 900 = 15:00 elapsed = 5:00 remaining
        events = [
            event(1, 1, 3, 800, "COL", "shot", "Early shot", "Early"),  # before last 5
            event(2, 2, 3, 950, "COL", "shot", "Late shot", "Late"),    # in last 5
            event(3, 3, 3, 1100, "COL", "shot", "Final shot", "Final"), # in last 5
            # other games to meet 3-game minimum
            event(4, 4, 3, 1100, "COL", "shot", "Other game shot", "Other"),
            event(5, 5, 3, 1100, "COL", "shot", "Other game shot 2", "Other2"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.title, "Who's The Closer?")

    def test_build_closer_finding_filters_team(self) -> None:
        """Only count target team's events."""
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "Makar shot", "Makar"),
            event(2, 2, 3, 1100, "DAL", "shot", "Rooke shot", "Rooke"),
            event(3, 3, 3, 1100, "COL", "shot", "Makar shot 2", "Makar"),
            event(4, 4, 3, 1100, "COL", "shot", "Makar shot 3", "Makar"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        # DAL player should not appear
        for row in finding.evidence_rows:
            self.assertNotIn("Rooke", row.player_name)
        self.assertEqual(finding.evidence_rows[0].player_name, "Makar")

    def test_build_closer_finding_filters_period(self) -> None:
        """Only count period 3 events."""
        events = [
            event(1, 1, 1, 1100, "COL", "shot", "Makar shot in P1", "Makar"),
            event(2, 2, 2, 1100, "COL", "shot", "Makar shot in P2", "Makar"),
            event(3, 3, 3, 1100, "COL", "shot", "Rantanen shot P3", "Rantanen"),
            event(4, 4, 3, 1100, "COL", "shot", "Rantanen shot P3b", "Rantanen"),
            event(5, 5, 3, 1100, "COL", "shot", "Rantanen shot P3c", "Rantanen"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        # Only Rantanen (P3) should appear, not Makar (P1/P2)
        self.assertEqual(len(finding.evidence_rows), 1)
        self.assertEqual(finding.evidence_rows[0].player_name, "Rantanen")

    def test_build_closer_finding_ranks_by_crunch_time_events(self) -> None:
        events = [
            # Player Alpha: 5 crunch-time events
            event(1, 1, 3, 1100, "COL", "shot", "Alpha shot", "Alpha"),
            event(1, 2, 3, 1110, "COL", "goal", "Alpha goal", "Alpha"),
            event(1, 3, 3, 1120, "COL", "blocked_shot", "Alpha block", "Alpha"),
            event(2, 4, 3, 1050, "COL", "shot", "Alpha shot 2", "Alpha"),
            event(3, 5, 3, 1000, "COL", "shot", "Alpha shot 3", "Alpha"),
            # Player Beta: 3 crunch-time events
            event(1, 6, 3, 1080, "COL", "shot", "Beta shot", "Beta"),
            event(2, 7, 3, 1090, "COL", "goal", "Beta goal", "Beta"),
            event(3, 8, 3, 1100, "COL", "blocked_shot", "Beta block", "Beta"),
            # Player Gamma: 1 crunch-time event (below threshold, excluded)
            event(1, 9, 3, 1100, "COL", "shot", "Gamma shot", "Gamma"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertEqual(finding.evidence_rows[0].player_name, "Alpha")
        self.assertEqual(finding.evidence_rows[0].crunch_time_events, 5)
        self.assertEqual(finding.evidence_rows[1].player_name, "Beta")
        self.assertEqual(finding.evidence_rows[1].crunch_time_events, 3)
        # Gamma has only 1 crunch-time event, below threshold of 2
        self.assertEqual(len(finding.evidence_rows), 2)

    def test_build_closer_finding_calculates_clutch_ratio(self) -> None:
        """Clutch ratio = player crunch events / player total events (all periods)."""
        events = [
            # Player Alpha: 4 crunch-time + 2 early = 6 total
            event(1, 1, 3, 1100, "COL", "shot", "Alpha shot late", "Alpha"),
            event(1, 2, 3, 1110, "COL", "goal", "Alpha goal late", "Alpha"),
            event(1, 3, 3, 1120, "COL", "blocked_shot", "Alpha block late", "Alpha"),
            event(2, 4, 3, 1050, "COL", "shot", "Alpha shot late 2", "Alpha"),
            event(1, 5, 3, 500, "COL", "shot", "Alpha shot early", "Alpha"),
            event(1, 6, 3, 600, "COL", "shot", "Alpha shot early 2", "Alpha"),
            # Player Beta: 3 crunch-time + 0 early = 3 total (all crunch)
            event(1, 7, 3, 1080, "COL", "shot", "Beta shot", "Beta"),
            event(2, 8, 3, 1090, "COL", "goal", "Beta goal", "Beta"),
            event(3, 9, 3, 1100, "COL", "blocked_shot", "Beta block", "Beta"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        alpha = finding.evidence_rows[0]
        beta = finding.evidence_rows[1]
        # Alpha: 4 crunch / 6 total = 0.67
        self.assertEqual(alpha.crunch_time_events, 4)
        self.assertEqual(alpha.total_events, 6)
        self.assertAlmostEqual(alpha.clutch_ratio, 4 / 6, places=2)
        # Beta: 3 crunch / 3 total = 1.0 (all pressure is crunch-time)
        self.assertEqual(beta.crunch_time_events, 3)
        self.assertEqual(beta.total_events, 3)
        self.assertAlmostEqual(beta.clutch_ratio, 1.0, places=2)

    def test_build_closer_finding_value_line_names_one_closer(self) -> None:
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "Makar shot", "Makar"),
            event(1, 2, 3, 1110, "COL", "goal", "Makar goal", "Makar"),
            event(2, 3, 3, 1050, "COL", "shot", "Makar shot 2", "Makar"),
            event(1, 4, 3, 1080, "COL", "shot", "Rantanen shot", "Rantanen"),
            event(2, 5, 3, 1090, "COL", "goal", "Rantanen goal", "Rantanen"),
            event(3, 6, 3, 1100, "COL", "blocked_shot", "Rantanen block", "Rantanen"),
            event(1, 7, 3, 1100, "COL", "shot", "Nagler shot", "Nagler"),
            event(2, 8, 3, 1100, "COL", "shot", "Nagler shot 2", "Nagler"),
            event(3, 9, 3, 1100, "COL", "shot", "Nagler shot 3", "Nagler"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertIn("Makar", finding.value)
        self.assertIn("late-pressure closer", finding.value)
        self.assertNotIn("Rantanen", finding.value)
        self.assertNotIn("Nagler", finding.value)

    def test_build_closer_finding_excludes_unknown_from_closer_call(self) -> None:
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "COL shot P3 18:20"),
            event(1, 2, 3, 1110, "COL", "goal", "COL goal P3 18:30"),
            event(1, 3, 3, 1120, "COL", "shot", "COL shot P3 18:40"),
            event(2, 4, 3, 1080, "COL", "shot", "Makar shot", "Makar"),
            event(2, 5, 3, 1090, "COL", "goal", "Makar goal", "Makar"),
            event(3, 6, 3, 1100, "COL", "blocked_shot", "Makar block", "Makar"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertIn("Makar", finding.value)
        self.assertNotIn("Unknown", finding.value)
        self.assertTrue(all(row.player_name != "Unknown" for row in finding.evidence_rows))

    def test_build_closer_finding_evidence_explains_method(self) -> None:
        events = [
            event(1, 1, 3, 1100, "COL", "shot", "Alpha shot", "Alpha"),
            event(1, 2, 3, 1110, "COL", "goal", "Alpha goal", "Alpha"),
            event(2, 3, 3, 1050, "COL", "shot", "Alpha shot 2", "Alpha"),
            event(1, 4, 3, 1080, "COL", "shot", "Beta shot", "Beta"),
            event(2, 5, 3, 1090, "COL", "goal", "Beta goal", "Beta"),
            event(3, 6, 3, 1100, "COL", "blocked_shot", "Beta block", "Beta"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertIn("last 5 minutes", finding.evidence)

    def test_build_closer_finding_across_multiple_games(self) -> None:
        """Events from different game_ids all count."""
        events = [
            event(2025020001, 1, 3, 1100, "COL", "shot", "Game 1 shot", "G1"),
            event(2025020001, 2, 3, 1110, "COL", "goal", "Game 1 goal", "G1"),
            event(2025020002, 3, 3, 1050, "COL", "shot", "Game 2 shot", "G2"),
            event(2025020003, 4, 3, 1100, "COL", "blocked_shot", "Game 3 block", "G3"),
        ]
        finding = build_closer_finding(events, team="COL")
        self.assertIsNotNone(finding)
        assert finding is not None
        self.assertIn("3 games", finding.detail)


if __name__ == "__main__":
    unittest.main()
