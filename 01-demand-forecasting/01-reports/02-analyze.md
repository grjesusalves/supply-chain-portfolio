# Analyze: California demand (Walmart M5)

PACE stage: **Analyze**. This page describes the California slice of the M5 files and stops there on purpose. It doesn't fit LightGBM, Prophet or even the lag-28 baseline, and it reports no forecast score, because all of that belongs to Construct.

The checks below are the ones [the plan](01-plan.md) said Analyze would confirm, and the page ends with my recommendation on the grain Construct should start with. Every figure comes from `04-src/01-analyze_ca.py`, run on the local raw files rather than a fresh download, so the summary tables sit in `03-data/02-processed/`, the charts in `02-visualizations/`, and the raw CSVs stay git-ignored.

## What I checked

I filtered `sales_train_evaluation` to `CA_1`, `CA_2`, `CA_3` and `CA_4` and joined each `d_` column to `calendar.csv` to get back the date, weekday, Walmart week and `snap_CA`. Then I compared the overlap with `sales_train_validation` and measured zeros, the weekday shape, the monthly level, SNAP, store and category volume, and whether `sell_prices` covers those item-store-weeks. No model is fit anywhere on this page.

## 1. Shape

| Check | Result |
|---|---|
| Item-store series | **12,196** |
| Distinct items | **3,049**, the same 3,049 in each of the four stores |
| Other California stores | None, `state_id` is only `CA` |
| Day columns | `d_1` to `d_1941` (**1,941** days) |
| `d_1` | **2011-01-29**, Saturday, Walmart week 11101 |
| `d_1941` | **2016-05-22**, Sunday, Walmart week 11617 |
| Missing day cells | **0** of 23,672,436 |
| Zero-sale cells | **15,621,951** of 23,672,436 (**66.0%**) |
| Series that never sell | **0** |
| Cells before the series' first sale | **5,149,759** (33.0% of all zero cells) |
| Total CA units | **29,196,717** (about **15,042** units per day) |
| Validation vs evaluation on `d_1` to `d_1913` | **0** mismatched cells across all 12,196 series |

The plan expected 3,049 × 4 = 12,196 series, and that is exactly what the filter returns. The validation file holds the same history minus the last 28 days, and on the overlapping days the two files agree exactly once rows are matched on `item_id` plus `store_id` (the `id` suffix is `_evaluation` in one file and `_validation` in the other).

A zero isn't one thing, though, and treating it as one would hurt every score that follows. Some zeros are days before the item was even listed, and as the price check below shows, those weeks carry **0** units. Others are days after listing when the item just didn't sell, and a few fall on Christmas, which is closer to a shutdown than a demand observation. The file doesn't say which of the remaining zeros were stockouts, so I don't call every zero a demand zero.

No date has a zero total across all four stores together. Christmas comes closest, and even it isn't clean:

| Date | Weekday | CA_1 | CA_2 | CA_3 | CA_4 | State total |
|---|---|---:|---:|---:|---:|---:|
| 2011-12-25 | Sunday | 0 | 7 | 1 | 0 | 8 |
| 2012-12-25 | Tuesday | 0 | 2 | 4 | 0 | 6 |
| 2013-12-25 | Wednesday | 0 | 2 | 3 | 0 | 5 |
| 2014-12-25 | Thursday | 0 | 6 | 0 | 0 | 6 |
| 2015-12-25 | Friday | 0 | 2 | 4 | 0 | 6 |

`CA_1` and `CA_4` record 0 on all five Christmas days, `CA_2` never has a store total of 0, and `CA_3` is 0 only on 2014-12-25. Those five days aren't why the zero share sits at 66%, but they are enough of a reason not to read December 25 as ordinary demand.

## 2. Weekly seasonality

This table averages the **statewide daily total** by weekday. Walmart's week starts on Saturday (`wday` 1), and the span has 278 Saturdays and Sundays and 277 of every other weekday.

| Weekday | Days | Total units | Average units per day |
|---|---:|---:|---:|
| Saturday | 278 | 5,068,641 | 18,232.5 |
| Sunday | 278 | 5,145,010 | 18,507.2 |
| Monday | 277 | 4,040,743 | 14,587.5 |
| Tuesday | 277 | 3,680,138 | 13,285.7 |
| Wednesday | 277 | 3,586,412 | 12,947.3 |
| Thursday | 277 | 3,598,892 | 12,992.4 |
| Friday | 277 | 4,076,881 | 14,718.0 |

Sunday is the peak and Wednesday the low point, with Sunday's average about **1.43 times** Wednesday's. Against the all-days average of about 15,042, Sunday sits at 1.23 and Wednesday at 0.86, so Saturday belongs with Sunday rather than with midweek, and Friday and Monday are the shoulders.

The same shape shows up when I correlate the statewide daily total with itself: **0.841** at a lag of 7 days and **0.844** at a lag of 28 days. Since 28 days is exactly four weeks, lag 28 lands on the same weekday, so on the state total it keeps the weekly pattern just as well as lag 7 does. That is the descriptive fact behind the baseline, but it isn't a fitted model, and it describes the aggregate series rather than each item.

![Average California units by weekday](../02-visualizations/02-ca_weekday_seasonality.png)

## 3. Trend

All four stores record positive units on 2011-01-29 and on 2016-05-22, so no store opens inside the file in a way that could look like a level break. The level still moves, though. The table shows average units per day by year, where 2011 starts on January 29 (337 days) and 2016 ends on May 22 (143 days).

| Year | Days | Total units | Average units per day | Change in average vs prior year |
|---|---:|---:|---:|---:|
| 2011 | 337 | 3,943,802 | 11,702.7 | n/a |
| 2012 | 366 | 5,268,487 | 14,394.8 | +23.0% |
| 2013 | 365 | 5,733,801 | 15,709.0 | +9.1% |
| 2014 | 365 | 5,748,876 | 15,750.3 | +0.3% |
| 2015 | 365 | 5,967,138 | 16,348.3 | +3.8% |
| 2016 (through May 22) | 143 | 2,534,613 | 17,724.6 | +8.4% vs full-year 2015 |

The obvious shift is the early climb from 2011 to 2013, while 2013 to 2014 is almost flat. The fairer way to read 2016 is January to April against January to April of 2015, so a partial May isn't compared with a full one. That gives 2,114,986 units over 121 days in 2016 (about 17,479 a day) against 1,818,718 units over 120 days in 2015 (about 15,156 a day), a change of **+15.3%**, which means the holdout sits on that higher level.

Within each year the monthly pattern repeats, with summer higher and winter lower. In 2015, August averages about 18,247 units a day and January about 14,783, so August is 23.4% above January. December is the weak month, with Christmas inside it, and January 2011 only has 3 days in the file, so it is a short month rather than a demand crash.

![Monthly average daily units](../02-visualizations/03-ca_monthly_trend.png)

What this means for a forecast, even before fitting one, is simple: a method that copies 2011 will sit too low. Lag-28 avoids that, because for the holdout it copies 2016-03-28 to 2016-04-24, which already sits on the 2016 level. A model that only learns one global mean, on the other hand, will smear the summer peak into the spring holdout.

## 4. SNAP

`snap_CA` is on for the **1st to the 10th of every month** in this date range and off otherwise, which gives 64 months × 10 days = **640** SNAP days against **1,301** non-SNAP days. January 2011 is missing days 1 to 10 because the file starts on January 29, so those days are absent from the data, not non-SNAP.

| | Days | Average daily units | Total units |
|---|---:|---:|---:|
| SNAP | 640 | 15,823.4 | 10,126,991 |
| Non-SNAP | 1,301 | 14,657.7 | 19,069,726 |

The SNAP average is about **8.0%** higher (15,823.4 / 14,657.7 minus 1), and that lift is far from evenly shared:

| Category | SNAP average daily units | Non-SNAP average | Lift |
|---|---:|---:|---:|
| FOODS | 10,733.4 | 9,736.0 | **10.2%** |
| HOUSEHOLD | 3,463.5 | 3,342.5 | 3.6% |
| HOBBIES | 1,626.5 | 1,579.3 | 3.0% |

Food moves and household and hobbies barely do. So a California model that drops `snap_CA`, or swaps in `snap_TX` or `snap_WI`, will dump that food miss onto the first ten days of every month, and the holdout itself has 10 straight SNAP days, **2016-05-01 to 2016-05-10**.

![SNAP vs non-SNAP by category](../02-visualizations/04-ca_snap_by_category.png)

## 5. Intermittency, and why it hurts MAPE

Here "sells on a day" means more than zero units, and I call a series intermittent if it sells on fewer than half of its days.

| Slice | Series | Fewer than half of all 1,941 days | Share | Fewer than half of days after the first sale | Share | Median share of days with a sale, after first sale |
|---|---:|---:|---:|---:|---:|---:|
| All CA | 12,196 | 9,145 | 75.0% | 7,679 | 63.0% | 40.6% |
| FOODS | 5,748 | 3,826 | 66.6% | 2,951 | 51.3% | 49.2% |
| HOUSEHOLD | 4,188 | 3,374 | 80.6% | 2,918 | 69.7% | 34.6% |
| HOBBIES | 2,260 | 1,945 | 86.1% | 1,810 | 80.1% | 25.1% |

Listing timing explains part of this, but not all of it. Even after each series' own first sale, 7,679 of 12,196 series (63%) still sell on fewer than half of the remaining days. The median series is positive on about 29% of all days and on about 41% of days after it starts. Hobbies are the thin end, with the median hobby series selling on about a quarter of days after its first sale, while food sits closer to a coin flip than to something that sells every day. By category, the zero share of cells is **60.1%** for FOODS, **69.2%** for HOUSEHOLD and **74.9%** for HOBBIES.

![Share of zero-sale item-days by category and store](../02-visualizations/10-zero_share_by_category_and_store.png)

MAPE divides the miss by the actual, so on a zero-actual day the ratio isn't defined, and those days are 15,621,951 of 23,672,436 item-store-days. That means a MAPE that silently drops them only scores the minority of days, and a MAPE that keeps them explodes. On top of that, when the actual is 1 unit a 1-unit miss is a 100% error, and when it is 2 the same miss is 50%, so an intermittent series can post a terrible MAPE on a tiny unit miss while a series that sells every day posts a modest MAPE on a much bigger one. That is why the plan scores MAPE only on positive-actual days, prints the share of days excluded, and puts WAPE (sum of absolute errors over sum of actual units, zeros included) right next to it. This stage still computes none of those scores, it just explains why they were set up that way.

## 6. Store differences

Every store carries the same 3,049 items, but volume is very different.

| Store | Total units | Share of CA units | Zero-cell share |
|---|---:|---:|---:|
| CA_3 | 11,363,540 | 38.9% | 59.4% |
| CA_1 | 7,832,248 | 26.8% | 63.8% |
| CA_2 | 5,818,395 | 19.9% | 68.8% |
| CA_4 | 4,182,534 | 14.3% | 72.0% |

`CA_3` sold about 2.7 times as many units as `CA_4` (11,363,540 / 4,182,534), and the smaller store is also the more intermittent one, with 72% of its cells at zero. One model can be fit across stores, but any score that isn't broken out by store will mostly be describing `CA_3`.

## 7. Category mix

The item id starts with the category, and `cat_id` sits on the row. There are three categories and nothing else.

| Category | Series | Total units | Share of CA units | Zero-cell share |
|---|---:|---:|---:|---:|
| FOODS | 5,748 | 19,535,863 | 66.9% | 60.1% |
| HOUSEHOLD | 4,188 | 6,565,267 | 22.5% | 69.2% |
| HOBBIES | 2,260 | 3,095,587 | 10.6% | 74.9% |

Food is two thirds of the units. Inside food, department `FOODS_3` alone contributes **14,106,481** units, which is **48.3%** of all California units from 3,292 series. `HOBBIES_2` is the small end, with 218,242 units (0.7% of the state) and 88.3% of its cells at zero.

![Units by store and by category](../02-visualizations/05-ca_volume_by_store_and_category.png)

## 8. Price coverage

`sell_prices` has one row per `item_id`, `store_id` and `wm_yr_wk`, so it is a weekly price, not a daily one. For California alone:

| Check | Result |
|---|---|
| CA price rows | **2,708,822** |
| Stores present | **4** (CA_1 to CA_4) |
| Duplicate item-store-week keys | **0** |
| Null prices | **0** |
| Price weeks | **11101 to 11621** |
| Sales weeks (`d_1` to `d_1941`) | **11101 to 11617** (278 weeks) |
| Series with no price row at all | **0** |
| Series whose first price week is after 11101 | **7,681** of 12,196 |
| Series with a price on the last sales week (11617) | **12,196** of 12,196 |
| Item-store-weeks in the sales span | **3,390,488** (12,196 × 278) |
| Of those, with a price | **2,660,038** (coverage **78.5%**) |
| Before the series' first price | **730,450** |
| Interior holes (missing week between first and last price) | **0** |
| Weeks after the last price but still inside the sales span | **0** |
| Price rows on weeks outside the sales span | **48,784** = 12,196 × 4 |
| Units sold on days before the first price week | **0** |

The uncovered share, 730,450 / 3,390,488 or about 21.5%, is entirely "not listed yet". Once a price shows up, every later sales week has one, so there is nothing to interpolate inside an active item's history, and since days before the first price contribute **0** units, the gap lines up with the leading zeros instead of hiding sales. The 48,784 extra rows are the four Walmart weeks after `d_1941` (11618 to 11621), one row per CA series. Those are the unpublished horizon's prices sitting in the file, and I don't use them here.

So Construct can use price as a feature for any week where the row exists, but it shouldn't fill a pre-listing week with a later price and then treat that week as if the item had been on the shelf, because those weeks have no sales.

## Holdout calendar

The last 28 day columns are the test window the plan named, and the calendar confirms it instead of leaving it assumed. `d_1914` to `d_1941` run from **2016-04-25 (Monday) to 2016-05-22 (Sunday)**, with Pesach End (2016-04-30), Orthodox Easter (2016-05-01), Cinco de Mayo (2016-05-05) and Mother's Day (2016-05-08) inside the window, and SNAP running from 2016-05-01 to 2016-05-10 (10 days). On Walmart weeks, **11613** has 5 days (Monday to Friday, partial), **11614 to 11616** have 7 days each, and **11617** has 2 days (Saturday and Sunday, partial).

A weekly executive table that sums 11613 or 11617 and calls it a week will understate volume. The daily score uses all 28 days anyway, so the partial weeks should be marked, not dropped.

## Worked lag-28 example (definition only)

To show the baseline from the plan on a real series, I picked a fast one so the copy isn't a string of zeros: `FOODS_3_090` at `CA_3`, the highest-unit item in the Excel pair I recommend below.

The holdout day `d_1914` (2016-04-25, a Monday) sold **133** units, and its lag-28 forecast is the actual on `d_1886` (2016-03-28, also a Monday), which was **61** units. That source day is inside training, since `d_1913` is the last training day, and the same shift covers the other 27 holdout days, with all the pairs in `03-data/02-processed/17-ca_lag28_example.csv`. This is just the definition made visible. It isn't a score, and one item's 133 versus 61 day says nothing about whether the baseline fails, because scoring it is Construct's job.

## Recommendation for Construct

Construct should prove the pipeline on **FOODS at CA_3** before fitting all 12,196 series. Food is 19,535,863 of 29,196,717 CA units (66.9%) and CA_3 is the biggest store, so together that pair is 1,437 item-store series and **7,625,660** units (26.1% of the state), with only **one** day where the category-store total is zero, 2014-12-25. It is also the Excel workbook pair, one category in one store with a daily total that really shows the weekly shape. If even 1,437 series is too heavy for a first debugging pass, `FOODS_3` (14,106,481 units, 48.3% of CA) is a smaller cut. HOBBIES is the wrong place to start, on the other hand, because 1,945 of its 2,260 series (86%) sell on fewer than half of days, so a bug in the zero handling would be invisible.

The decision grain stays item-store-day for all four stores, rolled up bottom-up, and the first grain to *build* is FOODS, not a separate weekly model. Lag-28 is the right naive baseline, because Sunday averages about 18,507 units against about 12,947 on Wednesday and the state total correlates 0.844 with itself 28 days later against 0.841 at lag 7, so the four-week copy keeps the weekday the plan relied on. On top of that, `snap_CA` should stay on the feature list for food, partial Walmart weeks shouldn't be scored as full weeks, and pre-listing price weeks should stay empty.

Construct and Execute are not done in this file, by design. What this stage gives instead is a measured starting point, which means the slice, the baseline and the traps are all known before I trust a single model.
