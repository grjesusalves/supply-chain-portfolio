# Construct: FOODS at CA_3, 28-day forecast

PACE stage: **Construct**. On 1,437 food items at Walmart's largest California store, I fit the seasonal naive baseline and one LightGBM model and scored both on the same 28-day holdout. The executive report and the dashboard belong to Execute.

Every figure comes from one run of `04-src/02-construct_forecast.py` on the local raw files. The metrics live in `03-data/02-processed/19-ca3_foods_metrics.csv` and the row-level forecasts in `20-ca3_foods_holdout_predictions.csv`; both store scores as ratios (0.649 rather than 64.9%), which this page writes as percents to one decimal.

## What I built

The scope is the cut Analyze recommended, and the plan's rules apply in full. The series are FOODS at store CA_3 only, **1,437** items with one series each, and the script stops if the count differs. The target is daily unit sales. The holdout is `d_1914` to `d_1941`, that is, **2016-04-25 (a Monday) to 2016-05-22 (a Sunday)**, which the script confirms from `calendar.csv` rather than assuming. Training labels come from `d_1` to `d_1913` only, and the first target day with every sales feature filled is `d_56`, because a 28-day rolling window that ends at lag 28 reaches 55 days into the past.

The **baseline** is the lag-28 seasonal naive: each holdout day receives the item's actual from the same weekday four weeks earlier, drawn from `d_1886` to `d_1913`, the 28 days immediately before the holdout, so no holdout actual is ever used. The **stronger model** is a single pooled LightGBM for all 1,437 items, fit with `lightgbm.train` (the native API, LightGBM 4.7.0) as a direct multi-step forecast; it is neither one model per item nor a recursive forecast.

| File | What it is |
|---|---|
| `04-src/02-construct_forecast.py` | The fit, the scores, the charts and the one-item workbook |
| `03-data/02-processed/20-ca3_foods_holdout_predictions.csv` | 40,236 rows: `item_id`, `day`, `actual`, `baseline`, `lgbm` |
| `03-data/02-processed/19-ca3_foods_metrics.csv` | MAPE, WAPE and bias, overall and by weekday |
| `02-visualizations/06-ca3_foods_forecast_vs_actual.png` | Daily total actual vs both forecasts |
| `02-visualizations/07-ca3_foods_daily_error.png` | Daily total forecast minus actual for both models |
| `01-reports/07-ca3_foods_one_item_forecast.xlsx` | The highest-volume item, baseline vs LightGBM |

The 40,236 rows are simply 1,437 items over 28 days.

## Why these features

Sales features are restricted to lags of 28 days or more. At a 28-day horizon, yesterday's units are not yet known, and a feature that pretends otherwise is a leak.

| Feature | What it is | Why it is here |
|---|---|---|
| `lag_28` | Units on the same weekday four weeks before the target day | It is the seasonal naive forecast itself, and the most recent same-weekday actual that is always already observed 28 days ahead |
| `lag_35` | Same weekday five weeks back | A second week, so one odd week isn't the whole story |
| `lag_42` | Same weekday six weeks back | A third point on the weekly cycle, still outside the horizon |
| `roll_mean_7_ending_lag28` | Mean of the 7 days ending on the lag-28 day | The latest fully known week, next to the single lag-28 point |
| `roll_mean_28_ending_lag28` | Mean of the 28 days ending on the lag-28 day | A month of level, shifted along with the target day |
| `wday` | Walmart weekday of the target day (1 = Saturday up to 7 = Friday), categorical | Known from the calendar ahead of time, and Analyze showed Sunday is the peak and Wednesday the low point |
| `month` | Month of the target day, categorical | Known ahead, and it carries the level within the year without using a future sales total |
| `snap_CA` | 1 on California SNAP days (the 1st to the 10th) | Known ahead. Analyze showed food moves more than household or hobbies on these days, and the holdout includes 2016-05-01 to 2016-05-10 |
| `event_flag` | 1 if `event_name_1` or `event_name_2` is filled | Known ahead. One flag, not one column per holiday |
| `sell_price` | Price of this item at CA_3 for the Walmart week that contains the target day | Comes from `sell_prices` when that week has a row. A price can change demand, and it isn't a sales lag |

`wday` and `month` enter as categories, so that the tree does not treat Saturday (1) as 'less than' Friday (7). There is no `item_id` column, given that each series' level arrives through its own lags. On the refit model, gain ranked the features as follows: `roll_mean_28_ending_lag28`, `roll_mean_7_ending_lag28`, `lag_28`, `sell_price`, `month`, `lag_42`, `lag_35`, `wday`, `snap_CA` and `event_flag`. The event flag was barely used; that ranking, however, describes this one fit, not a law that events never matter. Holdout prices were complete, and weeks before an item's listing stay missing in training instead of borrowing a later price.

## Leakage rule

A sales feature for target day `t` may only use units from day `t minus k` when `k` is at least 28. Both rolling means **end** on the lag-28 day, so neither includes lags 1 to 27, which would fall inside the horizon of a forecast made 28 days ahead.

Because the forecast is direct rather than recursive, the same columns are filled for all 28 holdout days from a history that ends on `d_1913`. The newest sales day any holdout feature reads is the lag-28 day of `d_1941`, which is `d_1913`, and the script raises an error if that check fails; moreover, the holdout `lag_28` column is checked against the sales matrix shifted by 28. Calendar fields describe the target day itself and the price is the target week's price, so neither is computed from sales inside the horizon.

Holdout actuals are never training labels. I chose the number of trees on an earlier slice that also precedes the holdout, `d_1886` to `d_1913`, with 2,629,710 training rows before it and 40,236 rows inside it. Early stopping watched L2 on that slice with a patience of 40 rounds and a cap of 400 trees, and the best iteration was **82**, with a validation L2 of about **12.24**. The scored model is a refit of **82** trees on every feature-complete day from `d_56` to `d_1913`, slice included, so the holdout sits in neither fit.

The remaining settings were fixed before I saw any holdout score: L2 regression, a learning rate of 0.05, 63 leaves, `min_child_samples` of 100, a bagging fraction of 0.8 on every tree, a feature fraction of 1 and seed 42. Negative predictions are clipped to zero, and this run clipped **0** of the 40,236.

## Metrics

All three definitions apply to item-days. **MAPE** is the mean of `|forecast - actual| / actual` over item-days with **positive actuals**, since a zero actual leaves the ratio undefined. **WAPE** is the sum of `|forecast - actual|` over the sum of actuals, zeros kept, so a high-volume miss moves it more than a one-unit miss. **Bias** is the sum of `(forecast - actual)` over the sum of actuals, positive when the forecast runs high in total units.

The holdout contains **109,870** actual units across **40,236** item-days. Of those, **25,302** have positive actuals and enter MAPE; the other **14,934** are zeros, excluded from MAPE only. Each weekday appears 4 times in the window, so each weekday row covers 1,437 items over 4 days, or **5,748** item-days.

### Overall

| Model | MAPE (actual > 0) | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive (lag-28) | 87.8% | 77.7% | +1.1% | 85,369 | +1,175 |
| LightGBM | 56.3% | 64.9% | +2.6% | 71,314.0 | +2,824.6 |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

**LightGBM beats the baseline on WAPE and on MAPE.** WAPE is the volume-weighted comparison the plan asked for, and absolute error falls from 85,369 units to about 71,314.

**On bias, however, LightGBM loses.** Both forecasts run high in total, the baseline by 1,175 units (1.1%) and LightGBM by about 2,825 units (2.6%). A lower absolute error with a higher total is still an over-forecast, and it gives no grounds for calling the model unbiased.

MAPE comes out far larger than WAPE for both models because it is a plain average over item-days, many of them small counts; a one-unit miss on a day that sold one unit is a 100% error. That is why MAPE should never lead a conversation with a manager.

### By weekday

| Weekday | Sum of actual | Naive MAPE | Naive WAPE | Naive bias | LightGBM MAPE | LightGBM WAPE | LightGBM bias |
|---|---:|---:|---:|---:|---:|---:|---:|
| Saturday | 17,450 | 90.4% | 74.0% | +4.0% | 58.2% | 61.2% | +2.8% |
| Sunday | 19,254 | 89.5% | 76.2% | +6.2% | 55.7% | 60.5% | -4.2% |
| Monday | 16,532 | 83.6% | 76.2% | -5.9% | 53.4% | 63.0% | -1.1% |
| Tuesday | 14,431 | 89.5% | 81.2% | +2.5% | 56.2% | 66.1% | +6.0% |
| Wednesday | 14,387 | 86.2% | 79.3% | -4.0% | 56.0% | 67.8% | +2.8% |
| Thursday | 13,309 | 85.5% | 80.7% | +1.4% | 57.2% | 71.0% | +10.7% |
| Friday | 14,507 | 89.7% | 78.1% | +2.0% | 57.8% | 67.7% | +4.3% |

![WAPE by weekday](../02-visualizations/09-wape_by_weekday.png)

LightGBM's WAPE is lower on every weekday; its bias is not. Thursday is the high extreme at 10.7% and Sunday the low extreme at 4.2% below actual, while the baseline's Sunday bias is positive at 6.2%, on the busiest weekday of the window, with 19,254 actual units.

## One item in Excel

[07-ca3_foods_one_item_forecast.xlsx](07-ca3_foods_one_item_forecast.xlsx) covers **FOODS_3_090**, department **FOODS_3**, store **CA_3**. I chose it as the FOODS item at CA_3 with the most units on `d_1` to `d_1913`, **250,502** training units, so holdout sales played no part in the choice; the holdout then sold **3,357** units, with all 28 days positive.

The workbook holds the 28 holdout days (actual, lag 28 and LightGBM), a line chart, the 28 source days the baseline copies (2016-03-28 to 2016-04-24) and the item's scores. Its first holdout day matches the worked example in Analyze: on **2016-04-25** the actual was **133**, the baseline **61** and LightGBM about **82**.

These are the scores on this item alone, from the Item metrics sheet.

| Model | MAPE | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive | 20.3% | 19.7% | -8.0% | 663 | -267 |
| LightGBM | 19.5% | 21.3% | -15.1% | 715.0 | -505.5 |

**On this item, LightGBM loses on WAPE.** The baseline's absolute error is 663 units against about 715 for LightGBM, although LightGBM's MAPE is slightly lower. Both forecasts run low here, and LightGBM runs lower, 15.1% against 8.0%. The aggregate win, in other words, is not a win on the busiest series, because a pooled model is pulled along by the other 1,436 items.

## What the charts show

![CA_3 FOODS daily actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

The lines are sums across all 1,437 items, and both forecasts keep the weekend peak. The baseline's largest daily miss falls on Sunday **2016-05-08**, Mother's Day, with an actual of **4,327**, a baseline of **5,453** (1,126 too high) and LightGBM at about **4,828** (about 501 too high). LightGBM's largest shortfall falls on the last day, Sunday **2016-05-22**, with an actual of **5,069**, LightGBM at about **4,399** (about 670 too low) and the baseline at **4,698** (371 too low).

![CA_3 FOODS daily total error](../02-visualizations/07-ca3_foods_daily_error.png)

The error chart plots the daily total forecast minus the daily total actual, so a point above zero marks a day on which the forecast ran high.

## What Execute should say to a manager

On food at CA_3, over the 28 days ending 2016-05-22, LightGBM beat the same-weekday copy on volume-weighted error, 64.9% against 77.7% WAPE, missing about 71,314 units against 85,369 on 109,870 sold. Both forecasts ran high in total, and LightGBM ran higher. MAPE on days with sales was 56.3% against 87.8%. On the busiest item, FOODS_3_090, the copy won (19.7% against 21.3% WAPE). The result covers one category, one store and one origin, and carries no dollar saving.

## What this page does not claim

No dollar impact is claimed, because none was calculated. LightGBM is not claimed to be unbiased, since its total bias is positive, nor to win on the highest-volume item, where it loses on WAPE. Nothing is claimed about CA_1, CA_2, CA_4, HOUSEHOLD or HOBBIES, which were not fit. Finally, the early-stopping slice sits inside the refit, so the tree count was chosen on days the final model also trains on; the holdout played no part in that choice, which limits how clean the tree count is without leaking a single holdout actual.

The improvement is real, but it is bounded: lower volume-weighted error on one slice, accompanied by a modest over-forecast that must be reported beside it.
