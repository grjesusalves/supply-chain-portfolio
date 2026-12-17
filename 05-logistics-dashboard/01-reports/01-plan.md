# Plan: logistics network and executive dashboard (Olist)

Olist does not publish a distance column, and its delivery clock sits on the order while freight and the seller sit on the item; this page therefore settles the question, the grain of each metric, and what 'distance', 'delivery time' and 'freight' mean before any of them is measured. It computes no rate, draws no map and builds no dashboard.

## Business question

Where are our customers relative to our sellers, how does distance affect delivery time and freight cost, and what does leadership need to see weekly?

Four readers use the answer, and each uses a different part of it. A **logistics lead** uses the network picture; if demand sits in states with few sellers, the conversation is coverage, not a faster carrier. A **fulfillment lead** uses delivery days split into seller handling and transit, given that a long wait inside one city is a seller problem while a wait that grows with kilometers is a network problem, and the two call for different meetings. A **finance partner** sets freight beside distance and beside weight, to see whether the business pays for distance, for heavy goods or for both. The **weekly reader**, finally, is a non-technical executive who needs one page, the same definitions every week, and no new chart unless it changes a decision.

## Grain, because one order is not one distance

An Olist order can contain several items, and those items can come from different sellers. Delivery timestamps live on the order, whereas freight and the seller live on the item; the customer zip lives on the customer row attached to the order, and the seller zip on the seller.

| Question | Grain | Why |
|---|---|---|
| Where are customers? | `customer_unique_id` | One person can place many orders. Counting `customer_id` would count orders, not people. |
| Where is demand? | `order_id` | Leadership cares about orders, not about unique people, when they ask "where is the volume." |
| Where are sellers? | `seller_id` | The seller table has one zip prefix per seller. This is not a warehouse network. |
| Freight versus distance | order item | `freight_value` is stored on the item, and each item has one seller. |
| Delivery time versus distance | order | The customer waits once, for the order. The clock is on the order, not on the item. |

**Decision.** On an order with more than one seller, delivery time is compared with the **farthest** seller-to-customer distance on that order, because the customer cannot receive the order until the last piece is in motion, and the short hop is not the one that explains the wait. The analysis counts how often an order has more than one seller, and the rule stays fixed whatever the chart shows. Freight, on the other hand, never uses that maximum: each item keeps its own distance and its own `freight_value`.

## What 'distance' means

There is no distance field. `olist_geolocation_dataset.csv` holds latitude and longitude by zip prefix, with many rows per prefix, 1,000,163 rows in all in the file already downloaded (see `03-data/README.md`).

**Decision.** For each zip prefix, the mean latitude and the mean longitude define the prefix centroid, and distance is the haversine distance, in kilometers, between the customer centroid and the seller centroid. Haversine is great-circle distance on a sphere; it is not road distance, not driving time, and not what a carrier charges.

A loose Brazil box, latitude -34 to 6 and longitude -74 to -32 with the boundary counted as inside, serves as a sanity check on the coordinates. A point outside it is counted, not dropped.

A prefix with no geolocation row cannot have a distance. Those items stay in the volume counts and drop out of every distance metric, and the analysis counts them. None is filled with a state average, since a filled-in distance would invent the very pattern this project sets out to measure.

Joining geolocation to items **before** collapsing to one centroid per prefix would multiply rows. The SQL in `05-sql/01-kpi_definitions.sql` therefore aggregates geolocation first, and the analysis proves the row counts before and after the join.

## What 'delivery time' means

**Decision.** Headline delivery time is purchase-to-door, that is, `order_delivered_customer_date` minus `order_purchase_timestamp`, in days. That is what the customer feels.

The population is every order whose `order_status` is `delivered` and whose delivered timestamp is present and later than the purchase; anything else is not a completed delivery, and the analysis lists the other statuses and the null timestamps that stay out of the median.

Purchase-to-door also splits into three legs, given that distance can explain only the last one. The approval lag runs from purchase to `order_approved_at`. Handling runs from approval to `order_delivered_carrier_date`, and it is mostly the seller rather than the map. Transit runs from the carrier handoff to `order_delivered_customer_date`, and it is the leg that should grow with kilometers. The weekly page shows purchase-to-door as the headline with transit beside it; a network change is on the table only if transit, rather than handling, grows with distance.

**On time** means delivered on or before `order_estimated_delivery_date`. Olist's estimate may already be looser for far destinations, so a far state can be slow in days and still 'on time'. Both median days and the on-time rate are therefore reported, because the rate alone would hide precisely the thing distance is supposed to affect.

Days are summarized by the median, with the mean beside it. A few very late orders pull a mean upward, and leadership acts on the typical order.

## What 'freight' means

**Decision.** Freight is `freight_value` on the order item, in Brazilian reais, for the same delivered orders used in the delivery-time metrics. The population is shared so that the two relationships can be read together.

Three freight figures are reported: total freight, median freight per item, and freight per kilogram after joining `olist_products_dataset.csv` on `product_id`. Weight is the control, and a chart of freight against distance that ignores weight is not an answer. Items with missing or non-positive weight stay in the freight totals and drop out of freight per kilogram; the analysis counts them.

Price is context, not a driver under test. Freight can be shown as a share of `price`, so that a R$15 freight bill reads differently on a cheap item than on an expensive one. That said, no claim is made that price causes freight.

## What leadership sees weekly

The data is a historical public extract, not a live feed. 'Weekly' means the page is shaped as a weekly operating review, with one row per week of `order_purchase_timestamp` plus a few cuts, and it is never described as a live pipeline.

The page, and only the page, carries seven items. First, the orders purchased that week. Second, median purchase-to-door days and median transit days. Third, the on-time rate against the estimated delivery date. Fourth, total freight and median freight per item. Fifth, the share of items that cross a state line, where the customer state differs from the seller state. Sixth, one distance-band table with order count, median purchase-to-door days, median transit days and median freight per item. Seventh, customers by state next to sellers by state, so that coverage is visible without a second report.

Review score is not on this page. The project folder used to mention reviews; however, this brief does not, and a star rating answers neither where customers sit nor what distance does to time and freight.

The distance bands come from the distance distribution once it is visible, and they are then written down and left unchanged rather than adjusted to make a chart look smoother. The plan does not invent the cut points.

## KPIs and their formulas

The plan calculates none of these numbers. It fixes the formulas, so no denominator could quietly change once the data was open, and the file sizes and row counts already in `03-data/README.md` are inventory, not findings.

**Cross-state share.** Among delivered items with both a customer state and a seller state, the share where those states differ.

**Median purchase-to-door.** The median of purchase-to-door days on delivered orders with a usable timestamp pair.

**On-time rate.** Among those same orders, the share delivered on or before `order_estimated_delivery_date`. Orders with a null estimate drop out of this rate alone, and the analysis counts them.

**Median freight per item.** The median of `freight_value` on delivered items.

**Freight per kilogram.** `freight_value` divided by product weight in kilograms, on delivered items with a positive weight. The product table stores weight in grams, and the SQL converts it.

**Distance band summary.** For each band, the item count, median distance and median freight per item, and, at order grain, median purchase-to-door and median transit under the farthest-seller rule above.

Those definitions live in SQL (`05-sql/01-kpi_definitions.sql`), and the dashboard reads the same definitions. A number that exists only inside a notebook will drift from the number on the page.

## Scope

| Decision | Choice | Why |
|---|---|---|
| Dataset | Brazilian E-Commerce Public Dataset by Olist, nine CSVs already in `03-data/01-raw/` | Same files as the Kaggle release. Source and license are in `03-data/README.md`. Non-commercial, with attribution. |
| Tables this question needs | orders, customers, sellers, order items, geolocation, products | Payments, reviews, and category translation do not answer this question. |
| Distance | Mean lat/lng per zip prefix, then haversine in km | The file has many points per prefix. Road distance is not in the data. |
| Delivery headline | Purchase-to-door, median, delivered orders only | What the customer feels. |
| Delivery split | Approval, handling, transit | So we do not blame the map for a seller delay. |
| Multi-seller orders | Farthest seller for delivery time; each item for freight | The clock is on the order. The bill is on the item. |
| Weight | Joined from products, freight per kg | Stops a weight effect from being called a distance effect. |
| Weekly page | The seven items listed above | An executive page, not the whole analysis. |
| Tool for the metrics | SQL | The skill this project is meant to show is joins and KPI definitions. |
| Dashboard | An interactive HTML page on GitHub Pages | Built in Construct from these definitions. |
| Executive summary and business report | Written in Execute | The plan reserves `01-reports/` for them. |

## Out of scope

A routing or warehouse-location solver is out of scope; the work can show that demand and sellers sit in different states, but it recommends no new building from a centroid. Carrier choice is out as well, since the files name no carrier. So is a regression leaderboard, because distance bands, the transit split and freight per kilogram make the argument, and a model is optional rather than the deliverable. Review text, payments and marketing stay out, and so does any conversion of reais to dollars, which would rest on a rate nobody observed. The plan itself, finally, builds no dashboard.

## Decisions locked here

Customer location is the order's customer, counted as a person with `customer_unique_id` and as demand with `order_id`. Distance is haversine kilometers between zip-prefix centroids, and missing prefixes are excluded rather than imputed. Delivery time is compared with the farthest seller on the order, while freight stays at item grain and is also shown per kilogram. The headline time is purchase-to-door, with transit beside it; on-time uses Olist's estimated date and is never the only time metric. The weekly page holds the seven items listed above, with no review score, and an interactive HTML page on GitHub Pages is the dashboard.
