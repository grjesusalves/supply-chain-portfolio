# Execute: CA_3 food forecast

PACE stage: **Execute**. This is the page a hiring manager can read in two minutes, so I kept it narrow on purpose. Nothing gets refit here, and every score below is the Construct holdout result, used exactly as it was computed.

## Question

For Walmart store **CA_3**, food only, how many units should replenishment expect over the next 28 days, and does a LightGBM forecast actually beat the simplest believable alternative, which is copying the same weekday from four weeks earlier?

## Answer

On error the answer is yes, but on bias it comes with a catch that deserves just as much weight. The holdout runs from **2016-04-25 to 2016-05-22** and covers 1,437 series, 40,236 item-days and **109,870** actual units, and on that window the number to quote is **WAPE**, not MAPE:

| Model | WAPE | MAPE (actual > 0 only) |
|---|---:|---:|
| Seasonal naive (lag-28) | **77.7%** | 87.8% |
| LightGBM | **64.9%** | 56.3% |

![Headline scores, lag-28 vs LightGBM](../02-visualizations/08-headline_scores.png)

MAPE can only be computed on the 25,302 item-days that sold at least one unit, and since about 66% of California item-days are zeros, MAPE quietly throws away most of the problem, which makes it a bad headline. WAPE keeps those days in the score.

Both forecasts run **high**. Measured as forecast minus actual over actual units, the bias is **+1.1%** for the lag-28 copy and **+2.6%** for LightGBM. A high forecast means the store plans **extra inventory**, not that the model is protecting the shelf from stockouts, and those are two different things. So LightGBM wins on WAPE and on MAPE, but it loses on bias, because it runs higher, not lower.

## Recommendation

Use **LightGBM** for CA_3 food replenishment planning, and keep the **lag-28** forecast as the benchmark every time the model is refreshed, so any loss of its edge gets caught early. Don't claim dollar savings, because none were calculated and none can be read off unit error alone.

The average also hides at least one clear exception. **FOODS_3_090** is the store's heaviest food item, with 250,502 training units and 3,357 holdout units, and on it the baseline WAPE of **19.7%** beats LightGBM's **21.3%**, which means a buyer shouldn't be told the model is better on every item.

## Out of scope

This page doesn't cover the other stores (CA_1, CA_2, CA_4), the other categories (HOUSEHOLD, HOBBIES) or inventory policy, since safety stock and reorder points belong to project 02. It also doesn't turn forecast error into a service level or a dollar figure, because neither follows directly from the scores above.

## Where to look

The longer write-up is the [business report](06-business-report.md), and the scores and method are in [Construct](03-construct.md). The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) runs on GitHub Pages, so it opens in any browser with no login, and its source is [02-visualizations/01-ca3_foods_dashboard.html](../02-visualizations/01-ca3_foods_dashboard.html). Every chart for this project is also in [02-visualizations](../02-visualizations/README.md).

![CA_3 FOODS daily actual vs both forecasts](../02-visualizations/06-ca3_foods_forecast_vs_actual.png)

The forecast is ready for planning use, and the chart above is the one I would put in front of a planner first, because it shows both forecasts tracking the weekly rhythm of the real totals.
