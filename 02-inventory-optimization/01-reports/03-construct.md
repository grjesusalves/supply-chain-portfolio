# Construct: CA_3 food inventory (reorder point and safety stock)

PACE stage: **Construct**. Across the 558 class A items, a policy holding about 14,461 units on average left 3.0% of demanded units unfilled on the holdout, under the 5% cap on every single item; this page shows how that policy was built and where it is weaker than the headline suggests. The [plan's decisions](01-plan.md#decisions) stay closed, class A is still the 558 items from [Analyze](02-analyze.md), and the forecast is neither refit nor debiased.

## What I counted

The demand file is the one Analyze used, `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`. I recompute the class cut with the Analyze functions rather than retyping it, which gives a class A of **558** items and **88,230** holdout units from **2016-04-25 to 2016-05-22**.

Signed error is still **`lgbm` minus `actual`**, and on class A the forecast runs about **5,021** units, or **5.7%**, low. I restate it so that the reorder point is not built on a different error, but I do not subtract it from `lgbm`; the forecast is used as it stands, and the objective stays in units.

## What the columns mean

One naming trap comes first. The column `fill_rate` in `03-data/02-processed/06-policy.csv` is **units short divided by units demanded**, that is, the unfilled share, which is what the plan's 'unit fill rate under 5%' constrains; the share of units sold is one minus it. The cap requires it to be **strictly under 0.05**, so exactly 0.05 fails.

A day counts as stocked out when its units short exceed zero. A **cycle** begins on a day when one or more lots are ordered and runs until the day before the next order, or until 2016-05-22 for the last one; a stockout on the order day itself counts, because that day's order arrives seven days later. `avg_on_hand` is the mean end-of-day on-hand over the 28 days, after demand and lost sales, and `cycle_stock_units` is the order quantity divided by two, the textbook half-batch, which is reported but is not the objective.

## How a day runs

An order placed on day t is available at the start of day t+7, before that morning's review and that day's demand, so it cannot serve the day on which it was ordered. A receipt moves units from on-order to on-hand, so the inventory position does not change when a receipt lands, and lost demand is not held as a backorder.

Because the data is daily, I approximate continuous review with two looks each day.

1. In the morning, before demand, if the position is at or under the reorder point, I order the smallest number of lots that lifts the position strictly above it.
2. Demand is the day's `actual`, and sales are the smaller of on-hand and actual, so on-hand never turns negative.
3. After demand, if the position is again at or under the reorder point, further lots go out the same day; they also arrive on day t+7, and they do not recover units already lost.

Across class A, **136** item-days placed more than one lot, so the second look does real work, even though most order days involve a single lot.

## Starting inventory

There is no on-hand history, and I did not invent one from the month before the holdout. On the morning of **2016-04-25**, on-hand equals the reorder point and on-order is zero; since the position already sits at the reorder point, every class A item orders on day 0, and the first receipt arrives on the morning of **2016-05-02**.

That starting point is part of the result, and it is a real limitation. The first week is covered only by the opening balance, so a different opening would change both the shortfall and the average on-hand, and I did not test other openings. That is the most serious limitation of the result: the 3.0% unfilled share is the score of this start on this one window, not proof that CA_3 would have missed 3% of units in April 2016.

## Order quantity and expected lead time demand

For each item, `mean_daily_lgbm` is the mean of its 28 `lgbm` values, and expected lead time demand is that mean times 7; it is the mean day over the lead time, not the sum of one particular week and certainly not `actual`.

The order quantity is the smallest whole number of units at least equal to that expected lead time demand, and at least 1, which is Excel's `ROUNDUP(x, 0)`; the search never changes it. The reorder point is expected lead time demand plus the integer safety stock, unrounded, so on-hand and units short can both be fractional.

## Safety stock

Safety stock is a whole number of units, chosen item by item. Two calculations appear here so that the search is not a black box, although neither is the policy.

The scale is the item's own 28-day sample standard deviation of daily error times the square root of 7, the usual lead time sigma if days are independent. Four non-overlapping 7-day blocks cannot give a per-item sigma, because a standard deviation of four points is unstable; what I computed instead is the ratio of that four-point spread to the independent-days scale. Its median is about **1.00**, its mean about **1.06**, and its quartiles about **0.72** and **1.33**, so for the median item the two widths are the same size, and the spread of the ratio is merely the noise of four points.

The pooled ratio, mean block variance over the mean of seven times the daily variance, is about **2.20**, but I did not apply it as a factor. It is pulled up by items whose weeks are much wider than their daily noise, and scaling every item by 2.2 would pad the typical item on account of that tail. The wide items instead receive whatever integer the simulation requires.

Lag correlations of the daily error, averaged across the 558 items, sit near zero: about **0.031** at lag 1, then 0.003, -0.022, -0.005, 0.005 and -0.017, and **0.016** at lag 7. Neighbouring days are thus only weakly dependent, which supports the square root of 7 as a description of a typical item's scale. That said, it still does not make it the policy, because the cap is a simulated unit shortfall, not a normal quantile.

The candidate built on that scale is the normal-loss solution. Let σ_L be the daily error standard deviation times the square root of 7. The standard normal loss is n(z) = φ(z) minus z(1 minus Φ(z)); the textbook backorder identity sets n(z) = 0.05 × order quantity / σ_L, and safety stock is z × σ_L, with z found by bisection, set to 0 when z is not positive and otherwise rounded up to an integer. The formula assumes normal lead time demand, an unbiased forecast, backorders and a long run of cycles, and this holdout offers none of them.

I simulated the candidate anyway, so that its miss is a count rather than a suspicion. On **186** items the candidate's shortfall was not under 5%, so the search used a higher safety stock; on **314** items it used a lower one; and on **58** items the two coincide (186 + 314 + 58 = 558). The candidate safety stocks add up to **3,012**, those actually used to **4,079**, with a median of 4 units for the candidate and 2 for the policy. The formula, in other words, under-buffers the items the low forecast hurts and over-buffers a larger group of small misses; since the cap applies to each item, the over-buffered items cannot compensate for the 186 misses. The candidate is therefore not the policy.

## The search

For each item, safety stock steps through 0, 1, 2 and onward, up to a bound that cannot stock out on this finite series, namely an opening on-hand at least equal to the item's total actual demand. A value is feasible when units short over units demanded is strictly under 0.05, and among feasible values I keep the one with the lowest average on-hand, with ties closer than 1e-8 going to the smaller safety stock.

On all 558 items, the lowest average on-hand landed on the smallest feasible integer, and `n_items_chosen_above_min_ss` is **0**. When a shortfall sits well under 5%, it is because either a safety stock of 0 already cleared the cap or the last unit tipped a miss into a much smaller shortfall; it is never because a larger buffer was preferred.

## Class A totals

The summary row is `03-data/02-processed/07-policy_summary.csv`, and the item rows are in `06-policy.csv`, sorted by `item_id`.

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

The shortfall is 2,681.6 units over 88,230, about 3.0%, so about 97.0% of units were sold. No class A item missed the cap, and the highest item shortfall, about **4.99%** on `FOODS_2_266`, remains under it.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

The objective, minimized item by item, adds up to about **14,461** units of average on-hand, whereas the textbook expression, half the order quantity plus safety stock, adds up to **14,620.5**. The two are close on this window but not identical, because the search used the simulation; the textbook figure is reported only so that the difference stays visible.

**193** items clear the cap without any safety stock, and the other **365** need a positive integer. **114** items have a shortfall of exactly 0, six of them with a positive safety stock, where the last unit removed every stockout; that is a step in a whole-number search, not a padded buffer. The median safety stock is 2, the 75th percentile 7, and the maximum **193**, on `FOODS_3_681` rather than on the busiest item. The median item shortfall is about **3.81%**, and about **4.31%** among items with a positive safety stock, so most items sit near the cap; the plain average of item shortfalls, about 2.92%, is pulled down by the zeros.

The five names from Analyze show that the buffer does not follow volume.

| Item | Units demanded | Order quantity | Safety stock | Reorder point | Unit shortfall |
|---|---:|---:|---:|---:|---:|
| FOODS_3_090 | 3,357 | 713 | 38 | 750.9 | 4.98% |
| FOODS_3_586 | 1,883 | 474 | 0 | 473.9 | 1.07% |
| FOODS_3_120 | 1,617 | 435 | 0 | 434.1 | 4.02% |
| FOODS_3_252 | 1,405 | 272 | 71 | 342.5 | 4.95% |
| FOODS_3_681 | 1,253 | 230 | 193 | 422.8 | 4.96% |

`FOODS_3_586` is the second busiest item and needs no safety stock, whereas `FOODS_3_681` is fifth and needs 193. Its forecast added up to about 919 units against 1,253 actual, a gap of about 334. Because the reorder point was not handed that gap as a debiased mean, the simulation placed 193 units on the safety stock instead, the only lever the search may move and the smallest integer that brings this item under 5%.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

The scatter makes the point directly: safety stock barely relates to how much an item sells, yet it climbs steeply as the 28-day forecast miss turns more negative.

![Safety stock and the unit shortfall](../02-visualizations/04-class_a_safety_stock.png)

The left panel shows the unit shortfall at the chosen safety stock, with the dashed line at 5%; the bar at zero holds the items that never stocked out, and the rest pile up against the cap, exactly as a search that stops at the first feasible integer should produce. The right panel plots safety stock against holdout units, with `FOODS_3_090` and `FOODS_3_681` labeled. A bigger item does not mean a bigger buffer.

## What I report beside the cap

The cap is the unit shortfall. The two measures below do not replace it, and one of them does not clear 5%.

The **day-level stockout rate** is **722** item-days with a shortfall out of 15,624, about **4.6%**. It is under 5% on this window, although it was never the constraint.

The **cycle stockout share** is **601** of **2,819** cycles, about **21.3%**, nowhere near 5%. The textbook cycle service level, the share of cycles without a stockout, is therefore about **78.7%**, not 95%; a policy that meets the unit cap on this file does not meet a 5% cycle cap. This is precisely the case the plan warned about when it refused to swap the two.

Nor can the window show a stable cycle service level. The median item has **4** cycles and the mean about **5.05**, ranging from **1** to **27**, and **295** items have four cycles or fewer, so a share built on four cycles is really a count. I report it nonetheless; the cap I enforced is the unit shortfall.

## FOODS_3_090

This is the busiest class A item and the live sheet in the workbook. Its mean daily forecast is about **101.84** units, expected lead time demand about **712.89**, order quantity **713**, safety stock **38** and reorder point about **750.89**. It ends with about **167.1** units short out of **3,357** demanded, a shortfall of about **4.98%**, with **3** days stocked out, **5** cycles of which **2** had a stockout, an average on-hand of about **345.9** and a cycle stock of **356.5**.

The item's forecast adds up to about 2,851.5 units against an actual of 3,357, so it runs about 505.5 units low over the 28 days. Safety stock is nonetheless 38, not 505, because whenever the position reaches the reorder point another lot of 713 goes on order; that pipeline is what replaces units, and the 38 is merely the extra the cap required on top of the rule.

The opening on-hand is about 750.9 units, and the first receipt arrives on 2016-05-02. The first seven days of actual add up to **904**, which the opening balance cannot cover, so the item stocks out before the first receipt even with 38 units of safety stock.

The shortfall lands on three days, 2016-04-30, 2016-05-01 and 2016-05-13. Orders go out on day indexes 0, 5, 12, 18 and 25, one lot each, and two of the five cycles contain a stockout; on this item, therefore, the cycle stockout share is 2 in 5 while the unit shortfall sits just under 5%. Same item, different score.

A safety stock of 37, the integer just below, leaves about 168.1 units short, a shortfall of about **5.008%**, which fails the strict cap. Its average on-hand, about 345.73, is slightly lower than at 38, about 345.91, so the objective would have taken 37 had 37 been feasible; it is not. A safety stock of 0, which is also the normal-loss candidate for this item, gives a shortfall of about 16.3%. The full enumeration, from 0 to 2,645, is on `Example_search` in the workbook, and its minimum feasible safety stock is 38, matching the Python choice.

## The workbook

`01-reports/07-construct-solver.xlsx` has four sheets.

`Example_FOODS_3_090` is the model. Safety stock in B8 is the decision; average end-of-day on-hand in B11 is the objective, computed by formula from the 28-day simulation beneath it; and the shortfall in B14, units short over units demanded, is held strictly under 0.05. The order quantity is `ROUNDUP` of mean daily `lgbm` times 7, at least 1, and a Solver run should change neither it, the lead time, the forecast nor the actuals. The named ranges are `SafetyStock`, `AvgOnHand`, `FillRate`, `OrderQty` and `ReorderPoint`. I recalculated that sheet outside Python, and at a safety stock of 38 the largest gap between the formula results and the Python trace was 0 to eight decimal places.

`Example_search` is the integer enumeration for this item, with values from Python and formulas that flag the cap and select the minimum feasible safety stock. `Class_A` has one row per item, with safety stock as the decision and the reorder point, shortfall, half-batch and cap flag computed by formula, although editing a safety stock there does not rerun 558 simulations; its items-missing-cap formula counted 0 on recalculation. `Notes` holds the Solver setup.

I did not run Excel Solver, because no Solver binary was available, and I did not invent a Solver answer. The integers are the Python enumeration, written into the decision cells so that the sheet shows the same policy as the CSV.

To run Solver on the example sheet, minimize `AvgOnHand` by changing `SafetyStock`, an integer at or above 0, with the shortfall under the cap. The Solver dialog offers `<=` but no strict `<`, so the practical constraint is a shortfall `<= 0.049999`. Use **Evolutionary**, because the simulation is a step function of safety stock; **GRG Nonlinear** assumes a smooth function and can stall on a flat step between integers, and simplex does not apply, since lost sales do not make a linear program.

## What this stage does not do

This stage sets no class B or C policy, does not debias `lgbm`, derives no per-item sigma from four blocks and does not treat a service factor as the answer. The order quantity stays fixed inside the search, and there is no alternative lead time, no lead time variability, no historical on-hand and no dollar cost. What it delivers is a class A policy that clears the unit cap on this window, with its weaker cycle-level service stated beside it rather than hidden.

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
