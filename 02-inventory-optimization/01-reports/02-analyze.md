# Analyze: CA_3 food inventory (volume and forecast error)

PACE stage: **Analyze**. Of the 1,437 food items in the CA_3 holdout, 558 carry 80% of the units, and on those 558 the planning forecast runs low rather than high; this page establishes both facts. It applies the class rule the plan already fixed and measures how far the forecast sits from what sold. It contains no reorder point, safety stock, order quantity, Solver solution or simulation, and it does not reopen the [plan's decisions](01-plan.md#decisions).

## What I counted

The only input is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, which I checked directly rather than reusing a rounded number from the plan. Its columns are `item_id`, `day`, `actual`, `baseline` and `lgbm`, without missing values, and the grid is complete: **1,437** items, **28** days and **40,236** rows, running from **2016-04-25 to 2016-05-22** without gaps. Every measure in it is daily unit sales.

The planning forecast is **`lgbm`**, `actual` is what sold, and `baseline` is project 01's seasonal naive, kept only so that the comparison can be recomputed on the same rows. I never treat `actual` as the demand a buyer expected on 2016-04-24.

I did not open `sell_price`. The shelf price is what the shopper paid, not what the unit cost the retailer, and there is no holding cost rate to turn a price into a cost of holding; ranking items by units times price, or scoring a miss in dollars, would mean inventing that cost. ABC is therefore ranked on actual holdout units, and everything stays in units.

## How the classes were cut

The plan's rule is cumulative unit volume, not a headcount picked in advance. I rank items by actual holdout units, highest first, where an item's **share** is its units over all **109,870** holdout units and its **cumulative share** is the running total of those shares in rank order. When two items have the same count, ascending `item_id` merely orders the file; it is not a rank.

**Class A** is every item with at least as many holdout units as the first item whose cumulative share reaches 80%. That item is included, because stopping one item earlier would leave the class short of 80%, and so is every other item with the same count, because splitting the tie would let `item_id` rather than units decide membership. **Class B** applies the same rule to the remainder, up to 95% plus the whole tie at that volume, and **class C** is everything else. None of it is ranked on retail value. The counts and shares are in `03-data/02-processed/02-abc_class_summary.csv`.

| Class | Items | Share of items | Holdout units | Share of units |
|---|---:|---:|---:|---:|
| A | 558 | 38.8% | 88,230 | 80.3% |
| B | 472 | 32.8% | 16,486 | 15.0% |
| C | 407 | 28.3% | 5,154 | 4.7% |
| All | 1,437 | 100% | 109,870 | 100% |

The items add up (558 + 472 + 407 = 1,437), and so do the units (88,230 + 16,486 + 5,154 = 109,870).

![Share of items vs share of units by class](../02-visualizations/05-items_vs_units_by_class.png)

The pivotal fact of this stage is that class A is not a small set. It takes **558** items, about 39% of the list, to reach 80% of units. The curve below climbs steeply on the left, since the busiest item alone holds about 3.1% of units, and then keeps climbing for 558 items before class A is complete. This category is not carried by a handful of SKUs.

The 80% line falls inside a tie, which is why the class does not stop at exactly 80%. `FOODS_3_825` is the last item with 50 units, at a cumulative share of 79.99%, so without the next item the class would still fall short. `FOODS_1_044` is the first item whose cumulative share reaches 80%, with 49 units and a cumulative share of 80.04%. Seven items have 49 units, and all seven are class A, the last of them `FOODS_3_819` at 80.30%, which is the class A unit share in the table; placing the later 49-unit items in B would have let `item_id` draw the line.

The 95% line works the same way. `FOODS_2_092` is the first item whose cumulative share reaches 95% (95.02%, with 23 units), and all twenty-one items with 23 units are class B, the last being `FOODS_3_705` at 95.31%. Class C starts at the next lower volume, and the sixteen items with zero holdout units sit in C.

![Cumulative share of holdout units](../02-visualizations/02-abc_cumulative_share.png)

The chart ranks items from busiest to slowest, with horizontal lines at 80% and 95% of units and vertical lines at the last class A item (item 558) and the last class B item (item 1,030). The vertical lines sit slightly past the horizontal ones because the tie at each cutoff stays in its class.

## The busiest items

These ten head `01-abc_classes.csv`, sorted by actual holdout units, and all ten are class A.

| Item | Holdout units | Share | Cumulative share |
|---|---:|---:|---:|
| FOODS_3_090 | 3,357 | 3.06% | 3.06% |
| FOODS_3_586 | 1,883 | 1.71% | 4.77% |
| FOODS_3_120 | 1,617 | 1.47% | 6.24% |
| FOODS_3_252 | 1,405 | 1.28% | 7.52% |
| FOODS_3_681 | 1,253 | 1.14% | 8.66% |
| FOODS_3_288 | 993 | 0.90% | 9.56% |
| FOODS_3_555 | 907 | 0.83% | 10.39% |
| FOODS_3_587 | 876 | 0.80% | 11.19% |
| FOODS_3_714 | 870 | 0.79% | 11.98% |
| FOODS_3_282 | 745 | 0.68% | 12.66% |

After ten items, the cumulative share is still under 13%. The plan listed the first five as context, not as the assortment, and that still holds: class A is all 558 items.

## Forecast error

Daily error is **`lgbm` minus `actual`**, so a positive error means the forecast sat above what sold that day. **Bias in units** is the sum of those daily errors over a scope, and **bias share of units** is that sum over the scope's actual units. **WAPE** is the sum of absolute daily errors over actual units, zeros included, as in project 01. **MAE** is the mean absolute daily error per item-day, and **daily error std** is the sample standard deviation of the signed daily error pooled across a scope; it describes how far one day's forecast sits from that day's actual, which is not the uncertainty of demand over a lead time.

Per item, the same definitions are in `03-data/02-processed/03-forecast_errors.csv`, and the scope rows are in `04-forecast_error_summary.csv`.

| Whole file | Value |
|---|---:|
| Item-days | 40,236 |
| Sum of actual | 109,870 |
| Sum of lgbm | 112,694.6 |
| Sum of absolute error | 71,314.0 |
| Bias, units | +2,824.6 |
| Bias share of units | +2.57% |
| WAPE | 64.91% |
| Baseline sum of absolute error | 85,369 |
| Baseline bias, units | +1,175 |
| Baseline WAPE | 77.70% |
| Baseline bias share of units | +1.07% |

MAE divides the absolute error sum by 40,236 item-days, which gives about 1.77 units per item-day. On these same rows the baseline still has the higher WAPE, and recomputing from the prediction file returns project 01's scores exactly.

Class A, however, points the other way.

| Class A | Value |
|---|---:|
| Items | 558 |
| Item-days | 15,624 |
| Sum of actual | 88,230 |
| Sum of lgbm | 83,209.4 |
| Sum of absolute error | 45,331.5 |
| Bias, units | -5,020.6 |
| Bias share of units | -5.69% |
| WAPE | 51.38% |

On the items that hold 80% of units, `lgbm` runs low, not high. The file-level high bias is simply the sum of the class biases, and those biases do not share a sign.

| Class | Bias, units | Bias share of units | WAPE |
|---|---:|---:|---:|
| A | -5,020.6 | -5.69% | 51.38% |
| B | +1,778.6 | +10.79% | 93.40% |
| C | +6,066.6 | +117.71% | 205.36% |
| All | +2,824.6 | +2.57% | 64.91% |

![Forecast bias by class](../02-visualizations/06-bias_by_class.png)

The three class biases add up to the overall 2,825 units. Class C holds under 5% of units yet carries an enormous high miss, so a single file-level bias does not describe the items for which a reorder point would actually be written. The forecast is nonetheless used as it stands, and no bias is removed before the holdout scores a policy.

## How wide the daily misses are

I measure width here in units per day rather than as a share, because a class can show a lower WAPE and still a wider unit miss, given that WAPE divides by that class's own units.

Across all item-days, MAE is about **1.77** units, pulled up by large misses, while the median item's own MAE is about 1.21. The pooled daily error std is about **3.32** units, against a median item's std of about 1.46. The middle item-day has a signed error of about 0.62, so on a typical row the forecast sits above actual, and about 61% of item-days carry a positive error. Most rows, in other words, run high by a fraction of a unit; the total bias, however, is a sum, not a typical row.

Daily error ranges from about 82 units under to about 60 over. The histogram draws only the 1st to the 99th percentile, about 10.5 under to 7.9 over, so that the body stays readable; the tails are real, and they remain in the summary file even though they fall off the axis.

On class A the unit misses are wider. MAE is about **2.90** units per item-day, with a median item MAE of about 2.10, and the pooled daily error std is about **4.96** units, with a median item std of about 2.56. The middle class A item-day still runs slightly high, by about 0.16 units, with about 52% of item-days positive; the unit-weighted bias is negative nonetheless, because the large misses point down. Both extremes of the whole file are class A days, and the class A 1st and 99th percentiles are about 17.0 under and 10.6 over.

![Daily forecast error](../02-visualizations/03-daily_forecast_error_hist.png)

The two panels share the horizontal scale but not the vertical one, since class A has fewer item-days and a shared count axis would flatten it.

## Seven days, as a description only

The lead time is the plan's assumed **7 days**. Lead time demand uncertainty is **not** the daily standard deviation above, because a 7-day miss is the sum of seven daily misses. I do not treat those days as independent, I do not multiply the daily std by the square root of 7, and I do not turn either spread into a safety stock.

What I did compute is narrower. The 28 holdout days split into four non-overlapping blocks of 7, saved in `03-data/02-processed/05-seven_day_blocks.csv`; overlapping windows would count the same days more than once.

| Block | Start | End | Days |
|---|---|---|---:|
| 0 | 2016-04-25 | 2016-05-01 | 7 |
| 1 | 2016-05-02 | 2016-05-08 | 7 |
| 2 | 2016-05-09 | 2016-05-15 | 7 |
| 3 | 2016-05-16 | 2016-05-22 | 7 |

For each item and block, the 7-day error is the block's sum of `lgbm` minus its sum of `actual`, and the standard deviation below is the sample standard deviation of those block errors. It describes how wide a 7-day miss was on this holdout; it is not a policy.

| Scope | Item-blocks | Mean 7-day error | Std of 7-day error | MAE of 7-day error |
|---|---:|---:|---:|---:|
| All items | 5,748 | +0.49 | 16.06 | 7.07 |
| Class A | 2,232 | -2.25 | 23.97 | 11.87 |

The 5,748 rows are 1,437 items over 4 blocks, and the 2,232 rows are 558 items over 4 blocks. The all-item mean runs high while the class A mean runs low, by about 2.25 units per item per block, in the same direction as the class A daily bias, and the class A 7-day std, about 24 units, is wider than the all-item one. The same blocks describe demand over 7 days as well: overall, the mean 7-day forecast is about 19.61 units per item-block against an actual of about 19.11, while on class A it is about 37.28 against 39.53.

## What is still missing

There is still no unit cost, holding cost rate or order cost, no on-hand position, no receipts and no supplier history, and the 7-day lead time remains an assumption.

Construct comes next. It builds the reorder point and safety stock, sets the order quantity to 7 days of `lgbm`, and tests policies by simulation against the 5% unit fill rate cap, with cycle service and the day-level stockout rate reported beside it.

## What this stage does not do

This stage gives no reorder point, safety stock, simulation, fill rate, Solver model or service factor, does not scale the daily standard deviation into a lead time buffer and does not debias. What it gives Construct is firm ground: a long class A list, and a forecast that runs low exactly where the volume is.

## How to reproduce

From the repo root:

```bash
python 02-inventory-optimization/04-src/01-analyze_inventory.py
```

| Output | What it is |
|---|---|
| `04-src/01-analyze_inventory.py` | The counts and the charts |
| `03-data/02-processed/01-abc_classes.csv` | One row per item, busiest first |
| `03-data/02-processed/02-abc_class_summary.csv` | Item counts and unit shares by class |
| `03-data/02-processed/03-forecast_errors.csv` | Per-item bias, MAE and daily error std |
| `03-data/02-processed/04-forecast_error_summary.csv` | Overall and classes A, B and C |
| `03-data/02-processed/05-seven_day_blocks.csv` | The four 7-day windows |
| `02-visualizations/02-abc_cumulative_share.png` | Cumulative unit curve |
| `02-visualizations/03-daily_forecast_error_hist.png` | Daily error, all items and class A |
