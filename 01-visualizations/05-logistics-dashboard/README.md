# Visualizations: logistics performance dashboard

Every chart for this project lives in this folder, numbered in the order the reports use them. The interactive weekly page comes first, and it is also published on GitHub Pages at https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/, where a date range, a band highlight and a state picker change the view without changing a single locked figure.

| # | File | Made by |
|---|---|---|
| 01 | [01-logistics_weekly.html](01-logistics_weekly.html) | `04-src/03-build_dashboard.py`, from the tables in `03-data/02-processed` ([live version](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/)) |
| 02 to 05 | Analyze charts | `04-src/01-analyze_logistics.py` |
| 06 to 08 | Summary charts | `04-src/05-make_charts.py`, which reads only `03-data/02-processed` |

## 02. Item distance distribution

The median delivered item travels 432 km and the mean 596 km, with a tall pile under 100 km and a long tail; the five distance bands were cut from this shape.

![Item distance distribution](02-item_distance_distribution.png)

## 03. Median days by distance band

Transit rises from 2.0 days under 50 km to 13.2 days at 1,000 km or more, while seller handling stays between 1.7 and 1.9 days.

![Median days by distance band](03-median_days_by_distance_band.png)

## 04. Median freight by distance band

Median freight per item rises from R$9.06 to R$25.38 across the bands, whereas freight per kilogram dips in the 50 to 200 km band before it rises.

![Median freight by distance band](04-median_freight_by_distance_band.png)

## 05. Customers against sellers by state

São Paulo holds 41.9% of customer people and 59.7% of sellers; Rio de Janeiro runs the other way.

![Customers against sellers by state](05-customers_vs_sellers_by_state.png)

## 06. Weekly orders purchased

Volume built through 2017 and stayed high into 2018; Mondays with no purchase are gaps, not zeros.

![Weekly orders purchased](06-weekly_orders.png)

## 07. Weekly median days and on-time rate

The full-period on-time rate is 93.2%, yet single weeks fall far below it; weeks with fewer than 100 delivered orders are left blank.

![Weekly median days and on-time rate](07-weekly_days_and_on_time.png)

## 08. On time against median days by band

The median wait more than triples from 4.9 to 16.4 days across the bands, while the on-time rate slips only from 95.6% to 89.6%.

![On time against median days by band](08-band_on_time_vs_median_days.png)
