# Plan: late delivery risk (DataCo)

PACE stage: **Plan**. The DataCo file holds 180,519 order lines, each carrying a flag that says whether the shipment arrived late; this page decides what that flag means, which numbers deserve trust and what a model may see. It computes no late rate, fits no classifier and recommends no shipping mode.

## How I would say this in an interview

The business is not really asking for a model. It is asking which orders are likely to miss the date the customer was promised, and whether those misses cluster in a shipping mode, a region or a product category; I therefore split the question into two jobs that share the same data and must not be confused.

The first job is a scorecard. Once deliveries have happened, what share arrived on time, how many days did shipping actually take, and which mode, region or category accounts for the misses? That is descriptive work, and SQL is the right tool, because the question calls for a few grouped rates rather than a prediction.

The second job is a watchlist. At the moment an order is placed, before the carrier has moved it, which orders deserve attention because they resemble past late orders? That is a classification model, and it is useful only if it relies on information the business would actually hold at order time. A model allowed to see the delivery status does not predict lateness; it reads the answer key. Plan is where those rules are written down, before any chart can tempt me to change the question.

## Business question

Which orders are likely to arrive late, and which shipping modes, regions or product categories drive the delays?

Each reader uses a different cut. A fulfillment lead reads the scorecard by mode, because if one mode misses its own promise far more often than the others, the fix is the promise or the carrier, not a smarter model. A regional operator reads it by order region and market, and here two things must be separated: a region with a worse slip has an execution problem, whereas a region that merely looks worse because it relies on a slower mode has a mix problem. A category manager reads it by department and category for the same reason, since a category that is late because it ships First Class calls for a different conversation from one that is late inside Standard Class. The watchlist, on the other hand, serves whoever can still step in before the ship date, that is, customer service or the person assigning a shipping mode; that person does not yet know the actual transit days, and the model may not know them either.

## What 'late' means

The file already carries a label, `Late_delivery_risk`, which is 1 if the shipment is late and 0 otherwise. The data dictionary (Constante, Silva and Pereira, 2019) also lists `Delivery Status` with four values (Late delivery, Advance shipping, Shipping on time and Shipping canceled), `Days for shipping (real)` for the actual shipping days, `Days for shipment (scheduled)` for the promised days, and `Shipping Mode` with four values (Standard Class, First Class, Second Class and Same Day).

**Decision.** The prediction target is `Late_delivery_risk`. The business question concerns arriving late, not arriving early, being canceled or being merely 'not perfect'; an early shipment is therefore not a late delivery, and a cancel is not a delivery at all.

I will not assume at this stage that the flag equals 'real days greater than scheduled days', nor that it lines up one for one with `Delivery Status`. Other public write-ups claim a perfect match between late status and the flag, but that is their result, not mine. Analyze will build the cross-tab and the day comparison, and the flag remains the target only if that check agrees; if it does not, I stop and commit to one definition in writing before any model is fit.

**Decision.** `Delivery Status`, `Days for shipping (real)` and anything else known only after the shipment has moved are **outcome fields**. They may define the KPI, but they may not feed the classifier, because putting them in the model would make its accuracy look excellent and leave it useless on a new order.

## KPIs and their formulas

None of these numbers is calculated here. The formulas are fixed now so that Analyze cannot quietly change the denominator.

The file has **180,519 rows and 53 columns** (see [03-data/README.md](../03-data/README.md)). A row is an order line, not necessarily a unique order, since `Order Id` can repeat; until Analyze checks whether every line on an order shares the same shipping outcome, every KPI below is computed at **line** grain.

**On-time delivery rate.** Among lines that were not canceled, the share with `Late_delivery_risk` equal to 0, that is, the lines that were genuinely a delivery attempt and were not flagged late, over all delivery attempts. The **late rate** is one minus that, on the same denominator.

**Why canceled lines leave the denominator.** A canceled shipment neither kept nor broke a delivery promise; if cancels are coded as 'not late', leaving them in makes on-time delivery look better than the operation really was.

**Lead time.** `Days for shipping (real)` on the same non-canceled lines. I report the **median**, with the mean beside it, because a handful of very long shipments pulls a mean up, whereas a fulfillment lead acts on the typical shipment, which the median captures, and on the tail, at which the mean hints.

**Schedule slip.** Real days minus scheduled days on the same lines, so that a positive slip means the shipment took longer than promised. It is the operational reading of lateness, the number of days by which the promise was missed rather than a 0 or a 1.

**The cuts that answer 'what drives delays'.** Late rate and median slip by `Shipping Mode`, by `Order Region` and `Market`, and by `Category Name` and `Department Name`. A high late **count** is not a high late **rate**, because Standard Class may hold the most late lines simply because it holds the most lines; the scorecard therefore leads with the rate and the slip and shows the line count beside every rate. Those grouped rates are built in SQL in [05-sql/](../05-sql/01-kpi_late_delivery.sql), so that the definition lives in one query rather than only inside Python.

## What the classifier may see

The candidate features are the fields known when the order is placed: `Shipping Mode` and `Days for shipment (scheduled)`, which may be the same fact written twice; `Order Region`, `Market` and `Order Country`; `Category Name`, `Department Name` and `Product Name`; `Customer Segment`; the quantity, price, sales and discount fields on the order line; and calendar parts of the order date, though not of the shipping date.

The model may not see `Late_delivery_risk`, the target, nor `Delivery Status` or `Days for shipping (real)`, nor `Shipping date (DateOrders)` if that field records when the goods actually moved. Customer name, email and street-level identifiers are personal data; they are not predictors I want, they have no place in a public portfolio, and they are dropped before any table is written to `03-data/02-processed/`.

## How I will know the model worked

A late delivery classifier is easy to overpraise. If most lines are late, a model that says 'everything is late' earns a high accuracy while doing nothing, so accuracy will not be the headline score. Three comparisons follow, all scored on held-out data and never on the rows a model was fit on.

1. **Majority class baseline.** Predict the more common label for every line; this is the score for doing nothing.
2. **Shipping mode baseline.** Predict using only `Shipping Mode`, with each mode's late rate estimated on the training rows alone. If the full model cannot beat this, the other features add no operational signal, and the honest recommendation is to manage the mode, not to deploy a model.
3. **The models.** A logistic regression first, because a coefficient on shipping mode is something a fulfillment lead can argue with, and then one tree model in scikit-learn, because interactions such as a category that is late in only one region are exactly what a single coefficient misses.

I report **ROC AUC** for ranking, that is, whether a line that was actually late tends to receive a higher risk score than one that was not, and **average precision**, because it focuses on the late class rather than on the easy on-time lines. I also report **recall on late lines** at one chosen threshold, since missing a late line is the operational failure.

## Scope

| Decision | Choice | Why |
|---|---|---|
| Dataset | DataCo Smart Supply Chain, Mendeley Data, DOI 10.17632/8gx2fvg2k6.5, CC BY 4.0 | Already on disk at `03-data/01-raw/DataCoSupplyChainDataset.csv`, Latin-1, 180,519 lines and 53 columns. Cite Constante, Silva and Pereira (2019). |
| File I won't use | `tokenized_access_logs.csv` | Web logs answer a different question. |
| Grain | Order line, until Analyze checks `Order Id` | The flag lives on the line. |
| Target | `Late_delivery_risk` | It matches "arrive late", and early isn't late. |
| KPI population | Drop canceled lines | A cancel isn't an on-time delivery. |
| Model inputs | Order time fields only | Otherwise the model sees the outcome. |
| Models | Logistic regression, then one scikit-learn tree model | Interpretable first, then interactions. |
| KPI tool | SQL | The scorecard is a grouped rate. |
| Model tool | Python and scikit-learn | What the project brief asked for. |
| Dashboard | Not at this stage | It comes in Execute, once the scorecard and the model exist. |

## Out of scope

A dollar cost per late day is out: the file has sales and profit fields but states no penalty for lateness, so any cost figure here would be invented. Fraud, payment type and the access logs are out as well. I may recommend changing a customer's shipping mode, but I will not simulate a re-price.

## What Analyze will check

1. Confirm 180,519 rows and 53 columns, and that the read uses Latin-1.
2. Count distinct `Order Id` against rows and, if they differ, show whether shipping mode, the late flag and real days are constant inside an order.
3. Cross-tab `Late_delivery_risk` against `Delivery Status`.
4. Compare the flag with real days minus scheduled days, and record every disagreement rather than smoothing it over.
5. Count canceled lines and how the flag labels them.
6. Measure the class balance of the flag on non-canceled lines.
7. Count nulls, especially on the candidate features.
8. Check whether `Days for shipment (scheduled)` is a one to one relabeling of `Shipping Mode`.
9. Measure the number of levels in region, category and product name.
10. List the personal data columns to drop before anything is saved.

## Decisions

The target is `Late_delivery_risk`, subject to the day comparison, and the on-time rate excludes canceled lines. The classifier sees no outcome field, and the headline scores are ROC AUC, average precision and late class recall, measured against a majority baseline and a shipping mode baseline. Logistic regression comes first and one tree model second; there is no horse race. Nothing needs downloading, because `DataCoSupplyChainDataset.csv` already sits in `03-data/01-raw/` on the project machine, git-ignored because of its size.
