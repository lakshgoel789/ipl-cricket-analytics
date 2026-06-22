import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "db" / "ipl.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def run(sql):
    conn = get_conn()
    df = pd.read_sql_query(sql, conn)
    conn.close()
    return df

# Q1 — Top 10 run scorers
Q1 = """
SELECT
    batsman,
    SUM(batsman_runs)                                      AS total_runs,
    COUNT(*)                                               AS balls_faced,
    ROUND(SUM(batsman_runs)*100.0 / NULLIF(COUNT(*),0), 1) AS strike_rate,
    SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END)       AS fours,
    SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END)       AS sixes
FROM deliveries
WHERE wide_runs = 0
GROUP BY batsman
ORDER BY total_runs DESC
LIMIT 10;
"""

# Q2 — Top 10 wicket takers
Q2 = """
SELECT
    bowler,
    COUNT(CASE WHEN dismissal_kind NOT IN
        ('run out','retired hurt','obstructing the field','')
        THEN 1 END)                                        AS wickets,
    ROUND(SUM(total_runs)*6.0 /
        NULLIF(COUNT(*)-SUM(wide_runs)-SUM(noball_runs),0),2) AS economy,
    COUNT(DISTINCT match_id)                               AS matches
FROM deliveries
GROUP BY bowler
HAVING wickets >= 10
ORDER BY wickets DESC
LIMIT 10;
"""

# Q3 — WINDOW: Season batting rank (RANK + DENSE_RANK)
Q3 = """
WITH season_runs AS (
    SELECT m.season, d.batsman, SUM(d.batsman_runs) AS runs
    FROM deliveries d
    JOIN matches m ON d.match_id = m.id
    WHERE d.wide_runs = 0
    GROUP BY m.season, d.batsman
)
SELECT
    season, batsman, runs,
    RANK()       OVER (PARTITION BY season ORDER BY runs DESC) AS rnk,
    DENSE_RANK() OVER (PARTITION BY season ORDER BY runs DESC) AS dense_rnk
FROM season_runs
ORDER BY season, rnk
LIMIT 30;
"""

# Q4 — WINDOW: Career running total (SUM OVER)
Q4 = """
WITH match_scores AS (
    SELECT match_id, batsman, SUM(batsman_runs) AS match_runs
    FROM deliveries WHERE wide_runs = 0
    GROUP BY match_id, batsman
)
SELECT
    batsman, match_id, match_runs,
    SUM(match_runs) OVER (
        PARTITION BY batsman
        ORDER BY match_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS career_total
FROM match_scores
WHERE batsman IN (
    SELECT batsman FROM deliveries
    WHERE wide_runs = 0
    GROUP BY batsman
    ORDER BY SUM(batsman_runs) DESC
    LIMIT 3
)
ORDER BY batsman, match_id;
"""

# Q5 — WINDOW: LAG — death over economy change per season
Q5 = """
WITH death AS (
    SELECT m.season, d.bowler,
        ROUND(SUM(d.total_runs)*6.0 /
            NULLIF(COUNT(*)-SUM(d.wide_runs)-SUM(d.noball_runs),0),2) AS economy
    FROM deliveries d
    JOIN matches m ON d.match_id = m.id
    WHERE d.over >= 17
    GROUP BY m.season, d.bowler
    HAVING COUNT(*) >= 12
)
SELECT
    season, bowler, economy,
    LAG(economy) OVER (PARTITION BY bowler ORDER BY season) AS prev_economy,
    ROUND(economy - LAG(economy)
        OVER (PARTITION BY bowler ORDER BY season), 2)      AS delta
FROM death
ORDER BY bowler, season;
"""

# Q6 — Toss impact
Q6 = """
SELECT
    toss_decision,
    COUNT(*)                                                    AS matches,
    SUM(CASE WHEN toss_winner=winner THEN 1 ELSE 0 END)        AS toss_winner_won,
    ROUND(SUM(CASE WHEN toss_winner=winner THEN 1 ELSE 0 END)
        *100.0/COUNT(*), 1)                                    AS win_pct
FROM matches
WHERE result='normal'
GROUP BY toss_decision;
"""

ALL = {
    "Q1 Top run scorers":          Q1,
    "Q2 Top wicket takers":        Q2,
    "Q3 Season rank (RANK)":       Q3,
    "Q4 Career running total":     Q4,
    "Q5 Death economy LAG":        Q5,
    "Q6 Toss impact":              Q6,
}

if __name__ == "__main__":
    for label, sql in ALL.items():
        print(f"\n{'='*55}")
        print(f" {label}")
        print('='*55)
        df = run(sql)
        print(df.to_string(index=False))