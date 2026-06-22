# IPL Cricket Analytics Engine

Analysing IPL data (2008–2017) using Python and SQLite. Built this as a DA portfolio project — wanted to get hands-on with SQL window functions on a dataset I actually care about.

Dataset: Kaggle IPL dataset — 636 matches, 150,460 deliveries across 10 seasons.

## What it does

Loads the raw CSVs into a SQLite database and runs analytical queries on top. The interesting part is the SQL — specifically window functions like RANK(), LAG(), and SUM() OVER which let you do things like track a bowler's economy across seasons or rank batsmen within each season without multiple queries.

## Stack

Python, pandas, SQLite, matplotlib

## Structure

data/       — put matches.csv and deliveries.csv here (not tracked)  
db/         — schema.sql defines the tables; ipl.db generated on first run  
queries/    — all SQL queries  
reports/    — charts output here  
loader.py   — reads CSVs, cleans, loads into SQLite  
viz.py      — matplotlib charts  

## Running it

pip install pandas matplotlib  
python loader.py             (creates ipl.db)  
python queries/queries.py    (runs all queries)  
python viz.py                (generates charts in reports/)  

## A few things I found

- Teams that field after winning the toss win 55.7% of matches vs 45.7% when batting first — consistent across all 10 seasons
- Zaheer Khan's death-over economy went from 8.17 in 2009 to 13.0 by 2017 — visible decline with age
- OverallQual is by far the strongest predictor in the house price model, swamping most other features

## Window functions used

RANK() OVER (PARTITION BY season ORDER BY runs DESC) — season batting leaderboard  
SUM() OVER (PARTITION BY batsman ORDER BY match_id ROWS UNBOUNDED PRECEDING) — career running total  
LAG(economy) OVER (PARTITION BY bowler ORDER BY season) — year-on-year economy change  
NTILE(4) OVER (ORDER BY economy) — bowler economy quartiles