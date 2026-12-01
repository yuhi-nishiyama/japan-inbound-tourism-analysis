# Japan inbound demand forecast 2027 (historical revision)

See [the revised market-level analysis](../forecast_2027_revised/README.md) for the current planning outlook.

As of 1 December 2026. Source: Japan National Tourism Organization (JNTO), [monthly arrivals by nationality, 18 November 2026 vintage](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf), pp. 1–4. Monthly total and China rows were transcribed; 2023–2025 annual sums match the published totals. 2026 Jan–Oct monthly sum is 34,642,960; published rounded cumulative total is 34,643,000. September and October 2026 are preliminary, earlier 2026 months provisional. Arrivals are not unique leisure tourists.

## Validation

Fixed-origin forecasts trained through December 2024 (12-month 2025 evaluation) and December 2025 (10-month 2026 evaluation). No test actuals are fed back. MAPE is mean absolute percentage error; MAE is in arrivals.

| Method | 2025 MAPE | 2026 Jan–Oct MAPE | 2027 arrivals |
|---|---:|---:|---:|
| Seasonal naive | 13.40% | 4.78% | 41.78m |
| Recent YoY | 15.01% | 15.19% | 39.68m |
| SARIMA | failed convergence | 10.69% | 43.05m |
| ETS | 9.82% | 7.83% | 45.57m |
| Split recent YoY | 19.80% | 17.30% | 43.87m |
| Prophet | unavailable | unavailable | not estimated |

Use seasonal naive as a conservative planning baseline because it has the lowest error in the latest validation window, not because it wins across all windows. ETS has a slightly lower unweighted two-window average. Selection is retrospective, so these errors are not an independent final test. SARIMA is log-scale SARIMA(1,0,0)(0,1,0,12) with intercept, back-transformed without bias correction. ETS is damped additive trend, multiplicative seasonality. Recent YoY uses the median of the latest six year-on-year ratios and compounds annually.

## 2027 scenarios

The 2026 seasonal-naive full-year estimate is 41.78 million (Jan–Oct actual and Nov–Dec projected). The 2027 baseline is flat at 41.78 million. A downside extrapolation of recent aggregate YoY growth yields 39.68 million. Holding China at its latest seasonal levels while continuing the recent ex-China growth ratio yields 46.70 million; this is an illustrative sensitivity scenario, not a calibrated prediction interval or a validated best model. The split recent YoY extrapolation yields 43.87 million. China-specific forecasts are especially fragile given the structural break. Future travel policy, exchange rates, air capacity and macroeconomic drivers are not modeled.

## Reproduce

Run `python forecast_2027.py` in this directory after installing numpy, pandas and statsmodels. Prophet is optional and was not installed in the execution environment for these results. The original forecast_model.py remains unchanged. Full country-level forecasts remain incomplete.

- [Input data](monthly_total_china.csv)
- [Forecast by month](forecast.csv)
- [Validation metrics](validation.csv)
- [Python code](forecast_2027.py)
