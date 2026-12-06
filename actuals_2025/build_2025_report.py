"""2025 Japan inbound tourism: selected official Excel sheets -> CSV -> analysis."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "data" / "csv"
OUT = ROOT / "generated_csv"

JNTO_URL = "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx"
SPENDING_URL = "https://www.mlit.go.jp/kankocho/content/002025515.xls"

# 1. Read only the two relevant official sheets and save the original cells.
def download():
    CSV.mkdir(parents=True, exist_ok=True)
    jnto = pd.read_excel(JNTO_URL, sheet_name="2025", header=None)
    spending = pd.read_excel(SPENDING_URL, sheet_name="参考2", header=None)
    jnto.to_csv(CSV / "jnto_2025.csv", index=False, header=False, encoding="utf-8-sig")
    spending.to_csv(CSV / "spending_reference2_2025.csv", index=False, header=False, encoding="utf-8-sig")

# 2. Prepare the spending table using its observed row/column layout.
def spending_data():
    raw = pd.read_csv(CSV / "spending_reference2_2025.csv", header=None)
    # Excel row 5: markets, row 6: metric, row 7: total per visit.
    # Each market has two columns: yen per visitor and percentage.
    if "2025" not in str(raw.iat[3, 1]) or "参考2" not in str(raw.iat[1, 1]):
        raise ValueError("Unexpected reference 2 sheet title or year")
    cols = [c for c in range(4, raw.shape[1]) if raw.iat[5, c] == "消費単価"]
    if len(cols) != 22:
        raise ValueError(f"Expected national aggregate and 21 market groups, got {len(cols)}")
    markets = raw.iloc[4, cols].astype(str).str.replace("･", "・", regex=False)
    if markets.iloc[0] != "全国籍・地域" or markets.iloc[-1] != "その他" or markets.duplicated().any():
        raise ValueError("Unexpected market header")
    if not str(raw.iat[6, 1]).startswith("全体"):
        raise ValueError("Unexpected total spending row")
    # Column C contains main spending categories; column D contains subitems.
    labels = raw.iloc[:, 2].fillna("").astype(str).str.replace(r"\s+", "", regex=True).str.replace("買い物", "買物", regex=False)
    print("Reference 2 main row labels:", [(i+1, v) for i,v in labels.items() if v])
    categories = {
        "宿泊費": "lodging", "飲食費": "food", "交通費": "transport",
        "娯楽等サービス費": "entertainment", "買物代": "shopping", "その他": "other",
    }
    result = pd.DataFrame({"market": markets.to_numpy(),
                           "total": pd.to_numeric(raw.iloc[6, cols], errors="raise").to_numpy()})
    for jp, en in categories.items():
        rows = labels[labels == jp].index
        if len(rows) != 1:
            raise ValueError(f"Expected one main category row for {jp}, got {list(rows)}")
        result[en] = pd.to_numeric(raw.iloc[rows[0], cols], errors="raise").to_numpy()
    if result.isna().any().any() or (result.drop(columns="market") < 0).any().any():
        raise ValueError("Missing or negative spending values")
    if (result.drop(columns=["market", "total"]).sum(axis=1).sub(result["total"]).abs() > 6).any():
        raise ValueError("Category amounts do not reconcile with total spending per visitor")
    result.to_csv(CSV / "general_per_visitor_yen.csv", index=False, encoding="utf-8-sig")
    return result

# 3. Prepare monthly arrivals from the JNTO 2025 sheet.
def arrivals_data(markets):
    raw = pd.read_csv(CSV / "jnto_2025.csv", header=None)
    if "2025" not in str(raw.iat[0, 0]):
        raise ValueError("Unexpected JNTO year")
    # Excel row 4: months; columns C, E, ..., Y: visitors; AA: annual total.
    cols = list(range(2, 25, 2))
    if raw.iloc[3, cols].tolist() != [f"{i}月" for i in range(1, 13)] or raw.iat[3, 26] != "累計":
        raise ValueError("Unexpected JNTO month columns")
    names = raw.iloc[:, 0].fillna("").astype(str).str.replace(r"\s+", "", regex=True).replace({"豪州": "オーストラリア", "豪": "オーストラリア"})
    expected = {"総数", *markets}
    selected = raw.loc[names.isin(expected), cols].copy()
    selected.index = names[names.isin(expected)]
    if set(selected.index) != expected or selected.index.duplicated().any():
        raise ValueError(f"Missing/duplicate arrivals markets: {expected-set(selected.index)}")
    selected = selected.apply(pd.to_numeric, errors="raise")
    published = pd.to_numeric(raw.loc[names.isin(expected), 26], errors="raise").to_numpy()
    if not (selected.sum(axis=1).to_numpy() == published).all():
        raise ValueError("Monthly arrivals do not match published annual totals")
    selected.columns = [f"2025-{i:02d}" for i in range(1, 13)]
    selected.index.name = "market"
    result = selected.reset_index().melt(id_vars="market", var_name="month", value_name="visitors")
    result.to_csv(CSV / "arrivals_monthly.csv", index=False, encoding="utf-8-sig")
    return result

# 4. Analyze the two normalized CSVs with pandas.
def analyze():
    OUT.mkdir(exist_ok=True)
    unit = pd.read_csv(CSV / "general_per_visitor_yen.csv").set_index("market")
    arrivals = pd.read_csv(CSV / "arrivals_monthly.csv")
    annual = arrivals.groupby("market")["visitors"].sum().sort_values(ascending=False)
    # Combine the market-level indicators in one table.
    # JNTO counts all arrivals; spending is per general visitor only.
    market = unit.drop(index="その他").rename(columns={
        "total": "spend_per_general_visitor_yen",
        **{name: f"{name}_yen" for name in unit.columns if name != "total"},
    })
    market = market.join(annual.rename(index={"総数": "全国籍・地域"}).rename("annual_arrivals_all_visitors"), how="left", validate="one_to_one")
    if market["annual_arrivals_all_visitors"].isna().any():
        raise ValueError("Missing annual arrivals for a selected market")
    market = market[["annual_arrivals_all_visitors", *[c for c in market.columns if c != "annual_arrivals_all_visitors"]]]
    ranked = market.drop(index="全国籍・地域").sort_values("spend_per_general_visitor_yen", ascending=False)
    market = pd.concat([market.loc[["全国籍・地域"]], ranked])
    market.to_csv(OUT / "market_analysis.csv", encoding="utf-8-sig")

    # General visitor spending mix, NOT the all-visitor spending total.
    national = unit.loc["全国籍・地域"]
    amounts = national.drop("total").copy()
    amounts["entertainment_and_other"] = amounts.pop("entertainment") + amounts.pop("other")
    breakdown = amounts.rename("yen_per_general_visitor").to_frame()
    breakdown["share_pct"] = breakdown["yen_per_general_visitor"] / national["total"] * 100
    breakdown.to_csv(OUT / "general_spending_mix.csv", encoding="utf-8-sig")
    ax = breakdown["share_pct"].sort_values().plot.barh(title="2025 general visitor spending mix (%)")
    ax.set_xlabel("Share of spending per general visitor (%)")
    plt.tight_layout()
    plt.savefig(OUT / "general_spending_mix.png", dpi=160)
    plt.close()
    print(f"2025 arrivals: {annual.loc['総数']:,}")
    print(f"General visitor spending per trip: {national['total']:,.2f} yen")
    print(f"Top three categories: {breakdown.loc[['lodging', 'shopping', 'food'], 'share_pct'].sum():.2f}%")

if __name__ == "__main__":
    download()
    unit = spending_data()
    arrivals_data(unit.loc[~unit.market.isin(["全国籍・地域","その他"]), "market"])
    analyze()
