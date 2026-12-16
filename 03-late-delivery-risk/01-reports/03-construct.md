# Construct: late delivery risk (DataCo)

PACE stage: **Construct**. On 34,272 held-out order lines, a rule that knows nothing but the shipping mode reaches a test ROC AUC of about 0.738, and neither a logistic regression nor a random forest beats it; this page shows the fits, the scores and why the gap runs the way it does. It fits two baselines and two models and scores them on held-out orders. It picks no operating threshold.

Every figure comes from one run of `04-src/02-construct_late_delivery.py` on the local raw file (Latin-1). The metric tables are the `construct` files in [03-data/02-processed/](../03-data/02-processed/), numbered 24 to 39, and the chart is [04-test_auc_ap_by_model.png](../02-visualizations/04-test_auc_ap_by_model.png). The raw CSV stays git-ignored, no row-level prediction file was written, and no personal data value appears in `03-data/02-processed/`.

## How I would say this in an interview

The model does not beat the shipping mode. On orders held out of training, the shipping mode baseline reaches a test ROC AUC of about **0.738**, logistic regression about **0.736** and the random forest about **0.735**, all on the same 19,722 late test lines out of 34,272.

When each rule flags the same share of lines as the training late rate, 19,613 of 34,272, the mode baseline catches **13,828 of 19,722** late lines, a recall of about 70.1%; logistic regression catches **13,790**, about 69.9%, and the forest **13,762**, about 69.8%. Both models are slightly worse, not better.

Average precision is higher for the two models (about 0.832 for logistic, 0.831 for the forest and 0.783 for the mode baseline), but that gap is not a discovered signal. The mode baseline has one score per mode, and scikit-learn's average precision steps once per tied score, using the precision after the whole tie; when lines are shuffled only inside each mode, with a fixed seed and without reordering the modes, the baseline's average precision moves to about **0.833**, just above both models. Inside Second Class, Same Day and Standard Class, where the flag still varies, both models have a ROC AUC at or below one half, with the forest on Same Day (about 0.505) the only exception.

The logistic coefficient on First Class, against Standard Class, is about 8.45, whereas the next largest coefficient that is not a shipping mode is Canada's, at about minus 0.32, and the forest places about 93% of its impurity importance on the four shipping mode levels. The honest recommendation is therefore to manage the mode, not to deploy either classifier.

![Test ROC AUC and average precision](../02-visualizations/04-test_auc_ap_by_model.png)

## What I built

The population is the one Analyze locked, every line whose `Delivery Status` is not `Shipping canceled`. The script stops unless that gives 172,765 lines and 98,977 late lines and unless the flag equals real days greater than scheduled days on every one of them; real days serve that check and are then dropped, so they are never a feature.

| Piece | What it is |
|---|---|
| Majority baseline | Training majority label for every test line. Ranking score is the training late rate, a constant. |
| Shipping-mode baseline | Late rate of each mode on training rows only, applied to test. This is the bar. |
| Logistic regression | scikit-learn 1.9.1, L2 (`l1_ratio` 0), `C` 1.0, `lbfgs`. Converged in 26 iterations (cap 2,000). |
| Random forest | 200 trees, `min_samples_leaf` 50, `max_features` sqrt, `random_state` 42, one process. |

I fit one tree model and ran no search. A forest was chosen over gradient boosting because the plan asked for the interactions a single coefficient misses, and a forest's impurity importance needs neither a learning rate nor a search over the number of trees. This stage is not a tuning study.

These are the outputs.

| File | What it is |
|---|---|
| `04-src/02-construct_late_delivery.py` | The fit, the scores, the chart |
| `03-data/02-processed/24-construct_split.csv` | Train and test lines, orders, late rates |
| `03-data/02-processed/25-construct_metrics.csv` | Test ROC AUC, average precision, both recalls, and the gap versus the mode baseline |
| `03-data/02-processed/26-construct_confusion_0_5.csv` | Counts at score 0.5, labeled as not the decision |
| `03-data/02-processed/30-construct_mode_rates.csv` | Training late rate of each mode (the baseline score) and the test rate beside it |
| `03-data/02-processed/31-construct_mode_tie_sensitivity.csv` | Mode baseline if ties inside a mode are shuffled |
| `03-data/02-processed/32-construct_metrics_by_mode.csv` | Test scores cut by shipping mode |
| `03-data/02-processed/27-construct_coefficients.csv` | Logistic coefficients and odds ratios, including the intercept |
| `03-data/02-processed/28-construct_importances.csv` | Forest impurity importance, one row per column of the design matrix |
| `03-data/02-processed/29-construct_importances_grouped.csv` | Those importances summed back to the original field |
| `03-data/02-processed/33-construct_reference_levels.csv` | The level each logistic dummy is compared with |
| `03-data/02-processed/34-construct_numeric_scaling.csv` | Training mean and scale of the three numeric columns |
| `03-data/02-processed/35-construct_unseen_categories.csv` | Test levels that were absent from training |
| `03-data/02-processed/36-construct_feature_redundancy.csv` | Why sales, the second price, and the discount rate are not in the model |
| `03-data/02-processed/37-construct_cardinality_kpi.csv` | Distinct levels on the 172,765 lines, and the keep-or-drop decision |
| `03-data/02-processed/38-construct_electronics_departments.csv` | The one category name that sits in two departments |
| `03-data/02-processed/39-construct_run.csv` | Library version and the fixed settings |
| `02-visualizations/04-test_auc_ap_by_model.png` | Test ROC AUC and average precision for the four models |

## Why these features, and why the others are out

These columns are known at order time, so they are in the model.

| Column | Why it is in |
|---|---|
| `Shipping Mode` | The promise. The baseline is this column alone. |
| `Order Region` | Place. 23 levels on the KPI population. A one-hot of that size is readable. |
| `Category Name` | Product type. 50 levels. A one-hot, not a huge one. |
| `Customer Segment` | The plan allowed it. 3 levels. |
| `order_month`, `order_dow` | Calendar parts of `order date (DateOrders)`. Categories, not integers, so December is not treated as twelve times January. |
| `Order Item Quantity` | Units on the line. |
| `Order Item Product Price` | Unit price. |
| `Order Item Discount` | Dollar discount. |

`Days for shipment (scheduled)` is not in the model, because on this population each mode has one scheduled value and each scheduled value one mode, and the script stops if that map breaks; both columns together would count the promise twice.

`Market` is out for the same reason, being the rollup of `Order Region` (5 markets over 23 regions), and `Department Name` is out because it rolls up `Category Name` (11 departments over 50 categories). The one name that is not nested is Electronics, which on these 172,765 lines is 1,070 lines in Footwear (627 late) and 1,954 in Outdoors (1,143 late); encoding the category name glues those two ids together, but a single exception is no reason to one-hot both hierarchies. The strings are kept as stored, trailing spaces included.

These columns are out because their one-hot would be long or huge, counted on the KPI population in this run.

| Column | Distinct values on 172,765 lines | Why it is out |
|---|---:|---|
| Product Name | 118 | Long one-hot beside category. Rare names memorize items. |
| Order Country | 164 | Long one-hot beside region. |
| Order City | 3,585 | Huge one-hot. |
| Order State | 1,083 | Huge one-hot. |

`Order Status` is out because on the full file `CANCELED` and `SUSPECTED_FRAUD` are exactly `Shipping canceled`, so the column encodes the delivery outcome the population filter already removed, and the remaining statuses are process states absent from the order-time list.

Customer names, email, password, street and the customer and order location fields are neither features nor written anywhere, and the customer id is an identifier, not a predictor. The shipping timestamp is not parsed, and `Delivery Status`, `Days for shipping (real)` and `Late_delivery_risk` are not inputs, the target being removed before the matrix is built.

Sales, the other price column, the line total and the discount rate restate the same facts as quantity, unit price and the dollar discount, as measured on all 172,765 lines.

| Check | Largest absolute difference |
|---|---:|
| `Product Price` against `Order Item Product Price` | 0 |
| `Sales` against quantity times unit price | under 0.0001 |
| `Sales per customer` against `Order Item Total` | 0 |
| `Order Item Total` against sales minus the dollar discount | about 0.01 |
| Discount rate against dollar discount over sales | about 0.005 |

The script stops if those identities break. Benefit and profit are not on the plan's feature list, so they are not in the model, and neither is payment type (`Type`).

The numeric columns are scaled for the logistic model only, using the training mean and scale, so that a coefficient on price is per one training standard deviation and can sit beside a 0 or 1 mode switch; the forest splits on raw units. These are the training moments.

| Column | Training mean | Training scale |
|---|---:|---:|
| Order Item Quantity | 2.13 | 1.45 |
| Order Item Product Price | 140.99 | 139.68 |
| Order Item Discount | 20.66 | 21.82 |

The logistic model drops one reference level so that the mode dummies are not the same column as the intercept. The reference for shipping mode is Standard Class, the largest mode and the promise that is usually met, so a coefficient measures the change against that promise rather than against whichever label sorts first; the other references are the most common training level. The forest keeps every level, because a dropped level would vanish from the importance list.

| Column | Reference level (logistic) |
|---|---|
| Shipping Mode | Standard Class |
| Order Region | Central America |
| Category Name | Cleats |
| Customer Segment | Consumer |
| order_month | January |
| order_dow | Sunday |

No test line carried a level absent from training, so the unseen count is 0 in all six categorical columns.

## The split

Lines on one order share the late flag, so a random line split would train on one line of an order and score another line of the same order. The split is therefore `GroupShuffleSplit` grouped by `Order Id`, one split with `test_size` 0.2 and `random_state` 42; in this library 0.2 is the share of orders, not lines.

| | Orders | Lines | Late lines | On-time lines | Late rate |
|---|---:|---:|---:|---:|---:|
| Population | 62,897 | 172,765 | 98,977 | 73,788 | 57.3% |
| Train | 50,317 | 138,493 | 79,255 | 59,238 | 57.2% |
| Test | 12,580 | 34,272 | 19,722 | 14,550 | 57.5% |

The orders, lines and late lines all add up, and no order is in both sets. The test set holds 20% of the orders but about 19.8% of the lines, because orders contain one to five lines. The training majority label is late, with 79,255 late lines and 59,238 on time, so the majority baseline's constant score is the training late rate, about 57.2%.

The mode baseline's scores are the training rates, and the test rates are printed beside them so that it is obvious the score did not use the test labels. First Class does not vary in either set.

| Shipping Mode | Train lines | Train late | Train rate (the score) | Test lines | Test late | Test rate |
|---|---:|---:|---:|---:|---:|---:|
| First Class | 21,250 | 21,250 | 100% | 5,263 | 5,263 | 100% |
| Second Class | 27,071 | 21,670 | 80.0% | 6,735 | 5,317 | 78.9% |
| Same Day | 7,431 | 3,538 | 47.6% | 1,862 | 916 | 49.2% |
| Standard Class | 82,741 | 32,797 | 39.6% | 20,412 | 8,226 | 40.3% |

## How the four scores are defined

All four are computed on the test lines alone. **ROC AUC** asks whether a line that was late tends to receive a higher score than one that was not, so a constant score gives 0.5. **Average precision** summarizes the precision and recall curve for the late class, so a constant score equals the test late rate, about 57.5%. **Recall at 0.5** is the share of the 19,722 late test lines whose score is at least 0.5, which is not an operating threshold. **Recall at the training late rate** flags the top 19,613 test scores, the training late rate times 34,272 lines rounded half up, so that every model flags the same count. Ties ignore the label and are broken by one seeded shuffle (`random_state` 42) shared by all four models; `Order Id` is not the tie break, because ids can follow time, and a smaller id would then pose as a risk score.

Accuracy is not computed, because a rule that flags every line is right on 19,722 of 34,272 test lines while doing nothing operational. The rate-matched cutoff is not a decision either; it merely stops a constant score of about 0.57 from looking good simply because it sits above 0.5.

## Test scores

| Model | ROC AUC | Average precision | Late recall at 0.5 | Late lines caught at 0.5 | Late recall at the training rate | Late lines caught in the top 19,613 |
|---|---:|---:|---:|---:|---:|---:|
| Majority baseline | 0.50 | 0.57 | 100% | 19,722 of 19,722 | 57.6% | 11,358 of 19,722 |
| Shipping mode baseline | 0.74 | 0.78 | 53.6% | 10,580 of 19,722 | 70.1% | 13,828 of 19,722 |
| Logistic regression | 0.74 | 0.83 | 53.9% | 10,626 of 19,722 | 69.9% | 13,790 of 19,722 |
| Random forest | 0.73 | 0.83 | 56.1% | 11,070 of 19,722 | 69.8% | 13,762 of 19,722 |

These are the gaps against the shipping mode baseline, model minus baseline, from the same file.

| Model | ROC AUC | Average precision | Recall at 0.5 | Recall at the training rate |
|---|---:|---:|---:|---:|
| Majority | -0.24 | -0.21 | +46.4 pts | -12.5 pts |
| Logistic regression | -0.00 | +0.049 | +0.2 pts | -0.2 pts |
| Random forest | -0.00 | +0.048 | +2.5 pts | -0.3 pts |

The majority baseline's recall at 0.5 is 100% only because its constant score of about 0.572 sits above 0.5, so every test line is flagged, all 14,550 on-time lines included. Its rate-matched recall of 11,358 of 19,722 is what a score that does not rank looks like. Neither fitted model beats the mode baseline, on ROC AUC or on rate-matched recall.

## The average precision gap is the tie

The mode baseline gives out only four scores, so every First Class test line is tied at 100%, every Second Class line at about 80.0%, every Same Day line at about 47.6% and every Standard Class line at about 39.6%. `average_precision_score` steps once per distinct score and uses the precision after the whole tie, which is the precision one would obtain by ranking a mode's on-time lines ahead of its late ones. It is therefore a harsh reading of a model that refused to rank inside the mode, not a measurement of a bad ranking the business could have used.

`31-construct_mode_tie_sensitivity.csv` keeps the mode order and shuffles lines inside each mode with the same seed as the rate-matched tie break. The jitter is half the smallest gap between mode scores, and the script stops if any line changes mode rank.

| Scoring of the mode baseline | ROC AUC | Average precision |
|---|---:|---:|
| Ties kept (the published baseline) | 0.74 | 0.78 |
| Within-mode seeded shuffle | 0.74 | 0.83 |

Against that shuffled baseline, logistic average precision is about 0.001 lower and the forest's about 0.002 lower, and ROC AUC moves by the same margins. The published ROC AUC of the tied baseline stays at about 0.738, because a model that does not rank inside a tie is scored as one step per mode, and the fitted models do not clear that bar either. The chart's orange bars show the published average precision, 0.783 for the mode baseline rather than the shuffled figure; they should be read beside this section, not as a win.

## Inside the modes that still vary

First Class is late on 5,263 of 5,263 test lines, so ROC AUC inside it is undefined, there being only one class. Both models, like the baseline, flag all 5,263 lines at a 0.5 cut, all of them late.

Where the flag still varies, the mode baseline has a single score, so its within-mode ROC AUC is 0.5; a model beats the mode only if it ranks inside these modes. The ROC AUCs below are computed on each mode's test lines alone.

| Model | Mode | Test lines | Late lines | ROC AUC | Recall at 0.5 | Caught at 0.5 | Recall in the global top 19,613 | Caught in that top slice |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Logistic | Second Class | 6,735 | 5,317 | 0.47 | 1.0 | 5,317 / 5,317 | 1.0 | 5,317 / 5,317 |
| Logistic | Same Day | 1,862 | 916 | 0.48 | 0.05 | 46 / 916 | 1.0 | 916 / 916 |
| Logistic | Standard Class | 20,412 | 8,226 | 0.50 | 0.0 | 0 / 8,226 | 0.28 | 2,294 / 8,226 |
| Forest | Second Class | 6,735 | 5,317 | 0.47 | 1.0 | 5,317 / 5,317 | 1.0 | 5,317 / 5,317 |
| Forest | Same Day | 1,862 | 916 | 0.51 | 0.54 | 490 / 916 | 0.99 | 910 / 916 |
| Forest | Standard Class | 20,412 | 8,226 | 0.49 | 0.0 | 0 / 8,226 | 0.28 | 2,272 / 8,226 |
| Mode baseline | Second Class | 6,735 | 5,317 | 0.5 | 1.0 | 5,317 / 5,317 | 1.0 | 5,317 / 5,317 |
| Mode baseline | Same Day | 1,862 | 916 | 0.5 | 0.0 | 0 / 916 | 1.0 | 916 / 916 |
| Mode baseline | Standard Class | 20,412 | 8,226 | 0.5 | 0.0 | 0 / 8,226 | 0.28 | 2,332 / 8,226 |

Both the logistic model and the forest fall below 0.5 inside Second Class and Standard Class, and the forest's Same Day AUC of about 0.505 on 1,862 lines, the only one above one half, is not a ranking a watchlist can use.

![Test ROC AUC inside each mode](../02-visualizations/07-auc_inside_each_mode.png)

The recall gap at 0.5 is a threshold artifact, not a better ranking. The mode baseline scores Same Day at its training rate of about 47.6%, below 0.5, so none of the 1,862 Same Day test lines is flagged. The logistic model flags 96 of them, 46 late, and that is its entire gain at 0.5: 46 more late lines against 50 more on-time lines flagged. The forest's mean score on Same Day test lines is about 0.501, just above 0.5, so it flags 1,012 Same Day lines, 490 of them late, paid for with 522 more on-time lines. Nobody flags Standard Class at 0.5. Moving Same Day from about 0.476 to about 0.501 does not mean the forest knows which Same Day lines will be late, and its AUC inside Same Day says plainly that it does not.

At the shared top 19,613, the mode order is still the whole list. The mode baseline takes every First Class line (5,263), every Second Class line (6,735) and every Same Day line (1,862), 13,860 in all, and then 5,753 Standard Class lines, catching 2,332 late ones there, about 28.3% of that mode's 8,226; those 5,753 lines are an arbitrary slice of a tied score. The logistic model takes the same three whole modes and 5,753 Standard Class lines and catches 2,294 late ones instead of 2,332. The forest drops 14 Same Day lines, flagging 1,848 and catching 910 of 916 late, and flags 5,767 Standard Class lines, catching 2,272 late; it ends 66 late lines behind the mode baseline.

## Logistic coefficients

Odds ratios are the exponential of the coefficient; mode rows are measured against Standard Class, and numeric rows are per one training standard deviation. The intercept is the log odds of the reference profile, not a shipping mode. L2 with `C` 1.0 is on, and since First Class is late on all 21,250 training lines, an unpenalized coefficient on that dummy would run off to infinity; the number below is finite because of the penalty, not because any First Class training line arrived on time. None did.

| Feature | Against | Coefficient | Odds ratio |
|---|---|---:|---:|
| First Class | Standard Class | 8.45 | about 4,664 |
| Second Class | Standard Class | 1.81 | 6.11 |
| Same Day | Standard Class | 0.33 | 1.39 |
| Intercept | reference profile | -0.41 | 0.66 |
| Canada | Central America | -0.32 | 0.73 |
| Men's Golf Clubs | Cleats | -0.15 | 0.86 |
| Central Africa | Central America | 0.14 | 1.15 |
| Order Item Discount | per training SD | -0.01 | 0.99 |
| Order Item Quantity | per training SD | -0.00 | 1.00 |
| Order Item Product Price | per training SD | -0.00 | 1.00 |

First Class is the model. Its coefficient is about 26 times the size of Canada's, the largest that is not a shipping mode, while the three numeric coefficients are noise beside a mode switch, with an odds ratio of about 0.994 for a one standard deviation change in discount. The interview question was whether the logistic model merely rediscovers First Class. It does.

Canada's sign matches the scorecard, given that Analyze found Canada has the lowest regional late rate on 907 lines, and this fit never saw the test labels. That said, the coefficient is small beside the mode, and the within-mode AUC above shows that region does not rank the lines the mode leaves undecided; it justifies no regional program.

## What the tree uses

Impurity importance shows which column the splits used, but not which way the rate moves. Standard Class can rank above First Class here because it is common and its rate differs from the other modes, not because it is the latest mode; the coefficient table is the one that carries a direction. The four shipping mode levels are the top four importances, and they add up to the grouped Shipping Mode importance of about 93%.

| Rank | Feature | Importance |
|---:|---|---:|
| 1 | Shipping Mode, Standard Class | 40.8% |
| 2 | Shipping Mode, First Class | 34.2% |
| 3 | Shipping Mode, Second Class | 15.1% |
| 4 | Shipping Mode, Same Day | 2.9% |
| 5 | Order Item Discount | 1.1% |
| 6 | Order Item Product Price | 0.6% |
| 7 | Order Item Quantity | 0.3% |
| 8 | Customer Segment, Consumer | 0.2% |
| 9 | Customer Segment, Corporate | 0.2% |
| 10 | order day of week, Monday | 0.2% |

This is the same importance summed back to the original field.

| Rank | Field | Importance |
|---:|---|---:|
| 1 | Shipping Mode | 93.1% |
| 2 | Order Region | 1.4% |
| 3 | order_month | 1.2% |
| 4 | Order Item Discount | 1.1% |
| 5 | order_dow | 1.1% |
| 6 | Category Name | 0.7% |
| 7 | Customer Segment | 0.6% |
| 8 | Order Item Product Price | 0.6% |
| 9 | Order Item Quantity | 0.3% |

Summing dummies favors a field with more levels, because impurity can be spent across more cuts; yet category, with 50 levels, ranks only sixth at under 1%, while shipping mode, with 4 levels, ranks first at about 93%. The bias toward many levels does not create that gap. The tree simply is the mode.

![Forest importance by field](../02-visualizations/08-forest_importance_by_field.png)

## Confusion at 0.5 is not the decision

This table uses a threshold of 0.5 on the test lines and describes one arbitrary cut, nothing more.

| Model | TN | FP | FN | TP | Flagged |
|---|---:|---:|---:|---:|---:|
| Majority baseline | 0 | 14,550 | 0 | 19,722 | 34,272 |
| Shipping-mode baseline | 13,132 | 1,418 | 9,142 | 10,580 | 11,998 |
| Logistic regression | 13,082 | 1,468 | 9,096 | 10,626 | 12,094 |
| Random forest | 12,610 | 1,940 | 8,652 | 11,070 | 13,010 |

The rows add up to 34,272. The mode baseline's 11,998 flagged lines are First Class plus Second Class, its 1,418 false positives are the on-time Second Class lines, and its 9,142 false negatives are the late Same Day lines plus the late Standard Class lines (916 + 8,226). The majority row flags every line, which is exactly why accuracy would have been the wrong headline: 19,722 of 34,272 looks like a result, yet it is only the base rate.

## What the chart shows

The bars in the chart at the top of this page show the test scores from the table above, rounded to three decimals so that they fit. The mode baseline's orange bar is the tied-score average precision, 0.783, not the shuffled 0.833; a reader who stops at the chart would conclude that the models won on average precision, which they did not once the tie is treated consistently. The blue bars are the comparison that does not depend on that convention, and there the mode baseline has the highest ROC AUC of the four.

## What this page does not claim

No dollar impact is claimed, because none was calculated, and neither logistic regression nor the forest is claimed to beat the shipping mode baseline, since both are worse on ROC AUC and on rate-matched late recall. The higher published average precision does not reflect a better ranking, because a shuffle inside the mode closes that gap and slightly reverses it. There is no operating threshold: the 0.5 table is not the decision, and the top 19,613 cut is a comparison, not a policy. Standard Class leading the importance list does not make it the problem, because importance has no direction, the late rate is lowest there, and the First Class coefficient is what carries direction. There is no regional or category program, because Canada's coefficient is real but small, and the within-mode AUC does not turn it into a ranking. The model never used the shipping date, real days, delivery status, scheduled days, order status, product name, city, state, country, market, department or personal data as inputs. Finally, the settings (L2 with `C` 1.0, 200 trees and a leaf floor of 50) were fixed in the script before I read the test score and were not tuned on the holdout; a different leaf floor might move an importance in the third digit, but it would not create a within-mode ranking absent from these scores.
