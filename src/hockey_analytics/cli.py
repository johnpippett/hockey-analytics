from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from hockey_analytics.chaos_recovery import ChaosRecoveryConfig, build_chaos_recovery_finding
from hockey_analytics.closer import build_closer_finding
from hockey_analytics.dashboard import render_team_dashboard, write_dashboard
from hockey_analytics.demo_data import avalanche_demo_games, avalanche_demo_play_by_play
from hockey_analytics.group_cost_value import build_group_cost_value_finding
from hockey_analytics.insights import build_team_insights
from hockey_analytics.nhl_api import (
    DEFAULT_TEAM,
    NHLApiClient,
    current_nhl_season,
    normalize_gamecenter_play_by_play,
    normalize_gamecenter_boxscore_skater_stats,
    normalize_schedule_games,
)
from hockey_analytics.player_value import build_player_value_per_minute_finding
from hockey_analytics.quiet_weight import build_quiet_weight_finding
from hockey_analytics.salary_value import build_player_cost_value_finding, load_salary_snapshot
from hockey_analytics.team_pressure_mix import build_team_pressure_mix_finding
from hockey_analytics.team_segments import build_team_segment_finding
from hockey_analytics.trouble_response import build_trouble_response_finding


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hockey-analytics")
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo = subparsers.add_parser("demo-dashboard", help="Build a local dashboard from a fixture.")
    demo.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/avalanche-dashboard.html"),
        help="HTML output path.",
    )
    live = subparsers.add_parser(
        "live-dashboard",
        help="Build a local dashboard from cached/fetched NHL GameCenter data.",
    )
    live.add_argument("--team", default=DEFAULT_TEAM, help="NHL team abbreviation.")
    live.add_argument("--season", type=int, default=current_nhl_season(), help="NHL season id.")
    live.add_argument(
        "--games",
        type=int,
        default=12,
        help="Maximum completed schedule games to inspect for play-by-play.",
    )
    live.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/avalanche-dashboard.html"),
        help="HTML output path.",
    )
    live.add_argument(
        "--salary-csv",
        type=Path,
        default=None,
        help="Optional local salary CSV with player_name, position, cap_hit_usd, season, source, source_url.",
    )

    args = parser.parse_args(argv)
    if args.command == "demo-dashboard":
        games = avalanche_demo_games()
        html = render_team_dashboard(
            team_name="Colorado Avalanche",
            season="2025-2026",
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            games=games,
            insights=build_team_insights(games),
            chaos_recovery=build_chaos_recovery_finding(
                avalanche_demo_play_by_play(),
                team="COL",
                config=ChaosRecoveryConfig(min_windows=5),
            ),
            closer=build_closer_finding(avalanche_demo_play_by_play(), team="COL"),
        )
        write_dashboard(args.output, html)
        print(args.output)
        return 0

    if args.command == "live-dashboard":
        client = NHLApiClient()
        schedule_payload = client.club_schedule_season(args.team, args.season)
        games = [game for game in normalize_schedule_games(schedule_payload, args.team) if game.is_completed]
        selected_games = games[-args.games :]
        events = []
        player_stats = []
        for game in selected_games:
            events.extend(normalize_gamecenter_play_by_play(client.gamecenter_play_by_play(game.game_id)))
            player_stats.extend(
                normalize_gamecenter_boxscore_skater_stats(
                    client.gamecenter_boxscore(game.game_id),
                    team=args.team,
                )
            )
        salaries = load_salary_snapshot(args.salary_csv) if args.salary_csv else {}

        html = render_team_dashboard(
            team_name=f"{args.team.upper()} hockey",
            season=str(args.season),
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            games=selected_games,
            insights=[],
            player_value=build_player_value_per_minute_finding(player_stats, min_minutes=60),
            salary_value=build_player_cost_value_finding(
                player_stats,
                salaries,
                min_minutes=60,
            ),
            group_cost=build_group_cost_value_finding(player_stats, salaries),
            quiet_weight=build_quiet_weight_finding(player_stats, min_minutes=60),
            trouble_response=build_trouble_response_finding(events, team=args.team.upper()),
            team_segments=build_team_segment_finding(events, team=args.team.upper()),
            team_pressure=build_team_pressure_mix_finding(events, team=args.team.upper()),
            chaos_recovery=build_chaos_recovery_finding(
                events,
                team=args.team.upper(),
                config=ChaosRecoveryConfig(min_windows=5),
            ),
            closer=build_closer_finding(events, team=args.team.upper(), player_stats=player_stats),
            data_note="Fetched NHL GameCenter data cached locally; independent analysis.",
        )
        write_dashboard(args.output, html)
        print(args.output)
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
