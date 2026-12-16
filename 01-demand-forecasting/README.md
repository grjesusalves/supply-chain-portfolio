# 01. Demand forecasting: Walmart M5

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/)

Walmart store CA_3 sold 109,870 food units across 1,437 items in the last 28 days of the M5 file. I forecast those days item by item and asked whether a LightGBM model beats the plainest believable alternative, copying the same weekday from four weeks earlier. It does on error; it does not on bias, and the honest answer has to carry both halves.

![CA_3 FOODS daily actual vs both forecasts](02-visualizations/06-ca3_foods_forecast_vs_actual.png)

## Start here

The files are numbered in the order I would read them, which is also the order in which the work was done: the story first, the evidence for each stage next, the code last.

1. This README, which states the question and the result.
2. The [executive summary](01-reports/05-executive-summary.md), one page for a manager.
3. [01-reports/01-plan.md](01-reports/01-plan.md), which argues for food at CA_3, the 28-day test and the choice of measures.
4. [01-reports/02-analyze.md](01-reports/02-analyze.md), the descriptive checks, with the weekday, trend, SNAP and volume charts inline.
5. [01-reports/03-construct.md](01-reports/03-construct.md), the model and the holdout scores.
6. [01-reports/04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md), which carry the recommendation.
7. [01-reports/07-ca3_foods_one_item_forecast.xlsx](01-reports/07-ca3_foods_one_item_forecast.xlsx), where one item (FOODS_3_090) is worked by hand in Excel.
8. [02-visualizations/](02-visualizations/README.md), every chart in one place, together with the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/).
9. [03-data/README.md](03-data/README.md), where the data came from and where the downloads go.
10. [04-src/01-analyze_ca.py](04-src/01-analyze_ca.py), [04-src/02-construct_forecast.py](04-src/02-construct_forecast.py) and [04-src/03-make_charts.py](04-src/03-make_charts.py), the code itself, commented to be read beside the reports.

The files in [03-data/02-processed/](03-data/02-processed/) are small tables written by the analyze and construct steps; they are worth opening only when a report points to one.

## Executive summary

**Business question.** How many food units will Walmart store CA_3 sell, item by item, over the next 28 days, and does LightGBM beat the plain alternative of copying the same weekday from four weeks earlier?

**Result.** The holdout runs from 2016-04-25 to 2016-05-22 and covers 1,437 FOODS series, 40,236 item-days and 109,870 actual units. On it, LightGBM's WAPE is **64.9%** against **77.7%** for the lag-28 seasonal naive, and MAPE on days with sales agrees, 56.3% against 87.8%. The victory is not clean, however. Both forecasts run high, LightGBM by 2.6% and lag 28 by 1.1%, and a high forecast turns into extra inventory, not fewer stockouts. LightGBM wins on WAPE and MAPE; it loses on bias.

![Headline scores, lag-28 vs LightGBM](02-visualizations/08-headline_scores.png)

**Recommendation.** Use LightGBM for CA_3 food replenishment planning and keep the lag-28 forecast as its benchmark. I claim no dollar savings, because no dollar figure was ever calculated.

**Scope.** Other stores, HOUSEHOLD, HOBBIES and inventory policy, which is project 02, lie outside this result. Nor does the aggregate win hold on every item: on FOODS_3_090, with 250,502 training units and 3,357 holdout units, the baseline's WAPE of 19.7% beats LightGBM's 21.3%.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) fits no model; it fixes the decisions every later stage must live with. I limited the scope to California's four stores, CA_1 to CA_4, because M5's three states and ten stores exceed what is needed to see store differences, whereas four stores still run on a laptop. The horizon is M5's official 28 days, the target is daily unit sales rather than dollars, and the forecast is made at item-store-day and summed to category-store-week for the executive view. The holdout is the last 28 days of `sales_train_evaluation`, with everything before it used for training. The baseline is a seasonal naive that copies the same weekday four weeks earlier, given that retail demand repeats weekly and a forecast made 28 days ahead cannot use actuals inside its own horizon. The stronger model is LightGBM on lag, calendar, price and SNAP features, with Prophet only as a category-level check. MAPE counts only days with sales and sits beside WAPE and bias, because MAPE explodes on zero days.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) is descriptive only. The data holds 12,196 item-store series, 3,049 items per store, from 2011-01-29 to 2016-05-22 with no missing cells, yet about **66%** of the cells are zeros. Sunday averages about 18,507 units a day across California and Wednesday about 12,947, and the statewide total correlates about 0.84 with itself at both 7 and 28 days, so lag 28 preserves the weekly pattern. SNAP days lift food by about 10% and household and hobbies by only 3 to 4%. CA_3 accounts for about 39% of California units and FOODS for about 67%; the first build is therefore food at CA_3, with 1,437 series and 7,625,660 units.

![Average California units by weekday](02-visualizations/02-ca_weekday_seasonality.png)

**Construct** ([03-construct.md](01-reports/03-construct.md)) fits the lag-28 baseline and one pooled LightGBM model on FOODS at CA_3, using lags of 28, 35 and 42 days, rolling means that end at lag 28, weekday, month, `snap_CA`, an event flag and the week's price. No lag shorter than 28 days is used, since those days would not yet exist at forecast time. LightGBM beats the baseline on WAPE and MAPE and wins WAPE on every weekday; it runs higher on bias, and on FOODS_3_090 the baseline wins.

![WAPE by weekday](02-visualizations/09-wape_by_weekday.png)

**Execute** ([04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md)) refits nothing. It recommends LightGBM for CA_3 food planning, keeps lag 28 as the benchmark and makes no dollar claim, while the [dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the daily totals with a hover readout and a sortable table.

## Key findings

On FOODS at CA_3, over the 2016-04-25 to 2016-05-22 holdout, LightGBM posts a WAPE of **64.9%** against **77.7%** for lag 28; MAPE on days with sales falls from 87.8% to 56.3%, and absolute error from 85,369 units to about 71,314 on 109,870 actual units. Both forecasts run high, LightGBM by 2.6% and lag 28 by 1.1%, which points toward extra inventory rather than stockout risk. Given that about 66% of California item-days are zeros, MAPE cannot be the headline; WAPE is. And the exception matters: on FOODS_3_090, the baseline's 19.7% WAPE beats LightGBM's 21.3%.

![Share of zero-sale item-days by category and store](02-visualizations/10-zero_share_by_category_and_store.png)

## Recommendation and impact

Use LightGBM for CA_3 food replenishment planning and keep the lag-28 forecast as the standing benchmark. It would be wrong to say the model wins on every item, and equally wrong to claim dollar savings that were never measured. The gain I can demonstrate is in units, a smaller absolute error; its price is a larger positive bias. Turning that trade-off into safety stock is precisely what project 02 does.

## Tools

Python with pandas, LightGBM and matplotlib, plus one Excel workbook. The dashboard is a single static HTML file published on [GitHub Pages](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/).

## Folder layout

```
01-demand-forecasting/
├── README.md
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report, Excel workbook
├── 02-visualizations/   dashboard HTML and every PNG chart, with a README gallery
├── 03-data/
│   ├── README.md        source, license, download date and file list
│   ├── 01-raw/          M5 downloads (git-ignored)
│   └── 02-processed/    small output tables, numbered in the order the scripts write them
└── 04-src/              01-analyze_ca.py, 02-construct_forecast.py, 03-make_charts.py
```

## How to reproduce

1. Download the raw data into `03-data/01-raw/`, following `03-data/README.md`.
2. Run `04-src/01-analyze_ca.py`, then `04-src/02-construct_forecast.py`, then `04-src/03-make_charts.py`. Everything is Python in `04-src/`; this project has no notebooks and no SQL.
3. Tables land in `03-data/02-processed/`, charts in `02-visualizations/` and write-ups in `01-reports/`. To refresh the copies in the root `01-visualizations/` folder and on GitHub Pages, run `python 01-visualizations/06-sync_visualizations.py` from the repo root.

## Takeaway

Cutting WAPE from 77.7% to 64.9% means something in a state where about 66% of item-days sell nothing. It is not, however, a licence to stop checking. The model must earn its place against the lag-28 benchmark at every refresh, and its high bias must be priced into inventory policy rather than ignored.
