# Business report: inventory policy for food at Walmart store CA_3

This report follows the work from the original question to the recommendation. The two-minute decision is in the [executive summary](05-executive-summary.md) and the planner page is [04-execute.md](04-execute.md). Nothing here recomputes a safety stock, and nothing here should be read as a dollar saving.

## Situation

Replenishment at CA_3 orders food in **units**, item by item, and Project 1 already produced a daily unit forecast. A forecast doesn't say when to buy, though, or how many extra units to keep so an ordinary miss doesn't empty the shelf, and answering those two questions is what this project does.

The original question asked which reorder point and safety stock, for our top products, would minimize holding costs while keeping stockouts under 5%. Before computing anything, [01-plan.md](01-plan.md) tightened two words in that sentence: what I minimize is **units held**, not dollars, and the stockout cap is a **unit fill rate**, meaning units short over units demanded, strictly under 5%. The reason is simple, which is that the M5 files have no unit cost, holding cost rate or order cost, and `sell_price` records what the shopper paid, not what the unit cost the retailer, so I don't claim any dollar savings.

## Approach

The work follows PACE, and I never reopened the ten planning decisions once they were set. **Plan** defined the reorder point, the safety stock and the 5% cap, and set the order quantity at 7 days of the LightGBM forecast in units instead of a dollar EOQ, with a fixed 7-day lead time, continuous review, lost sales and the forecast used exactly as published. **Analyze** cut the classes and measured forecast error without sizing any buffer ([02-analyze.md](02-analyze.md), code in `04-src/01-analyze_inventory.py`). **Construct** searched for a whole-number safety stock for each class A item and scored every candidate with a simulation ([03-construct.md](03-construct.md), code in `04-src/02-construct_policy.py`). **Execute**, which is the short pages, the dashboard and this report, says what a planner should load without changing the numbers.

## Data

No new download was needed. The demand file is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, with columns `item_id`, `day`, `actual`, `baseline` and `lgbm`, and its grid is complete.

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |

The planning forecast is `lgbm`, and `actual` only scores the policy, it is definitely not the demand a buyer expected on 2016-04-24. Unit cost, holding cost rate, order cost, lead time, on-hand inventory, receipts and supplier history are all missing from the files, and the raw CSVs stay git-ignored.

## What "top products" means

I rank items by actual holdout units, and class A is every item up to the volume where cumulative units reach 80%, including the whole tie at that volume. It isn't defined by retail value or by a headcount picked in advance.

| Class | Items | Share of items | Holdout units | Share of units |
|---|---:|---:|---:|---:|
| A | 558 | 38.8% | 88,230 | 80.3% |
| B | 472 | 32.8% | 16,486 | 15.0% |
| C | 407 | 28.3% | 5,154 | 4.7% |
| All | 1,437 | 100% | 109,870 | 100% |

![Share of items vs share of units by class](../02-visualizations/05-items_vs_units_by_class.png)

So class A runs to **558** items for about 80% of units, which is hardly a short list, and even after the ten busiest items the cumulative share is still under 13%, which means volume is spread thinly across a lot of products. The policy below covers those 558 items and nothing else.

## The forecast the policy used

Daily error is `lgbm` minus `actual`. Across the whole file the forecast runs high, with a bias of about **+2,825** units (+2.6%) and a WAPE of **64.9%** against **77.7%** for the seasonal naive.

Class A points the other way, though, with a bias of about **-5,021** units, about **5.7% low**, over **15,624** item-days and a WAPE of about **51.4%**. So the file-level high bias doesn't describe the items a reorder point is actually written for. The decision still stands, which is not to debias, and Construct never subtracted that gap from `lgbm`.

![Forecast bias by class](../02-visualizations/06-bias_by_class.png)

## How the quantities were built

The lead time is **7 days**, one number and an assumption. An order placed on day t is available at the start of day t+7, so it can't serve the day it was placed, and the inventory position is on hand plus on order, with lost sales never pushing it lower.

For each item, expected lead-time demand is the mean of its 28 `lgbm` values times 7, and the order quantity is the smallest whole number of units that is at least that mean week, and at least 1. It isn't an EOQ and the search never touches it.

Safety stock, on the other hand, is a whole number chosen item by item. I simulated the candidate from a normal-loss formula and then rejected it as the policy: on **186** items it missed the cap, on **314** the search settled lower, and on **58** the two agree. The candidate safety stocks add up to **3,012** while the ones actually used add up to **4,079**. The reason is structural, because the cap is a simulated unit shortfall rather than a normal quantile, class A `lgbm` runs low, unmet demand is lost and a typical item only completes a handful of cycles, and the formula assumes none of that.

The search tries safety stock 0, 1, 2 and so on and keeps the feasible integer with the lowest average end-of-day on-hand, and on all 558 items that turned out to be the smallest feasible integer.

There is no on-hand history, so on the morning of 2016-04-25 on-hand is set to the reorder point and on-order to zero before the review, which means every class A item orders that morning. The first receipt arrives on **2016-05-02**, so the first week is covered by the opening balance alone, which is an important assumption I come back to under Risks.

I didn't run Excel Solver, because no Solver binary was available, and I didn't make up a Solver answer. The integers come from the Python enumeration and are written into `01-reports/07-construct-solver.xlsx` so the workbook shows the same policy as the CSV, with `Example_FOODS_3_090` as the example sheet.

## Results

The class A totals come from `03-data/02-processed/07-policy_summary.csv`:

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

The shortfall is about 3.0% of units demanded, so about 97.0% of units were sold. The average on-hand I minimized and the textbook expression are close on this window but they aren't the same number, because the search relied on the simulation throughout.

The same policy doesn't deliver 95% cycle service, though. Of **15,624** item-days, **722** had a shortfall, a day-level rate of about **4.6%** that was never the constraint, and of **2,819** cycles, **601** had a stockout, about **21%**, which leaves about **79%** of cycles with none. The median item only has **4** cycles. The plan warned against swapping these scores, and this window is exactly the case it had in mind.

The buffer doesn't follow volume either, and five busy items from `06-policy.csv` show it:

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

`FOODS_3_586` is the second busiest item and needs no safety stock, while `FOODS_3_681` ranks fifth and carries **193**, the most in the file. Its `lgbm` added up to about 919.2 against 1,253 actual, and 193 is just the smallest integer that gets it under the cap, so it is neither a debiased mean nor a reward for size.

The item closest to the cap is `FOODS_2_266`, at a shortfall of about 4.99%, with a safety stock of 5, an order quantity of 13 and a reorder point of about 17.95 on 61 units demanded. The median item shortfall is about **3.81%**, rising to about **4.31%** among items with a positive safety stock, so since the search stops at the first integer that clears 5%, a lot of rows sit close to the line. On `FOODS_3_090`, for example, a safety stock of 37 gives about 5.01% and fails, while 38 passes.

## Risks

**Opening inventory.** The shelf starts at the reorder point rather than from a physical count, and a different opening balance would change both the shortfall and the average on-hand, but I didn't try other openings. On `FOODS_3_090`, the first seven days of actual sales add up to **904**, which the opening balance doesn't cover, so the item stocks out before the first receipt even with 38 units of safety stock.

**One window, one store, one category.** The test covers 28 days in late April and May 2016, so it proves nothing about a holiday quarter, another California store, or hobbies and household, and classes B and C get no policy here.

**The lead time is assumed.** It is fixed at seven days with no variability, because the files have no supplier lead time. Moving it would move the reorder point, and I didn't run a 3-day or 14-day grid to show by how much.

**Cycle service is the wrong headline.** About 21% of cycles had a stockout, so quoting 95% availability off the back of the unit result would misstate the file. What cleared the cap is the unit shortfall of about 3.0%.

**The class A forecast is low.** A buyer who adds the class A gap back into `lgbm` and also loads these safety stocks would buffer the same miss twice. On the other hand, a buyer who trims the big buffers because the file-level forecast is high (about 2.6% on all food items) would be reading the wrong sign, because on class A the sign is negative.

**No dollars.** Units held aren't a saving, and I didn't simulate a holding cost rate to turn them into one.

## Recommendation

Set the reorder point and safety stock for each of the 558 class A items to the values in `03-data/02-processed/06-policy.csv`, order seven days of that item's mean LightGBM forecast each time, and don't manage by cycle service, debias the forecast or claim a dollar saving. Before any of this reaches a real store, the assumed 7-day lead time should be replaced with real supplier lead times and the search rerun.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) on GitHub Pages lets a planner look up any class A item, and every chart for this project is in [02-visualizations](../02-visualizations/README.md).
