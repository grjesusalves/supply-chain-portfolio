# Visualizations: inventory optimization

Every chart for this project lives in this folder, numbered in the order a reader first meets it: the project README first, then the reports from 01 to 06. The interactive dashboard comes first, and it is also published on GitHub Pages at https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/, where any class A item can be searched and the policy table sorted without downloading anything.

| # | File | Made by |
|---|---|---|
| 01 | [01-class_a_policy_dashboard.html](01-class_a_policy_dashboard.html) | `04-src/04-build_dashboard.py`, from `07-policy_summary.csv` and `08-class_a_policy.csv` ([live version](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/)) |
| 02 to 05 | Unfilled share, items against units, bias by class, safety stock against the miss | `04-src/03-make_charts.py`, which reads only `03-data/02-processed` |
| 06 and 07 | Cumulative share, daily error spread | `04-src/01-analyze_inventory.py` |
| 08 | Class A safety stock | `04-src/02-construct_policy.py` |

## 02. Unfilled share by class A item

Every item sits under the 5% cap, and the tightest, FOODS_2_266, stands at about 4.99%.

![Unfilled share by class A item](02-unfilled_share_by_item.png)

## 03. Share of items vs share of units by class

Class A is about 39% of the items but about 80% of the units. That is where the policy work goes.

![Share of items vs share of units by class](03-items_vs_units_by_class.png)

## 04. Forecast bias by class

The forecast runs about 2.6% high overall, yet about 5.7% low on class A, because class C is overforecast by more than it sold.

![Forecast bias by class](04-bias_by_class.png)

## 05. Safety stock against volume and against the forecast miss

Safety stock barely relates to how much an item sells, yet it climbs steeply as the 28-day forecast miss turns more negative.

![Safety stock against volume and against the forecast miss](05-safety_stock_vs_forecast_miss.png)

## 06. Cumulative share of holdout units

Items run from best to worst seller, with the 80% and 95% lines that set the class cuts. The curve climbs steeply at first, yet 558 items are still needed to reach 80% of units.

![Cumulative share of holdout units](06-abc_cumulative_share.png)

## 07. Daily forecast error on class A

Most daily misses fall within a few units of zero, and class A spreads wider than the full file. The axis stops at the 1st and 99th percentiles, so the extreme days, about 82 under and about 60 over, sit off the edge; those tails are precisely what safety stock must absorb.

![Daily forecast error](07-daily_forecast_error_hist.png)

## 08. Class A safety stock and the unit shortfall

On the left, the shortfall of each item piles up just under the 5% cap, because the search stops at the smallest safety stock that passes, while a large group of items never runs short at all. On the right, safety stock against units demanded shows that the buffer is not a volume ranking: FOODS_3_090 sells the most and needs 38, whereas FOODS_3_681 needs 193.

![Safety stock and the unit shortfall](08-class_a_safety_stock.png)
