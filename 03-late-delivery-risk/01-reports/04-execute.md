# Execute: late delivery risk (DataCo)

PACE stage: **Execute**. Every one of the 26,513 First Class lines in this file arrived late, and no model trained on the other fields ranked late orders better than the shipping mode alone; this page turns those two facts into a decision a hiring manager can read in two minutes. It refits no model and picks no threshold, because the rates come from the Analyze scorecard and the model scores from the Construct holdout, used exactly as they came out.

## What I deliver

A fulfillment lead receives three things, and none of them is a classifier. The first is the mode scorecard, which gives the late rate, line count and median slip for each of the four shipping modes on **172,765** non-canceled lines. The second is the recommendation, which is to manage the shipping mode and fix the First Class promise, or the operation behind it, rather than deploy a model. The third is the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/), which opens in any browser; the longer write-up is the [business report](06-business-report.md).

The data behind the dashboard is `03-data/02-processed/40-mode_scorecard.csv`, which holds the non-canceled rows already in `06-late_rate_by_shipping_mode.csv` and `04-kpi_overall.csv`, with the scheduled days copied from the non-canceled day grid.

## Question

Which orders miss the date the customer was promised, and does the miss come from a shipping mode, a region, a category or something a model can rank at order time?

## Answer

It is the shipping mode. Of the lines that were a genuine delivery attempt, **98,977 of 172,765 are late**, a late rate of about **57.3%**, which leaves on-time delivery at **73,788**, about **42.7%**.

| Shipping mode | Lines | Late lines | Late rate | Median slip (days) | Scheduled days | Median real days |
|---|---:|---:|---:|---:|---:|---:|
| First Class | 26,513 | 26,513 | 100% | 1 | 1 | 2 |
| Second Class | 33,806 | 26,987 | 79.8% | 2 | 2 | 4 |
| Same Day | 9,293 | 4,454 | 47.9% | 0 | 0 | 0 |
| Standard Class | 103,153 | 41,023 | 39.8% | 0 | 4 | 4 |

![Late rate by shipping mode](../02-visualizations/02-late_rate_by_shipping_mode.png)

First Class promises 1 day and takes 2 on every non-canceled First Class line, so not a single First Class line in this file arrived on time. Standard Class, on the other hand, has both the most late lines (41,023) and the lowest late rate, and its median slip is 0.

Once the mode is fixed, region does not move the rate. First Class is late in all 23 regions and all 5 markets, and the median slip is 1 day in every region. The largest gap between a region's late rate and the rate its mode mix implies belongs to Canada, about **6.5 points below** its mix, on only **907** lines. Category gives the same negative result: the median slip is 1 for 49 of 50 categories, and Cleats, the largest category, is late on 13,496 of 23,514 lines, about 57.4%, right beside the overall rate.

The models lost to the mode rule. On held-out orders, with **19,722** late lines out of **34,272**, test ROC AUC is about **0.738** for the shipping mode baseline, **0.736** for the logistic regression and **0.735** for the random forest. When each rule flags the same share of lines, 19,613 of 34,272, the mode catches **13,828** late lines, the logistic model **13,790** and the forest **13,762**. Shipping mode carries about **93%** of the forest's impurity importance, category under 1%.

![Test AUC and average precision by model](../02-visualizations/04-test_auc_ap_by_model.png)

## Recommendation

Manage the shipping mode. The First Class promise is 1 day and delivery takes 2 on all **26,513** non-canceled First Class lines, so either the promise or the operation must change. Second Class is the next mode to manage, late on **26,987 of 33,806** lines with a median slip of 2 days. Neither the logistic model nor the random forest should be deployed.

## What I deliberately did not do

I set no operating threshold on either model, because neither beat the shipping mode baseline, so there is no score cutoff worth operating; the 0.5 table in Construct describes one arbitrary cut that is not adopted here. I make no dollar claim either, since the file carries no cost for a late delivery; if money comes up, the honest answer is that the figure is not available. Nor did I refit, add a fifth model or build a watchlist that ranks region or category inside a mode.

## Where to look

The [business report](06-business-report.md) has the long version, [Analyze](02-analyze.md) the scorecard and the region check, [Construct](03-construct.md) the model scores, and [02-visualizations/](../02-visualizations/README.md) every chart.
