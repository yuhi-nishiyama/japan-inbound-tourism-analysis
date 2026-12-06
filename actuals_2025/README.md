# 2025年訪日観光分析：必要なExcelシートのみ取得

Pythonは [build_2025_report.py](build_2025_report.py) 1本。

```bash
pip install -r actuals_2025/requirements.txt
python actuals_2025/build_2025_report.py
```

| 公式Excel | 使用シート | 内容 |
|---|---|---|
| JNTO | 2025 | 月別・市場別訪日外客数 |
| 観光庁 | 参考2 | 費目別1人1回当たり旅行消費単価（パッケージツアー参加費内訳含む） |

全シート探索は行わない。pd.read_excelでシート名を指定し、元のセルをCSVに保存してpd.read_csvで読み込む。観光庁の表は国別列を取り出し、費目を行から列へ整形する。公式表のタイトル・年・列・合計の整合性を確認する。

## ファイル構成（CSV 6本）

| 種類 | CSV | 内容 |
|---|---|---|
| 元データ | [jnto_2025.csv](data/csv/jnto_2025.csv) | JNTOの2025年シート |
| 元データ | [spending_reference2_2025.csv](data/csv/spending_reference2_2025.csv) | 観光庁の参考2シート |
| 前処理 | [arrivals_monthly.csv](data/csv/arrivals_monthly.csv) | 月別・市場別訪日外客数 |
| 前処理 | [general_per_visitor_yen.csv](data/csv/general_per_visitor_yen.csv) | 一般客の費目別旅行消費単価 |
| 分析結果 | [market_analysis.csv](generated_csv/market_analysis.csv) | 年間外客数・消費単価・費目別比較を統合（全国行＋20市場） |
| 分析結果 | [general_spending_mix.csv](generated_csv/general_spending_mix.csv) | 一般客の費目別支出・構成比 |

市場比較CSVの外客数は全訪日外客、消費単価は一般客の1人1回当たり。両者は集計対象が異なるため乗算して総額を求めない。全国行はランキング対象外。その他市場の単価は前処理CSVに保持する。

出典：[JNTO Excel](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-5.xlsx)（2025）、[観光庁 Excel](https://www.mlit.go.jp/kankocho/content/002025515.xls)（参考2）。過去の取得日時は[旧取得履歴](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/blob/562caf16093cf8fd2c14787be5ed1bad27e37a0b/actuals_2025/data/csv/sources.csv)で確認できる。実行日時はActions履歴に記録される。

Actionsで成功後にCSVをコミットする。グラフPNGはActionsのArtifactsに出力する。PDFや手入力JSONは使用しない。

**分析範囲の違い:** この2シートで算出できるのは訪日外客数、一般客の1人当たり旅行支出、一般客の費目別構成比と市場比較。全訪日客（クルーズ客を含む）の消費総額・国別総額はこの2シートに収録されていないため、このコードでは算出しない。一般客の消費単価とJNTOの全訪日外客数を掛け合わせて公式総額とすることはしない。旧公開PNGはreports/に保持し、旧SVG・CSVは[Git履歴](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/tree/562caf16093cf8fd2c14787be5ed1bad27e37a0b/actuals_2025/generated)から参照できる。旧レポートの全項目の再現には追加の公式総額データが必要。

実際のシート見出しは前回Actionsのログで確認済み。新コードの全工程の実行結果はActionsで確認する。
