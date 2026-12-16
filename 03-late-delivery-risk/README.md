# 03. Late delivery risk: DataCo

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/)

Of 172,765 DataCo order lines that were a real delivery attempt, 98,977 arrived late, and the question was whether those misses come from the shipping mode, the region or the product category. The answer is the shipping mode, so clearly that a logistic regression and a random forest with a dozen extra fields could not beat a rule that knows only the mode.

![Late rate by shipping mode](02-visualizations/02-late_rate_by_shipping_mode.png)

## Start here

The reports are numbered in the order the work was done, and the list below follows those numbers. A reader in a hurry can open the [executive summary](01-reports/05-executive-summary.md) alone, since it stands on its own.

1. This README, which gives the question and the result.
2. [01-reports/01-plan.md](01-reports/01-plan.md), which defines 'late', fixes the KPI formulas and decides what the model may see.
3. [01-reports/02-analyze.md](01-reports/02-analyze.md), the label checks and the scorecard by mode, region, market and category.
4. [01-reports/03-construct.md](01-reports/03-construct.md), the order-level split, the two baselines, the two models and why they lost.
5. [01-reports/04-execute.md](01-reports/04-execute.md), the decision and what was deliberately left undone.
6. [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md), one page for a manager.
7. [01-reports/06-business-report.md](01-reports/06-business-report.md), the longer version for a fulfillment lead.
8. [02-visualizations/](02-visualizations/README.md), the dashboard (file 01) and every chart in one place, together with the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/), which switches markets and sorts the region and category tables.
9. [03-data/README.md](03-data/README.md), where the data came from and where the download goes.
10. The code in [04-src/](04-src/), numbered in the order it runs, and the KPI queries in [05-sql/01-kpi_late_delivery.sql](05-sql/01-kpi_late_delivery.sql).

The files in [03-data/02-processed/](03-data/02-processed/) are small aggregate tables, worth opening only when a report points to one, such as [40-mode_scorecard.csv](03-data/02-processed/40-mode_scorecard.csv).

## Executive summary

**Business question.** Which orders are likely to be delivered late, and which shipping modes, regions and product categories drive the risk?

**Result.** Of 172,765 non-canceled order lines, 98,977 arrived late, a late rate of about 57.3%. First Class is late on all 26,513 of its lines, because it promises 1 day and takes 2 on every one, while Second Class is late on about 80% of its lines, with a median slip of 2 days. Once the mode is fixed, region and category barely move the rate, and on held-out orders neither model beat the mode rule: the test ROC AUC is about 0.738 for the mode against 0.736 for the logistic regression and 0.735 for the forest.

**Recommendation.** Manage the shipping mode by fixing the First Class promise or the operation behind it, and deploy no classifier.

**What it does not cover.** The file records no cost for a late delivery, so there is no dollar impact, and no operating threshold was picked, because no model earned one.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) splits the question into a scorecard and a watchlist, keeps the published `Late_delivery_risk` flag as the target, drops canceled lines from the denominator and keeps every field known only after shipping out of the model.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) confirms that the flag equals real days greater than scheduled days on every non-canceled line, shows that scheduled days are merely the shipping mode written as a number, and builds the scorecard, in which the mode gap dwarfs every regional, market and category gap.

![Late rate by mode inside each market](02-visualizations/03-late_rate_by_mode_and_market.png)

**Construct** ([03-construct.md](01-reports/03-construct.md)) splits by order, so that no order sits in both sets, and then scores a majority baseline, a shipping mode baseline, a logistic regression and a random forest. Neither model beats the mode, and inside the modes where lateness still varies, both rank at or below a coin flip.

![Test ROC AUC inside each mode](02-visualizations/04-auc_inside_each_mode.png)

**Execute** ([04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md)) turns that into a recommendation for a fulfillment lead, and the [dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/) shows the scorecard in a browser.

## Key findings

First Class fails structurally, not occasionally, in every region and every market. Standard Class, by contrast, has both the most late lines (41,023) and the lowest late rate, about 39.8%. Whatever signal region, category or price carry, the mode has already captured it: the forest places about 93% of its importance on the shipping mode and under 1% on category.

![Forest importance by field](02-visualizations/05-forest_importance_by_field.png)

## Recommendation and impact

Beyond First Class, Second Class is the next mode to manage, and neither model should receive an operating threshold.

## Tools

Python with pandas, scikit-learn and matplotlib, plus SQL for the KPI queries. The dashboard is a single static HTML file built by a script and published on [GitHub Pages](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/).

## Folder layout

```
03-late-delivery-risk/
├── README.md
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report
├── 02-visualizations/   dashboard HTML and every PNG chart, with a README gallery
├── 03-data/
│   ├── README.md        source, license, download date and file list
│   ├── 01-raw/          DataCo download (git-ignored)
│   └── 02-processed/    small aggregate tables, numbered in the order the scripts write them
├── 04-src/              01-analyze_late_delivery.py, 02-construct_late_delivery.py, 03-make_charts.py, 04-build_dashboard.py
└── 05-sql/              01-kpi_late_delivery.sql
```

## How to reproduce

1. Download the raw data into `03-data/01-raw/`, following `03-data/README.md`.
2. From the repo root, run `python 03-late-delivery-risk/04-src/01-analyze_late_delivery.py`, then `02-construct_late_delivery.py`, `03-make_charts.py` and `04-build_dashboard.py` from the same folder. The KPI queries in `05-sql/01-kpi_late_delivery.sql` match the Analyze tables.
3. Tables land in `03-data/02-processed/`, and charts and the dashboard in `02-visualizations/`. To refresh the copies in the root `01-visualizations/` folder and on GitHub Pages, run `python 01-visualizations/06-sync_visualizations.py` from the repo root.
