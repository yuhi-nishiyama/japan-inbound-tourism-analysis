"""Reproduce the descriptive indicators and charts from published snapshots."""
from pathlib import Path
import csv
ROOT = Path(__file__).resolve().parent
def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def growth(new, old):
    return (new / old - 1) * 100
j = read("japan_monthly.csv")
p = read("poland_annual.csv")
def total(year, key, through):
    rows = [r for r in j if int(r["year"]) == year and int(r["month"]) <= through]
    assert len(rows) == through and all(r[key] for r in rows)
    return sum(int(r[key]) for r in rows)
a, b = [total(y, "polish_nationality_arrivals", 8) for y in (2025, 2026)]
assert sum(int(r["polish_nationality_arrivals"]) for r in j if r["year"] == "2025") == 95900
print(f"Poland to Japan, Jan-Aug: {a:,} -> {b:,} ({growth(b,a):+.1f}%)")
x, y = [float(r["accommodation_arrivals_thousands"]) for r in p]
print(f"Poland accommodation arrivals: {x/1000:.2f}m -> {y/1000:.2f}m ({growth(y,x):+.1f}%)")
foreign = [float(r["accommodation_arrivals_thousands"])*float(r["foreign_share_pct"])/100 for r in p]
print(f"Estimated foreign accommodation arrivals: {foreign[0]/1000:.2f}m -> {foreign[1]/1000:.2f}m ({growth(*foreign[::-1]):+.1f}%)")
