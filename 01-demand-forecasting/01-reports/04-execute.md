# Execute: CA_3 food forecast

PACE stage: **Execute**. Over 28 days, Walmart store CA_3 sold 109,870 food units across 1,437 items; this page states what that holdout says about the forecast, in the time a hiring manager would give it. Nothing is refit here, and every score is the Construct result exactly as computed.

## Question

For store **CA_3**, food only, how many units should replenishment expect over the next 28 days, and does a LightGBM forecast beat the simplest believable alternative, copying the same weekday from four weeks earlier?

## Answer

On error, yes; on bias, no, and the second half deserves as much weight as the first. The holdout runs from **2016-04-25 to 2016-05-22** and covers 1,437 series and 40,236 item-days, and on that window the number to quote is **WAPE**, not MAPE.

| Model | WAPE | MAPE (actual > 0 only) |
|---|---:|---:|
| Seasonal naive (lag-28) | **77.7%** | 87.8% |
| LightGBM | **64.9%** | 56.3% |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

MAPE can only be computed on the 25,302 item-days that sold at least one unit, and given that about 66% of California item-days are zeros, it quietly discards most of the problem. WAPE keeps those days in the score.

Both forecasts, however, run **high**: the lag-28 copy by 1.1% of actual units and LightGBM by 2.6%. A high forecast leads the store to plan **extra inventory**; it does not, by itself, protect the shelf from stockouts. LightGBM therefore wins on WAPE and on MAPE and loses on bias.

## Recommendation

Use **LightGBM** for CA_3 food replenishment planning, and keep the **lag-28** forecast as the benchmark at every refresh, so that any erosion of its edge is caught early. Do not claim dollar savings; none were calculated, and none can be read off unit error alone.

The average also conceals a clear exception. **FOODS_3_090** is the store's heaviest food item, with 250,502 training units and 3,357 holdout units, and on it the baseline's WAPE of **19.7%** beats LightGBM's **21.3%**. A buyer should not be told that the model is better on every item.

## Out of scope

This page covers neither the other stores (CA_1, CA_2 and CA_4) nor the other categories (HOUSEHOLD and HOBBIES), and inventory policy, that is, safety stock and reorder points, belongs to project 02. Nor does it convert forecast error into a service level or a dollar figure, since neither follows directly from the scores above.

## Where to look

The longer write-up is the [business report](06-business-report.md), and the method sits in [Construct](03-construct.md). The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) runs on GitHub Pages and opens in any browser without a login; its source is [02-visualizations/01-ca3_foods_dashboard.html](../02-visualizations/01-ca3_foods_dashboard.html), and every chart for the project is gathered in [02-visualizations](../02-visualizations/README.md).

![CA_3 FOODS daily actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

This is the chart I would put in front of a planner first. Both forecasts follow the weekly rhythm of the real totals; neither follows it perfectly.
