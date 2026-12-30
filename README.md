# Dispatch Operations Report

A Python + SQL project that loads dispatch data into SQLite and
produces an operations report: on-time performance, driver rankings,
lane revenue, delay reasons, and weekly trend.

This is a demo project built with synthetic sample data: 500 loads over
three months across 12 drivers and 12 Canadian lanes, with pickup times,
scheduled vs. actual delivery times, miles, revenue, and a delay reason
recorded for every late load. The structure mirrors what a small carrier
tracks, informed by my 22 months working in dispatch and logistics
operations.

## Problem it solves

Dispatch data usually sits in spreadsheets or a TMS export where nobody
can answer basic questions: Are we hitting delivery windows? Which
drivers and lanes make money? Why are loads late? This project puts the
data in a database and answers those questions with repeatable SQL
queries instead of one-off spreadsheet work.

## How to run

```bash
pip install pandas openpyxl
python generate_dispatch_data.py  # creates data/dispatch_loads.csv (500 loads)
python dispatch_report.py         # creates output/dispatch.db and the report
```

The analysis queries live in `queries.sql`, separate from the Python
code, so they can be reviewed, reused, or pointed at a real database.

## Output

`output/dispatch_operations_report.xlsx` with six sheets:

- **Summary** — headline KPIs: loads, on-time %, miles, revenue,
  revenue per mile, top driver, top lane, top delay reason
- **On-Time Summary** — overall on-time percentage (83.8% in the sample)
- **Driver Performance** — loads, miles, revenue, revenue per mile,
  and on-time % per driver
- **Lane Revenue** — loads, average miles, revenue, and on-time %
  per origin-destination lane
- **Delay Reasons** — late loads grouped by reason with share of total
- **Weekly Trend** — loads, miles, revenue, and on-time % by week

## Tools

Python, SQLite, SQL, pandas, openpyxl
