# Executive summary: food demand forecast for Walmart store CA_3

Over 28 days in the spring of 2016, Walmart store CA_3 sold 109,870 food units across 1,437 items. The question was how many units each item would sell over that horizon, and whether a LightGBM model beats the simple habit of copying the same weekday from four weeks earlier.

On that holdout, from 2016-04-25 to 2016-05-22, LightGBM records a WAPE of **64.9%** against **77.7%** for the lag-28 copy, so its total miss is about 71,314 units instead of 85,369. MAPE on days with sales tells the same story, 56.3% against 87.8%; I do not lead with it, however, because about 66% of California item-days sell nothing and MAPE cannot handle those days.

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

The victory has two limits. Both forecasts run high, LightGBM by 2.6% and the copy by 1.1%, so ordering to either one builds extra inventory rather than protecting the shelf, and LightGBM is the higher of the two. Nor is the win universal: on the busiest item, FOODS_3_090, the copy's WAPE of 19.7% beats LightGBM's 21.3%.

![Daily total actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

**Recommendation.** Use LightGBM for CA_3 food replenishment planning and keep the lag-28 copy as the benchmark at every refresh, so that any loss of its edge surfaces quickly. No dollar savings are claimed, because no dollar figure was ever calculated, and turning this unit error into safety stock is the work of project 02.

**Scope.** The other California stores, household and hobbies, and inventory policy all lie outside this result, which rests on a single 28-day window in the spring of 2016.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) shows the daily totals with a hover readout, and the full reasoning sits in the [business report](06-business-report.md).
