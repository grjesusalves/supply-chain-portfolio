# 02. Inventory optimization: reorder point and safety stock (Walmart M5, CA_3 food)

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/)

I took the project 01 LightGBM forecast for food at Walmart store CA_3 and asked which reorder point and safety stock keep unfilled demand under 5% for the items that matter most, while holding as few units as possible. Everything stays in units, because the data has no supplier costs, so I don't claim any dollar savings.

![Unfilled share by class A item](02-visualizations/07-unfilled_share_by_item.png)

## Start here

The files are numbered in the order I would read them, so the decision comes first and the derivation after it, for anyone who wants to test the decision instead of taking it on trust.

1. This README, which gives the question, the result and the limits.
2. The [executive summary](01-reports/05-executive-summary.md), one page with the decision and the numbers behind it.
3. The [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/), where you can search any class A item and sort the whole policy table.
4. [03-data/README.md](03-data/README.md), which describes the one input file and, just as importantly, what it doesn't contain.
5. [01-reports/01-plan.md](01-reports/01-plan.md), where I fixed the rules before any numbers existed: class A, the 5% unit cap, the 7 day lead time and the reason the work stays in units.
6. [01-reports/02-analyze.md](01-reports/02-analyze.md), the ABC split and the size of the forecast misses, with the charts inline.
7. [01-reports/03-construct.md](01-reports/03-construct.md), the safety stock search and its results.
8. [01-reports/07-construct-solver.xlsx](01-reports/07-construct-solver.xlsx), where one item (FOODS_3_090) is traced by hand in Excel.
9. [01-reports/04-execute.md](01-reports/04-execute.md) and the [business report](01-reports/06-business-report.md), which carry the recommendation and the manager's version of it.
10. [02-visualizations/](02-visualizations/README.md), every chart in one place.
11. The code in [04-src/](04-src/), numbered in the order it runs.

If you want one item's numbers, [03-data/02-processed/06-policy.csv](03-data/02-processed/06-policy.csv) has the reorder point and safety stock for every class A item.

## Executive summary

**Business question.** For the top food items at CA_3, which reorder point and safety stock keep unfilled demand under 5% while holding as few units as possible?

**Result.** Class A is only 558 of the 1,437 food items, but it covers about 80% of the 109,870 units sold from 2016-04-25 to 2016-05-22. Replayed against those 28 days of real sales, the policy leaves about 2,682 of 88,230 class A units unfilled, which is an unfilled share of about 3.0%, or a unit fill rate of about 97%. Every item stays under the cap, and even the tightest one, FOODS_2_266, sits at about 4.99%. Average on-hand comes to about 14,461 units, 4,079 of which are safety stock, and 193 items need no safety stock at all.

![Share of items vs share of units by class](02-visualizations/05-items_vs_units_by_class.png)

**Recommendation.** Set each class A item's reorder point and safety stock from [06-policy.csv](03-data/02-processed/06-policy.csv), order one week of that item's forecast each time and use the forecast exactly as published. The number to track is the unfilled share of units, not cycle service.

**What it doesn't cover.** Class B and C items, other stores, dollar costs or savings and real lead times are all outside what this project can support.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) fixed every rule before any result existed, so no result could bend it. Class A comes from an ABC split on actual holdout units, taking the items that together reach 80% of units, including the whole tie at the cutoff. The cap is on units, so units short over units demanded has to stay under 5% for every class A item, and cycle service and stockout days are reported next to it without being the target. The lead time is a fixed 7 days, which is a labeled assumption because the data records none. The order quantity is one week of the item's average daily forecast rounded up to a whole unit, which is a simple rule and not an economic order quantity, and the forecast is LightGBM exactly as published, so it isn't corrected on the same 28 days that score the policy. In the replay, on-hand plus on-order is checked every day, unmet demand is a lost sale and safety stock is the only thing the search can move.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) found that the forecast runs about 2.6% high overall but about 5.7% low on class A, a shortfall of about 5,021 units, and the overall number only hides that because class C is overforecast by more than it actually sold. Daily misses on class A average about 2.9 units and range from about 82 under to about 60 over.

![Forecast bias by class](02-visualizations/06-bias_by_class.png)

**Construct** ([03-construct.md](01-reports/03-construct.md)) starts each item's safety stock at zero and raises it one unit at a time, replaying the 28 days at each step and keeping the smallest amount that holds the item under 5% unfilled. The reorder point is then one week of forecast plus that safety stock. Since the data has no inventory history, the replay starts on April 25 with on-hand at the reorder point.

**Execute** ([04-execute.md](01-reports/04-execute.md), the [executive summary](01-reports/05-executive-summary.md) and the [business report](01-reports/06-business-report.md)) turns the policy into something a planner can load, and the [dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) lets you look up any item.

## Key findings

The fill target was met with room to spare, because only about 3.0% of class A units went unfilled against a 5% cap and no item went over. Safety stock follows forecast error rather than sales volume, so the best seller, FOODS_3_090, needs 38 units while the second best, FOODS_3_586, needs none, and FOODS_3_681, fifth by volume, needs 193, the most in the class, because its forecast called for about 919 units and it sold 1,253.

![Safety stock against volume and against the forecast miss](02-visualizations/08-safety_stock_vs_forecast_miss.png)

The textbook formula would have failed. Daily error spread times the square root of 7 gives 3,012 units of safety stock, but under that rule 186 items still go over 5% while 314 others get more than they need, whereas testing each item directly takes 4,079 units and passes every one. Fill rate and cycle service also tell different stories, since about 21% of order cycles had at least one stockout, which means cycle service is about 79% and not 95%. Most of those misses were small, which is why the unit fill rate still holds at about 97%.

## Recommendation and impact

Set the reorder point and safety stock for each of the 558 class A items from [06-policy.csv](03-data/02-processed/06-policy.csv) and order one week of the item's forecast each time. The forecast shouldn't be corrected upward on the same period used to test the policy, and the shelf should be judged by the share of units unfilled rather than by cycle service. Every class A item meets the cap while holding about 14,461 units on average, 4,079 of them safety stock, and I don't claim savings because the data has no supplier costs and there are no "before" reorder points to compare against. That said, before any of this reaches a real store, the 7 day lead time has to be replaced with real supplier lead times and the search rerun.

## Limitations

The lead time is an assumed 7 days with no variability, and the opening stock on April 25 is assumed too, so a different starting balance would change both the unfilled units and the units held. The policy is tested on a single 28 day window in which a typical item only completes about four order cycles. Excel Solver wasn't run either, because the workbook reproduces the Python result for FOODS_3_090 while the search itself was done in Python.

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
3. Tables land in `03-data/02-processed/`, charts and the dashboard in `02-visualizations/` and the workbook in `01-reports/`. To refresh the copies in the root `01-visualizations/` folder and on GitHub Pages, run `python 01-visualizations/06-sync_visualizations.py` from the repo root.

## Takeaway

The policy works on the window it was tested on, and it works for a reason that is easy to miss, which is that it sizes safety stock to each item's forecast error instead of its volume. One window, one assumed lead time and one assumed opening balance are a starting point and not a verdict, though, so the next step is to rerun the same search with real supplier lead times before trusting it with a real shelf.
