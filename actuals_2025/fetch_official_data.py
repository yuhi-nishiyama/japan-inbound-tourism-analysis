"""Download official 2025 publications and produce traceable CSV inputs."""
from pathlib import Path
import hashlib
import re
import unicodedata
import pandas as pd
import pdfplumber
import requests

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
CSV = ROOT / "data" / "csv"
SOURCES = {
    "jnto.xlsx": "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx",
    "jnto.pdf": "https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf",
    "spending.xls": "https://www.mlit.go.jp/kankocho/content/002025515.xls",
    "spending.pdf": "https://www.mlit.go.jp/kankocho/content/002020010.pdf",
}
CATEGORIES = ["lodging", "food", "transport", "entertainment", "shopping", "other"]
MARKETS = "韓国 台湾 香港 中国 タイ シンガポール マレーシア インドネシア フィリピン ベトナム インド 英国 ドイツ フランス イタリア スペイン ロシア 米国 カナダ オーストラリア".split()

def clean(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value or "")))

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
        general_unit = spending_rows(table_rows(pdf.pages[21], (.115, .332, .495, .600)), allowed)
        general_total = spending_rows(table_rows(pdf.pages[21], (.115, .625, .840, .923)), allowed)
        cruise_total = spending_rows(table_rows(pdf.pages[22], (.505, .727, .890, .829)), ["全国籍・地域", "台湾", "中国", "その他"])
    for name, frame in (("general_per_visitor_yen", general_unit), ("general_spending_oku_yen", general_total), ("cruise_spending_oku_yen", cruise_total)):
        frame.to_csv(CSV / f"{name}.csv", index=False, encoding="utf-8-sig")

def extract_arrivals():
    # JNTO annual table for 2025 (PDF page 2). Each month is followed by YoY.
    with pdfplumber.open(RAW / "jnto.pdf") as pdf:
        page = pdf.pages[1]
        if "2025" not in page.extract_text():
            raise ValueError("JNTO page is not the 2025 table")
        rows = table_rows(page, (.010, .095, .990, .925))
    records = []
    for row in rows:
        cells = [clean(c) for c in row if clean(c)]
        if not cells or cells[0] not in ["総数", *MARKETS]:
            continue
        if len(cells) != 27:
            raise ValueError(f"Unexpected JNTO columns: {cells}")
        months = [integer(cells[1 + 2*i]) for i in range(12)]
        annual = integer(cells[25])
        if sum(months) != annual:
            raise ValueError(f"Monthly counts do not match annual: {cells[0]}")
        for i, count in enumerate(months, 1):
            records.append({"market": cells[0], "month": f"2025-{i:02d}", "visitors": count})
    frame = pd.DataFrame(records, columns=["market", "month", "visitors"])
    if frame.duplicated(["market", "month"]).any() or set(frame["market"]) != {"総数", *MARKETS}:
        raise ValueError("Missing or duplicate JNTO market rows")
    frame.to_csv(CSV / "arrivals_monthly.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    download()
    export_workbooks()
    extract_arrivals()
    extract_spending()
