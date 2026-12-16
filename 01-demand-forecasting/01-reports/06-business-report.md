# Business report: forecasting food demand at Walmart store CA_3

This report is the Execute deliverable, written for a replenishment planner and for a hiring manager who wants more than the two-minute page (that shorter page is [04-execute.md](04-execute.md)). Nothing here refits a model, and nothing here should be read as a dollar saving.

## Situation

Walmart's M5 file records daily unit sales for 3,049 items across ten stores. Replenishment orders **units**, not dollars, and it orders them by item and store, so a category manager can then read the same forecast once it is added up.

California has four stores, and the patterns are strong. Across all California categories **Sunday** is the peak weekday and Wednesday the low point, and **SNAP** days (the 1st to the 10th of each month) lift food by about **10%** while barely moving household and hobbies. **CA_3** is the biggest California store. Most importantly, about **66%** of California item-days are zeros, so a percentage error that divides by actual sales is a bad headline, because it either explodes or quietly ignores most days. That is why the score to quote is **WAPE**, total absolute error over total actual units.

![Share of zero-sale item-days by category and store](../02-visualizations/10-zero_share_by_category_and_store.png)

The finished model doesn't cover all of that ground, though. It covers **FOODS at CA_3** only.

## Approach

The work follows PACE, and each stage did one job. **Plan** fixed the question, the 28-day horizon, the holdout dates and the lag-28 baseline, plus the rule that MAPE only applies to days with sales while WAPE includes the zeros, and it refused to estimate dollar impact from the start (see [01-plan.md](01-plan.md)). **Analyze** measured the California slice without fitting anything, which is where the case for starting with food at CA_3, and for keeping `snap_CA` as a feature, comes from (see [02-analyze.md](02-analyze.md)). **Construct** fit the baseline and one LightGBM model and scored both on the holdout (see [03-construct.md](03-construct.md), with the code in `04-src/02-construct_forecast.py`). **Execute**, which is this report, the short page and the dashboard, says what to do with those scores without changing them.

## Data

The source is Walmart's M5 Forecasting Accuracy files, described in `03-data/README.md`. This is the slice I scored:

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |
| Days in MAPE (actual > 0) | 25,302 |
| Days left out of MAPE | 14,934 |

Training labels stop on 2016-04-24 and the holdout is a single origin, so actuals inside those 28 days are never used as features. The window happens to include SNAP days (2016-05-01 to 2016-05-10) and several events (Pesach End, Orthodox Easter, Cinco de Mayo and Mother's Day), which is just a property of this month, not a second test.

## Method

I compared two forecasts on the same holdout. The **seasonal naive (lag-28)** forecast for each item and holdout day is that item's actual sales on the same weekday four weeks earlier. Those source days are the 28 days right before the holdout, so they are known when the forecast is made, and it is a single observation rather than a four-week average. It is the benchmark any fancier model has to beat.

**LightGBM** is one pooled gradient-boosted tree model for all 1,437 items, and it forecasts direct multi-step rather than recursively day by day. Its features are lags of 28, 35 and 42 days, two rolling means that end at the lag-28 day, weekday, month, the California SNAP flag, an event flag and that week's price. Lags of 1 to 27 days are left out for a simple reason, which is that at a 28-day horizon those days haven't happened yet. Predictions below zero would be clipped to zero, although this run didn't need to clip a single holdout row. The model gives a point forecast of units, so it shouldn't be mistaken for a safety stock formula.

## Results

These come straight from the Construct file, written as percents rounded to one decimal.

| Model | MAPE | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive (lag-28) | 87.8% | 77.7% | +1.1% | 85,369 | +1,175 |
| LightGBM | 56.3% | 64.9% | +2.6% | 71,314.0 | +2,824.6 |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

LightGBM wins on both **WAPE** and **MAPE**. Absolute error drops from 85,369 units to about 71,314 on 109,870 units sold, which is real progress in units of miss, but it isn't a dollar figure.

LightGBM loses on **bias**, on the other hand. Both forecasts run high, the copy by 1,175 units and LightGBM by about 2,825, and lower absolute error with a bigger positive bias is still an over-forecast. MAPE looks worse than WAPE because every item-day counts the same and a one-unit miss on a one-unit day is a 100% error, so WAPE should lead.

![WAPE by weekday](../02-visualizations/09-wape_by_weekday.png)

The weekday view tells the same story, with LightGBM's WAPE lower on all seven days.

![Daily total actual versus both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

The chart above sums all 1,437 items by day, and both forecasts keep the weekend peak. The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) on GitHub Pages shows the same daily totals next to the metrics, so a planner can open it in a browser without downloading anything.

## One-item caveat

The highest-volume training item for this store and category is **FOODS_3_090**, with **250,502** units in training and **3,357** in the holdout, and on that item the baseline's **19.7% WAPE** beats LightGBM's **21.3%**. In other words, the overall win isn't a win on the busiest series. The workbook that traces it is `01-reports/07-ca3_foods_one_item_forecast.xlsx`, and the takeaway is that a buyer shouldn't be told the model is better on every item.

## Risks

**Intermittent demand.** Many series sell nothing on a typical day, and a point forecast of a fraction of a unit is a rate, not a case quantity. A zero can also mean "not listed yet", "didn't sell" or a stockout the file can't see, and MAPE either hides or explodes on those days, while WAPE does neither.

**Bias.** A forecast that is high on average builds **extra inventory** if the store orders to it, but it doesn't prevent stockouts by itself. LightGBM is the higher of the two (+2.6% against +1.1%), and individual days can still come in short, since the total can be high while a given Sunday is low. So bias is the direction of the total, not a promise about every day.

**One window, one store, one category.** The holdout covers late April and May 2016, so it doesn't prove the same gap in November, at CA_1 or in hobbies. The tree count was also chosen on a slice of training days that the final fit sees too. The holdout had no part in that choice, which means it is a limit on how clean the tree count is, not a leak of holdout sales.

## Next step

Project **02, inventory optimization**, is where these errors turn into a reorder point or a safety stock quantity, and where a holding cost could eventually turn units into money. This project stops on purpose at the unit forecast and the recommendation below.

**Use LightGBM for CA_3 food replenishment planning, keep the lag-28 forecast as the benchmark, and don't claim dollar savings.**
