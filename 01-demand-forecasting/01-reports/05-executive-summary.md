# Executive summary: food demand forecast for Walmart store CA_3

**The question.** How many food units will Walmart store CA_3 sell, item by item, over the next 28 days, and does a LightGBM model beat the simple habit of copying the same weekday from four weeks earlier?

**What I found.** On the 28-day holdout from 2016-04-25 to 2016-05-22, which covers 1,437 food items and 109,870 units actually sold, LightGBM has a WAPE of **64.9%** against **77.7%** for the lag-28 copy, so its total miss is about 71,314 units instead of 85,369. MAPE on the days that sold something tells the same story (56.3% against 87.8%), but I don't lead with it, because about 66% of California item-days sell nothing and MAPE can't handle those days.

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

**The catch.** Both forecasts run high, LightGBM by +2.6% and the copy by +1.1%, which means ordering to either one builds extra inventory rather than protecting the shelf from stockouts, and LightGBM is the higher of the two. The win also isn't universal, since on the busiest item, FOODS_3_090, the copy's WAPE of 19.7% beats LightGBM's 21.3%.

![Daily total actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

**What I recommend.** Use LightGBM for CA_3 food replenishment planning and keep the lag-28 copy as the benchmark at every refresh, so any loss of its edge shows up quickly. I am not claiming dollar savings, because no dollar figure was ever calculated, and turning this unit error into safety stock is the job of project 02.

**What it doesn't cover.** The other California stores, household and hobbies, and inventory policy are all outside this result, and it rests on one 28-day window in spring 2016.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the daily totals with a hover readout, and the full reasoning is in the [business report](06-business-report.md).
