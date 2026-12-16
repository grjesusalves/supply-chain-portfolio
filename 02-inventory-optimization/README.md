# 02. Inventory optimization: reorder point and safety stock (Walmart M5, CA_3 food)

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/)

Of the 1,437 food items at Walmart store CA_3, 558 sold about 80% of the units over four weeks in 2016, and for those 558 I asked which reorder point and safety stock keep unfilled demand under 5% while holding as few units as possible. The demand comes from the project 01 LightGBM forecast. Everything stays in units, because the data records no supplier cost; no dollar saving is claimed.

![Unfilled share by class A item](02-visualizations/07-unfilled_share_by_item.png)

## Start here

The files are numbered in reading order, so that the decision comes first and the derivation after it, for anyone who prefers to test the decision rather than take it on trust.

1. This README, which gives the question, the result and the limits.
2. The [executive summary](01-reports/05-executive-summary.md), one page with the decision and the numbers behind it.
3. The [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/), which searches any class A item and sorts the whole policy table.
4. [03-data/README.md](03-data/README.md), which describes the one input file and, just as importantly, what it lacks.
5. [01-reports/01-plan.md](01-reports/01-plan.md), where the rules were fixed before any number existed.
6. [01-reports/02-analyze.md](01-reports/02-analyze.md), the ABC split and the size of the forecast misses.
7. [01-reports/03-construct.md](01-reports/03-construct.md), the safety stock search and its results.
8. [01-reports/07-construct-solver.xlsx](01-reports/07-construct-solver.xlsx), where one item, FOODS_3_090, is traced in Excel.
9. [01-reports/04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md), which carry the recommendation and the manager's version of it.
10. [02-visualizations/](02-visualizations/README.md), every chart in one place.
11. The code in [04-src/](04-src/), numbered in the order it runs.

For one item's numbers, [03-data/02-processed/06-policy.csv](03-data/02-processed/06-policy.csv) holds the reorder point and safety stock of every class A item.

## Executive summary

**Business question.** For the top food items at CA_3, which reorder point and safety stock keep unfilled demand under 5% while holding as few units as possible?

**Result.** Class A is only 558 of the 1,437 food items, yet it covers about 80% of the 109,870 units sold from 2016-04-25 to 2016-05-22. Replayed against those 28 days of real sales, the policy leaves about 2,682 of 88,230 class A units unfilled, an unfilled share of about 3.0%. Every item stays under the cap, and even the tightest, FOODS_2_266, sits at about 4.99%. Average on-hand comes to about 14,461 units, 4,079 of which are safety stock, and 193 items need no safety stock at all.

![Share of items vs share of units by class](02-visualizations/05-items_vs_units_by_class.png)

**Recommendation.** Set each class A item's reorder point and safety stock from [06-policy.csv](03-data/02-processed/06-policy.csv), order one week of that item's forecast each time, and use the forecast exactly as published. The number to track is the unfilled share of units, not cycle service.

**What it does not cover.** Classes B and C, other stores, dollar costs and real lead times all lie outside what this project can support.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) fixed every rule before any result existed, so that no result could bend it. Class A comes from an ABC split on actual holdout units, taking the items that together reach 80% of units. The cap is on units: units short over units demanded must stay under 5% for every class A item. The lead time is an assumed 7 days, because the data records none, and the order quantity is one week of the item's average daily forecast rounded up to a whole unit, a simple rule rather than an economic order quantity.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) found that the forecast runs about 2.6% high overall but about 5.7% low on class A, a gap of about 5,021 units, which the overall figure conceals only because class C is overforecast by more than it actually sold. Daily misses on class A average about 2.9 units and range from about 82 under to about 60 over.

![Forecast bias by class](02-visualizations/06-bias_by_class.png)

**Construct** ([03-construct.md](01-reports/03-construct.md)) starts each item's safety stock at zero and raises it one unit at a time, replaying the 28 days at each step and keeping the smallest amount that holds the item under 5% unfilled. The reorder point is then one week of forecast plus that safety stock.

**Execute** ([04-execute.md](01-reports/04-execute.md), the [executive summary](01-reports/05-executive-summary.md) and the [business report](01-reports/06-business-report.md)) turns the policy into something a planner can load, and the [dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) looks up any item.

## Key findings

The fill target was met with room to spare: only about 3.0% of class A units went unfilled against a 5% cap, and no item went over. Safety stock, moreover, follows forecast error rather than sales volume. The best seller, FOODS_3_090, needs 38 units; the second best, FOODS_3_586, needs none; and FOODS_3_681, fifth by volume, needs 193, the most in the class, because its forecast called for about 919 units and it sold 1,253.

![Safety stock against volume and against the forecast miss](02-visualizations/08-safety_stock_vs_forecast_miss.png)

The textbook formula would have failed. Daily error spread times the square root of 7 gives 3,012 units of safety stock, yet under that rule 186 items still exceed 5% while 314 others receive more than they need; testing each item directly takes 4,079 units and passes every one. Fill rate and cycle service, moreover, tell different stories: about 21% of order cycles had at least one stockout, so cycle service is about 79%, not 95%. Most of those misses were small, which is why the unit fill rate still holds at about 97%.

## Recommendation and impact

Set the reorder point and safety stock for each of the 558 class A items from [06-policy.csv](03-data/02-processed/06-policy.csv) and order one week of the item's forecast each time. The forecast should not be corrected on the same period used to test the policy, and the shelf should be judged by the share of units unfilled rather than by cycle service. Every class A item meets the cap while holding about 14,461 units on average; no saving is claimed, because the data has neither supplier costs nor 'before' reorder points to compare against. That said, before any of this reaches a real store, the assumed lead time must give way to real supplier lead times, and the search must be rerun.

## Limitations

The lead time is an assumed 7 days without variability, and the opening stock on April 25 is assumed as well, so a different starting balance would change both the unfilled units and the units held. The policy is tested on a single 28-day window in which a typical item completes only about four order cycles. Excel Solver was not run; the workbook reproduces the Python result for FOODS_3_090, while the search itself was done in Python.

## Tools

Python with pandas, NumPy and matplotlib, plus one Excel workbook. The dashboard is a single static HTML file built by a script and published on [GitHub Pages](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/).

## Folder layout

```
02-inventory-optimization/
├── README.md
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report, Excel workbook
├── 02-visualizations/   dashboard HTML and every PNG chart, with a README gallery
├── 03-data/
│   ├── README.md        the one input file and what it lacks
│   └── 02-processed/    small output tables, numbered in the order the scripts write them
└── 04-src/              01-analyze_inventory.py, 02-construct_policy.py, 03-make_charts.py, 04-build_dashboard.py
```

## How to reproduce

1. Nothing needs downloading, because the only input is the committed project 01 file `../01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, described in `03-data/README.md`.
2. Run `04-src/01-analyze_inventory.py`, then `04-src/02-construct_policy.py`, then `04-src/03-make_charts.py` and `04-src/04-build_dashboard.py`.
3. Tables land in `03-data/02-processed/`, charts and the dashboard in `02-visualizations/`, and the workbook in `01-reports/`. To refresh the copies in the root `01-visualizations/` folder and on GitHub Pages, run `python 01-visualizations/06-sync_visualizations.py` from the repo root.

## Takeaway

The policy works on the window on which it was tested, and it works for a reason that is easy to miss: it sizes safety stock to each item's forecast error, not to its volume. One window, one assumed lead time and one assumed opening balance are, however, a starting point rather than a verdict. Real supplier lead times must come before a real shelf.
