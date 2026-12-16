# Construct: CA_3 food inventory (reorder point and safety stock)

PACE stage: **Construct**. Here I build the reorder point and safety stock the plan already defined and score them on the holdout. The ten decisions at the end of [01-plan.md](01-plan.md) stay closed, class A is still the 558 items from [02-analyze.md](02-analyze.md), and the forecast is neither refit nor debiased.

The page goes in order: the simulation, the safety stock search, the class A totals, and the one item you can open in the workbook.

## What I counted

The demand file is the same one Analyze used, `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`. I recompute the class cut with the Analyze functions instead of retyping it, which gives a class A of **558** items and **88,230** holdout units over **2016-04-25 to 2016-05-22**.

Signed error is still **`lgbm` minus `actual`**, and on class A that bias is about **-5,020.6** units, or **-5.69%** of units, so the forecast on these items runs low. I repeat it here so the reorder point isn't built on a different error, but I don't subtract it from `lgbm`, because the plan's decision stands and the forecast is used as it is. `sell_price` stays closed, and since there is still no unit cost, holding cost rate or order cost, the objective stays in units.

## What the columns mean

One naming trap first. The column `fill_rate` in `03-data/02-processed/06-policy.csv` is **units short divided by units demanded**, so it is the unfilled share, which is the plan's "unit fill rate under 5%", not the share of units sold (that is one minus it). The cap needs it to be **strictly under 0.05**, so exactly 0.05 fails.

A day counts as stocked out when its units short are above zero. A **cycle** starts on a day when one or more lots get ordered and runs until the day before the next order, or until 2016-05-22 for the last order. A stockout on the order day itself counts, because the order placed that day arrives seven days later, and `cycles_with_stockout` counts the cycles that contain a stockout day.

`avg_on_hand` is the mean end-of-day on-hand over the 28 days, after demand and lost sales, and `cycle_stock_units` is the order quantity divided by two, the textbook half-batch, which is reported but isn't the objective.

## How a day runs

The lead time is **7 days**, fixed, and an assumption, since the files have no lead time or lead time variability. An order placed on day t is available at the start of day t+7, before that morning's review and that day's demand, so it can't serve the day it was ordered. A receipt moves units from on-order to on-hand, which means the inventory position (on-hand plus on-order) doesn't change when a receipt lands. Unmet demand is lost, so it isn't held as a backorder and doesn't push the position lower.

Because the data is daily, I approximate continuous review with two looks each day:

1. In the morning, before demand, if the position is at or under the reorder point, I order the smallest number of lots that lifts the position strictly above it. That is one lot when the position equals the reorder point, and a second lot when one lot would land exactly on it, because the rule orders at `<=`.
2. Demand is the day's `actual`, and sales are the smaller of on-hand and actual, so on-hand never goes negative.
3. After demand, if the position is back at or under the reorder point, more lots go out the same day. They also arrive on day t+7, and they don't bring back units already lost.

Across class A, **136** item-days placed more than one lot, so the second look does real work even though most order days only involve one lot.

## Starting inventory

There is no on-hand history, and I didn't invent one from the month before the holdout. On the morning of **2016-04-25**, on-hand equals the reorder point and on-order is zero. The first review happens that same morning, and since the position already sits at the reorder point, the first order goes out before any holdout demand, so every class A item orders on day 0 and the first receipt arrives on the morning of **2016-05-02**.

That starting point is part of the result, and it is a real limitation. The shelf starts at the reorder point rather than empty and the first week is covered only by that opening balance, so a different opening balance would change both the shortfall and the average on-hand, and I didn't try other openings.

## Order quantity and expected lead-time demand

For each item, `mean_daily_lgbm` is the mean of its 28 `lgbm` values, and expected lead-time demand is that mean times 7. Since the forecast varies by day, this is the mean day times the lead time, not the sum of one particular week and not `actual`.

The order quantity is the smallest whole number of units that is at least that expected lead-time demand, and at least 1. That is `math.ceil` on a positive number, the same as Excel's `ROUNDUP(x, 0)`, so an exact integer stays as it is, and the search never changes it.

The reorder point is expected lead-time demand plus the integer safety stock, and I don't round it. So on-hand can sit on a fraction of a unit, because the forecast mean isn't an integer, and units short can be fractional too when the shelf holds a fraction and the day's demand is bigger, and the cap is applied to that ratio.

## Safety stock

Safety stock is a whole number of units, chosen item by item. I show two calculations on this page so the search isn't a black box, but neither one is the policy.

The scale is the item's own 28-day sample standard deviation of daily `lgbm` minus `actual` (the same `daily_error_std` as in Analyze), times the square root of 7, which is the usual lead-time sigma if days are independent. The plan said not to treat that product as the policy by itself, and I don't.

Four non-overlapping 7-day blocks can't give a per-item sigma, because each item only has four block errors and a standard deviation of four points is unstable. What I did compute is the ratio of that four-point standard deviation to the independent-days scale. Its median is about **1.00**, its mean about **1.06**, and its 25th and 75th percentiles about **0.72** and **1.33**, so for the median item the four-block width and the square-root-of-7 scale are the same size, and the spread of the ratio is just the noise of four points.

The mean of the block variances over the mean of (daily variance × 7) is about **2.20**, but I didn't apply it as a factor. It is pulled up by items whose four weeks are much wider than their daily noise, and scaling every item by 2.2 would pad the typical item because of that tail. Instead, the wide items get whatever integer the simulation needs, and the others aren't scaled up to match them.

Lag correlations of the daily error, averaged across the 558 items, sit near zero: about **0.031** at lag 1, then 0.003, -0.022, -0.005, 0.005 and -0.017, and **0.016** at lag 7, with a median lag-1 correlation of about 0.017. So neighbouring days are only weakly dependent, which supports the square root of 7 as a description of a typical item's scale, but it still doesn't make it the reorder point policy, because the cap is a simulated unit shortfall, not a normal quantile.

The candidate built on that scale is the normal-loss solution, and I reject it wherever the simulation says so. Let σ_L be the daily error standard deviation times the square root of 7. The standard normal loss is n(z) = φ(z) minus z(1 minus Φ(z)), the textbook backorder identity sets n(z) = 0.05 × order quantity / σ_L, and safety stock = z × σ_L, where I solve for z by bisection. If z isn't positive the candidate is 0, and otherwise it is that product rounded up to an integer. The formula assumes normal lead-time demand, an unbiased forecast, backorders and a long run of cycles, and this holdout has none of those, since class A `lgbm` runs low, unmet demand is lost, and a typical item only sees a handful of cycles.

I simulated the candidate anyway, so its miss is a count and not a suspicion. On **186** items the candidate's shortfall wasn't under 5%, so the search used a higher safety stock there. On **314** items the search used a lower one than the candidate, and on **58** items they are the same integer (186 + 314 + 58 = 558). The candidate safety stocks add up to **3,012** while the ones actually used add up to **4,079**, with a median of 4 units for the candidate and 2 for the policy. In other words, the formula under-buffers the items the low forecast hurts and over-buffers a bigger group of small misses, and since the cap applies to each item, the over-buffered items can't make up for the 186 misses, which is why the candidate isn't the policy.

For the example item, the candidate z is about **-0.162**, so its candidate safety stock is 0, because the order quantity is large compared with σ_L and the formula decides no buffer is needed. Simulating that zero gives a shortfall of about **16.3%**, so the search raises it, and the forecast mean isn't adjusted before that test.

## The search

For each item, safety stock steps through 0, 1, 2 and so on, up to a bound that can't stock out on this finite series, which is an opening on-hand at least equal to the item's total actual demand. That bound is just a bound, not a suggested buffer.

A value is feasible when units short over units demanded is strictly under 0.05. The objective is average end-of-day on-hand, and I keep the feasible value with the lowest average on-hand, with ties closer than 1e-8 going to the smaller safety stock so a tie never adds a unit.

On all 558 items, the lowest average on-hand landed on the smallest feasible integer, and `n_items_chosen_above_min_ss` is **0**, so the search never kept an extra unit past the cap. When a shortfall sits well under 5%, it is either because a safety stock of 0 already cleared the cap or because the last unit tipped a miss into a much smaller shortfall, never because a bigger buffer was preferred.

## Class A totals

The summary row is `03-data/02-processed/07-policy_summary.csv`, and the item rows are in `03-data/02-processed/06-policy.csv`, sorted by `item_id`.

| Class A | Value |
|---|---:|
| Items | 558 |
| Units demanded | 88,230 |
| Units short | 2,681.6 |
| Unit shortfall (`fill_rate`) | 3.04% |
| Total average on-hand | 14,461.1 |
| Total safety stock | 4,079 |
| Total cycle stock (order quantity / 2) | 10,541.5 |
| Textbook units held (cycle stock + safety stock) | 14,620.5 |
| Items missing the cap | 0 |
| Items with safety stock 0 | 193 |

The shortfall is 2,681.6 over 88,230, about 3.0%, which is the cap metric and sits under 5%, so about 97.0% of units were sold. No class A item missed the cap, and the highest item shortfall, about **4.99%** on `FOODS_2_266`, is still under it.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

The objective I minimized item by item adds up to about **14,461** units of average on-hand, while the textbook expression (half the order quantity plus safety stock) adds up to **14,620.5**. They are close on this window but they aren't the same number, because the search used the simulation and the textbook expression is only reported so the difference stays visible. Neither is a dollar holding cost.

**193** items clear the cap with no safety stock at all, and the other **365** need a positive integer. **114** items have a shortfall of exactly 0, and six of those carry a positive safety stock, where the last unit removed every stockout, which is just a step in a whole-number search rather than a padded buffer. The median safety stock is 2, the 75th percentile is 7, and the maximum is **193**, on `FOODS_3_681` rather than on the busiest item. The median item shortfall is about **3.81%**, and about **4.31%** among items with a positive safety stock, so most items sit near the cap, while the plain average of the item shortfalls (about 2.92%) is pulled down by the zeros.

The five names from Analyze, read from `06-policy.csv`, show that the buffer doesn't follow volume.

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

`FOODS_3_586` is the second busiest item and needs no safety stock, while `FOODS_3_681` is fifth and needs 193. Its `lgbm` added up to about 919.2 against 1,253 actual, a gap of about 333.8 units. I didn't hand the reorder point that gap as a debiased mean, so the simulation put 193 units on the safety stock instead, because that is the only lever the search can move and 193 is the smallest integer that gets this item under 5%.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

The scatter makes the point directly: safety stock barely relates to how much an item sells, but it climbs steeply as the 28-day forecast miss gets more negative.

![Safety stock and the unit shortfall](../02-visualizations/04-class_a_safety_stock.png)

The left panel shows the unit shortfall at the chosen safety stock, with the dashed line at 5%. The bar at zero holds the items that never stocked out, and the rest pile up against the cap, which is exactly what a search that stops at the first feasible integer should produce. The right panel plots safety stock against holdout units with `FOODS_3_090` and `FOODS_3_681` labeled, and again, a bigger item doesn't mean a bigger buffer.

## What I report next to the cap

The cap is the unit shortfall. The two measures below don't replace it, and one of them doesn't clear 5%.

The **day-level stockout rate** is **722** item-days with a shortfall out of 558 × 28 = 15,624, or about **4.6%**. It is under 5% on this window, but it was never the constraint or a target of the search.

The **cycle stockout share** is **601** of **2,819** cycles, about **21.3%**, which is nowhere near 5%. The textbook cycle service level, the share of cycles with no stockout, is about **78.7%**, not 95%, so a policy that meets the unit cap on this file doesn't meet a 5% cycle-stockout cap. The plan said not to swap the two, and this is exactly the case it was warning about.

The window also can't show a stable cycle service level. The median item has **4** cycles and the mean about **5.05**, with a minimum of **1** (one item) and a maximum of **27**, and **295** items have four cycles or fewer, so a share built on four cycles is really just a count. I still report it, but the cap I enforced is the unit shortfall.

## FOODS_3_090

This is the busiest class A item and the live sheet in the workbook. From `06-policy.csv`, its mean daily `lgbm` is about **101.84**, expected lead-time demand about **712.89**, order quantity **713**, safety stock **38** and reorder point about **750.89**. It ends up with about **167.1** units short out of **3,357** demanded, a shortfall of about **4.98%**, with **3** days stocked out, **5** cycles of which **2** had a stockout, an average on-hand of about **345.9** and a cycle stock of **356.5**.

The item's `lgbm` adds up to about 2,851.5 against an actual of 3,357, so the forecast runs low by about 505.5 units over the 28 days. Safety stock is 38, not 505, and the mean wasn't corrected. Whenever the position hits the reorder point another lot of 713 goes on order, and that pipeline is what replaces units, so the 38 is just the extra on the reorder point that the cap needed on top of that rule.

The opening on-hand is the reorder point, about 750.9, and the first receipt arrives on 2016-05-02. The first seven days of actual add up to **904**, and since the opening balance can't cover that, the item stocks out before the first receipt even with 38 units of safety stock. Those seven `lgbm` values add up to about 733.8, which isn't the planning expectation, because that is still the mean week of about 712.9.

The shortfall lands on three days, 2016-04-30, 2016-05-01 and 2016-05-13. Orders go out on day indexes 0, 5, 12, 18 and 25, one lot each, and two of the five cycles have a stockout, so on this item the cycle stockout share is 2 out of 5 while the unit shortfall sits just under 5%. Same item, different score, which is exactly why the cap is the unit shortfall.

A safety stock of 37, the integer just below, leaves about 168.1 units short, a shortfall of about **5.008%**, which fails the strict cap. Its average on-hand (about 345.73) is a little lower than at 38 (about 345.91), so the objective would have taken 37 if 37 were feasible, but it isn't. A safety stock of 0, which is also the normal-loss candidate, gives a shortfall of about 16.3%. The full enumeration is on `Example_search` in the workbook, from 0 to 2,645, and the minimum feasible safety stock there is 38, matching the Python choice, with the lowest feasible average on-hand also at 38.

## The workbook

`01-reports/07-construct-solver.xlsx` has four sheets.

`Example_FOODS_3_090` is the model. Safety stock in B8 is the decision, average end-of-day on-hand in B11 is the objective, computed by formula from the 28-day simulation below it, and the shortfall in B14 is units short over units demanded, with the constraint keeping that cell strictly under 0.05. The order quantity is `ROUNDUP` of mean daily `lgbm` times 7, at least 1, and a Solver run shouldn't change the order quantity, the lead time, the forecast or actual. The named ranges are `SafetyStock`, `AvgOnHand`, `FillRate`, `OrderQty` and `ReorderPoint`. I recalculated that sheet outside Python, and at a safety stock of 38 the largest gap between the formula on-hand and shortfall and the Python trace was 0 to eight decimal places.

`Example_search` is the integer enumeration for this item, with values from Python plus formulas that flag the cap and pick the minimum feasible safety stock. `Class_A` has one row per item, with safety stock as the decision and the reorder point, shortfall, half-batch and cap flag computed by formula from the recorded columns, although editing a safety stock there doesn't rerun 558 simulations. The portfolio objective on that sheet is the sum of average on-hand, and the items-missing-cap formula counted 0 when I recalculated it. `Notes` holds the Solver setup.

I didn't run Excel Solver, because no Solver binary was available, and I didn't make up a Solver answer either. The integers are the Python enumeration, written into the decision cells so the sheet shows the same policy as the CSV.

If you open Solver on the example sheet, minimize `AvgOnHand` by changing `SafetyStock`, with `SafetyStock` an integer ≥ 0 and the shortfall under the cap. The Solver dialog has `<=` but no strict `<`, so since the cap is strict, the practical constraint is a shortfall `<= 0.049999`, or you throw out any result that lands on exactly 0.05. Use **Evolutionary**, because the simulation is a step function of safety stock, while **GRG Nonlinear** assumes a smooth function and can stall on a flat step between integers, and simplex doesn't apply since lost sales don't make a linear program. `Example_search` is the integer search Evolutionary would be approximating, already done.

## What this stage does not do

This stage sets no class B or C policy, doesn't debias `lgbm`, doesn't derive a per-item sigma from four blocks and doesn't treat a service factor as the answer. The order quantity stays fixed inside the search, and there is no 3-day or 14-day lead time, no lead time variability, no historical on-hand and no dollar cost. It also doesn't claim the cycle stockout share is under 5%, because it is about 21%. What it does deliver is a class A policy that clears the unit cap on this window, with its weaker cycle-level service stated right next to it instead of hidden.

## How to reproduce

From the repo root:

```bash
python 02-inventory-optimization/04-src/02-construct_policy.py
python 02-inventory-optimization/04-src/03-make_charts.py
```

The construct script loads `01-analyze_inventory.py` for the file check, the signed error, the ABC cut and the 7-day blocks, and it needs pandas, NumPy, matplotlib and openpyxl.

| Output | What it is |
|---|---|
| `04-src/02-construct_policy.py` | The simulation and the integer search |
| `03-data/02-processed/06-policy.csv` | One row per class A item |
| `03-data/02-processed/07-policy_summary.csv` | One row of class A totals |
| `01-reports/07-construct-solver.xlsx` | The example simulation, the search and the class A sheet |
| `02-visualizations/04-class_a_safety_stock.png` | Shortfall at the chosen safety stock, and safety stock against volume |
| `02-visualizations/07-unfilled_share_by_item.png` and `08-safety_stock_vs_forecast_miss.png` | Drawn by `04-src/03-make_charts.py` from the two CSVs above |
