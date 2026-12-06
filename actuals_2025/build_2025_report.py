"""2025 Japan inbound tourism: official downloads, CSV inputs, analysis and charts."""
from pathlib import Path
import hashlib
import re
import unicodedata
import pandas as pd
import pdfplumber
import requests
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
CSV = ROOT / "data" / "csv"
OUT = ROOT / "generated_csv"
SOURCES = {
    "jnto.xlsx": "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx",
    "jnto.pdf": "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf",
    "spending.xls": "https://www.mlit.go.jp/kankocho/content/002025515.xls",
    "spending.pdf": "https://www.mlit.go.jp/kankocho/content/002020010.pdf",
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
        expected = {"pdf": b"%PDF", "xlsx": b"PK", "xls": bytes.fromhex("D0CF11E0")}[name.rsplit(".", 1)[-1]]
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

# 2. Extract structured analysis CSVs from official tables

def table_rows(page, bounds):
    """Extract ruled PDF tables in a verified page region (relative coordinates)."""
    x0, y0, x1, y1 = bounds
    crop = page.crop((x0 * page.width, y0 * page.height, x1 * page.width, y1 * page.height))
    tables = crop.extract_tables()
    if not tables:
        raise ValueError(f"No ruled table on page {page.page_number}")
    return [row for table in tables for row in table]

def spending_rows(rows, allowed):
    result = []
    for row in rows:
        cells = [clean(c) for c in row if clean(c)]
        if not cells or cells[0] not in allowed:
            continue
        if len(cells) < 8:
            raise ValueError(f"Unexpected table row: {cells}")
        result.append([cells[0], *[integer(v) for v in cells[1:8]]])
    frame = pd.DataFrame(result, columns=["market", "total", *CATEGORIES])
    if frame["market"].duplicated().any() or set(frame["market"]) != set(allowed):
        raise ValueError(f"Missing or duplicate markets: {set(allowed) - set(frame['market'])}")
    return frame

def extract_spending():
    # The annual report has the same official aggregate figures in ruled tables.
    # Page numbers below are zero-based; regions checked against the published PDF.
    allowed = ["全国籍・地域", *MARKETS, "その他"]
    with pdfplumber.open(RAW / "spending.pdf") as pdf:
        general_unit = spending_rows(table_rows(pdf.pages[21], (.108, .329, .500, .603)), allowed)
        general_total = spending_rows(table_rows(pdf.pages[21], (.108, .623, .845, .925)), allowed)
        cruise_total = spending_rows(table_rows(pdf.pages[22], (.500, .723, .895, .832)), ["全国籍・地域", "台湾", "中国", "その他"])
    for name, frame in (("general_per_visitor_yen", general_unit), ("general_spending_oku_yen", general_total), ("cruise_spending_oku_yen", cruise_total)):
        frame.to_csv(CSV / f"{name}.csv", index=False, encoding="utf-8-sig")

def extract_arrivals():
    # JNTO uses 豪州; the tourism agency uses オーストラリア.
    aliases = {"豪州": "オーストラリア"}
    expected = {"総数", *MARKETS}

    def parse(rows):
        records = []
        for row in rows:
            cells = [clean(c) for c in row if clean(c)]
            if not cells:
                continue
            market = aliases.get(cells[0], cells[0])
            if market not in expected:
                continue
            if len(cells) != 27:
                raise ValueError(f"Unexpected JNTO row: {cells}")
            months = [integer(cells[1 + 2*i]) for i in range(12)]
            annual = integer(cells[25])
            if sum(months) != annual:
                raise ValueError(f"Monthly counts do not match annual: {market}")
            for i, count in enumerate(months, 1):
                records.append({"market": market, "month": f"2025-{i:02d}", "visitors": count})
        frame = pd.DataFrame(records, columns=["market", "month", "visitors"])
        missing = expected - set(frame["market"])
        if missing or frame.duplicated(["market", "month"]).any():
            raise ValueError(f"JNTO missing markets: {sorted(missing)}; duplicate rows: {frame.duplicated(['market', 'month']).sum()}")
        return frame

    with pdfplumber.open(RAW / "jnto.pdf") as pdf:
        page = pdf.pages[1]
        if "2025" not in page.extract_text():
            raise ValueError("JNTO page is not the 2025 table")
        try:
            frame = parse(table_rows(page, (.010, .095, .990, .925)))
        except ValueError as exc:
            # If ruled-cell extraction merges geographic labels, recover text
            # from each horizontal row using its actual word coordinates.
            print(f"Ruled-table extraction failed: {exc}; trying text positions")
            words = page.extract_words(x_tolerance=1, y_tolerance=2)
            lines = []
            for word in sorted(words, key=lambda w: (w["top"], w["x0"])):
                if not lines or abs(word["top"] - lines[-1][0]["top"]) > 2:
                    lines.append([word])
                else:
                    lines[-1].append(word)
            rows = []
            for line in lines:
                line = sorted(line, key=lambda w: w["x0"])
                name = "".join(w["text"] for w in line if w["x0"] < page.width * .114)
                numeric = " ".join(w["text"] for w in line if w["x0"] >= page.width * .114)
                tokens = re.findall(r"[+−-]?[0-9][0-9,]*(?:\.[0-9]+)?", numeric)
                rows.append([name, *tokens])
            frame = parse(rows)
    frame.to_csv(CSV / "arrivals_monthly.csv", index=False, encoding="utf-8-sig")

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
    ax.figure.text(.01, .01, "Source: Japan Tourism Agency, 2025 annual report, tables 2-8 and 2-12", fontsize=8)
    plt.tight_layout(rect=(0, .04, 1, 1))
    plt.savefig(OUT / "spending_breakdown.png", dpi=160)
    plt.close()
    print(pd.read_csv(OUT / "summary.csv").to_string(index=False))

# 4. Run the complete pipeline
if __name__ == "__main__":
    download()
    export_workbooks()
    extract_arrivals()
    extract_spending()
    analyze()
