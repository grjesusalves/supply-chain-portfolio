# Visualizations: late delivery risk

Every chart for this project lives in this folder, numbered in the order a reader first meets it: the project README first, then the reports from 01 to 06. The interactive dashboard comes first, and it is also published on GitHub Pages at https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/, where markets can be switched and the region and category tables sorted without downloading anything.

| # | File | Made by |
|---|---|---|
| 01 | [01-late_delivery_dashboard.html](01-late_delivery_dashboard.html) | `04-src/04-build_dashboard.py`, from the tables in `03-data/02-processed` ([live version](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/)) |
| 02 and 06 | Late rate by mode, real days by mode | `04-src/01-analyze_late_delivery.py` |
| 03, 04, 05, 07 and 08 | Mode by market, AUC inside each mode, forest importance, region against mode mix, category rate | `04-src/03-make_charts.py`, which reads only `03-data/02-processed` |
| 09 | Test ROC AUC and average precision by model | `04-src/02-construct_late_delivery.py` |

## 02. Late rate by shipping mode

First Class is late on every line, Second Class on about 80% and Standard Class on about 40%. Every other gap is measured against this one.

![Late rate by shipping mode](02-late_rate_by_shipping_mode.png)

## 03. Late rate by mode inside each market

Inside each mode the five markets barely separate, so market does not explain the late rate once the mode is known.

![Late rate by mode inside each market](03-late_rate_by_mode_and_market.png)

## 04. Test ROC AUC inside each mode

Inside the modes where lateness still varies, neither model ranks late lines better than a coin flip.

![Test ROC AUC inside each mode](04-auc_inside_each_mode.png)

## 05. Forest importance by field

About 93% of the forest's importance sits on the shipping mode.

![Forest importance by field](05-forest_importance_by_field.png)

## 06. Real shipping days by mode

Real days land on only a few whole numbers in each mode, and the promise is a single cut on that list; that is why First Class misses every time.

![Real shipping days by mode](06-real_days_by_shipping_mode.png)

## 07. Region late rate against its mode mix

Most regions sit on the rate their mix of shipping modes implies, and Canada, the largest gap, is only 907 lines.

![Region late rate against its mode mix](07-region_rate_vs_mode_mix.png)

## 08. Category late rate against category size

The extreme rates belong to the smallest categories, while the large ones sit on the overall rate.

![Category late rate against category size](08-category_rate_vs_lines.png)

## 09. Test ROC AUC and average precision by model

The mode baseline has the highest ROC AUC of the four. The models' higher average precision stems from how tied scores are counted, as the construct report explains.

![Test ROC AUC and average precision by model](09-test_auc_ap_by_model.png)
