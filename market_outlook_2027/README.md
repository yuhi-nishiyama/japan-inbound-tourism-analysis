# 2027 Japan inbound market outlook | 1 December 2026

## Executive summary

| Planning scenario | Arrivals | Travel spending (JPY trillion) |
|---|---:|---:|
| Latest seasonal level | 41.778m | 9.578 |
| Half recent market YoY persists | 43.021m | 9.710 |
| Full recent market YoY persists | 44.264m | 9.843 |

These are conditional sensitivities, not probability-weighted forecasts or statistical prediction intervals. Holding the middle arrival scenario fixed and changing effective spend per arrival by +/-5% yields JPY 9.22–10.20 trillion. Taiwan, Korea and the US are large spending-market opportunities. China requires separate monitoring. The model does not estimate individual businesses' revenue.

## Inputs and sources

- [JNTO monthly market tables, 18 November 2026](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf), pages 1–2: 2025 annual totals and Oct–Dec observations; 2026 Jan–Oct cumulative arrivals and October arrivals. Recent figures are provisional/preliminary. Arrivals are visits, not unique people.
- [Japan Tourism Agency, 2025 Q4 final](https://www.mlit.go.jp/kankocho/content/002020050.pdf), [2026 Q1 second preliminary](https://www.mlit.go.jp/kankocho/content/002024442.pdf), [2026 Q2 second preliminary](https://www.mlit.go.jp/kankocho/content/002024946.pdf), [2026 Q3 first preliminary](https://www.mlit.go.jp/kankocho/content/002027752.pdf): total travel expenditure by market in units of JPY 100m (oku yen).
- Quarterly national expenditure history: [JTA 2025 Q1](https://www.mlit.go.jp/kankocho/content/002020047.pdf), [Q2](https://www.mlit.go.jp/kankocho/content/002020048.pdf), [Q3](https://www.mlit.go.jp/kankocho/content/002020049.pdf), and Q4 above. Each includes the corresponding 2024 quarter.
- 20 consistently reported markets plus a residual Other. Mexico, Nordic countries and Middle East are included in Other because separately published expenditure categories were added in 2026.

## Model choice

National arrivals: the [December business validation](../business_analysis_2026_12/validation.csv) uses 2025 and 2026 Jan–Oct fixed-origin evaluation. Seasonal naive achieves 14.78% and 4.78% MAPE; ETS 8.84% and 7.83%; SARIMA nonconvergent and 10.69%; segmented Ridge 24.47% and 37.20%. Seasonal naive is the conservative planning baseline because of its recent performance and explicit seasonality, not because it dominates every period. ETS remains a growth comparator. National history covers Jan 2015–Oct 2026; seasonal naive, ETS and SARIMA use post-2022 data, while segmented Ridge uses 2015–19 and 2023 onward. Prior selection is retrospective.

National expenditure: quarterly seasonal naive has MAPE 15.73% (2025 Q1–Q3) and 1.97% (2026 Q1–Q3). Extrapolating the 2024–2025 annual growth rate gives 14.07% MAPE in 2026. Quarterly seasonal naive is a simple benchmark (9.5893 trillion yen for 2027). Only three quarters are evaluated per year; no independent final test. The joint bottom-up scenario has not separately been validated.

## Market scenario method

For each market, the baseline repeats arrivals observed in November 2025–October 2026. Multiply that total by (1 + factor * Jan–Oct 2026 YoY growth), where factor = 0, 0.5, or 1. These factors are judgmental planning assumptions, not fitted parameters. Compute effective spending intensity as total expenditure over October 2025–September 2026 divided by JNTO arrivals in the same period. It is an aggregate planning ratio, not the official general-visitor spend statistic. Multiply 2027 arrivals by the effective intensity and sum markets. The arrival baseline and the spending intensity window differ by one month due to release timing; each ratio itself uses matching periods.

No future currency, aviation, prices or policy changes are incorporated. National totals are reconciled by construction. The original Prophet model is preserved; no new Prophet result is claimed. A fully validated market-specific forecast requires longer monthly histories, and country-level expenditure forecasts need additional quarters.

## Reproduce

Install pandas and numpy; run `python market_outlook.py` in this directory.
- [Market inputs](market_inputs.csv)
- [All market scenarios](market_forecasts.csv)
- [Spending sensitivity matrix](scenario_matrix.csv)
- [Quarterly spending data](spending_quarterly.csv)
- [Spending validation](spending_validation.csv)
