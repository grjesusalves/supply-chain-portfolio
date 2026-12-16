# Business report: late delivery at DataCo

This report is written for a fulfillment lead; the two-minute version is [Execute](04-execute.md). It refits no model, sets no threshold and claims no dollar saving.

## Question

Which orders miss the date the customer was promised, and do those misses sit in a shipping mode, a region or a product category? The person who can still change the outcome is the one who sets the shipping promise; a model that scores the line after the mode has been chosen therefore arrives too late to matter.

## What 'late' means

Each row in the file is an order line. The KPI population is every line whose `Delivery Status` is not `Shipping canceled`, because a cancel neither kept nor broke a delivery promise and has no place in the denominator. Late means `Late_delivery_risk` equal to 1, and on this population that flag matches real days greater than scheduled days on every line.

| KPI | Definition | Result |
|---|---|---|
| Population | Non-canceled lines | 172,765 |
| Late lines | Flag = 1 | 98,977 |
| On-time lines | Flag = 0 | 73,788 |
| Late rate | Late lines over population | 98,977 of 172,765, about 57.3% |
| On-time rate | On-time lines over population | 73,788 of 172,765, about 42.7% |
| Schedule slip | Real days minus scheduled days | Median of **1** on the pooled lines |

That pooled median is a mixture, not the median of any single shipping mode, so the report leads with the mode table rather than with 'usually one day late'.

## The mode table

The table is sorted by late rate, and the line count sits beside the rate on purpose, because Standard Class has both the most late lines and the lowest rate.

| Shipping mode | Lines | Late lines | Late rate | Median slip (days) | Scheduled days | Median real days |
|---|---:|---:|---:|---:|---:|---:|
| First Class | 26,513 | 26,513 | 100% | 1 | 1 | 2 |
| Second Class | 33,806 | 26,987 | 79.8% | 2 | 2 | 4 |
| Same Day | 9,293 | 4,454 | 47.9% | 0 | 0 | 0 |
| Standard Class | 103,153 | 41,023 | 39.8% | 0 | 4 | 4 |

The lines add up (26,513 + 33,806 + 9,293 + 103,153 = 172,765), and so do the late lines, to 98,977.

![Late rate by shipping mode](../02-visualizations/02-late_rate_by_shipping_mode.png)

First Class does not vary at all. The promise is 1 day and delivery takes 2 on every non-canceled First Class line, so the slip is 1, the flag is 1, and no on-time First Class line exists. Second Class promises 2 days, but the median line takes 4, which puts the median slip at 2, with 26,987 of 33,806 lines late. Same Day promises 0 days and its median slip is 0, because its 4,454 late lines are fewer than half of 9,293; when a Same Day line does miss, it misses by a day. Standard Class promises 4 days and its median real days are also 4, so the typical line meets its promise; the mode nonetheless accounts for 41,023 late lines, the largest late count in the file, at a rate of about 39.8%.

![Real shipping days by shipping mode](../02-visualizations/03-real_days_by_shipping_mode.png)

The same four rows are on the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/), built from `03-data/02-processed/40-mode_scorecard.csv`.

## Region and category do not move the rate

Once the shipping mode is fixed, region does not justify a second program. First Class is late in all 23 regions and all 5 markets, the median slip is 1 day in every region, and the median lead time is 3 days in every region, which ranks no place above another because it is simply the pool.

Within a mode, the five markets barely separate. First Class is late on 100% of lines in every market, and Standard Class runs only from about 39.5% in LATAM (11,790 of 29,812) to about 40.0% in Pacific Asia (9,459 of 23,630); none of those gaps approaches the gap between First Class at 100% and Standard Class at about 39.8%.

I also checked whether each region's late rate is merely the product of its mode mix. The largest gap between the actual rate and the rate its mix implies belongs to Canada, about 6.5 points below its mix on only 907 lines, and Canada's First Class lines are still all late; that gap is no reason to stand up a regional program. The source table is `03-data/02-processed/13-region_rate_vs_mode_mix.csv`.

Category gives the same negative result. The median slip is 1 for 49 of 50 categories, the exception being Men's Golf Clubs, with 135 of 274 lines late and a median slip of 0. The largest categories sit on the overall rate, Cleats at 13,496 of 23,514 (about 57.4%), so a category manager who starts with the highest rate, Golf Bags & Carts at 42 of 61, is starting with 61 lines.

## What the models did

On orders held out of training, with 19,722 late lines out of 34,272 test lines, a logistic regression and a random forest that also saw region, category, customer segment, the order's month and weekday, quantity, price and discount did not beat a baseline that knows only the shipping mode. Test ROC AUC is about 0.738 for the mode baseline, 0.736 for the logistic regression and 0.735 for the forest. When each flags the same share of lines, 19,613 of 34,272, the mode catches 13,828 late lines, the logistic model 13,790 and the forest 13,762; and inside Second Class, Same Day and Standard Class, where the flag still varies, the models do not rank late lines. The forest places about 93% of its impurity importance on shipping mode and under 1% on category. The models lost to the mode rule.

![Test AUC and average precision by model](../02-visualizations/04-test_auc_ap_by_model.png)

## Recommendation

Fix the First Class promise or the operation that delivers it, because the promise is 1 day and delivery takes 2 on every non-canceled First Class line (26,513 of 26,513). Second Class is the other mode to manage, with 26,987 of 33,806 lines late and a median slip of 2 days. Deploy no classifier and set no operating threshold on either model, since neither beat the shipping mode baseline. The file holds no dollar penalty for a late day, so no dollar impact is estimated; inventing one would be a mistake.

## How this was delivered

Plan locked the late definition and ruled out a dollar impact before any rate was computed ([Plan](01-plan.md)). Analyze measured the scorecard without fitting a model ([Analyze](02-analyze.md)), and Construct scored the two baselines, the logistic model and the forest, stopping short of a threshold ([Construct](03-construct.md)). This page says what to do with those results, and the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/) shows them in a browser.
