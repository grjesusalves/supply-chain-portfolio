# Business report: inventory policy for food at Walmart store CA_3

Of the 1,437 food items at Walmart store CA_3, 558 sold about 80% of the units over four weeks in 2016, and this report follows the work from the original question to a reorder rule for those 558. Nothing here recomputes a safety stock, and nothing here is a dollar saving, because the files record no unit cost, holding cost rate or order cost.

## Situation

Replenishment at CA_3 orders food in **units**, item by item, and project 01 had already produced a daily unit forecast for 1,437 items. A forecast, however, says neither when to buy nor how many extra units to keep so that an ordinary miss does not empty the shelf. Answering those two questions is what this project does.

The original question asked which reorder point and safety stock, for our top products, would minimize holding costs while keeping stockouts under 5%. Before computing anything, the [plan](01-plan.md) tightened two words in that sentence, minimizing **units held** rather than dollars and capping the **unit fill rate** rather than counting stockout events, because the files carry no cost a dollar objective could use. The objective changed its currency, not its purpose.

## Data

No new download was needed. The demand file is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, with columns `item_id`, `day`, `actual`, `baseline` and `lgbm`, and its grid is complete.

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |

The planning forecast is `lgbm`, and `actual` only scores the policy; it is not the demand a buyer expected on 2016-04-24.

Three assumptions carry the whole simulation, because the data records none of them. First, every order arrives **7 days** after it is placed, with no variability. Second, each item opens on 2016-04-25 with on-hand equal to its reorder point, since no stock-on-hand figure exists. Third, demand that finds an empty shelf is lost rather than back-ordered. Each order is seven days of the item's mean daily forecast, rounded up to a whole unit, and the cap is the **unit shortfall**, units short over units demanded, which must stay strictly under 5% for every item.

## What 'top products' means

| Class | Items | Share of items | Holdout units | Share of units |
|---|---:|---:|---:|---:|
| A | 558 | 38.8% | 88,230 | 80.3% |
| B | 472 | 32.8% | 16,486 | 15.0% |
| C | 407 | 28.3% | 5,154 | 4.7% |
| All | 1,437 | 100% | 109,870 | 100% |

![Share of items vs share of units by class](../02-visualizations/03-items_vs_units_by_class.png)

Class A runs to **558** items for about 80% of units, hardly a short list, and even after the ten busiest items the cumulative share is still under 13%. Volume is spread thinly across many products, and the policy below covers those 558 items and nothing else.

## The forecast the policy used

Across the whole file the forecast runs high, by about **2,825** units (2.6%), with a WAPE of **64.9%** against **77.7%** for the seasonal naive.

Class A, however, points the other way: about **5,021** units, or **5.7%**, low over **15,624** item-days, with a WAPE of about **51.4%**. The file-level high bias thus does not describe the items for which a reorder point is actually written. The plan's decision to use the forecast as published nonetheless stands, and that gap was never subtracted from `lgbm`.

![Forecast bias by class](../02-visualizations/04-bias_by_class.png)

## Why the textbook formula was rejected

Safety stock is a whole number chosen item by item, and I simulated the candidate from a normal-loss formula and then rejected it as the policy: on **186** items it missed the cap, on **314** the search settled lower, and on **58** the two agree. The candidate safety stocks add up to **3,012**, those actually used to **4,079**. The reason is structural. The cap is a simulated unit shortfall rather than a normal quantile, class A `lgbm` runs low, unmet demand is lost and a typical item completes only a handful of cycles; the formula assumes none of that.

## Results

Not one of the 558 items breaks the cap, and the class A totals, from `03-data/02-processed/07-policy_summary.csv`, show by what margin.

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

![Unfilled share by class A item](../02-visualizations/02-unfilled_share_by_item.png)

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

![Safety stock against volume and against the forecast miss](../02-visualizations/05-safety_stock_vs_forecast_miss.png)

`FOODS_3_586` is the second busiest item and needs no safety stock, whereas `FOODS_3_681` ranks fifth and carries **193**, the most in the file. Its forecast added up to about 919 units against 1,253 actual, and 193 is merely the smallest integer that brings it under the cap; it is neither a debiased mean nor a reward for size.

The item closest to the cap is `FOODS_2_266`, at a shortfall of about 4.99%, with a safety stock of 5, an order quantity of 13 and a reorder point of about 17.95 on 61 units demanded. The median item shortfall is about **3.81%**, rising to about **4.31%** among items with a positive safety stock; since the search stops at the first integer that clears 5%, many rows sit close to the line. On `FOODS_3_090`, for example, a safety stock of 37 gives about 5.01% and fails, while 38 passes.

## Risks

**One window, one store, one category.** The test covers 28 days in late April and May 2016, so it proves nothing about a holiday quarter, another California store, or hobbies and household, and classes B and C receive no policy here.

**An assumed opening balance.** Each item starts the window at its reorder point because no on-hand figure exists, and the first week is covered by that balance alone. A different start would change both the units short and the units held, and no other start was tested. Of all the limits on this result, this is the most serious.

**An assumed lead time.** Seven days with no variability stands in for supplier data the files do not hold.

**A low class A forecast.** A buyer who adds the class A gap back into `lgbm` and also loads these safety stocks would buffer the same miss twice. On the other hand, a buyer who trims the large buffers because the file-level forecast runs high would be reading the wrong sign, since on class A the sign is negative.

## Recommendation

Load the reorder point and safety stock for each of the 558 class A items from `03-data/02-processed/06-policy.csv`, order seven days of each item's mean LightGBM forecast every time, and neither manage by cycle service, debias the forecast nor claim a dollar saving. Before any of this reaches a real store, the assumed lead time should give way to real supplier lead times, and the search should be rerun.

Granted, a policy tested on one window, with an assumed lead time and an assumed opening balance, is not yet a store-ready plan. That said, it sizes each buffer to the item's own miss rather than to its volume, and it clears the cap on every one of 558 items. The rule is sound; its inputs need real data.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) on GitHub Pages looks up any class A item, and every chart for this project is in [02-visualizations](../02-visualizations/README.md).
