-- =============================================================
-- IPL Analytics Engine — Schema
-- Tables: matches, deliveries (raw), + derived views
-- =============================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ---------------------------------------------------------------
-- 1. MATCHES  (one row per match)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS matches (
    id                  INTEGER PRIMARY KEY,
    season              INTEGER NOT NULL,
    city                TEXT,
    date                TEXT NOT NULL,          -- ISO-8601
    team1               TEXT NOT NULL,
    team2               TEXT NOT NULL,
    toss_winner         TEXT NOT NULL,
    toss_decision       TEXT NOT NULL,          -- 'bat' | 'field'
    result              TEXT,                   -- 'normal' | 'tie' | 'no result'
    dl_applied          INTEGER DEFAULT 0,      -- 0/1
    winner              TEXT,
    win_by_runs         INTEGER DEFAULT 0,
    win_by_wickets      INTEGER DEFAULT 0,
    player_of_match     TEXT,
    venue               TEXT,
    umpire1             TEXT,
    umpire2             TEXT
);

-- ---------------------------------------------------------------
-- 2. DELIVERIES  (one row per ball bowled)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS deliveries (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    match_id            INTEGER NOT NULL REFERENCES matches(id),
    inning              INTEGER NOT NULL,       -- 1 or 2
    batting_team        TEXT NOT NULL,
    bowling_team        TEXT NOT NULL,
    over                INTEGER NOT NULL,       -- 0-indexed in raw data → stored 1-indexed
    ball                INTEGER NOT NULL,
    batsman             TEXT NOT NULL,
    non_striker         TEXT NOT NULL,
    bowler              TEXT NOT NULL,
    is_super_over       INTEGER DEFAULT 0,
    wide_runs           INTEGER DEFAULT 0,
    bye_runs            INTEGER DEFAULT 0,
    legbye_runs         INTEGER DEFAULT 0,
    noball_runs         INTEGER DEFAULT 0,
    penalty_runs        INTEGER DEFAULT 0,
    batsman_runs        INTEGER DEFAULT 0,
    extra_runs          INTEGER DEFAULT 0,
    total_runs          INTEGER DEFAULT 0,
    player_dismissed    TEXT,
    dismissal_kind      TEXT,
    fielder             TEXT
);

-- ---------------------------------------------------------------
-- 3. INDEXES  (speed up the heavy window-function queries)
-- ---------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_del_match    ON deliveries(match_id);
CREATE INDEX IF NOT EXISTS idx_del_batsman  ON deliveries(batsman);
CREATE INDEX IF NOT EXISTS idx_del_bowler   ON deliveries(bowler);
CREATE INDEX IF NOT EXISTS idx_del_inning   ON deliveries(inning);
CREATE INDEX IF NOT EXISTS idx_match_season ON matches(season);
CREATE INDEX IF NOT EXISTS idx_match_winner ON matches(winner);
