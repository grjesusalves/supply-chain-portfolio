# Execute: CA_3 food inventory (what a planner should change)

Load the reorder point and safety stock for each of the 558 class A items from `03-data/02-processed/06-policy.csv`, order seven days of each item's mean LightGBM forecast every time, and resist three temptations: managing by cycle service, debiasing the forecast and claiming a dollar saving.

PACE stage: **Execute**. This page recomputes no policy, changes no safety stock and runs no new simulation. Every number below already appears in [Construct](03-construct.md), [Analyze](02-analyze.md), `06-policy.csv` or `07-policy_summary.csv`; this page only says what to load and what to leave alone.

## What to set

Class A is **558** items and **88,230** holdout units, about **80.3%** of CA_3 food units from **2016-04-25 to 2016-05-22**, and it is not a short list. Even the ten busiest items together reach only about 12.7% of units; rolling the policy out on the five names at the top of the ranking and stopping there would miss the point entirely. The file has one row per class A item, sorted by `item_id`; classes B and C are not in it.

For each of those 558 rows, three values are set. **Safety stock** comes from `safety_stock`, which adds up to **4,079** units, with **193** items at 0 and the other **365** at a positive integer; the median is 2, the 75th percentile 7, and the maximum, **193**, belongs to `FOODS_3_681`. The **reorder point** comes from `reorder_point`, which already equals expected lead time demand plus the integer safety stock and is deliberately left unrounded. The **order quantity** comes from `order_qty`, seven days of the item's own mean forecast rounded up to a whole unit; it is one lead time of supply, not an economic order quantity.

Review stays continuous, so an order goes out whenever the inventory position is at or under the reorder point. The lead time stays at the assumed **7 days**, and unmet demand remains a lost sale.

These integers keep the unit shortfall strictly under 5%. On the class A total, that is **2,681.6 units out of 88,230, about 3.0%**, so about **97.0%** of units were sold, and **no** item missed the cap. The objective, average end-of-day on-hand, adds up to about **14,461** units, while half the order quantity plus safety stock adds up to **14,620.5**, that is, a cycle stock of **10,541.5** plus a safety stock of **4,079**.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

## Do not manage by cycle service

The unit cap was met. A cycle service cap was not, but it was never the constraint either.

Of **2,819** cycles, **601** had a stockout, about **21%**, so the share of cycles without one is about **78.7%**, well short of 95%. That figure, however, carries less weight than it seems, because the median item has only **4** cycles and **295** items have four or fewer; a percentage built on four cycles is really a count. Safety stock should therefore not be retuned to push it to 95%.

The day-level stockout rate is reported beside the cap but was never searched for: **722** of **15,624** item-days had a shortfall, about **4.6%**, which happens to sit under 5% on this window without being the rule.

The item closest to the cap is `FOODS_2_266`, at a shortfall of about **4.99%**, about 3.05 units short out of 61 demanded, with a safety stock of 5, an order quantity of 13 and a reorder point of about 17.95. It is still under 5%, so it is not a failure; it is, nonetheless, not a place to shave a unit without a new simulation.

## Do not debias

Use `lgbm` exactly as it stands. Across the whole holdout file the forecast runs about 2.6% high, yet on class A it runs low by about **5,021** units, or about **5.7%** of class A units. The safety stocks were searched against that low forecast, not against a corrected mean; subtracting the bias before ordering would be a different policy altogether, and this stage does not build it.

![Forecast bias by class](../02-visualizations/06-bias_by_class.png)

`FOODS_3_681` shows why. Its forecast added up to about 919 units against 1,253 actual, a gap of about 334, yet its safety stock is **193**, not that gap, with a reorder point of about 422.8 and an order quantity of 230. The 193 is merely the smallest integer that brought this item's shortfall under 5%, to about 4.96%, and the forecast itself was never touched.

## Do not claim dollars

There is still no unit cost, holding cost rate or order cost, and `sell_price` was not used. An average on-hand of about 14,461 units on a 28-day window is a count of units and nothing more. No dollar saving is claimed.

## The opening inventory limits the claim

There is no on-hand history, and I did not invent one. On the morning of **2016-04-25**, on-hand is set to the reorder point and on-order to zero, so every class A item orders that morning, and the first receipt arrives on **2016-05-02**; the first week is covered by the opening balance alone.

The shelf therefore starts neither empty nor from a counted position, and that is the most serious limitation of the result. A different opening balance would change both the shortfall and the average on-hand, and I did not test other openings. The 3.0% unfilled share is the score of this start on this one window; it is not proof that CA_3 would have missed 3% of units in April 2016, still less in a holiday quarter.

## What to watch

The search kept the smallest feasible integer on every item. Most items sit close to the cap, with a median item shortfall of about **3.81%**, or about **4.31%** among items with a positive safety stock, so trimming a unit from those rows in the name of leaner inventory would be a mistake. On `FOODS_3_090`, a safety stock of 38 gives a shortfall of about **4.98%**, while 37 gives about **5.01%** and fails the strict cap. 38 stands.

Volume does not decide the buffer, and the same five names from Analyze make that plain.

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

`FOODS_3_586` is the second busiest item and needs no safety stock, whereas `FOODS_3_681` is fifth and carries the largest buffer in the file, because the forecast on it runs low. That row deserves watching. A planner who 'corrects' the forecast while keeping 193 would buffer twice, and a planner who drops the 193 because the item is not the busiest would push the shortfall back over the cap; neither change belongs in this policy.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

`FOODS_3_090` is the worked example in `01-reports/07-construct-solver.xlsx`. Its first seven days of actual sales add up to 904, so it stocks out before the first receipt even with 38 units of safety stock; that is the opening-balance limit showing on the busiest item, not a reason to invent a bigger buffer.

## What this stage does not do

This stage runs no new simulation and changes no safety stock, reorder point or order quantity. It does not debias the forecast, set a class B or C policy, compute a dollar cost, test another lead time or draw on any supplier file, and it does not claim a 95% cycle service, because the figure is about 79%.

I did not run Excel Solver, nor did I invent a Solver answer. The integers are the Python enumeration from Construct, written into `01-reports/07-construct-solver.xlsx` so that the sheet matches `06-policy.csv`.

## Dashboard and where to go next

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) runs on GitHub Pages, so a planner can search any class A item and sort the policy table in a browser; its source is [02-visualizations/01-class_a_policy_dashboard.html](../02-visualizations/01-class_a_policy_dashboard.html). The planner extract behind it is [03-data/02-processed/08-class_a_policy.csv](../03-data/02-processed/08-class_a_policy.csv), whose `fill_rate` column is the unfilled share, with `units_filled_share` beside it.

The one-page version is the [executive summary](05-executive-summary.md), and the longer story is the [business report](06-business-report.md). The policy is ready to load. What it needs now is not a better number on this window, but a second window and a real lead time to test it against.
