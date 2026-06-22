import argparse
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
DB_PATH     = BASE_DIR / "db" / "ipl.db"
SCHEMA_PATH = BASE_DIR / "db" / "schema.sql"

MATCHES_COLS = {
    "id":"id","season":"season","city":"city","date":"date",
    "team1":"team1","team2":"team2","toss_winner":"toss_winner",
    "toss_decision":"toss_decision","result":"result","dl_applied":"dl_applied",
    "winner":"winner","win_by_runs":"win_by_runs","win_by_wickets":"win_by_wickets",
    "player_of_match":"player_of_match","venue":"venue","umpire1":"umpire1","umpire2":"umpire2",
}

DELIVERIES_COLS = {
    "match_id":"match_id","inning":"inning","batting_team":"batting_team",
    "bowling_team":"bowling_team","over":"over","ball":"ball","batsman":"batsman",
    "non_striker":"non_striker","bowler":"bowler","is_super_over":"is_super_over",
    "wide_runs":"wide_runs","bye_runs":"bye_runs","legbye_runs":"legbye_runs",
    "noball_runs":"noball_runs","penalty_runs":"penalty_runs","batsman_runs":"batsman_runs",
    "extra_runs":"extra_runs","total_runs":"total_runs","player_dismissed":"player_dismissed",
    "dismissal_kind":"dismissal_kind","fielder":"fielder",
}

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn

def apply_schema(conn):
    with open(SCHEMA_PATH) as f:
        conn.executescript(f.read())
    print("Schema applied")

def load_matches(conn, csv_path):
    df = pd.read_csv(csv_path)
    print(f"matches.csv: {len(df)} rows")
    print(f"Columns found: {list(df.columns)}")
    df.columns = [c.strip().lower().replace(" ","_") for c in df.columns]
    keep = [c for c in MATCHES_COLS if c in df.columns]
    df = df[keep].rename(columns=MATCHES_COLS)
    df["dl_applied"]     = df.get("dl_applied", 0).fillna(0).astype(int)
    df["win_by_runs"]    = df.get("win_by_runs", 0).fillna(0).astype(int)
    df["win_by_wickets"] = df.get("win_by_wickets", 0).fillna(0).astype(int)
    df["city"]           = df.get("city", "").fillna("Unknown")
    df["winner"]         = df.get("winner", "").fillna("")
    df.to_sql("matches", conn, if_exists="replace", index=False)
    print(f"Loaded {len(df)} matches")

def load_deliveries(conn, csv_path):
    df = pd.read_csv(csv_path)
    print(f"deliveries.csv: {len(df)} rows")
    print(f"Columns found: {list(df.columns)}")
    df.columns = [c.strip().lower().replace(" ","_") for c in df.columns]
    keep = [c for c in DELIVERIES_COLS if c in df.columns]
    df = df[keep].rename(columns=DELIVERIES_COLS)
    if "over" in df.columns:
        df["over"] = df["over"] + 1
    int_cols = ["wide_runs","bye_runs","legbye_runs","noball_runs",
                "penalty_runs","batsman_runs","extra_runs","total_runs","is_super_over"]
    for col in int_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0).astype(int)
    for col in ["player_dismissed","dismissal_kind","fielder"]:
        if col in df.columns:
            df[col] = df[col].fillna("")
    df.to_sql("deliveries", conn, if_exists="replace", index=False)
    print(f"Loaded {len(df)} deliveries")

def sanity_check(conn):
    print("\n── Sanity Check ──────────────")
    checks = {
        "Total matches"    : "SELECT COUNT(*) FROM matches",
        "Total deliveries" : "SELECT COUNT(*) FROM deliveries",
        "Seasons covered"  : "SELECT COUNT(DISTINCT season) FROM matches",
        "Unique batsmen"   : "SELECT COUNT(DISTINCT batsman) FROM deliveries",
        "Unique bowlers"   : "SELECT COUNT(DISTINCT bowler) FROM deliveries",
    }
    for label, sql in checks.items():
        val = conn.execute(sql).fetchone()[0]
        print(f"  {label:<22}: {val}")

def main():
    matches_csv    = DATA_DIR / "matches.csv"
    deliveries_csv = DATA_DIR / "deliveries.csv"
    for f in [matches_csv, deliveries_csv]:
        if not f.exists():
            print(f"Missing: {f}")
            return
    conn = connect()
    apply_schema(conn)
    print("\nLoading matches...")
    load_matches(conn, matches_csv)
    print("\nLoading deliveries...")
    load_deliveries(conn, deliveries_csv)
    conn.commit()
    sanity_check(conn)
    conn.close()
    print("\nDone — ipl.db is ready.")

if __name__ == "__main__":
    main()