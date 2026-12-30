"""Generate synthetic dispatch/load data: ~500 loads over 3 months.

Fields mirror what a small carrier tracks: load ID, date, driver,
origin/destination lane, miles, revenue, pickup and scheduled/actual
delivery times, on-time flag, and delay reason for late loads.
Run dispatch_report.py to load it into SQLite and build the report.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(99)
OUT = Path(__file__).parent / "data" / "dispatch_loads.csv"

DRIVERS = ["J. Carter", "M. Singh", "R. Thompson", "A. Novak", "D. Fraser",
           "K. O'Brien", "S. Gill", "P. Dubois", "T. Nguyen", "B. Walsh",
           "H. Ahmed", "C. Meyer"]
# (origin, destination, approx miles)
LANES = [
    ("Toronto, ON", "Montreal, QC", 335),
    ("Toronto, ON", "Ottawa, ON", 280),
    ("Brampton, ON", "London, ON", 120),
    ("Mississauga, ON", "Hamilton, ON", 45),
    ("Toronto, ON", "Windsor, ON", 230),
    ("Winnipeg, MB", "Regina, SK", 355),
    ("Calgary, AB", "Edmonton, AB", 185),
    ("Vancouver, BC", "Calgary, AB", 605),
    ("Toronto, ON", "Winnipeg, MB", 1370),
    ("Montreal, QC", "Quebec City, QC", 160),
    ("Hamilton, ON", "Kingston, ON", 195),
    ("London, ON", "Toronto, ON", 120),
]
DELAY_REASONS = [("Traffic congestion", 30), ("Shipper loading delay", 22),
                 ("Weather", 16), ("Receiver unloading delay", 14),
                 ("Mechanical issue", 10), ("Driver hours / rest break", 8)]


def weighted_reason():
    reasons, weights = zip(*DELAY_REASONS)
    return random.choices(reasons, weights=weights)[0]


def main():
    rows = []
    start = datetime(2026, 1, 1)
    for i in range(500):
        origin, destination, base_miles = random.choice(LANES)
        miles = int(base_miles * random.uniform(0.95, 1.08))
        rate = random.uniform(2.15, 3.45)  # revenue per mile
        revenue = round(miles * rate, 2)
        pickup = start + timedelta(days=random.randint(0, 89),
                                   hours=random.randint(4, 20),
                                   minutes=random.choice([0, 15, 30, 45]))
        # Scheduled: 50 mph average + 4h buffer for loading/unloading
        scheduled = pickup + timedelta(hours=miles / 50 + 4)
        # Actual: usually close to schedule, sometimes late
        roll = random.random()
        if roll < 0.82:
            actual = scheduled - timedelta(hours=random.uniform(0.2, 3.0))
            on_time, reason = 1, ""
        else:
            actual = scheduled + timedelta(hours=random.uniform(0.5, 9.0))
            on_time, reason = 0, weighted_reason()
        rows.append({
            "load_id": f"LD-{7001 + i}",
            "pickup_date": pickup.strftime("%Y-%m-%d"),
            "driver": random.choice(DRIVERS),
            "origin": origin,
            "destination": destination,
            "miles": miles,
            "revenue": revenue,
            "pickup_time": pickup.strftime("%Y-%m-%d %H:%M"),
            "scheduled_delivery": scheduled.strftime("%Y-%m-%d %H:%M"),
            "actual_delivery": actual.strftime("%Y-%m-%d %H:%M"),
            "on_time": on_time,
            "delay_reason": reason,
        })
    rows.sort(key=lambda r: r["pickup_time"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    late = sum(1 for r in rows if not r["on_time"])
    print(f"Wrote {len(rows)} loads to {OUT} ({late} late, "
          f"{100 * (1 - late / len(rows)):.1f}% on-time)")


if __name__ == "__main__":
    main()
