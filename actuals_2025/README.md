# 2025年訪日観光分析：資料と再現手順

[訪日消費の資料（最新版）](generated_csv/japan_inbound_2025_spending.svg) ｜ [Pythonコード](build_2025_report.py)

```bash
pip install -r actuals_2025/requirements.txt
python actuals_2025/build_2025_report.py
# GitHubに保存したCSVを使って、ダウンロードせず再現する場合
python actuals_2025/build_2025_report.py --offline
```

## 何をどこから取得するか

| 指標 | 入力と対象 |
|---|---|
| 訪日外客数 | [JNTO Excel](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx)の「2025」シート。全訪日外客。 |
| 消費総額・費目構成・消費総額上位市場 | [観光庁2025年確報の図表3（2ページ）](https://www.mlit.go.jp/kankocho/content/002020046.pdf#page=2)を転記した[出典付きCSV](data/spending_final_2025.csv)。クルーズ客を含む、単位は億円。 |
| 市場別・費目別の1人当たり支出 | [観光庁 Excel](https://www.mlit.go.jp/kankocho/content/002025515.xls)の「参考2」。国内分のパッケージツアー費を含み、クルーズ客は除く。単位は円／人・回。 |

Pythonは1本。通常実行時は公式Excelの必要な2シートだけを取り込み、PDFを取得・解析しない。確報の消費総額は上記CSVから読む。一般客の単価と全外客数を掛けて総額を推定しない。外客数はこのJNTO版の42,683,301人、概数は4,268万人。観光庁の確報概要とは集計時点が異なるため、正確な人数は混用しない。

## コードのどこで資料を作るか

- `download()`：公式Excelの2シートをCSV化。
- `spending_data()`・`arrivals_data()`：市場名・費目・月別外客数を整形し、元表と照合。
- `analyze()`：[市場別の年間外客数と単価](generated_csv/market_analysis.csv)、[一般客だけの費目構成](generated_csv/general_spending_mix.csv)を作成。
- `build_public_report()`：確報CSVの全訪日客消費総額から費目の割合と上位市場を計算し、一般客の費目別単価を並べて公開用の図を生成。

上位3費目が85.5%なのは、丸め前の金額を合算してから総額で割るため。娯楽等とその他も、先に金額を合算する。確報表では億円単位の丸めにより金額内訳と公式総額には僅かな差があるが、割合は公式総額を分母にし、図の5区分は100.0%。公開図と一般客だけの構成比は対象が異なるため、値を混用しない。
