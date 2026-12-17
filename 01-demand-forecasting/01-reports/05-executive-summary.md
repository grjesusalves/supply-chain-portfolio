# Executive summary: food demand forecast for Walmart store CA_3

Over 28 days in the spring of 2016, from 2016-04-25 to 2016-05-22, Walmart store CA_3 sold 109,870 food units across 1,437 items. The question was how many units each item would sell over that horizon, and whether a LightGBM model beats the simple habit of copying the same weekday from four weeks earlier, the 'lag-28' forecast.

The score that matters is WAPE, the total absolute miss in units divided by the total units sold, because about two thirds of California item-days sell nothing and a percentage error on a zero day is undefined. On that measure LightGBM records **64.9%** against **77.7%** for the lag-28 copy; its total miss is therefore about 71,314 units instead of 85,369. MAPE, computed only on days with sales, tells the same story, 56.3% against 87.8%.

![Headline scores, lag-28 vs LightGBM](../02-visualizations/03-headline_scores.png)

Granted, the victory has two limits. First, both forecasts run high, LightGBM by 2.6% and the copy by 1.1%, and ordering to a high forecast builds extra inventory rather than protecting the shelf; LightGBM is the higher of the two, which means it fails the project's own rule that the winner must not carry a worse bias. Second, the win is not universal: on the busiest item, FOODS_3_090, the copy's WAPE of 19.7% beats LightGBM's 21.3%. Neither limit, however, undoes the larger fact that across 1,437 items the model misses by fewer units on every weekday of the window. The gain is real.

![Daily total actual vs both forecasts](../02-visualizations/02-ca3_foods_forecast_vs_actual.png)

**Recommendation.** Use LightGBM for CA_3 food replenishment planning on the strength of its WAPE, and keep the lag-28 copy as the benchmark at every refresh, so that any loss of its edge surfaces quickly. Its slight over-forecast travels with it into project 02, which turns forecast error into safety stock. No dollar savings are claimed, because the data holds neither a holding cost nor a margin, and no dollar figure was ever calculated.

**Scope and assumptions.** The model was trained on every day from 2011-01-29 to 2016-04-24 and forecast the whole window from that single origin, so no actual from inside the window was used. The sales file records units sold rather than demand, and a zero may therefore be a stockout as easily as a day without buyers. The result says nothing about November, nothing about the other three California stores and nothing about household or hobbies. One window is evidence, not proof.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the daily totals with a hover readout, and the full reasoning sits in the [business report](06-business-report.md).
