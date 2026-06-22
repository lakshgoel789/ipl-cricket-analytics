# IPL Cricket Analytics Engine
**DA Portfolio Project | IIT Delhi | Python · SQLite · pandas · SQL Window Functions · matplotlib**

---

## Project Overview

A data analytics pipeline built on the Kaggle IPL dataset (~950 matches, ~200K deliveries).  
Demonstrates core DA skills: schema design, ETL, advanced SQL, and visualization.

## Tech Stack

| Layer        | Tool                    |
|--------------|-------------------------|
| Language     | Python 3.10+            |
| Storage      | SQLite (via `sqlite3`)  |
| Data wrangling | pandas                |
| Querying     | SQL with window functions |
| Visualization | matplotlib, seaborn   |

---

## Folder Structure

```
ipl_analytics/
├── data/                   ← Drop matches.csv + deliveries.csv here
├── db/
│   ├── schema.sql          ← Table definitions + indexes
│   └── ipl.db              ← Auto-generated SQLite database
├── queries/
│   └── queries.py          ← 10 analytical SQL queries
├── reports/                ← Generated charts (PNG)
├── loader.py               ← ETL: CSV → SQLite
├── viz.py                  ← matplotlib visualizations
└── README.md
```

---

## Quick Start

```bash
# 1. Clone / open project
cd ipl_analytics

# 2. Add your Kaggle CSVs
cp ~/Downloads/matches.csv    data/
cp ~/Downloads/deliveries.csv data/

# 3. Load data into SQLite
python loader.py

# 4. Run SQL analytics queries
python queries/queries.py

# 5. Generate all charts
python viz.py
```

---

## Dataset

- **Source**: [Kaggle IPL Dataset](https://www.kaggle.com/datasets/manasgarg/ipl)  
- **matches.csv**: ~950 rows — one per IPL match (2008–2022)  
- **deliveries.csv**: ~200,000 rows — one per ball bowled  

---

## SQL Window Functions Used

| Query | Window Function | Purpose |
|-------|----------------|---------|
| Q3 | `RANK() OVER (PARTITION BY season ORDER BY runs DESC)` | Season batting rank |
| Q4 | `SUM() OVER (PARTITION BY batsman ORDER BY match_id ROWS UNBOUNDED)` | Career running total |
| Q5 | `LAG(economy) OVER (PARTITION BY bowler ORDER BY season)` | Economy change YoY |
| Q8 | `NTILE(4) OVER (ORDER BY economy)` | Economy quartile buckets |
| Q8 | `PERCENT_RANK() OVER (ORDER BY economy)` | Percentile ranking |

---

## Key Analytical Questions Answered

1. **Who are the top 20 run-scorers of all time, and what are their strike rates?**
2. **Who are the top 20 wicket-takers, with economy and bowling average?**
3. **How does each player's batting rank change season to season?** *(RANK window)*
4. **What is the career running total of the top 5 batsmen, match by match?** *(SUM window)*
5. **Who bowls best in the death overs, and how has their economy changed over seasons?** *(LAG window)*
6. **Does winning the toss actually help? Bat vs Field breakdown.**
7. **Which venues produce the highest-scoring first innings?**
8. **Which bowler quartile do players fall in by economy rate?** *(NTILE window)*
9. **Which teams are best at powerplay vs death over acceleration?**
10. **All-time win count per IPL team.**

---

## CV Talking Points

- Designed normalized relational schema with foreign key constraints and selective indexes
- Built ETL pipeline handling ~200K records with pandas column normalization and null handling
- Wrote 10 analytical SQL queries including 5 distinct window functions (`RANK`, `DENSE_RANK`, `SUM`, `LAG`, `NTILE`, `PERCENT_RANK`)
- Produced 8 matplotlib visualizations with custom dark theme and IPL team color palette
- End-to-end: raw CSV → cleaned SQLite → SQL analysis → visual reports
