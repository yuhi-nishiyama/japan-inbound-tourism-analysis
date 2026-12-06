# 2025年 訪日観光・消費実績：Excel → CSV → Pandas

分析コードは [build_2025_report.py](build_2025_report.py) の1本です。

```bash
pip install -r actuals_2025/requirements.txt
python actuals_2025/build_2025_report.py
```

1. JNTO・観光庁の公式ExcelをHTTPで取得し、URL・SHA256を保存。
2. Excel全シートをCSVに変換。ファイル名とシート名は workbook_inventory.csv に記録。
3. CSVを読み込み、2025年の月別外客数と旅行消費額・費目別支出を見出しから抽出。
4. Pandasで集計・比較し、CSVとグラフを出力。

PDFは取得・抽出しません。手入力JSONも使用しません。
入力CSVは data/csv/、集計結果は generated_csv/。GitHub Actionsの成功時に検証済みCSVをコミットします。全シートの変換CSVはArtifactsに保存します。

公式資料はExcel配布でありAPIではありません。全国消費額は一般客とクルーズ客の合算、国別総額は一般客のみ。旧PNG・SVG・CSVは履歴として残しています。

実際のExcelの表構造が想定と異なる場合、抽出はエラー終了し、シートの見出しをActionsログに記録します。現時点ではExcel由来の分析結果の全工程の検証は未完了です。
