# Business report: forecasting food demand at Walmart store CA_3

Walmart's M5 file records daily unit sales for 3,049 items across ten stores, and this report turns one slice of it into a decision for a replenishment planner and for a hiring manager who wants more than the [two-minute page](04-execute.md). Nothing here refits a model, and nothing here should be read as a dollar saving.

## Situation

Replenishment orders **units**, not dollars, and it orders them by item and store; a category manager then reads the same forecast once it is added up. California's four stores show strong and stable patterns. **Sunday** is the peak weekday and Wednesday the trough, and **SNAP** days, the 1st to the 10th of each month, lift food by about **10%** while barely moving household and hobbies. **CA_3** is the largest California store.

Above all, about **66%** of California item-days are zeros. A percentage error that divides by actual sales therefore either explodes or quietly ignores most days, which is why the score to quote is **WAPE**, total absolute error over total actual units.

![Share of zero-sale item-days by category and store](../02-visualizations/10-zero_share_by_category_and_store.png)

The finished model, however, does not cover all of that ground. It covers **FOODS at CA_3**.

## Approach

The work follows PACE, and each stage did one job. **Plan** fixed the question, the 28-day horizon, the holdout dates and the lag-28 baseline, set MAPE on days with sales against WAPE on all days, and ruled out dollar impact from the start ([01-plan.md](01-plan.md)). **Analyze** measured the California slice without fitting anything, and it is the source of the case for starting with food at CA_3 and for keeping `snap_CA` as a feature ([02-analyze.md](02-analyze.md)). **Construct** fit the baseline and one LightGBM model and scored both on the holdout ([03-construct.md](03-construct.md), with the code in `04-src/02-construct_forecast.py`). **Execute**, that is, this report, the short page and the dashboard, states what to do with those scores without altering them.

## Data

The source is Walmart's M5 Forecasting Accuracy files, described in [03-data/README.md](../03-data/README.md). This is the slice I scored.

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |
| Days in MAPE (actual > 0) | 25,302 |
| Days left out of MAPE | 14,934 |

Training labels stop on 2016-04-24 and the holdout has a single origin, so no actual from inside those 28 days is ever a feature. The window happens to include ten SNAP days (2016-05-01 to 2016-05-10) and four events (Pesach End, Orthodox Easter, Cinco de Mayo and Mother's Day); that is a property of this month, not a second test.

## Method

I compared two forecasts on the same holdout. The **seasonal naive at lag 28** gives each item, on each holdout day, its actual sales on the same weekday four weeks earlier; those source days are the 28 days immediately before the holdout, known when the forecast is made, and the copy is a single observation rather than a four-week average. It is the benchmark any more sophisticated model must beat.

**LightGBM** is one pooled gradient-boosted tree model for all 1,437 items, forecasting all 28 days directly rather than recursively. Its features are lags of 28, 35 and 42 days, two rolling means that end at the lag-28 day, weekday, month, the California SNAP flag, an event flag and the week's price. Lags of 1 to 27 days are excluded for a simple reason: at a 28-day horizon, those days have not happened yet. The model produces a point forecast of units; it is not a safety stock formula.

## Results

These come straight from the Construct file.

| Model | MAPE | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive (lag-28) | 87.8% | 77.7% | +1.1% | 85,369 | +1,175 |
| LightGBM | 56.3% | 64.9% | +2.6% | 71,314.0 | +2,824.6 |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

LightGBM wins on both **WAPE** and **MAPE**. Absolute error falls from 85,369 units to about 71,314 on 109,870 units sold, which is real progress measured in units of miss. It is not, however, a dollar figure.

On **bias**, LightGBM loses. Both forecasts run high, the copy by 1,175 units and LightGBM by about 2,825, and a lower absolute error with a larger positive bias is still an over-forecast. MAPE looks worse than WAPE because every item-day counts equally and a one-unit miss on a one-unit day is a 100% error; WAPE should lead.

![WAPE by weekday](../02-visualizations/09-wape_by_weekday.png)

The weekday view tells the same story, with LightGBM's WAPE lower on all seven days.

![Daily total actual versus both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

The chart sums all 1,437 items by day, and both forecasts keep the weekend peak. The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the same daily totals beside the metrics, in a browser, without a download.

## One-item caveat

The highest-volume training item for this store and category is **FOODS_3_090**, with **250,502** training units and **3,357** in the holdout, and on it the baseline's **19.7% WAPE** beats LightGBM's **21.3%**. The aggregate win, in other words, is not a win on the busiest series. The workbook that traces it is [07-ca3_foods_one_item_forecast.xlsx](07-ca3_foods_one_item_forecast.xlsx), and the lesson is that a buyer should not be told the model is better on every item.

## Risks

**Intermittent demand.** Many series sell nothing on a typical day, and a point forecast of a fraction of a unit is a rate, not a case quantity. A zero may mean that the item was not yet listed, that it did not sell or that it was out of stock, a distinction the file cannot make; MAPE either hides or explodes on those days, whereas WAPE does neither.

**Bias.** A forecast that runs high on average builds **extra inventory** when the store orders to it, yet it does not prevent stockouts on its own. LightGBM runs the higher of the two, 2.6% against 1.1%, and individual days can still come in short, since a total can run high while a given Sunday runs low. Bias is the direction of the total, not a promise about every day.

**One window, one store, one category.** The holdout covers late April and May 2016, so it proves nothing about November, CA_1 or hobbies. Moreover, the tree count was chosen on a slice of training days that the final fit also sees; the holdout played no part in that choice, which limits how clean the tree count is without leaking any holdout sales.

## Next step

Project **02, inventory optimization**, is where these errors become a reorder point and a safety stock quantity. This project stops, deliberately, at the unit forecast and the recommendation.

**Use LightGBM for CA_3 food replenishment planning, keep the lag-28 forecast as the benchmark, and do not claim dollar savings.**
