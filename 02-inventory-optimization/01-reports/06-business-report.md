# Business report: inventory policy for food at Walmart store CA_3

This report follows the work from the original question to the recommendation. The two-minute decision is in the [executive summary](05-executive-summary.md), and the planner page is [Execute](04-execute.md). Nothing here recomputes a safety stock, and nothing here should be read as a dollar saving.

## Situation

Replenishment at CA_3 orders food in **units**, item by item, and project 01 had already produced a daily unit forecast for 1,437 items. A forecast, however, says neither when to buy nor how many extra units to keep so that an ordinary miss does not empty the shelf. Answering those two questions is what this project does.

The original question asked which reorder point and safety stock, for our top products, would minimize holding costs while keeping stockouts under 5%. Before computing anything, the [plan](01-plan.md) tightened two words in that sentence: what I minimize is **units held**, not dollars, and the stockout cap is a **unit fill rate**, units short over units demanded, strictly under 5%. The reason is simple: the M5 files record no unit cost, holding cost rate or order cost, and `sell_price` records what the shopper paid, not what the unit cost the retailer.

## Approach

The work follows PACE, and the ten planning decisions were never reopened once set. **Plan** defined the reorder point, the safety stock and the 5% cap, and fixed the order quantity at 7 days of the LightGBM forecast in units, with a fixed 7-day lead time, continuous review, lost sales and the forecast used exactly as published. **Analyze** cut the classes and measured forecast error without sizing any buffer ([Analyze](02-analyze.md), code in `04-src/01-analyze_inventory.py`). **Construct** searched for a whole-number safety stock for each class A item and scored every candidate with a simulation ([Construct](03-construct.md), code in `04-src/02-construct_policy.py`). **Execute**, that is, the short pages, the dashboard and this report, says what a planner should load without changing the numbers.

## Data

No new download was needed. The demand file is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, with columns `item_id`, `day`, `actual`, `baseline` and `lgbm`, and its grid is complete.

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |

The planning forecast is `lgbm`, and `actual` only scores the policy; it is not the demand a buyer expected on 2016-04-24. Unit cost, holding cost rate, order cost, lead time, on-hand inventory, receipts and supplier history are all absent from the files.

## What 'top products' means

I rank items by actual holdout units, and class A is every item up to the volume at which cumulative units reach 80%, including the whole tie at that volume, rather than a set defined by retail value or by a headcount picked in advance.

| Class | Items | Share of items | Holdout units | Share of units |
|---|---:|---:|---:|---:|
| A | 558 | 38.8% | 88,230 | 80.3% |
| B | 472 | 32.8% | 16,486 | 15.0% |
| C | 407 | 28.3% | 5,154 | 4.7% |
| All | 1,437 | 100% | 109,870 | 100% |

![Share of items vs share of units by class](../02-visualizations/05-items_vs_units_by_class.png)

Class A therefore runs to **558** items for about 80% of units, hardly a short list, and even after the ten busiest items the cumulative share is still under 13%. Volume is spread thinly across many products, and the policy below covers those 558 items and nothing else.

## The forecast the policy used

Daily error is `lgbm` minus `actual`. Across the whole file the forecast runs high, by about **2,825** units (2.6%), with a WAPE of **64.9%** against **77.7%** for the seasonal naive.

Class A, however, points the other way: about **5,021** units, or **5.7%**, low over **15,624** item-days, with a WAPE of about **51.4%**. The file-level high bias thus does not describe the items for which a reorder point is actually written. The decision nonetheless stands, and Construct never subtracted that gap from `lgbm`.

![Forecast bias by class](../02-visualizations/06-bias_by_class.png)

## How the quantities were built

The lead time is **7 days**, one number and an assumption. An order placed on day t is available at the start of day t+7, so it cannot serve the day on which it was placed, and the inventory position is on-hand plus on-order, with lost sales never pushing it lower.

For each item, expected lead time demand is the mean of its 28 forecast values times 7, and the order quantity is the smallest whole number of units at least equal to that mean week, and at least 1. The search never touches it.

Safety stock, on the other hand, is a whole number chosen item by item. I simulated the candidate from a normal-loss formula and then rejected it as the policy: on **186** items it missed the cap, on **314** the search settled lower, and on **58** the two agree. The candidate safety stocks add up to **3,012**, those actually used to **4,079**. The reason is structural. The cap is a simulated unit shortfall rather than a normal quantile, class A `lgbm` runs low, unmet demand is lost and a typical item completes only a handful of cycles; the formula assumes none of that.

The search tries safety stock 0, 1, 2 and onward and keeps the feasible integer with the lowest average end-of-day on-hand, and on all 558 items that turned out to be the smallest feasible integer.

There is no on-hand history, so on the morning of 2016-04-25 on-hand is set to the reorder point and on-order to zero, which means every class A item orders that morning. The first receipt arrives on **2016-05-02**, so the first week is covered by the opening balance alone, an assumption to which I return under Risks.

I did not run Excel Solver, because no Solver binary was available, and I did not invent a Solver answer. The integers come from the Python enumeration and are written into `01-reports/07-construct-solver.xlsx`, so that the workbook shows the same policy as the CSV.

## Results

The class A totals come from `03-data/02-processed/07-policy_summary.csv`.

| Class A | Value |
|---|---:|
| Items | 558 |
| Units demanded | 88,230 |
| Units short | 2,681.6 |
| Unit shortfall | 3.04% |
| Total average on-hand | 14,461.1 |
| Total safety stock | 4,079 |
| Total cycle stock (order quantity / 2) | 10,541.5 |
| Textbook units held | 14,620.5 |
| Items missing the cap | 0 |
| Items with safety stock 0 | 193 |

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

The shortfall is about 3.0% of units demanded, so about 97.0% of units were sold. The average on-hand I minimized and the textbook expression are close on this window but not identical, because the search relied on the simulation throughout.

The same policy, however, does not deliver 95% cycle service. Of **15,624** item-days, **722** had a shortfall, a day-level rate of about **4.6%** that was never the constraint; of **2,819** cycles, **601** had a stockout, about **21%**, leaving about **79%** without one. The median item has only **4** cycles. The plan warned against swapping these scores, and this window is exactly the case it had in mind.

Nor does the buffer follow volume, as five busy items from `06-policy.csv` show.

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

`FOODS_3_586` is the second busiest item and needs no safety stock, whereas `FOODS_3_681` ranks fifth and carries **193**, the most in the file. Its forecast added up to about 919 units against 1,253 actual, and 193 is merely the smallest integer that brings it under the cap; it is neither a debiased mean nor a reward for size.

The item closest to the cap is `FOODS_2_266`, at a shortfall of about 4.99%, with a safety stock of 5, an order quantity of 13 and a reorder point of about 17.95 on 61 units demanded. The median item shortfall is about **3.81%**, rising to about **4.31%** among items with a positive safety stock; since the search stops at the first integer that clears 5%, many rows sit close to the line. On `FOODS_3_090`, for example, a safety stock of 37 gives about 5.01% and fails, while 38 passes.

## Risks

**Opening inventory.** The shelf starts at the reorder point rather than from a physical count, and a different opening balance, which I did not test, would change both the shortfall and the average on-hand. On `FOODS_3_090`, the first seven days of actual sales add up to **904**, which the opening balance does not cover, so the item stocks out before the first receipt even with 38 units of safety stock.

**One window, one store, one category.** The test covers 28 days in late April and May 2016, so it proves nothing about a holiday quarter, another California store, or hobbies and household, and classes B and C receive no policy here.

**An assumed lead time.** It is fixed at seven days without variability, because the files hold no supplier lead time. Moving it would move the reorder point, and I did not run alternative lead times to show by how much.

**The wrong headline.** About 21% of cycles had a stockout, so quoting 95% availability on the strength of the unit result would misstate the file. What cleared the cap is the unit shortfall of about 3.0%.

**A low class A forecast.** A buyer who adds the class A gap back into `lgbm` and also loads these safety stocks would buffer the same miss twice. On the other hand, a buyer who trims the large buffers because the file-level forecast runs high would be reading the wrong sign, since on class A the sign is negative.

**No dollars.** Units held are not a saving, and I did not simulate a holding cost rate to turn them into one.

## Recommendation

Load the reorder point and safety stock for each of the 558 class A items from `03-data/02-processed/06-policy.csv`, order seven days of each item's mean LightGBM forecast every time, and neither manage by cycle service, debias the forecast nor claim a dollar saving. Before any of this reaches a real store, the assumed lead time should give way to real supplier lead times, and the search should be rerun.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) on GitHub Pages looks up any class A item, and every chart for this project is in [02-visualizations](../02-visualizations/README.md).
