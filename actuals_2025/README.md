# 2025年 訪日観光・消費実績：公式データ→CSV→Pandas

新しい再現用パイプラインでは、数値を手入力したJSONを使用しません。

```bash
pip install -r actuals_2025/requirements.txt
python actuals_2025/fetch_official_data.py
python actuals_2025/analyze_official_csv.py
```

- 公式ExcelとPDFをHTTPでダウンロードし、元ファイルとURL・SHA256を保存します。
- Excelの全シートを無加工に近いCSVとして保存し、シート名とファイルの対応表を作成します。
- 分析用のCSVは、現時点では表構造を確認できた公式PDF（JNTO 2025年表・観光庁年次報告書 図表2-7、2-8、2-12）から機械抽出します。Excel実ファイルの表構造は未確認のため、Excel由来の分析とは区別します。
- Pandasで月別→年別訪日客数、全国費目別合算・構成比、一般客の市場別消費総額・単価ランキング、主要3市場比較を算出します。
- 国別総額は一般客のみ。クルーズ客の「その他」を個別国へ割り振らず、全国合計のみに加算します。
- 公式資料がExcel/PDF配布のため、公開APIによる取得とは呼びません。表抽出・検証に失敗した場合はエラー終了し、旧JSONへフォールバックしません。
- GitHub Actions: Official 2025 tourism CSV pipeline。取得できたCSV・分析結果は実行のArtifactsから取得できます。現時点では実ファイルを用いた実行検証は未完了です。

旧 `build_2025_report.py` と `source_data_2025.json` は公開済みレポートの履歴再現専用に残しています。新規分析には上記の2本を使用してください。
