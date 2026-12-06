"""2025 Japan inbound tourism: official downloads, CSV inputs, analysis and charts."""
from pathlib import Path
import hashlib
import re
import unicodedata
import pandas as pd
import requests
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
CSV = ROOT / "data" / "csv"
OUT = ROOT / "generated_csv"
SOURCES = {
    "jnto.xlsx": "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx",
    "spending.xls": "https://www.mlit.go.jp/kankocho/content/002025515.xls",
}
CATEGORIES = ["lodging", "food", "transport", "entertainment", "shopping", "other"]
MARKETS = "韓国 台湾 香港 中国 タイ シンガポール マレーシア インドネシア フィリピン ベトナム インド 英国 ドイツ フランス イタリア スペイン ロシア 米国 カナダ オーストラリア".split()

# 1. Download official data and convert workbooks to CSV

def clean(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value if value is not None else "")))

def integer(value):
    s = clean(value).replace(",", "")
    if not re.fullmatch(r"[0-9]+", s):
        raise ValueError(f"Unexpected integer: {value!r}")
    return int(s)

def download():
    RAW.mkdir(parents=True, exist_ok=True)
    CSV.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name, url in SOURCES.items():
        response = requests.get(url, timeout=(15, 120), headers={"User-Agent": "Mozilla/5.0 (research reproducibility)"})
        response.raise_for_status()
        data = response.content
        expected = {"xlsx": b"PK", "xls": bytes.fromhex("D0CF11E0")}[name.rsplit(".", 1)[-1]]
        if not data.startswith(expected):
            raise ValueError(f"Unexpected file format: {url}")
        (RAW / name).write_bytes(data)
        manifest.append({"file": name, "url": url, "sha256": hashlib.sha256(data).hexdigest(), "retrieved_utc": pd.Timestamp.now(tz="UTC").isoformat()})
    pd.DataFrame(manifest).to_csv(CSV / "sources.csv", index=False)

def export_workbooks():
    """Preserve all cells, including multirow headers, without hand transcription."""
    inventory = []
    for name in ("jnto.xlsx", "spending.xls"):
        with pd.ExcelFile(RAW / name) as book:
            for idx, sheet in enumerate(book.sheet_names):
                frame = pd.read_excel(book, sheet_name=sheet, header=None, dtype=object)
                output = f"{Path(name).stem}_sheet_{idx:03d}.csv"
                frame.to_csv(CSV / output, index=False, header=False, encoding="utf-8-sig")
                inventory.append({"workbook": name, "sheet": sheet, "csv": output, "rows": len(frame), "columns": len(frame.columns)})
    pd.DataFrame(inventory).to_csv(CSV / "workbook_inventory.csv", index=False, encoding="utf-8-sig")

# 2. Extract structured inputs from the official Excel-derived CSV files
# No PDF, hard-coded spending amounts or manual JSON transcription.
ALIASES = {
    "豪州": "オーストラリア", "豪": "オーストラリア", "アメリカ": "米国",
    "イギリス": "英国", "全体": "全国籍・地域", "全国籍": "全国籍・地域",
    "国籍・地域計": "全国籍・地域", "合計": "全国籍・地域", "総計": "全国籍・地域",
}
NATIONAL = "全国籍・地域"
CATEGORY_LABELS = {
    "lodging": "宿泊費", "food": "飲食費", "transport": "交通費",
    "entertainment": "娯楽等サービス費", "shopping": "買物代", "other": "その他",
}

def normalized(value):
    return clean(value).replace("買い物", "買物").replace("・", "").replace("･", "")

def market_name(value):
    name = clean(value)
    for suffix in ("(全目的)", "(一般客)"):
        name = name.removesuffix(suffix)
    if name in ALIASES:
        return ALIASES[name]
    return name

def number(value):
    s = clean(value).replace(",", "")
    if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", s):
        raise ValueError(f"Not a numeric cell: {value!r}")
    return float(s) if "." in s else int(s)

def sheets(workbook):
    inventory = pd.read_csv(CSV / "workbook_inventory.csv")
    for item in inventory[inventory["workbook"] == workbook].itertuples():
        frame = pd.read_csv(CSV / item.csv, header=None, dtype=str, keep_default_na=False)
        yield item.sheet, frame

def choose(candidates, label):
    if not candidates:
        raise ValueError(f"No validated Excel table found for {label}. See workbook inventory and printed headers.")
    first_name, first = candidates[0]
    for name, frame in candidates[1:]:
        if not first.sort_values(list(first.columns)).reset_index(drop=True).equals(frame.sort_values(list(frame.columns)).reset_index(drop=True)):
            raise ValueError(f"Ambiguous tables for {label}: {first_name}, {name}")
    print(f"Selected {label}: {first_name}")
    return first

def extract_arrivals():
    expected = {NATIONAL, *MARKETS}
    candidates = []
    for name, frame in sheets("jnto.xlsx"):
        print(f"JNTO sheet: {name!r}, shape={frame.shape}")
        for i in range(min(35, len(frame))):
            row = frame.iloc[i].map(clean)
            months = {}
            for col, value in enumerate(row):
                m = re.fullmatch(r"(?:2025年)?0?([1-9]|1[0-2])月", value)
                if m:
                    months[int(m.group(1))] = col
            if len(months) != 12:
                continue
            context = name + " " + " ".join(frame.iloc[max(0,i-6):i+1].values.flatten())
            if "2025" not in normalized(context):
                continue
            # Identify monthly count columns; adjacent columns may be YoY.
            for offset in (0, 1):
                records = []
                for row in frame.iloc[i+1:].itertuples(index=False, name=None):
                    names = [market_name(v) for v in row[:min(months.values())]]
                    market = next((v for v in names if v in expected or v == "総数"), None)
                    if market is None:
                        continue
                    if market == NATIONAL:
                        market = "総数"
                    try:
                        counts = [number(row[months[m]+offset]) for m in range(1,13)]
                    except (ValueError, IndexError):
                        continue
                    if any(v < 0 or int(v) != v for v in counts):
                        continue
                    # Require a matching published annual total in the row.
                    tail = row[max(months.values())+offset+1:]
                    annual_values = []
                    for cell in tail:
                        try:
                            annual_values.append(number(cell))
                        except ValueError:
                            pass
                    if sum(counts) not in annual_values:
                        continue
                    records.extend({"market": market, "month": f"2025-{m:02d}", "visitors": int(v)} for m,v in enumerate(counts,1))
                result = pd.DataFrame(records, columns=["market","month","visitors"])
                if set(result.market) == {"総数", *MARKETS} and not result.duplicated(["market","month"]).any() and len(result) == 12 * (len(MARKETS)+1):
                    candidates.append((name, result))
    choose(candidates, "2025 monthly arrivals").to_csv(CSV / "arrivals_monthly.csv", index=False, encoding="utf-8-sig")

def extract_spending():
    candidates = {key: [] for key in ("general_per_visitor_yen","general_spending_oku_yen","cruise_spending_oku_yen")}
    allowed = {NATIONAL, *MARKETS, "その他"}
    for name, frame in sheets("spending.xls"):
        print(f"Spending sheet: {name!r}, shape={frame.shape}")
        # Search both conventional and transposed tables using semantic labels.
        for table in (frame, frame.T.reset_index(drop=True)):
            for i in range(min(80,len(table))):
                headers = table.iloc[i].map(normalized).tolist()
                cols = {}
                for k,label in CATEGORY_LABELS.items():
                    matched = [j for j,v in enumerate(headers) if normalized(label) in v and (k != "other" or v.startswith("その他"))]
                    if len(matched) == 1:
                        cols[k] = matched[0]
                totals = [j for j,v in enumerate(headers) if v in {"総額","合計","総計","旅行支出","旅行消費額","旅行支出合計","旅行消費額合計","総支出","総消費額"}]
                if len(cols) != len(CATEGORY_LABELS) or len(totals) != 1:
                    continue
                cols["total"] = totals[0]
                if len(set(cols.values())) != 7:
                    continue
                text = normalized(name + " " + " ".join(table.iloc[max(0,i-10):i+2].values.flatten()))
                cruise = "クルーズ" in text and "一般客" not in text
                general = "一般客" in text and "クルーズ" not in text
                if not (cruise or general):
                    continue
                unit = "億円" if "億円" in text else "円" if ("円/人" in text or "1人当たり" in text or "一人当たり" in text) else None
                if not unit:
                    continue
                rows = []
                for row in table.iloc[i+1:].itertuples(index=False,name=None):
                    market = next((market_name(v) for j,v in enumerate(row) if j not in cols.values() and market_name(v) in allowed), None)
                    if market is None:
                        continue
                    try:
                        values = {k: number(row[j]) for k,j in cols.items()}
                    except ValueError:
                        continue
                    if any(v < 0 for v in values.values()):
                        continue
                    rows.append({"market":market, **values})
                result = pd.DataFrame(rows, columns=["market","total",*CATEGORIES])
                if result.empty or result.market.duplicated().any():
                    continue
                needed = {NATIONAL, "台湾", "中国", "その他"} if cruise else allowed
                if set(result.market) != needed:
                    continue
                national = result.set_index("market").loc[NATIONAL]
                if abs(national[CATEGORIES].sum() - national["total"]) > 6:
                    continue
                key = "cruise_spending_oku_yen" if cruise and unit == "億円" else "general_spending_oku_yen" if general and unit == "億円" else "general_per_visitor_yen" if general and unit == "円" else None
                if key:
                    candidates[key].append((name,result))
    for key, tables in candidates.items():
        choose(tables,key).to_csv(CSV / f"{key}.csv",index=False,encoding="utf-8-sig")

def print_workbook_layout():
    """Record the actual headers in Actions logs to diagnose schema changes."""
    for workbook in SOURCES:
        for name, frame in sheets(workbook):
            print(f"\n{workbook} / {name}: {frame.shape}")
            for i,row in enumerate(frame.iloc[:12].itertuples(index=False,name=None)):
                values = [f"{j}:{str(v)[:160]}" for j,v in enumerate(row) if clean(v)]
                print(f"row {i}: " + " | ".join(values[:45]))

# 3. Read the CSV files with pandas and analyze

def read(name):
    return pd.read_csv(CSV / (name + ".csv"))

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
    ax.figure.text(.01, .01, "Source: Japan Tourism Agency, 2025 final statistical workbook", fontsize=8)
    plt.tight_layout(rect=(0, .04, 1, 1))
    plt.savefig(OUT / "spending_breakdown.png", dpi=160)
    plt.close()
    print(pd.read_csv(OUT / "summary.csv").to_string(index=False))

# 4. Run the complete pipeline
if __name__ == "__main__":
    download()
    export_workbooks()
    print_workbook_layout()
    extract_arrivals()
    extract_spending()
    analyze()
