# 2025年 訪日観光・消費実績：公式データ→CSV→Pandas

分析コードは [build_2025_report.py](build_2025_report.py) の1本です。

```bash
pip install -r actuals_2025/requirements.txt
python actuals_2025/build_2025_report.py
```

1. 公式Excel・PDFをHTTPで自動取得し、元ファイルとURL・SHA256を保存。
2. Excelの全シートをCSVへ変換し、公式PDFの表から分析用CSVを機械抽出。
3. pandas.read_csvで分析用CSVを読み込み、年別訪日客数、費目別合算・構成比、一般客の国別消費総額・単価、主要3市場比較を集計。
4. 集計結果CSV・Matplotlibグラフを出力。

入力CSVは `data/csv/`、出力は `generated_csv/`。GitHub Actionsで全処理が成功した場合は、検証済み入力・集計CSVをリポジトリに保存します。全Excelシートの変換CSVはActionsのArtifactsにあります。

公開APIではなく、公式のExcel・PDF配布ファイルのHTTP取得です。分析用CSVは公式PDFの表から機械抽出します。全国消費額は一般客とクルーズ客の合計、国別消費額ランキングは一般客のみです。旧手入力JSONは使用しません。公開済みの旧PNG・SVG・CSVは履歴として残します。

前回の実行ではダウンロードとExcelのCSV変換は成功しましたが、JNTO市場名の照合で失敗しました。今回、豪州の名称正規化と抽出の代替処理を追加しました。実データでの全工程の成功はActionsで確認してください。
