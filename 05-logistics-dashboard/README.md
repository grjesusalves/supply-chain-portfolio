# 05. Logistics performance dashboard: Olist Brazilian e-commerce

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/)

On 96,470 delivered Olist orders, 93.2% arrived on or before the promised date, and the figure sounds like a network in good health until one notices that the longest band is still 89.6% on time with a median wait of 16.4 days. The question was where customers sit relative to sellers, what distance does to delivery time and freight, and what leadership should see each week. The answer is that coverage is uneven, the extra days accumulate in transit rather than in seller handling, and the rise in freight per item is no basis for a new price or a booked saving. The weekly page is an interactive HTML dashboard on GitHub Pages.

## Start here

The files are numbered in reading order, from the big picture down to the code.

1. This README, which gives the question and the main findings.
2. The [executive summary](01-reports/05-executive-summary.md), the findings and the recommendation on one page.
3. The [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/), the result at a glance, with a date range, a band highlight and a state picker to try.
4. [01-reports/01-plan.md](01-reports/01-plan.md), the definitions of customer, order, seller, distance and on time, and the reasoning behind each.
5. [01-reports/02-analyze.md](01-reports/02-analyze.md), the analysis and its charts in [02-visualizations/](02-visualizations/), including the zip-code padding and the data checks.
6. [01-reports/03-construct.md](01-reports/03-construct.md), how the distance bands were frozen and how the weekly extracts and the dashboard were built.
7. [01-reports/04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md), the full recommendation, its limits, and why there is no saving.
8. The SQL in [05-sql/](05-sql/), the metric definitions behind every number.
9. The code, in the order it runs: [01-analyze_logistics.py](04-src/01-analyze_logistics.py), [02-construct_logistics.py](04-src/02-construct_logistics.py) and [03-build_dashboard.py](04-src/03-build_dashboard.py).
10. [03-data/README.md](03-data/README.md) for the source and license, and [03-data/02-processed/](03-data/02-processed/) to check a number yourself, for example in [10-distance_bands.csv](03-data/02-processed/10-distance_bands.csv) or [09-weekly_scorecard.csv](03-data/02-processed/09-weekly_scorecard.csv).

## Executive summary

**Business question.** Where are our customers relative to our sellers, how does distance affect delivery time and freight cost, and what does leadership need to see weekly?

**Result.** São Paulo holds 59.7% of sellers but 41.9% of customer people, and 63.8% of delivered items cross a state line. Median transit rises from 2.0 days under 50 km to 13.2 days at 1,000 km or more, whereas median seller handling stays between 1.7 and 1.9 days. Median freight per item rises from R$9.06 to R$25.38 across the same bands; freight per kilogram, however, dips before it rises, so weight is in the mix.

**Recommendation.** Treat coverage, transit and the promise as three separate conversations, keep median days beside the on-time rate, and do not reprice from the freight slope.

**What it does not cover.** No causal claim, no carrier, no warehouse recommendation, and no conversion of reais to dollars; the extract is historical, with delivered purchases from 15 Sep 2016 to 29 Aug 2018.

## Data

[03-data/README.md](03-data/README.md) gives the source, the license and the file inventory.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) fixes the question, the grain of each metric, and the definitions of distance and the KPIs before any of them is computed.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) checks the grain, builds haversine distance between zip-prefix centroids, and sets delivery time and freight beside it.

**Construct** ([03-construct.md](01-reports/03-construct.md)) freezes the five distance bands and builds the weekly page and the extracts it reads.

**Execute** ([04-execute.md](01-reports/04-execute.md), the [executive summary](01-reports/05-executive-summary.md) and the [business report](01-reports/06-business-report.md)) gives the recommendation, what is not claimed, and how the page is delivered.

## Key findings

63.8% of delivered items cross a state line, 70,328 of 110,189. São Paulo holds 59.7% of sellers, 1,849 of 3,095, yet only 41.9% of customer people, 40,302 of 96,096, while Rio de Janeiro has 12.9% of the people and just 5.5% of the sellers.

Median purchase-to-door time on 96,470 delivered orders is 10.2 days. Median transit rises from 2.0 days under 50 km to 13.2 days at 1,000 km or more, whereas median seller handling stays between 1.7 and 1.9 days; the extra wait, in other words, does not stem from handling.

Median freight per item rises from R$9.06 under 50 km to R$25.38 at 1,000 km or more. Median freight per kilogram, however, is R$22.22 overall and is not higher in every longer band. On time by calendar date is 93.2%, 89,936 of 96,470, including 89.6% in the longest band, where the median wait is 16.4 days.

## Recommendation and impact

Treat coverage, transit and the promise as three separate conversations, and do not reprice from the freight slope. Sellers concentrate in São Paulo; Paraná is seller-heavy, with 5.1% of people and 11.3% of sellers, and Alagoas, Tocantins, Amapá and Roraima have customers and no seller at all. The extra days sit in transit, not in handling, so median days belong next to the on-time rate on every weekly page. Median freight per item rises across the bands; however, freight per kilogram dips and then rises, and turning that slope into a new price, or quoting a saving, would be a mistake.

The impact is not a dollar figure, and it is not a forecast. In this extract, the median purchase-to-door time is 11.5 days longer in the 1,000 km or more band than under 50 km, 16.4 against 4.9; median transit is 11.2 days longer, while handling differs by only 0.2 days. Those are differences and rates in a historical extract, neither days saved nor reais saved, and no USD figure is estimated.

## Dashboard

The weekly page is published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>, and the same HTML in this repo is [02-visualizations/01-logistics_weekly.html](02-visualizations/01-logistics_weekly.html). It is interactive, with tooltips on every week, band and state, a weekly date range, band highlighting, and a state picker with sorting. The KPI cards stay full-period, so a filter changes the view, not the locked numbers.

## Tools

SQL in SQLite, with the definitions in `05-sql/`, and Python with pandas. The dashboard is one self-contained interactive HTML page, inline SVG and JavaScript with no external libraries, generated by `04-src/03-build_dashboard.py` from the processed extracts, and the script checks the locked figures before it writes the page. The weekly and band charts come from `04-src/05-make_charts.py`, which reads only `03-data/02-processed/`.

## Folder layout

```
05-logistics-dashboard/
├── README.md
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report
├── 02-visualizations/   weekly dashboard HTML and every PNG chart
├── 03-data/
│   ├── README.md        source, license, download date and file list
│   ├── 01-raw/          Olist download (git-ignored)
│   └── 02-processed/    output tables, numbered in the order the scripts write them
├── 04-src/              01-analyze_logistics.py, 02-construct_logistics.py, 03-build_dashboard.py, 04-dashboard-assets/
└── 05-sql/              01-kpi_definitions.sql, 02-kpi_analyze.sql, 03-kpi_construct.sql
```

## How to reproduce

1. Download the raw data into `03-data/01-raw/`, following `03-data/README.md`.
2. From `05-logistics-dashboard/`, run `python3 04-src/01-analyze_logistics.py` and then `python3 04-src/02-construct_logistics.py`, which also rebuilds the dashboard. The KPI definitions are the SQL in `05-sql/`.
3. Processed outputs land in `03-data/02-processed/`, charts and the dashboard in `02-visualizations/`, and the write-ups in `01-reports/`.
