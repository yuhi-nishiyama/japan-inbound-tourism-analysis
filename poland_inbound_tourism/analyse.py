"""Validate official rounded tourism estimates and print a compact summary."""
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent
def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
m = read("monthly.csv")
c = read("markets.csv")
annual = {2024:19723, 2025:21414}
assert len(m) == 12 and len({r["market"] for r in c}) == len(c)
for year, total in annual.items():
    key = f"{year}_thousand"
    # Published estimates rounded independently; annual total is authoritative.
    assert abs(sum(float(r[key]) for r in m)-total) < 15
    assert abs(sum(float(r[key]) for r in c)-total) < 15
print(f"2025: {annual[2025]/1000:.2f}m (+{(annual[2025]/annual[2024]-1)*100:.1f}%)")
key = "2025_thousand"
for r in sorted(c,key=lambda r:float(r[key]),reverse=True)[:5]:
    print(f"{r['market']}: {float(r[key])/1000:.2f}m")
print("Peak month:",max(m,key=lambda r:float(r[key]))["month"])
