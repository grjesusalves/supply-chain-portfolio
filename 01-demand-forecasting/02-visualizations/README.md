# Visualizations: demand forecasting

Every chart for this project lives in this folder, numbered in the order a reader first meets it: the project README first, then the reports from 01 to 06. The interactive dashboard comes first, and it is also published on GitHub Pages at https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/, where it opens in any browser without a download.

| # | File | Made by |
|---|---|---|
| 01 | [01-ca3_foods_dashboard.html](01-ca3_foods_dashboard.html) | A hand-built page drawn from `20-ca3_foods_holdout_predictions.csv` ([live version](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/)) |
| 02 and 10 | Daily actual against both forecasts, and daily error | `04-src/02-construct_forecast.py` |
| 03, 05 and 06 | Headline scores, WAPE by weekday, zero share | `04-src/03-make_charts.py`, which only reads `03-data/02-processed` |
| 04, 07, 08 and 09 | Weekday, monthly trend, SNAP, store and category volume | `04-src/01-analyze_ca.py` |

## 02. Daily total actual against both forecasts

Summed over all 1,437 items, both forecasts follow the weekend peaks of the real totals.

![CA_3 FOODS daily actual vs both forecasts](02-ca3_foods_forecast_vs_actual.png)

## 03. Headline scores

LightGBM is lower on WAPE and MAPE, yet it runs slightly higher on bias.

![Headline scores, lag-28 vs LightGBM](03-headline_scores.png)

## 04. Average California units by weekday

Sunday is the peak and Wednesday the trough. That weekly rhythm is what makes a same-weekday copy a fair baseline.

![Average California units by weekday](04-ca_weekday_seasonality.png)

## 05. WAPE by weekday

LightGBM's WAPE beats the copy's on all seven weekdays.

![WAPE by weekday](05-wape_by_weekday.png)

## 06. Share of zero-sale item-days

About two thirds of California item-days sell nothing, with hobbies and the smallest store worst of all. That is why WAPE leads and MAPE does not.

![Share of zero-sale item-days by category and store](06-zero_share_by_category_and_store.png)

## 07. Monthly average daily units

The level climbs from 2011 to 2013, and the holdout sits on the higher 2016 level; copying old history would therefore forecast too low.

![Monthly average daily units](07-ca_monthly_trend.png)

## 08. SNAP against non-SNAP days by category

SNAP days lift food by about 10%, while household and hobbies barely move.

![SNAP vs non-SNAP by category](08-ca_snap_by_category.png)

## 09. Units by store and by category

CA_3 is the largest store and food accounts for about two thirds of the units, which is why the first build is food at CA_3.

![Units by store and by category](09-ca_volume_by_store_and_category.png)

## 10. Daily total error

Forecast minus actual by day; a point above zero marks a day on which the forecast ran high.

![CA_3 FOODS daily total error](10-ca3_foods_daily_error.png)
