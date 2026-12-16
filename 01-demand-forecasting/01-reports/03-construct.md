# Construct: FOODS at CA_3, 28-day forecast

PACE stage: **Construct**. This is where I fit the seasonal naive baseline and one LightGBM model and score both on the holdout. It isn't the executive report or the dashboard, since those belong to Execute.

Every figure here comes from one run of `04-src/02-construct_forecast.py` on the local raw files. The metrics are in `03-data/02-processed/19-ca3_foods_metrics.csv`, the row-level forecasts in `03-data/02-processed/20-ca3_foods_holdout_predictions.csv`, and the raw CSVs stay git-ignored. The CSVs store every score as a ratio (0.649 rather than 64.9%), and on this page I write them as percents rounded to one decimal so they are easier to read.

## What I built

The scope is the cut Analyze recommended, and the plan's rules still apply in full. The series are FOODS at store CA_3 only, **1,437** items with one series each, and the script stops if that count is anything else. The target is daily unit sales. The holdout is `d_1914` to `d_1941`, which is **2016-04-25 (Monday) to 2016-05-22 (Sunday)**, or 28 days, and the script confirms that window from `calendar.csv` instead of assuming it. Training labels come from `d_1` to `d_1913` only, and the first target day with every sales feature filled is `d_56`, because a 28-day rolling window that ends at lag 28 reaches back 55 days.

The **baseline** is the seasonal naive, lag-28, so each holdout day's forecast is that item's actual from 28 days earlier, the same weekday four weeks back. For this horizon the source days are `d_1886` to `d_1913`, the 28 days right before the holdout, which means no holdout actual is ever used. The **stronger model** is LightGBM, direct multi-step, with one pooled model for all 1,437 items fit with `lightgbm.train` (the native API, LightGBM 4.7.0). It isn't a separate model per item and it isn't a recursive forecast.

| File | What it is |
|---|---|
| `04-src/02-construct_forecast.py` | The fit, the scores, the charts and the one-item workbook |
| `03-data/02-processed/20-ca3_foods_holdout_predictions.csv` | 40,236 rows: `item_id`, `day`, `actual`, `baseline`, `lgbm` |
| `03-data/02-processed/19-ca3_foods_metrics.csv` | MAPE, WAPE and bias, overall and by weekday |
| `02-visualizations/06-ca3_foods_forecast_vs_actual.png` | Daily total actual vs both forecasts |
| `02-visualizations/07-ca3_foods_daily_error.png` | Daily total forecast minus actual for both models |
| `01-reports/07-ca3_foods_one_item_forecast.xlsx` | The highest-volume item, baseline vs LightGBM |

The 40,236 rows are simply 1,437 items × 28 days.

## Why these features

Sales features are limited to lags of 28 or more, because at a 28-day horizon yesterday's units aren't known yet, so they can't go into the model.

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

`wday` and `month` are categorical so the tree doesn't treat Saturday (1) as "less than" Friday (7).

There is no `item_id` column, because each series' level comes in through its own lags. On the refit model, gain ranked the features in this order: `roll_mean_28_ending_lag28`, `roll_mean_7_ending_lag28`, `lag_28`, `sell_price`, `month`, `lag_42`, `lag_35`, `wday`, `snap_CA`, `event_flag`. The event flag was barely used, but that ranking describes this one fit, so it isn't a claim that events never matter.

Holdout prices were complete (0% missing), and weeks before an item was listed stay missing in training instead of getting a later price.

## Leakage rule

A sales feature for target day `t` can only use units from day `t minus k` when `k ≥ 28`. Both rolling means **end** on the lag-28 day, so neither one includes lags 1 to 27, which would sit inside the horizon of a forecast made 28 days ahead. That is exactly the leak this rule is there to stop.

The forecast is direct multi-step, not recursive, so the same columns get filled for all 28 holdout days from history that ends on `d_1913`. The newest sales day any holdout feature reads is the lag-28 day of `d_1941`, which is `d_1913`, and the script raises an error if that check fails. On top of that, the holdout `lag_28` column gets checked against the sales matrix shifted by 28. Calendar fields describe the target day's own calendar and the price is the target week's price, so neither is computed from sales inside the horizon.

Holdout actuals are never training labels. I chose the tree count on an earlier slice that also comes before the holdout, `d_1886` to `d_1913`, with 2,629,710 training rows before that slice and 40,236 rows inside it. Early stopping watches L2 on that slice with a patience of 40 rounds and a cap of 400 trees, and the best iteration in the log was **82**, with a validation L2 of about **12.24**. The model I scored is a refit of **82** trees on every feature-complete day from `d_56` to `d_1913`, early-stopping slice included, so the holdout is in neither fit.

The other settings were fixed before I saw the holdout score: L2 regression, learning rate 0.05, 63 leaves, `min_child_samples` 100, a bagging fraction of 0.8 on every tree, feature fraction 1 and seed 42. Predictions below 0 get clipped to 0, and this run clipped **0** of the 40,236 holdout predictions. Lags 1 to 27 are never built recursively or used.

## Metrics

The definitions apply to item-days, not to the daily total and not averaged per item first. **MAPE** is the mean of `|forecast - actual| / actual` on item-days with **actual > 0**, since a zero actual leaves the ratio undefined, so those days only drop out of MAPE. **WAPE** is the sum of `|forecast - actual|` over the sum of actual, with zeros kept in, which makes it the volume-weighted score where a high-unit miss moves the result more than a one-unit miss. **Bias** is the sum of `(forecast - actual)` over the sum of actual, so a positive value means the forecast is high in total units and a negative one means it is low.

The holdout has **109,870** actual units across **40,236** item-days. Of those, **25,302** have actual > 0 and go into MAPE, and the other **14,934** are zeros, left out of MAPE only. Each weekday shows up 4 times in a 28-day window, so each weekday row covers 1,437 × 4 = **5,748** item-days.

### Overall

| Model | MAPE (actual > 0) | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive (lag-28) | 87.8% | 77.7% | +1.1% | 85,369 | +1,175 |
| LightGBM | 56.3% | 64.9% | +2.6% | 71,314.0 | +2,824.6 |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

**LightGBM beat the baseline on WAPE and on MAPE.** WAPE is the volume-weighted comparison the plan asked for, and absolute error fell from 85,369 units to about 71,314.

**LightGBM didn't win on bias, though.** Both forecasts run high in total, with the baseline high by 1,175 units (+1.1%) and LightGBM high by about 2,825 units (+2.6%). A lower absolute error with a higher total is still an over-forecast, so it is no reason to call the model unbiased.

MAPE comes out much bigger than WAPE for both models because it is a plain average over item-days, and lots of those are small counts. A 1-unit miss on a day that sold 1 unit is a 100% MAPE error, which is why MAPE should never lead a conversation with a manager.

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

LightGBM's WAPE is lower on every weekday, but its bias isn't. Thursday is the high side at +10.7% and Sunday the low side at -4.2%, while the baseline's Sunday bias is positive at +6.2%, and Sunday is also the biggest weekday in this window with 19,254 actual units.

## One item in Excel

`01-reports/07-ca3_foods_one_item_forecast.xlsx` covers **FOODS_3_090**, department **FOODS_3**, store **CA_3**. I picked it as the FOODS item at CA_3 with the most units on `d_1` to `d_1913` (**250,502** training units), so holdout units played no part in the choice, and the holdout then sold **3,357** units with all 28 days positive.

The workbook holds the 28 holdout days (actual, lag-28 and LightGBM), a line chart, the 28 source days the baseline copies (2016-03-28 to 2016-04-24) and this item's scores. Its first holdout day matches the worked example in Analyze: on **2016-04-25** the actual was **133** and the lag-28 baseline was **61**, which is the actual on 2016-03-28, while LightGBM forecast about **81.7** for that day.

These are the scores on this item alone, from the Item metrics sheet:

| Model | MAPE | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive | 20.3% | 19.7% | -8.0% | 663 | -267 |
| LightGBM | 19.5% | 21.3% | -15.1% | 715.0 | -505.5 |

**On this item, LightGBM loses on WAPE.** The baseline's absolute error is 663 units against about 715 for LightGBM, even though LightGBM's MAPE is a bit lower. Both forecasts run low here and LightGBM runs lower (-15.1% against -8.0%), which means the overall win isn't a win on the busiest series, since the pooled model gets pulled along by the other 1,436 items.

## What the charts show

![CA_3 FOODS daily actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

The lines are sums across all 1,437 items, not one item, and both forecasts keep the weekend peak. The baseline's biggest daily miss in this window is on Sunday **2016-05-08**, with actual **4,327**, baseline **5,453** (error **+1,126**) and LightGBM about **4,827.5** (error about **+500.5**). LightGBM's biggest shortfall is on the last day, Sunday **2016-05-22**, with actual **5,069**, LightGBM about **4,399.3** (error about **-669.7**) and baseline **4,698** (error **-371**).

![CA_3 FOODS daily total error](../02-visualizations/07-ca3_foods_daily_error.png)

The error chart plots daily total forecast minus daily total actual, so a point above zero is a day where the forecast was high. It covers the same 28 days, it is not a new model.

## What Execute should say to a manager

Execute should say this and nothing more. On food at CA_3, for the 28 days ending 2016-05-22, a LightGBM model beat a same-weekday-four-weeks-ago copy on volume-weighted absolute error, with a WAPE of 64.9% against 77.7%. The absolute miss was about 71,314 units against 85,369, on 109,870 units actually sold. Both forecasts came out high in total, the copy by 1,175 units and LightGBM by about 2,825, because lower absolute error is not the same thing as an unbiased forecast.

MAPE on days that sold at least one unit was 56.3% for LightGBM and 87.8% for the copy. It looks worse than WAPE because small item-days count as much as big ones, and because the 14,934 of 40,236 item-days that sold nothing are left out of MAPE.

The busiest item, FOODS_3_090, is the exception I already measured: on that series the four-week copy had the lower WAPE (19.7% against 21.3%), so a buyer shouldn't be told the model is better on every item.

This is one category, one store and one 28-day origin, so it isn't a score for the other California stores or for household and hobbies, and no dollar saving, service level change or safety stock cut should be attached to these numbers. Whether the remaining unit error is small enough to change a replenishment buffer is a later decision (inventory is project 02), not something this page answers. Execute can show the daily chart and the metrics table, but it shouldn't refit the model or widen the scope on the executive page.

## What this file does not claim

I want the limits stated plainly so the result is read for what it is. No dollar impact is claimed, because none was calculated. LightGBM isn't claimed to be unbiased, since its bias is positive overall, and it isn't claimed to win on the highest-volume item, because on WAPE it doesn't. Nothing is claimed about CA_1, CA_2, CA_4, HOUSEHOLD or HOBBIES, since those series weren't fit. Finally, the early-stopping slice (`d_1886` to `d_1913`) sits inside the refit, so the tree count was chosen on days the final model also trains on. The holdout played no part in that choice, so this limits how clean the tree count is, but it isn't a leak of holdout actuals.

Put together, it is a real but bounded improvement: lower volume-weighted error on one slice, with a modest over-forecast that Execute has to report right next to it.
