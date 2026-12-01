# Japan Inbound Tourism Analysis

## Overview
This project analyzes inbound tourism trends to Japan and forecasts future demand using data analytics and machine learning.

## Latest update — October 2026 (released 18 November 2026)

Official JNTO data show 34.643 million arrivals in January–October 2026 (-2.5% year on year), despite October reaching 3.913 million (+0.4%). Excluding China, cumulative arrivals rose 13.1%. South Korea (+21.4%) and Taiwan (+17.7%) offset part of China's decline (-54.7%).

- [Latest market analysis and methodology](updates/2026-10.md)
- [Monthly arrivals CSV](updates/monthly_arrivals_2026_10.csv)
- [Market-level comparison CSV](updates/market_arrivals_2026_10.csv)

Source: [Japan National Tourism Organization (JNTO)](https://www.jnto.go.jp/news/press/20261118_monthly.html). 2026 data are preliminary/provisional. The previous Prophet forecast has not yet been re-estimated; its numerical accuracy against the new observations remains unverified.

## 2027 forecast — December 2026 update

Using official JNTO monthly arrivals for January 2023–October 2026, the latest validation favors a conservative seasonal-naive baseline of **41.78 million arrivals in 2027** (2026 full-year estimate: 41.78 million). SARIMA estimates 43.05 million and ETS 45.57 million. Recent YoY and a flat-China/growing-ex-China scenario give illustrative values of 39.68 and 46.70 million, not confidence bounds. Prophet was unavailable in this execution environment; the original Prophet model is preserved.

[Forecast methodology, monthly results, validation and reproducible code](forecast_2027/README.md).

## Tools
- BigQuery (data extraction)
- Python (forecasting with Prophet)
- Tableau (data visualization)

## Data Flow
BigQuery → Python → Tableau

## Analysis
- Identified post-COVID recovery trends
- Analyzed major source markets (especially East Asia)
- Built a time series forecasting model using Prophet

## Original Key Insights (historical analysis)
- Inbound tourism shows strong recovery after COVID-19
- East Asia (China, Korea, Taiwan) is the primary growth driver
- Clear seasonality patterns exist across markets
- Demand is expected to continue growing toward 2027

## Original Result (historical analysis)
The original model anticipated continued growth following the post-COVID recovery. The October 2026 update above supersedes the earlier qualitative outlook; a new forecast requires refitting and validation.

## Files
- forecast_model.py: Time series forecasting pipeline using Prophet
- data_extraction.sql: SQL queries used for data extraction and preprocessing

## Dataset
- Source: Japan Tourism Statistics (official data)

## Dashboard
Tableau Public:
https://public.tableau.com/app/profile/yuhi.nishiyama/vizzes

## Note
Some country labels and field names remain in Japanese because the original dataset is in Japanese.
