# Japan & Poland | Tourism demand
2026-12-02 / 2026年12月2日

## 01 Japan — 訪日市場

| 指標 / Metric | 実績 / Result | 前年比 / YoY |
|---|---:|---:|
| 訪日外客数 / Japan arrivals (Oct 2026, estimate) | 3,912,500 | +0.4% |
| ポーランド国籍の訪日外客数 / Polish arrivals (Jan–Aug 2026) | 68,421 | +15.1% |

![Monthly Polish arrivals in Japan](polish_arrivals.svg)

2026年1〜8月は全8か月で前年超え。日本の観光企業は春の需要に合わせた欧州市場向けの広告・予約ページを小規模に検証する価値がある。

All eight months exceeded the previous year. Test targeted European-market campaigns ahead of spring demand.

## 02 Poland — ポーランド宿泊市場

| 指標 / Metric | 2024 | 2025 | YoY |
|---|---:|---:|---:|
| 宿泊施設利用者 / All accommodation arrivals | 38.84m | 42.74m | +10.0% |
| 外国人宿泊施設利用者 / Foreign arrivals (approx.) | 7.88m | 8.85m | +12.2% |

2026年7〜8月は国内・外国人合計1,000万人（+2.5%、速報値）。外国人向け施策の検証と繁忙期の人員計画に活用できる。

July–August 2026: 10.0m domestic and foreign arrivals combined (+2.5%, flash estimate).

## 03 Data & reproducibility

- [Japan monthly data](japan_monthly.csv) / [Poland annual data](poland_annual.csv) / [Python](analyse.py)
- JNTO: [2026-11-18 monthly tables](https://www.jnto.go.jp/statistics/data/_files/20261118_1615-4.pdf), [October release](https://www.jnto.go.jp/news/press/20261118_monthly.html).
- Statistics Poland (GUS): [Poland in figures 2026](https://plwliczbach.stat.gov.pl/EN/pages/culture.html), [summer flash estimate, 2026-09-08](https://stat.gov.pl/en/experimental-statistics/tourism/occupancy-of-tourist-accommodation-establishments-in-july-and-august-2026,4,1.html).
- [September 2026 accommodation tables, released 2026-11-24](https://stat.gov.pl/en/topics/culture-tourism-sport/tourism/tourists-in-tourist-accommodation-establishments-september-2026,3,165.html): workbook values not yet incorporated.

Run `python tourism_monitor/analyse.py` from repository root. CSV snapshots are transcribed from official tables, not live API pulls. Polish foreign accommodation arrivals are approximate because published shares are rounded. GUS counts stays/check-ins at establishments with at least 10 beds; JNTO counts visitor arrivals, including non-leisure visitors. Do not compare the levels directly. Missing nationality data are blank, not zero. No new forecast or Japan-to-Poland origin breakdown is claimed here.
