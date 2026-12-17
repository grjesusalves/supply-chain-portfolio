# Executive summary: late delivery risk at DataCo

Of the **172,765** DataCo order lines placed between 2015-01-01 and 2018-01-31 that were a real delivery attempt, that is, every line except the 7,754 canceled ones, **98,977** arrived late, a late rate of about **57.3%**; more than half of all deliveries missed their promise. A line counts as late when the file's `Late_delivery_risk` flag is 1, and on these lines the flag means exactly one thing: delivery took more days than the shipping mode promised. The question was whether those misses come from the shipping mode, the region or the product category. The answer is the shipping mode.

![Late rate by shipping mode](../02-visualizations/02-late_rate_by_shipping_mode.png)

First Class is the clearest problem: it promises 1 day and takes 2 on every one of its **26,513** lines, so it is late **100%** of the time, in every region and every market. Second Class comes next, late on **26,987 of 33,806** lines, about 80%, with a typical slip of 2 days. Standard Class has the most late lines, **41,023**, yet the lowest late rate, about 40%, and its typical line arrives on time.

Region and category do not change that picture. Inside each mode the five markets sit within about five points of one another, against a gap of about 60 points between First Class and Standard Class, and the large categories sit right on the overall rate.

![Late rate by mode inside each market](../02-visualizations/03-late_rate_by_mode_and_market.png)

I also tested whether a model could flag late orders better than the mode alone. Granted, a logistic regression and a random forest that also knew region, category, customer segment, order month and weekday, quantity, price and discount had every advantage on paper. On orders they never saw, however, neither beat a rule that knows only the shipping mode. When each flagged the same number of lines, the mode rule caught **13,828** late lines, the logistic model **13,790** and the forest **13,762**.

![Test ROC AUC inside each mode](../02-visualizations/04-auc_inside_each_mode.png)

**Recommendation.** Fix the First Class promise or the operation behind it, and treat Second Class as the next mode to manage. Deploy no classifier and set no threshold on one, because neither beat the mode rule. No dollar impact is claimed, because none was calculated. The fix is operational, not statistical.

The [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/) shows the same scorecard, and the [business report](06-business-report.md) has the longer version.
