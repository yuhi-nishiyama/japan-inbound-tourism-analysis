# Poland inbound tourism | Turystyka przyjazdowa do Polski

**2025: 21.41 million international overnight tourist trips (+8.6% YoY).**  
2025: 21,41 mln przyjazdów turystów zagranicznych (+8,6% r/r).

## 01 Market size / Wielkość rynku

| Year | Tourist trips |
|---|---:|
| 2024 | 19.72m |
| 2025 | **21.41m** |
| 2026 | 22.8m (conditional ministry projection, 30 June 2026; not actual) |

## 02 Source markets / Rynki pochodzenia

| Market / Rynek | 2025 trips | YoY |
|---|---:|---:|
| Germany / Niemcy | 6.74m | +7.7% |
| Ukraine / Ukraina | 3.74m | +3.6% |
| UK / Wielka Brytania | 1.23m | +13.2% |
| USA / USA | 0.71m | +11.4% |
| Italy / Włochy | 0.69m | +20.6% |

Germany and Ukraine account for approximately 49% of international overnight trips. Test acquisition campaigns in the UK and Italy alongside the largest markets.

## 03 Seasonality / Sezonowość

![Monthly international overnight tourist arrivals](monthly.svg)

July and August are the peak months. Test early booking offers and prepare capacity before summer.

## 04 Spending / Wydatki

2025 shares: personal shopping 42.4%, accommodation 19.8%, food 18.2%, transport 12.4%. Test accommodation and dining packages; national expenditure shares are not individual company revenue.

## Data and methods / Dane i metody

[Monthly CSV](monthly.csv) · [Market CSV](markets.csv) · [Python](analyse.py)

Sources: [Ministry of Sport and Tourism, 2025 inbound travel report, tables 2, 3, 9](https://www.gov.pl/attachment/b13bb02b-944f-4de5-991b-ecc0d3ee3aa7); [June 2026 conditional outlook](https://www.gov.pl/web/sport/dobre-perspektywy-dla-polskiej-turystyki-w-2026-r).

Coverage: overnight trips by non-residents, including non-leisure purposes, excluding same-day visitors. Market is country of residence. The monthly and market data are rounded official estimates; use published annual totals. No independent 2027 forecast yet. CSVs are transcribed snapshots, not automated API downloads. Run `python poland_inbound_tourism/analyse.py`.
