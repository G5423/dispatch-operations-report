"""Dispatch operations report: CSV -> SQLite -> SQL analysis -> Excel.

Input : data/dispatch_loads.csv (synthetic sample data, ~500 loads)
        queries.sql             (the analysis queries, kept separate
                                 so they can be reviewed and reused)
Output: output/dispatch.db                    SQLite database
        output/dispatch_operations_report.xlsx
        - "Summary"            headline KPIs
        - "On-Time Summary"    on-time percentage overall
        - "Driver Performance" loads, miles, revenue, on-time % per driver
        - "Lane Revenue"       revenue and on-time % per lane
        - "Delay Reasons"      why late loads were late
        - "Weekly Trend"       loads, revenue, on-time % by week
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = Path(__file__).parent
INPUT = BASE / "data" / "dispatch_loads.csv"
QUERIES = BASE / "queries.sql"
DB_PATH = BASE / "output" / "dispatch.db"
OUTPUT = BASE / "output" / "dispatch_operations_report.xlsx"

SHEET_TITLES = {
    "on_time_summary": "On-Time Summary",
    "driver_performance": "Driver Performance",
    "lane_revenue": "Lane Revenue",
    "delay_reasons": "Delay Reasons",
    "weekly_trend": "Weekly Trend",
}
HEADER_FILL = PatternFill("solid", fgColor="0F2A43")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name="Calibri", bold=True, color="0F2A43", size=14)


def load_database(df):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("loads", conn, if_exists="replace", index=False)
    conn.commit()
    return conn


def parse_queries(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"--\s*name:\s*(\w+)", text)
    queries = {}
    for name, sql in zip(parts[1::2], parts[2::2]):
        sql = sql.strip().rstrip(";")
        if sql:
            queries[name] = sql
    return queries


def style_sheet(ws, widths):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width


def main():
    df = pd.read_csv(INPUT)
    conn = load_database(df)
    queries = parse_queries(QUERIES)
    results = {name: pd.read_sql_query(sql, conn)
               for name, sql in queries.items()}
    conn.close()

    on_time = results["on_time_summary"].iloc[0]
    top_driver = results["driver_performance"].iloc[0]
    top_lane = results["lane_revenue"].iloc[0]
    top_delay = results["delay_reasons"].iloc[0]
    summary = pd.DataFrame([
        ("Period", f"{df['pickup_date'].min()} to {df['pickup_date'].max()}"),
        ("Total loads", int(on_time["total_loads"])),
        ("On-time loads", int(on_time["on_time_loads"])),
        ("Late loads", int(on_time["late_loads"])),
        ("On-time percentage", f"{on_time['on_time_pct']}%"),
        ("Total miles", int(df["miles"].sum())),
        ("Total revenue", float(df["revenue"].sum())),
        ("Avg revenue per mile", round(df["revenue"].sum() / df["miles"].sum(), 2)),
        ("Top driver by revenue",
         f"{top_driver['driver']} (${top_driver['total_revenue']:,.2f}, "
         f"{int(top_driver['loads'])} loads)"),
        ("Top lane by revenue",
         f"{top_lane['lane']} (${top_lane['total_revenue']:,.2f}, "
         f"{int(top_lane['loads'])} loads)"),
        ("Top delay reason",
         f"{top_delay['delay_reason']} ({int(top_delay['late_loads'])} late loads)"),
    ], columns=["Metric", "Value"])

    widths = {
        "Summary": [26, 52],
        "On-Time Summary": [16, 16, 14, 16],
        "Driver Performance": [18, 10, 14, 16, 18, 14],
        "Lane Revenue": [42, 10, 12, 16, 22, 14],
        "Delay Reasons": [30, 14, 18],
        "Weekly Trend": [14, 10, 14, 16, 14],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUTPUT, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Summary", index=False, startrow=2)
        for name, frame in results.items():
            frame.to_excel(writer, sheet_name=SHEET_TITLES[name], index=False)
        wb = writer.book
        ws = wb["Summary"]
        ws["A1"] = "Dispatch Operations Report - Summary"
        ws["A1"].font = TITLE_FONT
        for i, width in enumerate(widths["Summary"], start=1):
            ws.column_dimensions[get_column_letter(i)].width = width
        # Total revenue row (row 3 header + 7th metric)
        ws.cell(row=10, column=2).number_format = '"$"#,##0.00'
        for title in SHEET_TITLES.values():
            style_sheet(wb[title], widths[title])
        for cell in wb["Driver Performance"]["D"][1:]:
            cell.number_format = '"$"#,##0.00'
        for cell in wb["Lane Revenue"]["D"][1:]:
            cell.number_format = '"$"#,##0.00'
        for cell in wb["Lane Revenue"]["E"][1:]:
            cell.number_format = '"$"#,##0.00'
        for cell in wb["Weekly Trend"]["D"][1:]:
            cell.number_format = '"$"#,##0.00'

    print(f"Loads: {int(on_time['total_loads'])}, "
          f"on-time {on_time['on_time_pct']}%")
    print(f"Total revenue: ${df['revenue'].sum():,.2f} "
          f"over {int(df['miles'].sum()):,} miles")
    print(f"Wrote {OUTPUT} and {DB_PATH}")


if __name__ == "__main__":
    main()
