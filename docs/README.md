# 分析コード・データの目次

[トップページ](../README.md) ｜ [企業向けレポート](../reports/japan-inbound-tourism-2027.pdf)

## 01 データの確認
| 内容 | ファイル |
|---|---|
| 全国の月次外客数（2015年〜2026年10月） | [CSV](../business_analysis_2026_12/monthly_total_2015_2026.csv) |
| 予測用の月次外客数（2023年〜2026年10月） | [CSV](../single_forecast_2027/data/monthly_markets.csv) |
| 国別外客数と消費額の入力データ | [CSV](../single_forecast_2027/data/market_inputs.csv) |
| 四半期別の旅行消費額 | [CSV](../single_forecast_2027/data/spending_quarterly.csv) |
| 出典・データの定義 | [詳細](../single_forecast_2027/data/SOURCES.md) |

## 02 最新の予測モデル
採用モデルは、4系列（中国・韓国・台湾・残りの市場）を別々に予測して合計する指数平滑法（ETS）。

| 内容 | ファイル |
|---|---|
| 選定理由と検証期間 | [解説](../single_forecast_2027/README.md) |
| データ読み込み〜予測〜消費額集計 | [Python](../single_forecast_2027/predict.py) |
| 過去の実績を使った精度比較 | [CSV](../single_forecast_2027/validation.csv) |

## 03 最新の予測結果
| 内容 | ファイル |
|---|---|
| 月別の外客数予測 | [CSV](../single_forecast_2027/monthly_forecast.csv) |
| 国別の外客数・消費額予測 | [CSV](../single_forecast_2027/market_forecast.csv) |
| 企業向けの分析結果 | [レポート](../reports/japan-inbound-tourism-2027.pdf) |

## 04 再現手順
リポジトリのルートで実行。

```bash
python -m pip install -r single_forecast_2027/requirements.txt
python single_forecast_2027/predict.py
```

結果は `single_forecast_2027/` にCSVとして出力。入力データは同じ予測フォルダの `data/` に保存済み。フォルダ移動は不要。予測モデルは最新版のコードを使用すること。

## 05 過去の分析（参考・比較用）
これらは最新版の予測値とは異なる。経緯と再現性のために保存。

| 内容 | ファイル |
|---|---|
| 2026年10月までの市場比較 | [分析結果](../updates/2026-10.md) |
| 最初のProphet予測 | [Python（履歴）](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/blob/0a8babba4cae965bc7e3b731c34586a27b3eb4c3/forecast_model.py) |
| BigQueryによる抽出 | [SQL（履歴）](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/blob/0a8babba4cae965bc7e3b731c34586a27b3eb4c3/data_extraction.sql) |
| 初回の2027年モデル比較 | [初版の履歴](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/tree/96c4d77e9acf0609400e1fa8c415099bd18fa34a/forecast_2027) |
| 国別モデルの再比較 | [旧版の履歴](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/tree/0e3cb45b4d96a03de41aa74864bcf2a5a0e66ccd/forecast_2027_revised) |
| 長期データでの検証 | [CSV](../business_analysis_2026_12/validation.csv) |
| 成長率別シナリオと消費額試算 | [旧版の履歴](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/tree/0e3cb45b4d96a03de41aa74864bcf2a5a0e66ccd/market_outlook_2027) |
