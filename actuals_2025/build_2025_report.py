"""2025年の訪日観光実績を、公式集計表の転記データから再現する。"""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = ("宿泊費", "買い物代", "飲食費")
GROUPS = dict((k, (k,)) for k in (*MAIN, "交通費"))
GROUPS["娯楽等サービス費・その他"] = ("娯楽等サービス費", "その他")


def rounded(n, digits=1):
    return Decimal(str(n)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def percent(value, total):
    return 100 * Decimal(value) / Decimal(total)


def man(value):
    return f"{rounded(Decimal(value) / 10000):,.1f}万円"


def top(values, limit):
    return sorted(values.items(), key=lambda row: (-row[1], row[0]))[:limit]


def analyze(data):
    """一般客とクルーズ客の金額を先に合算し、公表総額を分母にする。"""
    total = data["spending_total_oku"]
    source_amounts = data["category_amounts_oku"]
    amounts = {
        key: sum(row[item] for row in source_amounts.values() for item in items)
        for key, items in GROUPS.items()
    }
    if abs(sum(amounts.values()) - total) > len(amounts):
        raise ValueError("費目別の金額と公表総額が丸めの範囲を超えて不一致")
    shares = {k: rounded(percent(v, total)) for k, v in amounts.items()}
    top_three = rounded(percent(sum(amounts[k] for k in MAIN), total))
    markets = data["market_category_per_general_visitor_yen"]
    leaders = {k: max(markets, key=lambda n: markets[n][k]) for k in MAIN}
    return amounts, shares, top_three, markets, leaders


def render_svg(data, result):
    """EPSやPNGではなく、追加ライブラリ不要のSVGで同じ集計結果を描く。"""
    amounts, shares, top_three, markets, leaders = result
    total = data["spending_total_oku"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1180" width="1200" height="1180" role="img">', '<title>2025年 訪日観光・消費実績</title>',
           '<style>text{font-family:"Noto Sans CJK JP","Yu Gothic","Hiragino Sans",sans-serif}</style>']
    teal, plum, ink, muted = "#086B5C", "#62447C", "#14302C", "#526A65"

    def box(x, y, w, h, fill, r=0):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')

    def label(x, y, value, size=23, color=ink, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    box(0, 0, 1200, 1180, "#EEF4F0")
    box(0, 0, 1200, 214, "#14302C")
    label(44, 47, "訪日観光市場  /  2025年 通年確報", 24, "#B4DACE", 700)
    label(42, 117, f"訪日消費 {rounded(Decimal(total)/10000, 2):.2f}兆円", 62, "#FFFFFF", 700)
    visits = rounded(Decimal(data["arrivals_total"])/10000, 0)
    label(44, 169, f"訪日外客数 約{visits:,}万人（前年比 +{data['arrivals_yoy_pct']}%）", 26, "#DEF0E8")
    arr = top(data["arrivals_top_markets"], 3)
    label(44, 199, "人数上位： " + " ／ ".join(f"{m} 約{rounded(Decimal(v)/10000, 0):,}万人" for m, v in arr), 20, "#DEF0E8")

    top_spend = top(data["spending_top_markets_oku"], 5)
    top_unit = top(data["spend_per_general_visitor_yen"], 5)
    for x, heading, rows, color, suffix, foot in [
        (35, "消費総額 上位5市場", top_spend, teal, lambda v: f"{v:,}億円",
         f"上位5市場で全体の{rounded(percent(sum(v for _,v in top_spend), total))}%"),
        (613, "1人当たり旅行支出 上位5市場", top_unit, plum, man,
         f"一般客の全体平均 {man(data['spend_per_general_visitor_average_yen'])}"),
    ]:
        box(x, 236, 552, 321, "#FFFFFF", 18)
        label(x+22, 276, heading, 29, color, 700)
        for idx, (name, val) in enumerate(rows):
            y = 321 + idx*43
            label(x+22, y, name, 23, ink, 700)
            box(x+199, y-13, 168, 12, "#E8ECE8", 5)
            box(x+199, y-13, 168*val/rows[0][1], 12, color, 5)
            label(x+529, y, suffix(val), 23, color, 700, "end")
        label(x+22, 532, foot, 22, color)

    box(35, 579, 1130, 203, "#FFFFFF", 18)
    label(57, 620, f"全国の訪日消費 ｜ 上位3費目で {top_three}%", 32, ink, 700)
    for i, (name, value) in enumerate(shares.items()):
        x = 57+219*i
        box(x, 646, 208, 84, "#E1F1E9", 10)
        label(x+14, 671, name, 16, teal, 700)
        label(x+14, 709, f"{value}%", 30, teal, 700)
    label(57, 759, f"娯楽等とその他は金額を足してから割合を算出。表示合計 {sum(shares.values())}%。", 19, muted)

    box(35, 804, 1130, 308, "#FFFFFF", 18)
    label(57, 844, "消費総額上位3市場の比較", 32, ink, 700)
    label(1138, 844, "一般客1人当たり・滞在全体", 19, muted, 400, "end")
    xs = (390, 690, 990)
    for x, k in zip(xs, MAIN):
        label(x, 886, k, 22, muted, 700, "middle")
    for i, (name, values) in enumerate(markets.items()):
        y = 931 + 46*i
        box(55, y-30, 1089, 38, "#EEF4F0", 7)
        label(76, y-4, name, 23, ink, 700)
        for x, k in zip(xs, MAIN):
            lead = leaders[k] == name
            label(x, y-4, man(values[k]), 23, teal if lead else ink,
                  700 if lead else 400, "middle")
    label(58, 1081, "3市場内の最多： " + " ／ ".join(f"{k}＝{leaders[k]}" for k in MAIN), 23, teal, 700)
    label(37, 1140, "出典：JNTO 訪日外客統計、観光庁 2025年年次報告書、北海道運輸局の確報資料。", 18, muted)
    label(37, 1165, "消費総額・構成比はクルーズ客を含む。1人当たり支出は一般客。国際旅客運賃は含めない。", 17, muted)
    return "\n".join(svg + ["</svg>"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, default=HERE / "source_data_2025.json")
    cli.add_argument("--out", type=Path, default=HERE / "generated")
    args = cli.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = analyze(data)
    amounts, shares, top_three, markets, leaders = result
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "spending_breakdown.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["費目", "金額（億円）", "表示構成比（%）"])
        writer.writerows((k, v, shares[k]) for k, v in amounts.items())
    with (args.out / "top_market_spending.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["国・地域", "宿泊費（円/人）", "買い物代（円/人）", "飲食費（円/人）"])
        writer.writerows((k, *(v[x] for x in MAIN)) for k, v in markets.items())
    (args.out / "japan_inbound_2025.svg").write_text(render_svg(data, result), encoding="utf-8")
    print(f"上位3費目: {top_three}% ／ 5区分の表示合計: {sum(shares.values())}%")
    print("費目別の最多:", " / ".join(f"{k}: {v}" for k, v in leaders.items()))


if __name__ == "__main__":
    main()
