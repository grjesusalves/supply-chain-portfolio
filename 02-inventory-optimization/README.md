# Inventory Optimization — Reorder Point and Safety Stock (Walmart M5, CA_3 Food)

## Start here

Read the files in the order below. The short versions come first, because the decision matters more than its derivation; the detail follows for anyone who wants to test that decision rather than take it on trust.

1. This README, which sets out the question, the result and the limits.
2. [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md), which states the decision and the numbers that support it.
3. [02-visualizations/01-class_a_policy_dashboard.html](02-visualizations/01-class_a_policy_dashboard.html), the one-page dashboard; download it and open it in a browser.
4. [03-data/README.md](03-data/README.md), which describes the one input file, the Project 1 forecast, and — just as importantly — what it does not contain.
5. [01-reports/01-plan.md](01-reports/01-plan.md), which fixes the rules before any numbers exist: class A, the 5% unit cap, the 7-day lead time, and the reason the work stays in units.
6. [01-reports/02-analyze.md](01-reports/02-analyze.md), best read with [ABC cumulative share](02-visualizations/02-abc_cumulative_share.png) and [daily forecast error](02-visualizations/03-daily_forecast_error_hist.png) open.
7. [01-reports/03-construct.md](01-reports/03-construct.md), alongside [class A safety stock](02-visualizations/04-class_a_safety_stock.png).
8. [03-data/02-processed/06-policy.csv](03-data/02-processed/06-policy.csv), where any item's reorder point and safety stock can be looked up.
9. [01-reports/07-construct-solver.xlsx](01-reports/07-construct-solver.xlsx), where a single item (FOODS_3_090) is traced by hand in Excel.
10. [01-reports/04-execute.md](01-reports/04-execute.md) and [01-reports/06-business-report.md](01-reports/06-business-report.md), which carry the final recommendation and the manager's version of it.
11. [04-src/01-analyze_inventory.py](04-src/01-analyze_inventory.py), then [04-src/02-construct_policy.py](04-src/02-construct_policy.py), for readers who want to see the code itself.

## Executive summary

**Business question.** For the top food items at Walmart store CA_3, which reorder point and safety stock keep unfilled demand under 5% while holding as few units as possible? The question builds directly on the Project 1 LightGBM forecast.

**Result.** Class A comprises just 558 of 1,437 food items, yet it accounts for 80.3% of the 109,870 units sold from 2016-04-25 through 2016-05-22. Replayed against those 28 days of real sales, the policy leaves 2,682 of 88,230 class A units unfilled — a 3.0% unfilled share, or equivalently a 97.0% unit fill rate. Every item stays under the 5% cap; even the tightest, FOODS_2_266, sits at 4.99%. Average on-hand comes to about 14,461 units, of which 4,079 are safety stock. Moreover, 193 items need no safety stock at all.

**Recommendation.** Set each class A item's reorder point and safety stock from [06-policy.csv](03-data/02-processed/06-policy.csv), order one week of that item's forecast each time, and use the forecast exactly as published. The metric to track is the unfilled share of units — not cycle service.

**Not in this result.** Class B and C items, other stores, dollar costs or savings, and real lead times all lie outside what this project can support.

## Reports, charts, and code

| | |
|---|---|
| Plan | [01-reports/01-plan.md](01-reports/01-plan.md) |
| Analyze | [01-reports/02-analyze.md](01-reports/02-analyze.md) |
| Construct | [01-reports/03-construct.md](01-reports/03-construct.md), [01-reports/07-construct-solver.xlsx](01-reports/07-construct-solver.xlsx) |
| Execute | [01-reports/04-execute.md](01-reports/04-execute.md) |
| Executive summary | [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md) |
| Business report | [01-reports/06-business-report.md](01-reports/06-business-report.md) |
| Charts | [02-abc_cumulative_share.png](02-visualizations/02-abc_cumulative_share.png), [03-daily_forecast_error_hist.png](02-visualizations/03-daily_forecast_error_hist.png), [04-class_a_safety_stock.png](02-visualizations/04-class_a_safety_stock.png) |
| Dashboard | [02-visualizations/01-class_a_policy_dashboard.html](02-visualizations/01-class_a_policy_dashboard.html) (open the file; GitHub will show the source) and [02-visualizations/TABLEAU.md](02-visualizations/TABLEAU.md) |
| Code | [04-src/01-analyze_inventory.py](04-src/01-analyze_inventory.py), [04-src/02-construct_policy.py](04-src/02-construct_policy.py) |

![Class A safety stock by item](02-visualizations/04-class_a_safety_stock.png)

The dashboard is a static HTML page, which means it opens without any login. Publishing to Tableau Public remains a manual step, and it begins by importing `02-visualizations/08-class_a_policy.csv`. Note that in that file `fill_rate` denotes the unfilled share, not the filled share — an easy inversion to make, and a costly one. Nothing has yet been published to Tableau Public.

## Data
The input is documented in [`03-data/README.md`](03-data/README.md). It consists of a single file, the committed Project 1 forecast; no raw data is downloaded.

## Approach (PACE: Plan, Analyze, Construct, Execute)
- **Plan:** [01-reports/01-plan.md](01-reports/01-plan.md). Every decision below was made before any result existed, so that no result could bend it.
  - **Which items:** ABC classification on actual holdout units. Class A comprises the items that together reach 80% of units, including the whole tie at the cutoff.
  - **The cap:** a unit fill rate. Units short divided by units demanded must fall under 5% for every class A item. Cycle service and stockout days are reported alongside it, but neither serves as the target.
  - **Lead time:** a fixed 7 days. Given that the data record no lead time, this is a labeled assumption rather than a finding.
  - **Units, not dollars:** the data contain no unit cost, holding rate or order cost, and shelf price is not supplier cost, which means no dollar figures are claimed.
  - **Order quantity:** one week of the item's average daily forecast, rounded up to a whole unit — deliberately not an EOQ.
  - **Forecast:** LightGBM exactly as published, not corrected on the same 28 days that are used to score the policy.
  - **Replay rules:** on-hand plus on-order is checked every day, unmet demand becomes a lost sale, and safety stock is the only lever the search may move.
- **Analyze:** [01-reports/02-analyze.md](01-reports/02-analyze.md). Overall, the forecast runs 2.6% high. On class A, however, it runs 5.7% low, a shortfall of 5,021 units, and the overall average conceals that gap only because class C is over-forecast by more than it actually sold. Daily misses on class A average 2.9 units and range from about 82 under to about 60 over.
- **Construct:** [01-reports/03-construct.md](01-reports/03-construct.md). For each item, safety stock starts at zero and rises one unit at a time; each step replays the 28 days, and the smallest amount that keeps the item under 5% unfilled is retained. The reorder point is then one week of forecast plus that safety stock. Note that the replay starts on April 25 with on-hand at the reorder point, given that the data carry no inventory history.
- **Execute:** [01-reports/04-execute.md](01-reports/04-execute.md), [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md), [01-reports/06-business-report.md](01-reports/06-business-report.md) and the dashboard translate the policy into something a planner can load.

## Key Findings
- **The fill target was met with room to spare.** Only 3.0% of class A units went unfilled against a 5% cap, and not a single item went over.
- **Safety stock follows forecast error, not sales volume.** The best seller, FOODS_3_090, needs 38 units, whereas the second-best seller, FOODS_3_586, needs none. FOODS_3_681, fifth by volume, needs 193 — the most in the class — because its forecast called for 919 units and it sold 1,253.
- **The textbook formula would have failed.** Daily error spread multiplied by the square root of 7 yields 3,012 units of safety stock; yet under that rule 186 items still exceed 5%, while 314 others receive more than they need. Testing each item directly takes 4,079 units and passes every one.
- **Fill rate and cycle service tell different stories.** About 21% of order cycles had at least one stockout, which means cycle service is about 79%, not 95%. Most of those misses were small, which is why the unit fill rate still holds at 97%.

## Recommendation
Set the reorder point and safety stock for each of the 558 class A items from [06-policy.csv](03-data/02-processed/06-policy.csv), and order one week of the item's forecast each time. The forecast should not be corrected upward on the same period used to test the policy, and the shelf should be judged by the share of units unfilled rather than by cycle service. Before any of this reaches a real store, however, the 7-day lead time must be replaced with actual supplier lead times and the search rerun.

## Impact
Every class A item meets the 5% unfilled-unit cap while holding about 14,461 units on average, 4,079 of them safety stock. No dollar savings are claimed, and for good reason: the data contain no supplier costs, and there are no "before" reorder points against which to compare.

## Limitations
- Lead time is an assumed 7 days, with no variability whatsoever.
- The opening stock on April 25 is assumed, and a different starting balance would change both the unfilled units and the units held.
- The policy is tested on a single 28-day window, in which a typical item completes only about 4 order cycles.
- Excel Solver was not run. The workbook reproduces the Python results for FOODS_3_090, but the search itself was carried out in Python.

## Tools
The work uses Python (pandas, NumPy, Matplotlib) and Excel.

## How to Reproduce
1. No download is needed. The sole input is the committed Project 1 file `../01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, described in `03-data/README.md`.
2. Run `python 04-src/01-analyze_inventory.py`, then `python 04-src/02-construct_policy.py`.
3. Outputs are written to `03-data/02-processed/`, charts to `02-visualizations/`, dashboard files to `02-visualizations/` and write-ups to `01-reports/`.

## Takeaway
The policy works on the window it was tested on, and it works for a reason that is easy to miss: it sizes safety stock to each item's forecast error rather than to its volume. That said, one window, one assumed lead time and one assumed opening balance are a starting point, not a verdict. The measured next step is to rerun the same search with real supplier lead times before trusting it with a real shelf.
