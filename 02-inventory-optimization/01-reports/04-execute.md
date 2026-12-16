# Execute: CA_3 food inventory (what a planner should change)

Set the reorder point and safety stock for each of the 558 class A items to the values already in `03-data/02-processed/06-policy.csv`, order seven days of that item's mean LightGBM forecast each time, and don't manage by cycle service, debias the forecast or claim a dollar saving.

PACE stage: **Execute**. This page is the handoff and nothing more, so it recomputes no policy, changes no safety stock and runs no new simulation. Every number below already appears in [03-construct.md](03-construct.md), [02-analyze.md](02-analyze.md), `06-policy.csv` or `07-policy_summary.csv`, and a planner who wants the derivation should go there, because this page only says what to load.

## What to set

Class A is **558** items and **88,230** holdout units, about **80.3%** of CA_3 food units from **2016-04-25 to 2016-05-22**, and it isn't a short list. Even the ten busiest items together only reach about 12.7% of units, which means rolling this policy out on the five names at the top of the ranking and stopping there would miss the point entirely. The file has one row per class A item, sorted by `item_id`, and classes B and C aren't in it.

For each of those 558 rows, set three things. **Safety stock** goes to `safety_stock`, which adds up to **4,079** units, with **193** items at 0 and the other **365** at a positive integer (the median is 2, the 75th percentile 7, and the maximum, **193**, belongs to `FOODS_3_681`). **Reorder point** goes to `reorder_point`, which already equals expected lead-time demand (the item's mean daily `lgbm` times 7) plus the integer safety stock, and I left it unrounded on purpose. **Order quantity** goes to `order_qty`, which is seven days of the item's own mean `lgbm` rounded up to a whole unit, and at least 1. That is one lead time of supply, not an economic order quantity, because there is no order cost or holding cost rate to optimize against, and the search never changed it.

Review stays continuous, so an order goes out whenever the inventory position (on hand plus on order) is at or under the reorder point. The lead time stays fixed at **7 days**, which is an assumption I had to make because the files have no lead time or supplier history, and unmet demand stays a lost sale, with no 3-day or 14-day case bolted on.

These integers were built to keep the unit shortfall (units short over units demanded) strictly under 5%. On the class A total, that is **2,681.6 out of 88,230, about 3.0%**, so about **97.0%** of units were sold, and **0** items missed the cap. The objective I minimized, average end-of-day on-hand, adds up to about **14,461** units, while half the order quantity plus safety stock adds up to **14,620.5** (cycle stock of **10,541.5** plus safety stock of **4,079**). Those totals are close but not the same, and neither is a dollar holding cost.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

## Don't manage by cycle service

The unit cap was met. A cycle service cap wasn't, but it was never the constraint either.

Of **2,819** cycles, **601** had a stockout, which is about **21%**, nowhere near under 5%, and the share of cycles with no stockout is about **78.7%**, well short of 95%. That figure carries less weight than it seems, though, because the median item only has **4** cycles (the mean is about 5.05) and **295** items have four or fewer, so a percentage built on four cycles is really a count. That is why safety stock shouldn't be retuned to push it to 95%, and Construct already shows why the two scores disagree.

The day-level stockout rate is reported next to the cap but it was never searched for. Out of 558 × 28 = **15,624** item-days, **722** had a shortfall, about **4.6%**, which happens to sit under 5% on this window but isn't the rule.

The item closest to the cap is `FOODS_2_266`, at a shortfall of about **4.99%**, which is about 3.05 units short out of 61 demanded, with a safety stock of 5, an order quantity of 13 and a reorder point of about 17.95. It is still under 5%, so it isn't a failure, but it also isn't a place to shave a unit without a new simulation, and this stage runs none.

## Don't debias

Use `lgbm` exactly as it is. Across the whole holdout file the forecast runs about 2.6% high, but on class A it runs low by about **5,021** units, or about **5.7%** of class A units. The safety stocks were searched against that low forecast, not against a corrected mean, which means subtracting the bias before ordering would be a different policy altogether, and this stage doesn't build it.

![Forecast bias by class](../02-visualizations/06-bias_by_class.png)

`FOODS_3_681` shows why. Its `lgbm` added up to about 919.2 against 1,253 actual, a gap of about 333.8 units, but its safety stock is **193**, not that gap, with a reorder point of about 422.8 and an order quantity of 230. The 193 is just the smallest integer that got this item's shortfall under 5% (to about 4.96%), and the forecast mean itself was never touched.

## Don't claim dollars

There is still no unit cost, holding cost rate or order cost, `sell_price` wasn't used, and no supplier shows up anywhere in this result. An average on-hand of about 14,461 and textbook units held of 14,620.5 are units on a 28-day window and nothing more, so I don't claim any dollar savings.

## The opening inventory limits the claim

There is no on-hand history, and I didn't invent one from the month before the holdout. On the morning of **2016-04-25**, on-hand is set to the reorder point and on-order to zero before the first review, and since the position already sits at the reorder point, every class A item orders that morning. The first receipt arrives on the morning of **2016-05-02**, so the first week is covered by the opening balance alone.

So the shelf doesn't start empty, but it doesn't start from a counted position either, and that is the biggest limitation of the result. A different opening balance would change both the shortfall and the average on-hand, and I didn't try other openings, which means the 3.0% unfilled share is the score of this start on this one window. It isn't proof that CA_3 would have missed 3% of units in April 2016, and it is even less proof for a holiday quarter.

## What to watch

The search kept the smallest feasible integer on every item (`n_items_chosen_above_min_ss` is **0**). Where a shortfall sits well under 5%, either a safety stock of 0 already cleared the cap or the last unit turned a miss into a much smaller shortfall. Most of the other items sit close to the cap, though, with a median item shortfall of about **3.81%**, or about **4.31%** among items with a positive safety stock, so trimming a unit off those rows in the name of leaner inventory would be a mistake. On `FOODS_3_090`, a safety stock of 38 gives a shortfall of about **4.98%**, while 37 gives about **5.01%** and fails the strict cap. The objective would have taken 37 if it were feasible, but it isn't, so 38 stands.

Volume doesn't decide the buffer, and the same five names from Analyze make that plain:

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

`FOODS_3_586` is the second busiest item and needs no safety stock, while `FOODS_3_681` is fifth and carries the biggest buffer in the file, 193, because the forecast on it runs low. That row deserves watching. A planner who "corrects" the forecast while keeping 193 would be buffering twice, and a planner who drops the 193 because the item isn't the busiest would push the shortfall back over the cap, so neither change belongs in this handoff.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

`FOODS_3_090` is the worked example in `01-reports/07-construct-solver.xlsx`, with a mean daily `lgbm` of about 101.84, expected lead-time demand of about 712.89, an order quantity of 713, a safety stock of 38 and a reorder point of about 750.89. Its first seven days of actual sales add up to 904, so it stocks out before the first receipt even with 38 units of safety stock, which is the opening-balance limit showing up on the busiest item, not a reason to invent a bigger buffer here.

## What this stage does not do

This stage runs no new simulation and changes no safety stock, reorder point or order quantity. It doesn't debias the forecast, set any class B or C policy, compute a dollar cost, test a 3-day or 14-day lead time or draw on any supplier file, and it doesn't claim cycle service is 95%, because it is about 79%.

I didn't run Excel Solver and didn't make up a Solver answer. The integers are the Python enumeration from Construct, written into `01-reports/07-construct-solver.xlsx` so the sheet matches `06-policy.csv`.

## Dashboard and where to go next

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) runs on GitHub Pages, so a planner can search any class A item and sort the policy table in a browser, and its source is [02-visualizations/01-class_a_policy_dashboard.html](../02-visualizations/01-class_a_policy_dashboard.html). The planner extract behind it is [03-data/02-processed/08-class_a_policy.csv](../03-data/02-processed/08-class_a_policy.csv), and note that its `fill_rate` column is the unfilled share, with `units_filled_share` next to it.

The one-page version is the [executive summary](05-executive-summary.md), the longer story is the [business report](06-business-report.md), and the scores and simulation rules are in [Construct](03-construct.md). The policy is ready to load, and what it needs now isn't a better number on this window but a second window and a real lead time to test it against.
