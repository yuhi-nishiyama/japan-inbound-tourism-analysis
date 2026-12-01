# Japan Inbound Tourism Analysis

## Overview
Independent, data-driven analysis of Japan's inbound tourism market, source-market opportunities, and demand planning for 2027. The project supports business decisions through reproducible Python analysis and company-facing PDF reports.

## Latest findings (1 December 2026)
JNTO reported 34.643 million arrivals in January–October 2026 (-2.5% YoY), despite October reaching 3.913 million (+0.4%). Excluding China, cumulative arrivals increased 13.1%. South Korea (+21.4%) and Taiwan (+17.7%) offset part of China's decline (-54.7%).

Source: [JNTO, November 18, 2026 release](https://www.jnto.go.jp/news/press/20261118_monthly.html). The latest observations are provisional/preliminary.

## Integrated 2027 arrivals and spending outlook (latest)

The [market outlook](market_outlook_2027/README.md) combines official JNTO and JTA statistics for 20 markets plus Other. The middle planning scenario yields **43.02 million arrivals and JPY 9.71 trillion travel spending**. The flat and full recent growth scenarios yield 41.78m / JPY 9.58tn and 44.26m / JPY 9.84tn respectively. These are conditional sensitivities, not prediction intervals.

- [Market-level forecast and spending CSV](market_outlook_2027/market_forecasts.csv)
- [Scenario assumptions and spending sensitivity](market_outlook_2027/scenario_matrix.csv)
- [Model choice and data sources](market_outlook_2027/README.md)
- [Reproducible Python code](market_outlook_2027/market_outlook.py)

National arrivals baseline: seasonal naive; national expenditure benchmark: quarterly seasonal naive. Market spending scenarios apply matched-period effective spending intensity to arrivals. Full validation of the joint market model remains future work.

## Earlier 2027 revised demand outlook
Using 46 months of official monthly data (Jan 2023–Oct 2026), we evaluated seasonal naive, ETS, SARIMA and Ridge regression by national and source-market time series.

| National model | 2025 MAPE | 2026 Jan–Oct MAPE | 2027 |
|---|---:|---:|---:|
| Seasonal naive | 13.40% | 4.78% | 41.78m |
| ETS | 9.82% | 7.83% | 45.57m |
| SARIMA | nonconvergent | 10.69% | 43.05m |
| Ridge | 27.66% | 36.43% | 56.69m |

Seasonal naive is the conservative national planning baseline. ETS is a stable candidate for South Korea, Taiwan and other markets. China requires scenario analysis because forecast errors are large. The reconciled market scenarios yield 41.78m, 43.01m and 44.24m arrivals; these are sensitivities, not statistical prediction intervals. Selection is retrospective, so validation errors are not independent final test results.

- [Revised analysis, methodology and market scenarios](forecast_2027_revised/README.md)
- [Python code](forecast_2027_revised/reanalysis.py)
- [Source data](forecast_2027_revised/monthly_markets.csv)
- [Validation results](forecast_2027_revised/validation.csv)
- [Monthly forecasts](forecast_2027_revised/forecast.csv)
- [Scenario data](forecast_2027_revised/scenarios.csv)
- [October 2026 market comparison](updates/2026-10.md)

## Business use
Prioritize acquisition experiments in South Korea and Taiwan, diversify source-market exposure and track China separately. Evaluate India and Mexico as smaller growth markets. Arrival volume alone does not establish customer profitability.

## Tools and data flow
JNTO official statistics → Python (pandas, statsmodels, scikit-learn) → reproducible CSV analysis and business PDF report. Historical BigQuery extraction SQL is retained.

## Historical work
- [Original Prophet pipeline](forecast_model.py)
- [Historical SQL](data_extraction.sql)
- [Earlier 2027 forecast](forecast_2027/README.md)

The old forecast is retained for comparison, not presented as the current estimate. Prophet was not installed for the revised analysis. Full country-level forecasts, independent holdout evaluation, and external drivers remain future work.
