from __future__ import annotations

from html import escape
from pathlib import Path

from hockey_analytics.models import (
    ChaosRecoveryFinding,
    CloserEvidenceRow,
    CloserFinding,
    GameSummary,
    GroupCostEvidenceRow,
    GroupCostFinding,
    InsightCard,
    PlayerCostEvidenceRow,
    PlayerCostFinding,
    PlayerValueEvidenceRow,
    PlayerValueFinding,
    QuietWeightEvidenceRow,
    QuietWeightFinding,
    RecoveryEvidenceRow,
    TeamSegmentEvidenceRow,
    TeamSegmentFinding,
    TeamPressureEvidenceRow,
    TeamPressureFinding,
    TroubleResponseEvidenceRow,
    TroubleResponseFinding,
)


def render_team_dashboard(
    *,
    team_name: str,
    season: str,
    generated_at: str,
    games: list[GameSummary],
    insights: list[InsightCard],
    chaos_recovery: ChaosRecoveryFinding | None = None,
    player_value: PlayerValueFinding | None = None,
    salary_value: PlayerCostFinding | None = None,
    group_cost: GroupCostFinding | None = None,
    quiet_weight: QuietWeightFinding | None = None,
    trouble_response: TroubleResponseFinding | None = None,
    team_segments: TeamSegmentFinding | None = None,
    team_pressure: TeamPressureFinding | None = None,
    closer: CloserFinding | None = None,
    data_note: str = "Demo fixture; not official NHL data.",
) -> str:
    cards = "\n".join(_render_card(card) for card in insights)
    rows = "\n".join(_render_game_row(game) for game in games)
    insight_sections = "\n".join(
        section
        for section in [
            _render_group_cost(group_cost),
            _render_quiet_weight(quiet_weight),
            _render_trouble_response(trouble_response),
            _render_team_pressure(team_pressure),
            _render_player_value(player_value),
            _render_salary_value(salary_value),
            _render_team_segments(team_segments),
            _render_chaos_recovery(chaos_recovery),
            _render_closer(closer),
        ]
        if section
    )
    insight_grid = (
        f"""<section class="insight-grid" aria-label="Featured insights">
      {insight_sections}
    </section>"""
        if insight_sections
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(team_name)} {escape(season)} Dashboard</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #172033;
      --muted: #5b6578;
      --line: #d9dee8;
      --ice: #f7fafc;
      --accent: #8b1f41;
      --accent-2: #1f5f7a;
    }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--ice);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    main {{
      width: min(1120px, calc(100% - 32px));
      margin: 0 auto;
      padding: 28px 0 40px;
    }}
    header {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: end;
      border-bottom: 1px solid var(--line);
      padding-bottom: 18px;
    }}
    h1 {{
      margin: 0;
      font-size: clamp(1.8rem, 3vw, 3rem);
      letter-spacing: 0;
    }}
    .meta {{
      color: var(--muted);
      font-size: 0.92rem;
      text-align: right;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 12px;
      margin: 22px 0;
    }}
    .card {{
      background: white;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }}
    .card h2 {{
      margin: 0 0 10px;
      font-size: 0.95rem;
      color: var(--muted);
    }}
    .value {{
      color: var(--accent);
      font-size: 1.75rem;
      font-weight: 760;
      margin-bottom: 8px;
    }}
    .detail {{
      margin: 0 0 10px;
      line-height: 1.4;
    }}
    .evidence {{
      margin: 0;
      color: var(--muted);
      font-size: 0.88rem;
      line-height: 1.35;
    }}
    .deep-insight {{
      background: white;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }}
    .deep-insight h2 {{
      margin: 0 0 10px;
      font-size: 1.05rem;
      color: var(--muted);
    }}
    .deep-insight .value {{
      color: var(--accent-2);
    }}
    .insight-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
      margin: 22px 0;
    }}
    .insight-summary {{
      display: block;
      min-height: 148px;
      padding: 18px;
      cursor: pointer;
      list-style: none;
    }}
    .insight-summary::-webkit-details-marker {{
      display: none;
    }}
    .insight-kicker {{
      color: var(--muted);
      font-size: 0.84rem;
      font-weight: 760;
      margin-bottom: 10px;
    }}
    .insight-phrase {{
      color: var(--accent-2);
      font-size: clamp(1.15rem, 2vw, 1.55rem);
      font-weight: 800;
      line-height: 1.15;
      margin-bottom: 12px;
    }}
    .insight-preview {{
      color: var(--ink);
      line-height: 1.4;
      margin: 0;
    }}
    .insight-body {{
      border-top: 1px solid var(--line);
      padding: 16px 18px 18px;
    }}
    .section-label {{
      margin: 18px 0 10px;
      color: var(--muted);
      font-size: 0.92rem;
      font-weight: 760;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: white;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      border-bottom: 1px solid var(--line);
      white-space: nowrap;
    }}
    th {{
      color: var(--muted);
      font-size: 0.82rem;
      font-weight: 700;
      background: #eef3f7;
    }}
    tr:last-child td {{
      border-bottom: 0;
    }}
    .result-w {{
      color: var(--accent-2);
      font-weight: 760;
    }}
    .result-loss {{
      color: var(--accent);
      font-weight: 760;
    }}
    @media (max-width: 700px) {{
      header {{
        display: block;
      }}
      .meta {{
        text-align: left;
        margin-top: 8px;
      }}
      .table-wrap {{
        overflow-x: auto;
      }}
      .insight-grid {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <div>
        <h1>{escape(team_name)}</h1>
        <div>{escape(season)} team detail</div>
      </div>
      <div class="meta">Generated {escape(generated_at)}<br>{escape(data_note)}</div>
    </header>
    <section class="cards" aria-label="Insight cards">
      {cards}
    </section>
    {insight_grid}
    <section class="table-wrap" aria-label="Game evidence table">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Opp</th>
            <th>H/A</th>
            <th>Result</th>
            <th>Score</th>
            <th>Shots</th>
            <th>PP</th>
          </tr>
        </thead>
        <tbody>
          {rows}
        </tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def write_dashboard(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def _render_expandable_insight(
    *,
    title: str,
    phrase: str,
    preview: str,
    evidence: str,
    section_label: str,
    table_html: str,
) -> str:
    return f"""<details class="deep-insight" aria-label="{escape(title)}">
  <summary class="insight-summary">
    <div class="insight-kicker">{escape(title)}</div>
    <div class="insight-phrase">{escape(phrase)}</div>
    <p class="insight-preview">{escape(preview)}</p>
  </summary>
  <div class="insight-body">
    <p class="detail">{escape(preview)}</p>
    <p class="evidence">{escape(evidence)}</p>
    <div class="section-label">{escape(section_label)}</div>
    <div class="table-wrap">
      {table_html}
    </div>
  </div>
</details>"""


def _render_chaos_recovery(finding: ChaosRecoveryFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_recovery_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Game</th>
          <th>When</th>
          <th>What happened</th>
          <th>What came next</th>
          <th>Wait</th>
          <th>Read</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Examples from the games",
        table_html=table_html,
    )


def _render_closer(finding: CloserFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_closer_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Player</th>
          <th>Crunch-time events</th>
          <th>Total pressure events</th>
          <th>Clutch ratio</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Crunch-time closer check",
        table_html=table_html,
    )


def _render_closer_row(row: CloserEvidenceRow) -> str:
    return f"""<tr>
  <td>{escape(row.player_name)}</td>
  <td>{row.crunch_time_events}</td>
  <td>{row.total_events}</td>
  <td>{row.clutch_ratio * 100:.0f}%</td>
</tr>"""


def _render_player_value(finding: PlayerValueFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_player_value_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Player</th>
          <th>Pos</th>
          <th>Games</th>
          <th>Minutes</th>
          <th>Pts</th>
          <th>Shots</th>
          <th>Blocks</th>
          <th>Takeaways</th>
          <th>Hits</th>
          <th>Useful plays</th>
          <th>Useful / 20</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=_friendlier_phrase(finding.value),
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Why he shows up here",
        table_html=table_html,
    )


def _render_salary_value(finding: PlayerCostFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_salary_value_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Player</th>
          <th>Cap hit</th>
          <th>Minutes</th>
          <th>Useful plays</th>
          <th>Useful plays per $1M</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Cap-hit snapshot check",
        table_html=table_html,
    )


def _render_salary_value_row(row: PlayerCostEvidenceRow) -> str:
    return f"""<tr>
  <td>{escape(row.player_name)}</td>
  <td>${row.cap_hit_usd / 1_000_000:.2f}M</td>
  <td>{row.minutes:.1f}</td>
  <td>{row.useful_actions:.1f}</td>
  <td>{row.useful_actions_per_million:.1f}</td>
</tr>"""


def _render_group_cost(finding: GroupCostFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_group_cost_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Group</th>
          <th>Players</th>
          <th>Cap hit</th>
          <th>Minutes</th>
          <th>Useful plays</th>
          <th>Useful plays per $1M</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Forward group value proxy",
        table_html=table_html,
    )


def _render_group_cost_row(row: GroupCostEvidenceRow) -> str:
    return f"""<tr>
  <td>{escape(row.group_name)}</td>
  <td>{escape(row.players)}</td>
  <td>${row.cap_hit_usd / 1_000_000:.2f}M</td>
  <td>{row.minutes:.1f}</td>
  <td>{row.useful_actions:.1f}</td>
  <td>{row.useful_actions_per_million:.1f}</td>
</tr>"""


def _render_quiet_weight(finding: QuietWeightFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_quiet_weight_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Player</th>
          <th>Pos</th>
          <th>Pts</th>
          <th>Shots</th>
          <th>Blocks</th>
          <th>Takeaways</th>
          <th>Hits</th>
          <th>Quiet plays</th>
          <th>Quiet / 20</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Non-point work check",
        table_html=table_html,
    )


def _render_quiet_weight_row(row: QuietWeightEvidenceRow) -> str:
    return f"""<tr>
  <td>{escape(row.player_name)}</td>
  <td>{escape(row.position)}</td>
  <td>{row.points}</td>
  <td>{row.shots_on_goal}</td>
  <td>{row.blocked_shots}</td>
  <td>{row.takeaways}</td>
  <td>{row.hits}</td>
  <td>{row.quiet_plays:.1f}</td>
  <td>{row.quiet_plays_per_20:.1f}</td>
</tr>"""


def _render_trouble_response(finding: TroubleResponseFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_trouble_response_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Game</th>
          <th>When</th>
          <th>What started it</th>
          <th>Next pressure</th>
          <th>Wait</th>
          <th>Read</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Trouble-burst examples",
        table_html=table_html,
    )


def _render_trouble_response_row(row: TroubleResponseEvidenceRow) -> str:
    seconds = "-" if row.seconds_to_next_pressure is None else str(row.seconds_to_next_pressure)
    return f"""<tr>
  <td>{row.game_id}</td>
  <td>P{row.period} {escape(row.trigger_time)}</td>
  <td>{escape(row.trigger)}</td>
  <td>{escape(row.next_event)}</td>
  <td>{escape(seconds)}s</td>
  <td>{escape(row.classification)}</td>
</tr>"""


def _render_team_segments(finding: TeamSegmentFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_team_segment_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Segment</th>
          <th>Avs pressure</th>
          <th>Other pressure</th>
          <th>Avs share</th>
          <th>Vs usual</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Period pressure check",
        table_html=table_html,
    )


def _render_team_segment_row(row: TeamSegmentEvidenceRow) -> str:
    delta = f"{row.share_delta * 100:+.0f} pts"
    return f"""<tr>
  <td>{escape(row.segment)}</td>
  <td>{row.pressure_for}</td>
  <td>{row.pressure_against}</td>
  <td>{row.pressure_share * 100:.0f}%</td>
  <td>{escape(delta)}</td>
</tr>"""


def _render_team_pressure(finding: TeamPressureFinding | None) -> str:
    if finding is None:
        return ""
    rows = "\n".join(_render_team_pressure_row(row) for row in finding.evidence_rows)
    table_html = f"""<table>
      <thead>
        <tr>
          <th>Area</th>
          <th>Avs</th>
          <th>Other team</th>
          <th>Avs share</th>
          <th>Vs usual</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>"""
    return _render_expandable_insight(
        title=finding.title,
        phrase=finding.value,
        preview=finding.detail,
        evidence=finding.evidence,
        section_label="Pressure type check",
        table_html=table_html,
    )


def _render_team_pressure_row(row: TeamPressureEvidenceRow) -> str:
    delta = f"{row.share_delta * 100:+.0f} pts"
    return f"""<tr>
  <td>{escape(row.label)}</td>
  <td>{row.pressure_for}</td>
  <td>{row.pressure_against}</td>
  <td>{row.pressure_share * 100:.0f}%</td>
  <td>{escape(delta)}</td>
</tr>"""


def _render_player_value_row(row: PlayerValueEvidenceRow) -> str:
    return f"""<tr>
  <td>{escape(row.player_name)}</td>
  <td>{escape(row.position)}</td>
  <td>{row.games}</td>
  <td>{row.minutes:.1f}</td>
  <td>{row.points}</td>
  <td>{row.shots_on_goal}</td>
  <td>{row.blocked_shots}</td>
  <td>{row.takeaways}</td>
  <td>{row.hits}</td>
  <td>{row.useful_actions:.1f}</td>
  <td>{row.useful_actions_per_20:.1f}</td>
</tr>"""


def _friendlier_phrase(value: str) -> str:
    return value.replace(":", " is at")


def _render_recovery_row(row: RecoveryEvidenceRow) -> str:
    seconds = "-" if row.seconds_to_next_pressure is None else str(row.seconds_to_next_pressure)
    return f"""<tr>
  <td>{row.game_id}</td>
  <td>P{row.period} {escape(row.trigger_time)}</td>
  <td>{escape(row.trigger)}</td>
  <td>{escape(row.next_event)}</td>
  <td>{escape(seconds)}s</td>
  <td>{escape(row.classification)}</td>
</tr>"""


def _render_card(card: InsightCard) -> str:
    return f"""<article class="card">
  <h2>{escape(card.title)}</h2>
  <div class="value">{escape(card.value)}</div>
  <p class="detail">{escape(card.detail)}</p>
  <p class="evidence">{escape(card.evidence)}</p>
</article>"""


def _render_game_row(game: GameSummary) -> str:
    score = _score(game)
    shots = _shots(game)
    power_play = _power_play(game)
    result_class = "result-w" if game.result == "W" else "result-loss"
    return f"""<tr>
  <td>{escape(game.date)}</td>
  <td>{escape(game.opponent)}</td>
  <td>{escape(game.home_away)}</td>
  <td class="{result_class}">{escape(game.result)}</td>
  <td>{escape(score)}</td>
  <td>{escape(shots)}</td>
  <td>{escape(power_play)}</td>
</tr>"""


def _score(game: GameSummary) -> str:
    if game.goals_for is None or game.goals_against is None:
        return "-"
    return f"{game.goals_for}-{game.goals_against}"


def _shots(game: GameSummary) -> str:
    if game.shots_for is None or game.shots_against is None:
        return "-"
    return f"{game.shots_for}-{game.shots_against}"


def _power_play(game: GameSummary) -> str:
    if game.power_play_goals_for is None or game.power_play_opportunities_for is None:
        return "-"
    return f"{game.power_play_goals_for}/{game.power_play_opportunities_for}"
