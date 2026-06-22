"""
viz.py — IPL Analytics Engine
Generates matplotlib charts from the SQL query results.
Saves PNGs to reports/ folder.

Usage:
    python viz.py          # generate all charts
    python viz.py --show   # also open interactive windows
"""

import sqlite3
import sys
import argparse
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "queries"))
from queries import (
    get_conn, run,
    Q1_TOP_BATSMEN, Q2_TOP_BOWLERS, Q3_SEASON_BATTING_RANK,
    Q6_TOSS_IMPACT, Q7_VENUE_SCORES, Q9_POWERPLAY_VS_DEATH,
    Q10_TEAM_WIN_COUNT, Q5_DEATH_OVER_ECONOMY
)

REPORTS_DIR = Path(__file__).parent.parent / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

# ── Style ─────────────────────────────────────────────────────
DARK_BG  = "#0f1117"
CARD_BG  = "#1a1d27"
ACCENT   = "#f5a623"
GREEN    = "#2ecc71"
RED      = "#e74c3c"
BLUE     = "#3498db"
TEXT     = "#e8e8e8"

IPL_COLORS = {
    "Mumbai Indians"          : "#004BA0",
    "Chennai Super Kings"     : "#FDB913",
    "Royal Challengers Bangalore": "#EC1C24",
    "Kolkata Knight Riders"   : "#2E0854",
    "Sunrisers Hyderabad"     : "#F7A721",
    "Delhi Capitals"          : "#00368D",
    "Delhi Daredevils"        : "#00368D",
    "Rajasthan Royals"        : "#EA1A85",
    "Punjab Kings"            : "#ED1B24",
    "Kings XI Punjab"         : "#ED1B24",
    "Deccan Chargers"         : "#F7A721",
    "Pune Warriors"           : "#1BABD5",
    "Kochi Tuskers Kerala"    : "#F26522",
    "Rising Pune Supergiants" : "#870F57",
    "Rising Pune Supergiant"  : "#870F57",
    "Gujarat Lions"           : "#EF7B23",
    "Lucknow Super Giants"    : "#A72056",
    "Gujarat Titans"          : "#1C4B8E",
}

def team_color(team: str) -> str:
    return IPL_COLORS.get(team, ACCENT)

def setup_fig(title: str, figsize=(14, 6)):
    fig, ax = plt.subplots(figsize=figsize, facecolor=DARK_BG)
    ax.set_facecolor(CARD_BG)
    ax.tick_params(colors=TEXT)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)
    ax.title.set_color(ACCENT)
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12)
    for spine in ax.spines.values():
        spine.set_edgecolor("#333")
    return fig, ax

def save(fig, name: str, show: bool):
    path = REPORTS_DIR / name
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=DARK_BG)
    print(f"  ✓ Saved {path.name}")
    if show:
        plt.show()
    plt.close(fig)


# ── Chart 1: Top Batsmen ──────────────────────────────────────
def chart_top_batsmen(conn, show):
    df = run(conn, Q1_TOP_BATSMEN).head(15)
    fig, ax = setup_fig("Top 15 IPL Run-Scorers (All Time)", (14, 7))
    colors = [BLUE if i % 2 == 0 else ACCENT for i in range(len(df))]
    bars = ax.barh(df["batsman"], df["total_runs"], color=colors, edgecolor="none")
    ax.set_xlabel("Total Runs", color=TEXT)
    ax.invert_yaxis()
    # annotate SR
    for bar, sr in zip(bars, df["strike_rate"]):
        ax.text(bar.get_width() + 30, bar.get_y() + bar.get_height()/2,
                f"SR {sr}", va="center", fontsize=8, color=TEXT)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    save(fig, "01_top_batsmen.png", show)


# ── Chart 2: Top Bowlers ──────────────────────────────────────
def chart_top_bowlers(conn, show):
    df = run(conn, Q2_TOP_BOWLERS).head(15)
    fig, ax = setup_fig("Top 15 IPL Wicket-Takers", (14, 7))
    colors = [RED if i % 2 == 0 else ACCENT for i in range(len(df))]
    ax.barh(df["bowler"], df["wickets"], color=colors, edgecolor="none")
    ax.set_xlabel("Wickets", color=TEXT)
    ax.invert_yaxis()
    save(fig, "02_top_bowlers.png", show)


# ── Chart 3: Season Orange Cap (top run-scorer per season) ────
def chart_orange_cap(conn, show):
    sql = """
    WITH season_runs AS (
        SELECT m.season, d.batsman, SUM(d.batsman_runs) AS runs
        FROM deliveries d JOIN matches m ON d.match_id = m.id
        WHERE d.wide_runs = 0
        GROUP BY m.season, d.batsman
    ),
    ranked AS (
        SELECT *, RANK() OVER (PARTITION BY season ORDER BY runs DESC) AS rk
        FROM season_runs
    )
    SELECT season, batsman, runs FROM ranked WHERE rk = 1 ORDER BY season;
    """
    df = run(conn, sql)
    fig, ax = setup_fig("Orange Cap Winners — Runs Scored Each Season", (14, 6))
    ax.bar(df["season"].astype(str), df["runs"], color=ACCENT, edgecolor="none")
    for i, row in df.iterrows():
        ax.text(i, row["runs"] + 15, row["batsman"].split()[-1],
                ha="center", fontsize=7, color=TEXT, rotation=45)
    ax.set_xlabel("Season", color=TEXT)
    ax.set_ylabel("Runs", color=TEXT)
    save(fig, "03_orange_cap.png", show)


# ── Chart 4: Toss Impact ──────────────────────────────────────
def chart_toss_impact(conn, show):
    df = run(conn, Q6_TOSS_IMPACT)
    fig, ax = setup_fig("Toss Impact — Win% When Choosing Bat vs Field", (8, 5))
    bars = ax.bar(df["toss_decision"], df["win_pct"],
                  color=[GREEN, BLUE], width=0.4, edgecolor="none")
    ax.set_ylabel("Win %", color=TEXT)
    ax.set_ylim(0, 70)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"{bar.get_height():.1f}%", ha="center", color=TEXT, fontweight="bold")
    save(fig, "04_toss_impact.png", show)


# ── Chart 5: Powerplay vs Death RR ───────────────────────────
def chart_pp_vs_death(conn, show):
    df = run(conn, Q9_POWERPLAY_VS_DEATH)
    df = df.dropna().sort_values("death_rr", ascending=False).head(12)
    x = range(len(df))
    w = 0.35
    fig, ax = setup_fig("Powerplay vs Death Over Run Rates (1st Innings)", (14, 6))
    ax.bar([i - w/2 for i in x], df["pp_rr"], width=w, label="Powerplay (Ov 1-6)",
           color=BLUE, edgecolor="none")
    ax.bar([i + w/2 for i in x], df["death_rr"], width=w, label="Death (Ov 17-20)",
           color=RED, edgecolor="none")
    ax.set_xticks(list(x))
    ax.set_xticklabels([t.replace(" ", "\n") for t in df["batting_team"]],
                       fontsize=7, color=TEXT)
    ax.set_ylabel("Run Rate", color=TEXT)
    ax.legend(facecolor=CARD_BG, labelcolor=TEXT)
    save(fig, "05_pp_vs_death.png", show)


# ── Chart 6: Team Win Counts ──────────────────────────────────
def chart_team_wins(conn, show):
    df = run(conn, Q10_TEAM_WIN_COUNT).head(12)
    fig, ax = setup_fig("All-Time IPL Win Count by Team", (14, 6))
    colors = [team_color(t) for t in df["team"]]
    ax.bar(df["team"], df["total_wins"], color=colors, edgecolor="none")
    ax.set_xticklabels([t.replace(" ", "\n") for t in df["team"]],
                       fontsize=7, color=TEXT)
    ax.set_ylabel("Wins", color=TEXT)
    save(fig, "06_team_wins.png", show)


# ── Chart 7: Venue Average Scores ────────────────────────────
def chart_venue_scores(conn, show):
    df = run(conn, Q7_VENUE_SCORES).head(12)
    fig, ax = setup_fig("Top Venues — Average 1st Innings Score", (14, 6))
    ax.barh(df["venue"], df["avg_1st_innings"], color=ACCENT, edgecolor="none")
    ax.invert_yaxis()
    ax.set_xlabel("Average Runs (1st Innings)", color=TEXT)
    save(fig, "07_venue_scores.png", show)


# ── Chart 8: Death-over economy trends (line chart) ──────────
def chart_death_economy(conn, show):
    df = run(conn, Q5_DEATH_OVER_ECONOMY)
    # top 5 bowlers by appearances
    top_bowlers = df.groupby("bowler")["season"].count().nlargest(5).index
    fig, ax = setup_fig("Death-Over Economy Trend — Top 5 Bowlers", (14, 6))
    palette = [ACCENT, BLUE, GREEN, RED, "#9b59b6"]
    for i, bowler in enumerate(top_bowlers):
        sub = df[df["bowler"] == bowler].sort_values("season")
        ax.plot(sub["season"], sub["economy"], marker="o", label=bowler,
                color=palette[i % len(palette)], linewidth=2)
    ax.set_xlabel("Season", color=TEXT)
    ax.set_ylabel("Economy Rate", color=TEXT)
    ax.legend(facecolor=CARD_BG, labelcolor=TEXT, fontsize=8)
    save(fig, "08_death_economy_trend.png", show)


# ── Main ──────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="Open interactive windows")
    args = parser.parse_args()

    conn = get_conn()
    print("Generating charts → reports/\n")

    chart_top_batsmen(conn, args.show)
    chart_top_bowlers(conn, args.show)
    chart_orange_cap(conn, args.show)
    chart_toss_impact(conn, args.show)
    chart_pp_vs_death(conn, args.show)
    chart_team_wins(conn, args.show)
    chart_venue_scores(conn, args.show)
    chart_death_economy(conn, args.show)

    conn.close()
    print("\nAll charts saved to reports/")


if __name__ == "__main__":
    main()
