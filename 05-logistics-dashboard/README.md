# 05. Logistics performance dashboard: Olist Brazilian e-commerce

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/)

On 96,470 delivered Olist orders, 93.2% arrived on or before the promised date, and the figure sounds like a network in good health until one notices that the longest band is still 89.6% on time with a median wait of 16.4 days. The question was where customers sit relative to sellers, what distance does to delivery time and freight, and what leadership should see each week. The answer is that coverage is uneven, the extra days accumulate in transit rather than in seller handling, and the rise in freight per item is no basis for a new price or a booked saving. The weekly page is an interactive HTML dashboard on GitHub Pages.

## Start here

The reports are numbered in the order the work was done, and the list below follows those numbers. A reader in a hurry can open the [executive summary](01-reports/05-executive-summary.md) alone, since it stands on its own.

1. This README, which gives the question and the main findings.
2. [01-reports/01-plan.md](01-reports/01-plan.md), the definitions of customer, order, seller, distance and on time, and the reasoning behind each.
3. [01-reports/02-analyze.md](01-reports/02-analyze.md), the analysis and its charts, including the zip-code padding and the data checks.
4. [01-reports/03-construct.md](01-reports/03-construct.md), how the distance bands were frozen and how the weekly extracts and the dashboard were built.
5. [01-reports/04-execute.md](01-reports/04-execute.md), the recommendation, its limits, and why there is no saving.
6. [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md), the findings and the recommendation on one page.
7. [01-reports/06-business-report.md](01-reports/06-business-report.md), the full write-up.
8. [02-visualizations/](02-visualizations/README.md), the weekly dashboard (file 01) and every chart in one place, together with the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/), which has a date range, a band highlight and a state picker.
9. [03-data/README.md](03-data/README.md) for the source and license, and [03-data/02-processed/](03-data/02-processed/) to check a number yourself, for example in [10-distance_bands.csv](03-data/02-processed/10-distance_bands.csv) or [09-weekly_scorecard.csv](03-data/02-processed/09-weekly_scorecard.csv).
10. The code, in the order it runs: [01-analyze_logistics.py](04-src/01-analyze_logistics.py), [02-construct_logistics.py](04-src/02-construct_logistics.py), [03-build_dashboard.py](04-src/03-build_dashboard.py) and [05-make_charts.py](04-src/05-make_charts.py), with the metric definitions in [05-sql/](05-sql/).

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

Behind the state shares sit real counts: 70,328 of 110,189 delivered items cross a state line, and São Paulo holds 1,849 of 3,095 sellers but only 40,302 of 96,096 customer people, while Rio de Janeiro has 12.9% of the people and just 5.5% of the sellers.

Median purchase-to-door time on 96,470 delivered orders is 10.2 days, and the gap between the bands sits in transit rather than handling. Median freight per kilogram is R$22.22 overall and is not higher in every longer band. On time by calendar date is 93.2%, 89,936 of 96,470, including 89.6% in the longest band, where the median wait is 16.4 days.

## Recommendation and impact

Coverage is the first of the three conversations. Paraná is seller-heavy, with 5.1% of people and 11.3% of sellers, and Alagoas, Tocantins, Amapá and Roraima have customers and no seller at all.

Granted, the gaps between the bands are large. However, the impact is not a money figure, and it is not a forecast. In this extract, the median purchase-to-door time is 11.5 days longer in the 1,000 km or more band than under 50 km, 16.4 against 4.9; median transit is 11.2 days longer, while handling differs by only 0.2 days. Those are differences between medians, neither days saved nor reais saved.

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
├── 04-src/              01-analyze_logistics.py, 02-construct_logistics.py, 03-build_dashboard.py, 04-dashboard-assets/, 05-make_charts.py
└── 05-sql/              01-kpi_definitions.sql, 02-kpi_analyze.sql, 03-kpi_construct.sql
```

## How to reproduce

1. Download the raw data into `03-data/01-raw/`, following `03-data/README.md`.
2. From `05-logistics-dashboard/`, run `python3 04-src/01-analyze_logistics.py` and then `python3 04-src/02-construct_logistics.py`, which also rebuilds the dashboard, and then `python3 04-src/05-make_charts.py` for the weekly and band charts. The KPI definitions are the SQL in `05-sql/`.
3. From the repository root, run `python3 01-visualizations/06-sync_visualizations.py` to refresh the gallery mirror and the GitHub Pages copy.
4. Processed outputs land in `03-data/02-processed/`, charts and the dashboard in `02-visualizations/`, and the write-ups in `01-reports/`.
