# Analyze: logistics network and executive dashboard (Olist)

PACE stage: **Analyze**. Of 110,189 delivered items, 70,328 cross a state line, and that single count already says more about this network than any map would; this page checks the grain, builds distance, and sets delivery time and freight beside that distance. It neither builds the dashboard, nor freezes the distance bands, nor writes a recommendation.

The checks below are the ones [the plan](01-plan.md) said Analyze would confirm. Every figure comes from `04-src/01-analyze_logistics.py`, run on the local raw files rather than a fresh download; the joins and the KPI filters are the SQL in `05-sql/02-kpi_analyze.sql`, the aggregate tables sit in `03-data/02-processed/`, and the charts in `02-visualizations/`. The raw CSVs stay git-ignored. Purchase timestamps in the file carry no timezone, so they are reported as stored, and the currency is Brazilian reais throughout, with nothing converted.

## How I would say this in an interview

There are **96,096 customer people** and **99,441 orders**, so counting `customer_id` would have counted orders rather than people. The **3,095** sellers sit in **23** states, while customers sit in **27**. São Paulo holds 41.9% of the people (40,302 of 96,096) and 59.7% of the sellers (1,849 of 3,095); Rio de Janeiro runs the other way, with 12.9% of the people and 5.5% of the sellers, and Paraná is seller-heavy, with 5.1% of the people and 11.3% of the sellers. Four states have customers and no seller at all. Of the items actually delivered, **70,328 of 110,189 cross a state line**, that is, 63.8%.

Olist does not publish a distance. The geolocation file has 1,000,163 points across 19,015 zip prefixes, so I first took the mean latitude and longitude of each prefix and then computed the haversine kilometers between the customer prefix and the seller prefix, with an earth radius of 6,371 km. The median item distance is **432 km** and the mean **596 km**; the shape is skewed, with a tall pile under 100 km and a long tail, so the bands below are round cuts near the percentiles, proposed here and frozen in Construct.

On **96,470 delivered orders**, the median purchase-to-door time is **10.2 days** and the mean **12.6**. Median transit, carrier to door, is **7.1 days**, and median handling, approval to carrier, is **1.8 days**. Across the bands, handling stays between 1.7 and 1.9 days, whereas transit rises from 2.0 days under 50 km to 13.2 days at 1,000 km or more. The extra wait shows up in transit, not in seller handling. That describes these orders; it does not claim that kilometers caused the wait.

Median freight per item is **R$16.26**, and it rises in every longer band, from R$9.06 to R$25.38. Median freight per kilogram is **R$22.22**, yet it does not rise in the second band, which means weight is doing some of the work; that is precisely why freight per kilogram is on the page at all.

**89,936 of 96,470** orders, or **93.2%**, arrived on or before the promised calendar date, and even the longest band is 89.6% on time although its median wait is 16.4 days. The promise moves with the haul, so both days and the rate are required. A timestamp comparison, moreover, would have called 1,292 same-day deliveries late, because every estimate in this file is stored at midnight.

Only 1,275 of the 96,470 delivered orders have more than one seller. The farthest-seller rule changes the distance band for 558 of them, and it cannot move the overall median days, which does not use distance at all.

## What was checked

The plan's ten checks come first, and the relationships those checks justify follow; no dashboard is built here.

1. Row counts against `03-data/README.md`, from the nine CSVs.
2. People against orders against sellers, and the share of orders with more than one seller.
3. `order_status`, null door timestamps, and any door timestamp on or before purchase.
4. The minimum and maximum `order_purchase_timestamp`, measured rather than assumed.
5. Zip prefixes with no centroid after the collapse, with and without zero-padding.
6. Item rows before and after the geolocation join, which must not grow.
7. Centroid coordinates outside a loose Brazil box, counted rather than dropped.
8. Null and non-positive freight, price and weight.
9. Null `order_estimated_delivery_date` on the delivered population.
10. The distribution of item distance, and a proposed set of bands.

## 1. Shape

The files were read with the csv module, so that a quoted line break does not become a second row. The translation file carries a byte-order mark on its header, although stripping it leaves the row count unchanged, and reviews, payments and the translation were counted but not loaded, since they fall outside the question.

| File | Rows | Columns | Matches `03-data/README.md` |
|---|---:|---:|---|
| `olist_customers_dataset.csv` | 99,441 | 5 | Yes |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | Yes |
| `olist_order_items_dataset.csv` | 112,650 | 7 | Yes |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | Yes |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | Yes |
| `olist_orders_dataset.csv` | 99,441 | 8 | Yes |
| `olist_products_dataset.csv` | 32,951 | 9 | Yes |
| `olist_sellers_dataset.csv` | 3,095 | 4 | Yes |
| `product_category_name_translation.csv` | 71 | 2 | Yes |

These counts are an inventory, not a finding. The script stops if a key that should be unique is not; `order_id`, `customer_id`, `seller_id` and `product_id` are all unique, and there are **0** duplicate `(order_id, order_item_id)` pairs.

## 2. Grain

| Check | Result |
|---|---|
| Orders | **99,441** |
| Distinct `customer_id` | **99,441** (one row per order) |
| Distinct `customer_unique_id` (people) | **96,096** |
| People with more than one order | **2,997** (maximum 17 orders) |
| People in more than one state | **39** (38 in two states, 1 in three) |
| Sellers | **3,095**, in **23** states |
| Customer states | **27** |
| Items | **112,650** |
| Orders with at least one item | **98,666** |
| Orders with no item | **775** |
| Orders with more than one seller, among orders that have an item | **1,278 / 98,666** |
| Same share on the delivered population | **1,275 / 96,470** |
| Items whose order, customer, or seller is missing | **0** |
| Sellers in the seller table with no item | **0** |

`customer_id` is the order's customer row, whereas `customer_unique_id` is the person, and the state picture counts people. A person in two states is counted in each, so the state counts sum to **96,136**, that is, 96,096 plus 40 extra state links. Demand, on the other hand, counts orders, and each order has one state, so the order counts sum to 99,441.

The 775 orders with no item are not delivered; they can have neither a seller distance nor a freight line, and their statuses appear in section 3.

Multi-seller orders are rare. Of the 95,992 delivered orders with a distance, **558** would land in a different band if delivery time used the nearest seller instead of the farthest, and all 558 are among the 1,269 multi-seller orders that have both a minimum and a maximum distance. The farthest-seller rule stays, because Plan locked it and because 558 orders are no reason to redraw a chart.

## 3. Status, null door times and time order

| `order_status` | Orders | Door timestamp missing | Door timestamp present |
|---|---:|---:|---:|
| delivered | 96,478 | 8 | 96,470 |
| shipped | 1,107 | 1,107 | 0 |
| canceled | 625 | 619 | 6 |
| unavailable | 609 | 609 | 0 |
| invoiced | 314 | 314 | 0 |
| processing | 301 | 301 | 0 |
| created | 5 | 5 | 0 |
| approved | 2 | 2 | 0 |
| All orders | 99,441 | 2,965 | 96,476 |

The eight statuses sum to the 99,441 orders. The population for time and freight is `order_status = 'delivered'`, with a door timestamp present and falling **after** the purchase timestamp.

| Exclusion | Orders |
|---|---:|
| Delivered, door timestamp missing | **8** |
| Delivered, door timestamp on or before purchase | **0** |
| Not delivered, but a door timestamp is present | **6**, all `canceled` |
| Population that remains | **96,470** |

Removing the 8 null door times from 96,478 delivered orders leaves 96,470. No delivered order has a door time on or before purchase, so the 'after purchase' rule removes nobody else, and the 6 canceled orders with a door timestamp stay out, given that a cancel is not a completed delivery.

None of the orders with no item is in the population; by status, they are as follows.

| `order_status` | Orders with no item |
|---|---:|
| unavailable | 603 |
| canceled | 164 |
| created | 5 |
| invoiced | 2 |
| shipped | 1 |
| All | 775 |

Those five statuses sum to 775, and every delivered order has at least one item. The population therefore comprises **110,189 items** on 96,470 orders.

## 4. Purchase-date window

The file marks no timezone, so these are the strings in `order_purchase_timestamp`, and none of them is null.

| Population | Minimum | Maximum |
|---|---|---|
| All 99,441 orders | 2016-09-04 21:15:19 | 2018-10-17 17:30:18 |
| The 96,470 delivered orders | 2016-09-15 12:16:38 | 2018-08-29 15:00:37 |

**26** orders were purchased after the last delivered purchase, 25 canceled and 1 shipped. The undelivered orders, therefore, do not form a second era at the end of the file; they sit inside this window, and they stay out of the time and freight medians because they are not completed deliveries. A missing door time is never a fast delivery.

## 5. Zip prefixes and the centroid

Geolocation collapses to one row per prefix before any join, giving **19,015** centroids from 1,000,163 points. The busiest prefix has **1,146** points, and the file contains **0** null coordinates.

Customer and seller prefixes in this extract are not zero-padded, whereas geolocation prefixes have five characters. The join therefore pads with `printf('%05d', ...)`, which restores the leading zero without inventing a coordinate for a prefix that is still absent.

| Match | Customer rows | Seller rows |
|---|---:|---:|
| Rows | 99,441 | 3,095 |
| Distinct prefixes | 14,995 | 2,246 |
| Missing a centroid, **without** padding | **24,265** | **1,033** |
| Missing a centroid, **with** padding | **279** | **8** |
| Distinct prefixes still missing after the pad | **158** | **8** |

The unpadded join is the wrong join. Plan did not spell out the pad; the data did, and `05-sql/01-kpi_definitions.sql` now says so. The 279 customer rows and 8 sellers that remain are genuinely missing, and they are not filled with a state average.

On the delivered-item population, the same rule drops the distance, not the item.

| Delivered items | Count |
|---|---:|
| Items | 110,189 |
| With both centroids | 109,651 |
| Missing a distance | **538** |
| Missing the customer centroid | 289 (153 distinct prefixes) |
| Missing the seller centroid | 250 (8 distinct prefixes) |
| Missing both | 1 |

538 items lose their distance, since one item misses on both sides. **478** delivered orders have no item distance, and **4** have a distance on some items but not all; the 478 stay in the purchase-to-door median and the on-time rate, but they are placed in no distance band.

## 6. The join does not multiply items

| Check | Rows |
|---|---:|
| Items before the join | 112,650 |
| Items after the centroid join | **112,650** |
| Centroid rows | 19,015 |
| Distinct centroid prefixes | 19,015 |

Had the customer side been joined to the raw points instead of the centroid, the item table would have grown to **17,195,778** rows, and the seller side, joined the same wrong way, to **16,252,304**. That is the fanout the centroid exists to prevent. Freight summed on the exploded table would not be freight.

## 7. Coordinates outside Brazil

The box from the plan spans latitude -34 to 6 and longitude -74 to -32, a point on the boundary counts as inside, and this stage counts without **dropping**.

| Check | Count |
|---|---:|
| Raw geolocation points outside the box | **31** |
| Prefixes with at least one such point | **20** |
| Of those, centroid still inside the box | **10** |
| Centroids outside the box | **10** |
| Centroids with a null coordinate | **0** |
| Delivered items whose customer or seller centroid is outside the box | **8** |

The ten outside centroids are listed in `03-data/02-processed/02-centroids_outside_brazil.csv`; their mean latitudes run from -0.48 to 42.18, and one mean longitude is 121.11. A mean can also hide a bad point, since ten prefixes have an outside point yet a centroid that still lands inside Brazil, the other points pulling the average back. Those were not removed either.

A second warning, again not a drop: **313** prefixes span more than one degree of latitude or longitude (15,937 points), and **2,544** delivered items use one of them as the customer or seller prefix. Plan locked the mean. A median coordinate would resist a stray point; however, this stage does not switch rules.

**7** item distances reach 3,500 km or more, **4** reach 4,000 km and **1** reaches 6,000 km, with a maximum of **8,678 km**. They stay in the 1,000+ band, whose median is 1,664 km, so these few points do not set the median.

## 8. Freight, price and weight

| Check | All items (or products) | Delivered items |
|---|---:|---:|
| Freight null | 0 | 0 |
| Freight equal to 0 | **383** | **381** |
| Freight negative | 0 | 0 |
| Price null, zero, or negative | 0 | 0 |
| Product rows with null weight | **2** | n/a |
| Product rows with weight 0 | **4** | n/a |
| Product rows with negative weight | 0 | n/a |
| Items with null weight | 18 | **18** |
| Items with weight ≤ 0 | 8 | **8** |

Zero freight stays in the freight total and in the median freight per item, as the plan said to count it rather than drop it, and a few zeros cannot decide a median of R$16.26.

Null or non-positive weight keeps an item in the freight total and removes it from freight per kilogram, which affects **26** delivered items (18 null and 8 non-positive); freight per kilogram is therefore computed on the other **110,163**. Every one of the 538 items with no distance has a positive weight, so the 26 weight exclusions all sit inside the distance bands.

Delivered-item money was computed in cents from the file's two-decimal text, so that the total is not a float artifact.

| Amount | Value |
|---|---|
| Total freight | 220,283,580 cents = **R$2,202,835.80** |
| Total item price | 1,322,024,893 cents = **R$13,220,248.93** |
| Median freight per item | **R$16.26** (110,189 is odd, so this is one item's freight) |
| Mean freight per item | R$19.99 (19.991) |
| Median price | **R$74.90** |
| Median freight / price | **0.232** (23.2% of the item price) |

Freight as a share of price is context, not a claim that price causes freight.

## 9. The estimated delivery date

None of the 99,441 orders has a null estimate, so nothing is dropped from the on-time rate for a missing promise.

Every estimate is stored at `00:00:00`, all 99,441 of them, and comparing full timestamps would therefore mark a delivery later on the promised day as late. That happened to **1,292** orders, which is every order delivered on the estimate's calendar day. The definition in `05-sql/01-kpi_definitions.sql` now uses the calendar date: `date(delivered) <= date(estimated)`.

| Rule | On time | Rate |
|---|---:|---:|
| Calendar date (the KPI) | **89,936 / 96,470** | 93.2% |
| Raw timestamp (not the KPI) | 88,644 / 96,470 | 91.9% |

The gap between the two rules is exactly those 1,292 orders. On the calendar rule, **6,534** orders, or 6.8%, are late; nonetheless, the on-time rate is never the only time metric, for reasons the section on delivery time makes plain.

## 10. Item distance, and the bands Construct will freeze

Distance is defined on the 109,651 delivered items with both centroids. The rank quantile below is an observed kilometer, the value at rank `ceil(p × n)` in the sorted list, so for this odd count the 50% rank is the median.

| Rank | Item distance (km) | Farthest-seller distance on the order (km) |
|---|---:|---:|
| Minimum | 0 | 0 |
| 10% | 34.1 | 34.9 |
| 25% | 185.2 | 189.3 |
| 50% | 431.9 | 435.6 (see note) |
| 75% | 791.6 | 800.3 |
| 90% | 1,446.3 | 1,457.5 |
| 95% | 2,086.0 | 2,096.4 |
| 99% | 2,479.2 | 2,483.9 |
| Maximum | 8,677.9 | 8,677.9 |
| Mean | 596.3 | 602.1 |
| n | 109,651 | 95,992 |

The order-distance median used everywhere else is the average of the two central orders, because 95,992 is even; both sit at about 435.6 km, and their average, about **435.6 km**, matches the lower one in the table at one decimal.

The histogram is not a set of equal piles. There is a tall bar under 100 km, another mass around 300 to 500 km, and a tail of **6,234** items at 2,000 km or more, which form the grey bar on the chart and stay in the metrics.

![Item distance is skewed, and the cuts are a proposal](../02-visualizations/02-item_distance_distribution.png)

The **proposed bands** are right-open, so 50 km belongs to 50 to 200 rather than to 0 to 50, and the last band holds everything at 1,000 km or above, the 8,678 km point included.

| Cut | Why this round number |
|---|---|
| 50 km | Just above the 10th percentile (34 km). The local pile. |
| 200 km | Next to the 25th percentile (185 km). |
| 500 km | Just above the median (432 km). |
| 1,000 km | Between the 75th percentile (792 km) and the 90th (1,446 km). |
| 1,000+ | The tail. Not its own set of pretty cuts. |

These bands are not frozen yet, since the distribution is too lumpy to settle them in passing. Construct writes down one set and does not move it to make a chart smoother.

## Delivery time by distance

At order grain, the band follows the farthest seller, and the population is the 95,992 delivered orders with a distance. Handling and transit medians drop negative durations; purchase-to-door does not need to, because the population already requires the door time to follow the purchase.

| Band | Orders | Median km | Median purchase-to-door | Mean purchase-to-door | Median transit | Median handling | On time |
|---|---:|---:|---:|---:|---:|---:|---|
| 0 to 50 | 11,672 | 19 | 4.9 days | 6.2 | 2.0 days | 1.7 days | 11,153 / 11,672 = 95.6% |
| 50 to 200 | 12,832 | 103 | 6.5 | 8.0 | 3.4 | 1.8 | 12,234 / 12,832 = 95.3% |
| 200 to 500 | 30,258 | 355 | 10.0 | 12.1 | 7.0 | 1.8 | 28,323 / 30,258 = 93.6% |
| 500 to 1,000 | 25,829 | 707 | 12.1 | 14.3 | 8.8 | 1.9 | 24,000 / 25,829 = 92.9% |
| 1,000+ | 15,401 | 1,674 | 16.4 | 19.1 | 13.2 | 1.9 | 13,792 / 15,401 = 89.6% |

The five bands sum to the 95,992 orders.

![Transit rises across the bands. Handling does not.](../02-visualizations/03-median_days_by_distance_band.png)

The leg definitions apply to all 96,470 delivered orders, not only those in a band.

| Leg | What it is | Rows used | Rows excluded | Median | Mean |
|---|---|---:|---:|---:|---:|
| Purchase-to-door | Door minus purchase | 96,470 | 0 inside the population | 10.2 days | 12.6 days |
| Approval | Approved minus purchase | 96,456 | 14 with no approval timestamp, 0 negative | 0.014 days | 0.43 days |
| Handling | Carrier minus approval | 95,105 | 15 with a missing timestamp, **1,350 negative** | 1.8 days | 2.9 days |
| Transit | Door minus carrier | 96,446 | 1 with no carrier timestamp, **23 negative** | 7.1 days | 9.3 days |

Approval's median is about 0.014 days, roughly 21 minutes, while its mean is 0.43 days because a few approvals take far longer; the median is the typical order.

Negative handling is a timestamp out of order, not a duration, and the worst case is -171.2 days. Those 1,350 orders amount to 1.4% of the population, and leaving them in would move the handling median only from 1.85 to 1.82 days and the mean from 2.85 to 2.80 days, so the band story does not depend on the exclusion. They are excluded from the handling median and mean nonetheless, while the orders stay in purchase-to-door. Negative transit covers 23 orders, the worst at -16.1 days, and leaving them in leaves the transit median at 7.1 days; the same rule applies.

The three median legs do not add up to the median purchase-to-door time, since 0.014 plus 1.8 plus 7.1 is not 10.2. Medians of different rows do not add, and the leg populations are not the same rows. Therefore, a dashboard that stacked the three medians into the headline would be wrong.

On time falls from 95.6% to 89.6% while median days rise from 4.9 to 16.4. Far orders are slower in days and yet usually 'on time', because the estimate is already looser where the haul is longer; this file does not say how Olist built that estimate.

The purchase-to-door median is the average of two central orders, because 96,470 is even, and comes to about **10.2** days against a mean of about **12.6**. Full-precision medians, means and the two central rows behind every even count are kept in `03-data/02-processed/08-analyze_summary.json` and `03-data/02-processed/03-distance_band_summary.csv`.

## Freight by distance, and freight per kilogram

At item grain, the band follows that item's own distance rather than the order's farthest seller, so an order can have items in different bands, by design.

| Band | Items | Median km | Median freight | Mean freight | Median R$ per kg | Median weight | Cross-state items |
|---|---:|---:|---:|---:|---:|---:|---|
| 0 to 50 | 13,449 | 19 | R$9.06 | R$11.53 | R$18.33 | 500 g | 41 / 13,449 = 0.3% |
| 50 to 200 | 14,708 | 103 | R$11.92 | R$13.82 | R$17.27 | 610 g | 1,294 / 14,708 = 8.8% |
| 200 to 500 | 34,748 | 354 | R$15.70 | R$19.09 | R$20.13 | 800 g | 22,772 / 34,748 = 65.5% |
| 500 to 1,000 | 29,495 | 705 | R$17.75 | R$21.12 | R$23.88 | 710 g | 28,501 / 29,495 = 96.6% |
| 1,000+ | 17,251 | 1,664 | R$25.38 | R$31.70 | R$36.92 | 650 g | 17,251 / 17,251 = 100% |

The five bands sum to the 109,651 items with a distance.

![Freight per item rises. Freight per kilogram dips, then rises.](../02-visualizations/04-median_freight_by_distance_band.png)

The 538 items with no distance are not in this table. Their freight, R$11,609.26, sits inside the R$2,202,835.80 total and outside the chart.

Freight per kilogram is `freight_value / (product_weight_g / 1000)` on each item. The median of those ratios is R$22.22 on 110,163 items, while the mean of the ratios is R$39.33, and that mean is the wrong headline: the lightest positive weight is **2 grams**, and the highest ratio is **R$19,800 per kg**. A 2 gram item with a normal freight bill looks expensive per kilogram.

The other average, total freight on the positive-weight items divided by total kilograms, is 2,202,383.64 reais over 230,222.996 kg, or about **R$9.57 per kg**. Heavy goods dominate that number, and it is neither the median nor what the plan defined; it appears here only so that the R$39.33 mean is never quoted as the cost of moving a kilogram.

The 50 to 200 km band is the one place where median freight per kilogram falls, from R$18.33 to R$17.27, while median freight per item rises, and the median item in that band is heavier, at 610 g against 500 g. That is consistent with a weight mix; it is neither a rate card nor a reason to drop the per-kilogram column. Past that band, both item freight and per-kilogram freight are higher in every longer band.

## Cross-state

Among delivered items with both a customer state and a seller state, **70,328 of 110,189**, or about 63.8%, cross a state line, and no item is missing either state.

The 39,792 same-state items with a distance have a median of **97 km**, whereas the 69,859 cross-state items have a median of **654 km**. The longest same-state item distance in this file is **927 km**, so the 1,000+ band is entirely cross-state. That is a fact about these centroids, not a claim that a state cannot be 1,000 km across.

Short bands stay mostly inside one state, with 0.3% cross-state under 50 km. That reflects the same pattern as distance, not a second cause.

## Where customers and sellers sit

People and orders come from the whole customer table, not only from delivered orders. The largest gap between a state's share of all orders and its share of delivered orders is **0.12 percentage points**, in Rio de Janeiro, so the delivered mix does not draw a different map. Sellers come from the seller table, and **2,970** of its 3,095 appear on a delivered item; São Paulo accounts for 1,769 of those 2,970, or 59.6%, against 59.7% of the full seller table. The mismatch, in other words, is not an artifact of sellers who never delivered.

The top 10 states by customer people follow, with shares computed on 96,096 people and 3,095 sellers.

| State | People | Share of people | Orders | Share of orders | Sellers | Share of sellers |
|---|---:|---:|---:|---:|---:|---:|
| SP | 40,302 | 41.9% | 41,746 | 42.0% | 1,849 | 59.7% |
| RJ | 12,384 | 12.9% | 12,852 | 12.9% | 171 | 5.5% |
| MG | 11,259 | 11.7% | 11,635 | 11.7% | 244 | 7.9% |
| RS | 5,277 | 5.5% | 5,466 | 5.5% | 129 | 4.2% |
| PR | 4,882 | 5.1% | 5,045 | 5.1% | 349 | 11.3% |
| SC | 3,534 | 3.7% | 3,637 | 3.7% | 190 | 6.1% |
| BA | 3,277 | 3.4% | 3,380 | 3.4% | 19 | 0.6% |
| DF | 2,075 | 2.2% | 2,140 | 2.2% | 30 | 1.0% |
| ES | 1,964 | 2.0% | 2,033 | 2.0% | 23 | 0.7% |
| GO | 1,952 | 2.0% | 2,020 | 2.0% | 40 | 1.3% |

![Seller share does not follow customer share](../02-visualizations/05-customers_vs_sellers_by_state.png)

Four states have customers and no seller.

| State | People | Orders | Sellers |
|---|---:|---:|---:|
| AL | 401 | 413 | 0 |
| TO | 273 | 280 | 0 |
| AP | 67 | 68 | 0 |
| RR | 45 | 46 | 0 |

Together they hold 786 people and 807 orders. All 27 customer states and all 23 seller states are in `03-data/02-processed/04-state_summary.csv`, and the chart shows the top 10 because that is where the mismatch is large enough to see. This is a coverage picture, not a site-selection model. A centroid is not a warehouse.

## What is not claimed

First, distance is not shown to cause a longer transit or a higher freight bill. The bands are a cross-section, and product mix, the day of the week and the way the promise was set can all move with distance, while the file names no carrier. Second, flat seller handling across the bands does not prove that sellers are fast; it proves only that the extra days in the longer bands do not sit in the handling leg. Third, the on-time rate does not measure speed, since a 16-day delivery can be on time.

Haversine kilometers are neither road kilometers nor what the carrier charges, and the mean centroid is wrong for any prefix whose points are scattered; the 313 wide prefixes and the ten centroids outside Brazil, used by 8 delivered items, were left in deliberately, and although they set the maximum, they do not set the medians. The mean of freight-per-kilogram ratios is not the cost per kilogram shipped, and total freight over total kilograms, R$9.57, is not the KPI either. No reais were converted to dollars, no review score was computed, and no warehouse was recommended.

## What Construct will build

Construct freezes the five bands above, unless a different round cut is chosen before that work starts, and it does not retune them after seeing the chart.

The weekly page carries the seven lines from the plan, on these definitions. Orders purchased that week come from `order_purchase_timestamp`, not only from delivered orders. Median purchase-to-door days and median transit days use the delivered population, and the on-time rate by calendar date sits next to the median days rather than replacing them. Total freight and median freight per item are in reais, beside the cross-state share of delivered items. The distance-band table shows order count, median purchase-to-door, median transit and median freight per item, with time following the farthest seller and freight following the item. Customers by state sit next to sellers by state.

The page is shaped as a weekly review of a historical extract, not a live feed, and a week of purchases that have not been delivered never receives a door time of zero. Tableau Public is the tool from Construct onward, and the SQL in `05-sql/02-kpi_analyze.sql` is the definition the page should read, because a number that exists only in a notebook will drift. Construct carries no routing model, no warehouse solver, no regression leaderboard, no review text, no payments and no currency conversion.

## Decisions left

None blocks Construct. The band edges are the one choice still standing as a proposal, and the pattern Construct would freeze is already visible: transit rises, handling does not, freight per item rises, and freight per kilogram is not a straight line. Unless the cuts should differ, those five stand, and they will not be moved later to make a bar chart smoother.

The out-of-Brazil centroids and the wide prefixes stay in, affecting 8 delivered items for the box and 2,544 for the wide-prefix flag. Dropping them would produce a different metric, and that was not done here. Execute is not carried out in this file, so there is no recommendation and no impact estimate yet.
