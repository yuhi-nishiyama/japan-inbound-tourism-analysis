# Japan inbound tourism: revised 2027 demand outlook

**Historical model comparison.** For the published forecast, see [the current version](../single_forecast_2027/README.md). Links to prior outputs point to the commit that preserves them.

As of 1 December 2026. Source: Japan National Tourism Organization (JNTO), [monthly arrivals by market, November 18 release](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf), pages 1–4. Monthly total, China, South Korea and Taiwan were transcribed. Other is the residual, not an independently published market. January 2023–October 2026 (46 observations). Recent 2026 data are provisional/preliminary. Arrivals are visits rather than unique leisure tourists.

## Model evaluation

Fixed-origin validation: train to December 2024 and forecast 2025; train to December 2025 and forecast January–October 2026. MAPE is mean absolute percentage error; MAE is in arrivals. No validation observations are fed back into forecasts.

| Total model | 2025 MAPE | 2026 MAPE | 2027 arrivals |
|---|---:|---:|---:|
| Seasonal naive | 13.40% | 4.78% | 41.778m |
| ETS | 9.82% | 7.83% | 45.570m |
| SARIMA | nonconvergent | 10.69% | 43.055m |
| Ridge | 27.66% | 36.43% | 56.691m |

Use seasonal naive as the conservative national planning baseline; it wins the most recent validation, not every window. ETS is stable for Korea (7.07%, 6.98%), Taiwan (9.13%, 5.26%) and other markets (6.46%, 6.49%). China forecasts remain fragile: even SARIMA has 33.11% MAPE in 2026. Do not treat a China point forecast as reliable. Taiwan's final SARIMA fit did not converge. Prophet was not available and was not evaluated. Model selection is retrospective, not an independent final test.

ETS uses a damped additive trend and multiplicative seasonality (12 months); SARIMA uses log arrivals, (1,0,0)(0,1,0,12) and an intercept (without log back-transform bias correction); Ridge uses standardized elapsed month and two annual Fourier harmonics, alpha=1. Seasonal naive repeats the latest 12 months.

## Reconciled planning scenarios

| 2027 scenario | China | Korea | Taiwan | Other | Total |
|---|---:|---:|---:|---:|---:|
| Flat seasonal baseline | 4.608m | 11.097m | 7.764m | 18.310m | 41.778m |
| Half recent YoY | 3.347m | 12.283m | 8.452m | 18.926m | 43.009m |
| Full recent YoY | 2.087m | 13.469m | 9.141m | 19.543m | 44.240m |

These are deterministic sensitivities, not confidence intervals or probability-weighted forecasts. Apply 0%, 50%, or 100% of each segment's Jan–Oct 2026 year-on-year change to its seasonal-naive 2027 monthly baseline. Totals reconcile subject to rounding. The baseline repeats the last 12 observed months, including November–December 2025.

## Business implications

Prioritize Korean and Taiwanese acquisition tests; monitor China separately. Evaluate the United States as a large market and India and Mexico as smaller growth markets, based on the published 2026 year-to-date comparison; these three do not have separate forecasts in this revision. Validate conversion, acquisition cost, revenue and regional demand before allocating budgets. Travel purpose, accommodation, expenditure, airfare, policy and currency are not modeled.

## Reproduce

Install numpy, pandas, statsmodels and scikit-learn, then run `python reanalysis.py` in this directory. See [input data](monthly_markets.csv), [validation](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/blob/46caa3d1ffbf6ab7c6722ac1105c4d44a62fb57e/forecast_2027_revised/validation.csv), [monthly forecasts](https://github.com/yuhi-nishiyama/japan-inbound-tourism-analysis/blob/46caa3d1ffbf6ab7c6722ac1105c4d44a62fb57e/forecast_2027_revised/forecast.csv) and [scenarios](scenarios.csv). Historical Prophet code and previous forecasts remain archived in the repository for comparison.
