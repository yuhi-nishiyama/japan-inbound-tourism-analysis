"""2025 Japan inbound tourism: official Excel + final spending CSV -> analysis."""
from argparse import ArgumentParser
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from html import escape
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


# 5. Rebuild the public report using all-visitor totals and general-only unit costs.
def rounded(value):
    return Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def build_public_report():
    source = pd.read_csv(ROOT / "data" / "spending_final_2025.csv").set_index("market", verify_integrity=True)
    market = pd.read_csv(OUT / "market_analysis.csv").set_index("market", verify_integrity=True)
    national = "全国籍・地域"
    if set(source.index) != set(market.index) | {"その他"}:
        raise ValueError("Final spending CSV markets do not match the Excel-based dataset")
    if (source < 0).any().any() or source.isna().any().any():
        raise ValueError("Final spending CSV contains invalid amounts")
    row = source.loc[national]
    total = int(row["spending_oku_yen"])
    costs = {
        "宿泊費": int(row["lodging_oku_yen"]),
        "買い物代": int(row["shopping_oku_yen"]),
        "飲食費": int(row["food_oku_yen"]),
        "交通費": int(row["transport_oku_yen"]),
        "娯楽等・その他": int(row["entertainment_oku_yen"] + row["other_oku_yen"]),
    }
    if total <= 0 or abs(sum(costs.values()) - total) > 3:
        raise ValueError("Final category totals differ beyond published rounding")
    share = {name: rounded(Decimal(amount) * 100 / total) for name, amount in costs.items()}
    major = rounded(Decimal(sum(list(costs.values())[:3])) * 100 / total)
    if total != 94549 or major != Decimal("85.5") or sum(share.values()) != Decimal("100.0"):
        raise ValueError("2025 final-release checks failed")

    spend = source.drop(index=[national, "その他"])["spending_oku_yen"].sort_values(ascending=False)
    top3 = spend.head(3).index.tolist()
    if top3 != ["中国", "台湾", "米国"]:
        raise ValueError("Unexpected 2025 spending ranking")
    by_person = market.loc[top3, ["lodging_yen", "shopping_yen", "food_yen"]]
    best = by_person.idxmax()
    visitors = int(market.loc[national, "annual_arrivals_all_visitors"])
    high = market.drop(index=national)["spend_per_general_visitor_yen"].nlargest(3)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1350" width="1200" height="1350" role="img" aria-labelledby="title"><title id="title">2025年 訪日外国人の旅行消費</title>']
    font = "Noto Sans CJK JP, Noto Sans JP, Hiragino Sans, Yu Gothic, Meiryo, sans-serif"
    ink, muted, teal, rule = "#112840", "#465c73", "#087e79", "#dce7ee"

    def box(x,y,w,h,fill,r=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')

    def label(x,y,s,size=24,color=ink,bold=False,anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(s))}</text>')

    box(0,0,1200,1350,"#eef4f8")
    box(0,0,1200,277,ink)
    label(66,57,"2025年通年確報  |  JAPAN INBOUND TOURISM",22,"#a8dfe1",True)
    label(66,124,"訪日外国人は何にお金を使った？",50,"#ffffff",True)
    label(66,177,"訪日外客数",20,"#d0dee7")
    label(425,177,"旅行消費額",20,"#d0dee7")
    label(807,177,"宿泊・買い物・飲食の割合",20,"#d0dee7")
    label(66,237,f"{round(visitors/10000):,}万人",45,"#ffffff",True)
    label(425,237,f"{total//10000}兆{total%10000:,}億円",45,"#ffffff",True)
    label(807,237,f"{major}%",45,"#a8efeb",True)

    box(52,304,1096,382,"#ffffff",22)
    label(78,356,"旅行消費の内訳",35,bold=True)
    label(78,394,"全訪日客の消費額に占める割合（クルーズ客を含む）",22,muted)
    for i,(name,pct) in enumerate(share.items()):
        y=421+i*47
        label(80,y+23,name,22,bold=i<3)
        box(302,y+5,620,18,"#e9eff4",9)
        box(302,y+5,round(float(pct)*15.5,2),18,teal if i<3 else "#7993a8",9)
        label(1091,y+24,f"{pct}%",27,bold=True,anchor="end")
    label(1091,666,f"表示の合計：{sum(share.values())}%",19,muted,anchor="end")

    box(52,708,1096,410,"#ffffff",22)
    label(78,761,"消費総額上位3市場：1人当たりではどう違う？",33,bold=True)
    label(78,802,"市場の選定は全訪日客の消費総額。表の金額は一般客1人・1回当たり（万円）。",21,muted)
    for x,txt in zip([81,585,805,1034],["市場","宿泊費","買い物代","飲食費"]):
        label(x,848,txt,23,bold=True,anchor="start" if x==81 else "middle")
    for i,c in enumerate(top3):
        y=870+i*51
        box(75,y-1,1049,1,rule)
        label(81,y+35,c,25,bold=True)
        for x,k in zip([585,805,1034],by_person.columns):
            winner=c==best[k]
            if winner:
                box(x-55,y+7,110,38,"#d7f3ef",11)
            label(x,y+35,rounded(by_person.loc[c,k]/10000),25,teal if winner else ink,winner,"middle")
    label(81,1061,f"3市場内では、宿泊費・飲食費は{best['lodging_yen']}、買い物代は{best['shopping_yen']}が最多。",24,teal,True)
    totals_label = " ／ ".join(f"{name} {spend[name]//10000}兆{spend[name]%10000:,}億円" for name in top3)
    label(81,1094, "旅行消費総額：" + totals_label,19,muted)

    label(66,1164,"旅行1回当たりの消費が高い市場（一般客）",24,bold=True)
    label(66,1201," ／ ".join(f"{name} {rounded(value/10000)}万円" for name,value in high.items()),29,teal,True)
    box(66,1228,1068,1,"#b9cbd8")
    label(66,1262,"国際旅客運賃は含まない。一般客はクルーズ客を除く。消費総額は観光庁の推計。",18,muted)
    label(66,1293,"出典：JNTO 訪日外客数（2025年）／ 観光庁 インバウンド消費動向調査 2025年確報 図表3・参考2",18,muted)
    svg.append('</svg>')
    (OUT / "japan_inbound_2025_spending.svg").write_text("\n".join(svg)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Reuse the saved source-sheet CSV files.")
    if not parser.parse_args().offline:
        download()
    unit = spending_data()
    arrivals_data(unit.loc[~unit.market.isin(["全国籍・地域","その他"]), "market"])
    analyze()
    build_public_report()

