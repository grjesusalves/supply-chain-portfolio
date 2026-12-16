# Business report: forecasting food demand at Walmart store CA_3

Walmart's M5 file records daily unit sales for 3,049 items across ten stores, and this report turns one slice of it, food at store CA_3, into a decision for a replenishment planner. Nothing here refits a model, and nothing here is a dollar saving, because the data holds neither a holding cost nor a margin.

## Situation

Replenishment orders **units**, not dollars, and it orders them by item and store; a category manager then reads the same forecast once it is added up. California's four stores show strong and stable patterns. **Sunday** is the peak weekday and Wednesday the trough, and **SNAP** days, the 1st to the 10th of each month, lift food by about **10%** while barely moving household and hobbies. **CA_3** is the largest California store.

Above all, about **66%** of California item-days are zeros. A percentage error that divides by actual sales therefore either explodes or quietly ignores most days, which is why the score to quote is **WAPE**, the total absolute miss in units divided by the total units sold, zero days included. MAPE, the average percentage miss, is shown only on days with sales, and **bias** is total forecast minus total actual as a share of actual, positive when the forecast runs high.

![Share of zero-sale item-days by category and store](../02-visualizations/06-zero_share_by_category_and_store.png)

The finished model, however, does not cover all of that ground. It covers **FOODS at CA_3**.

## Data

The source is Walmart's M5 Forecasting Accuracy files, described in [03-data/README.md](../03-data/README.md). The benchmark is the 'lag-28' copy, in which each day's forecast is the actual from the same weekday four weeks earlier; LightGBM is a single tree model fit on all 1,437 items, using only sales at least 28 days old, the calendar, SNAP days and price. Both forecast the whole window from one origin, so no actual from inside it was used. This is the slice I scored.

| Item | Value |
|---|---|
| Store and category | CA_3, FOODS |
| Series | 1,437 |
| Training days | 2011-01-29 to 2016-04-24 |
| Holdout | 2016-04-25 to 2016-05-22 (28 days) |
| Item-days | 40,236 |
| Actual units | 109,870 |
| Days in MAPE (actual > 0) | 25,302 |
| Days left out of MAPE | 14,934 |

## Results

LightGBM wins on error and loses on bias, and the table holds both halves.

| Model | MAPE | WAPE | Bias | Sum of absolute error (units) | Sum of forecast minus actual (units) |
|---|---:|---:|---:|---:|---:|
| Seasonal naive (lag-28) | 87.8% | 77.7% | +1.1% | 85,369 | +1,175 |
| LightGBM | 56.3% | 64.9% | +2.6% | 71,314.0 | +2,824.6 |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/03-headline_scores.png)

LightGBM wins on both **WAPE** and **MAPE**. Absolute error falls from 85,369 units to about 71,314 on 109,870 units sold, which is real progress measured in units of miss.

On **bias**, LightGBM loses. Both forecasts run high, the copy by 1,175 units and LightGBM by about 2,825, and a lower absolute error with a larger positive bias is still an over-forecast. The project's own rule required the winner to carry no worse bias than the copy; LightGBM therefore earns its place on WAPE alone.

![WAPE by weekday](../02-visualizations/05-wape_by_weekday.png)

The weekday view tells the same story, with LightGBM's WAPE lower on all seven days.

![Daily total actual versus both forecasts](../02-visualizations/02-ca3_foods_forecast_vs_actual.png)

The chart sums all 1,437 items by day, and both forecasts keep the weekend peak. The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the same daily totals beside the metrics, in a browser, without a download.

## One-item caveat

The highest-volume training item for this store and category is **FOODS_3_090**, with **250,502** training units and **3,357** in the holdout, and on it the baseline's **19.7% WAPE** beats LightGBM's **21.3%**. The aggregate win, in other words, is not a win on the busiest series. The workbook that traces it is [07-ca3_foods_one_item_forecast.xlsx](07-ca3_foods_one_item_forecast.xlsx), and the lesson is that a buyer should not be told the model is better on every item.

## Risks

**What a zero means.** A zero may mean that the item was not yet listed, that it did not sell or that it was out of stock, a distinction the file cannot make.

**Bias.** A forecast that runs high on average builds **extra inventory** when the store orders to it, yet it does not prevent stockouts on its own. LightGBM runs the higher of the two, 2.6% against 1.1%, and individual days can still come in short, since a total can run high while a given Sunday runs low. Bias is the direction of the total, not a promise about every day.

**One window, one store, one category.** The holdout covers late April and May 2016, so it proves nothing about November, CA_1 or hobbies.

## Recommendation

**Use LightGBM for CA_3 food replenishment planning, keep the lag-28 forecast as the benchmark at every refresh, and carry its slight over-forecast into the safety-stock work of project 02.**

Granted, a model that runs high and loses on the busiest item is not an easy sell. That said, the alternative is a copy that misses by more units on every weekday, while LightGBM's bias is measured, stated and small enough to price into inventory policy. A known bias can be managed; a larger miss cannot.
