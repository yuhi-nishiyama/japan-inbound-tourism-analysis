"""Analyze machine-extracted official CSV data; never read the legacy JSON."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "csv"
OUT = ROOT / "generated_csv"
CATEGORIES = ["lodging", "food", "transport", "entertainment", "shopping", "other"]

def read(name):
    return pd.read_csv(DATA / (name + ".csv"))

def analyze():
    OUT.mkdir(exist_ok=True)
    arrivals = read("arrivals_monthly")
    general = read("general_spending_oku_yen").set_index("market")
    cruise = read("cruise_spending_oku_yen").set_index("market")
    unit = read("general_per_visitor_yen").set_index("market")
    national = "全国籍・地域"
    g, c = general.loc[national], cruise.loc[national]
    total = g["total"] + c["total"]
    amounts = g[CATEGORIES] + c[CATEGORIES]
    if abs(amounts.sum() - total) > 6:
        raise ValueError("Category sums do not match published total within rounding tolerance")
    amounts["entertainment_and_other"] = amounts.pop("entertainment") + amounts.pop("other")
    breakdown = amounts.rename("amount_oku_yen").to_frame()
    breakdown["share_pct"] = (100 * breakdown["amount_oku_yen"] / total).round(1)
    breakdown.to_csv(OUT / "spending_breakdown.csv", encoding="utf-8-sig")
    annual = arrivals.groupby("market")["visitors"].sum().sort_values(ascending=False)
    annual.to_csv(OUT / "annual_arrivals.csv", encoding="utf-8-sig")
    # General-only ranking: do not allocate the cruise 'other' bucket to countries.
    markets = general.drop(index=[national, "その他"])
    markets.sort_values("total", ascending=False).to_csv(OUT / "general_market_spending.csv", encoding="utf-8-sig")
    per_visitor = unit.drop(index=[national, "その他"]).sort_values("total", ascending=False)
    per_visitor.to_csv(OUT / "general_market_per_visitor.csv", encoding="utf-8-sig")
    unit.loc[["中国", "台湾", "米国"], ["lodging", "shopping", "food"]].to_csv(OUT / "three_market_comparison.csv", encoding="utf-8-sig")
    pd.DataFrame([{"year": 2025, "arrivals": annual.loc["総数"], "spending_oku_yen": total, "general_per_visitor_yen": unit.loc[national, "total"], "top_three_category_share_pct": round(100 * amounts[["lodging", "shopping", "food"]].sum() / total, 1)}]).to_csv(OUT / "summary.csv", index=False)
    ax = breakdown["share_pct"].sort_values().plot.barh(title="Japan inbound spending by category, 2025 (%)")
    ax.set_xlabel("Share of national spending (%)")
    ax.figure.text(.01, .01, "Source: Japan Tourism Agency, 2025 annual report, tables 2-8 and 2-12", fontsize=8)
    plt.tight_layout(rect=(0, .04, 1, 1))
    plt.savefig(OUT / "spending_breakdown.png", dpi=160)
    plt.close()
    print(pd.read_csv(OUT / "summary.csv").to_string(index=False))

if __name__ == "__main__":
    analyze()
