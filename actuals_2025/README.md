# 2025年 訪日観光・消費実績の再現

2027年予測とは独立した実績集計です。Python 3.9以降で動き、外部ライブラリ・APIキーは不要です。

リポジトリのルートから実行:

```sh
python actuals_2025/build_2025_report.py
```

`actuals_2025/generated/` に費目別・主要市場別のCSVと [実績図のSVG](generated/japan_inbound_2025.svg) を出力します。SVGは公開済みのPNGと同じ主要数値を別レイアウトで描いた再現版です。

## 入力と計算

- [入力データ](source_data_2025.json) は公式表から転記した集計値です。PDFの取得・転記自体はこのコードに含まれません。
- 訪日外客数は [JNTOの市場別月次統計・2025年表](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf#page=2)。消費額の調査に載る外客数とは、参照版の違いで元の件数に小差があります。見出しは万人単位で表示します。
- 全国の旅行消費額は [観光庁の年次報告書の年間集計表](https://www.mlit.go.jp/kankocho/content/002020010.pdf#page=4) の一般客＋クルーズ客の総額。消費総額の上位5市場は [北海道運輸局の年間確報資料](https://wwwtb.mlit.go.jp/hokkaido/content/000374820.pdf#page=15) の公表値を使用します。
- 全国の費目別構成比は [一般客の図表2-8](https://www.mlit.go.jp/kankocho/content/002020010.pdf#page=22) と [クルーズ客の図表2-12](https://www.mlit.go.jp/kankocho/content/002020010.pdf#page=23) の金額を合算し、公表総額を分母に計算。上位3費目も金額合算後に計算します。元の金額が億円単位で丸められているため、費目別金額の和と公表総額に小さな差があります。
- 1人当たり支出は一般客のみ。[図表2-7](https://www.mlit.go.jp/kankocho/content/002020010.pdf#page=22) の公表値を使用し、上位5市場の並べ替えでは「その他」を除外します。宿泊費・買い物代・飲食費の最多比較は中国・台湾・米国の3市場内です。
