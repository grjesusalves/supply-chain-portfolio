# Analyze: late delivery risk (DataCo)

PACE stage: **Analyze**. Of the 172,765 order lines that were genuinely a delivery attempt, 98,977 arrived late, and every single First Class line among them did; this page establishes those facts and asks what drives them. It checks the label, states the late rate and cuts it by shipping mode, region, market, category and department. It fits no classifier, baseline or threshold.

Every figure comes from `04-src/01-analyze_late_delivery.py`, run on the local raw file. The aggregate tables are in [03-data/02-processed/](../03-data/02-processed/), the same population and grouped rates are defined in [05-sql/01-kpi_late_delivery.sql](../05-sql/01-kpi_late_delivery.sql), and the charts are in [02-visualizations/](../02-visualizations/README.md). The raw CSV stays git-ignored, and no personal data value is written under `03-data/02-processed/`.

## How I would say this in an interview

The question is which orders miss the date the customer was promised, and whether those misses sit in a shipping mode, a region or a category. The scorecard is the first job, and it is the only one done here.

Of the lines that were genuinely a delivery attempt, **98,977 of 172,765 are late**, a late rate of about 57.3%, which leaves an on-time rate of about 42.7% (73,788 lines). Late is the majority class, so a rule that says 'everything is late' is right on most lines while doing nothing operational; that is exactly why accuracy is the wrong headline.

The published flag and the day comparison agree on every one of those 172,765 lines, since `Late_delivery_risk` is 1 exactly when `Days for shipping (real)` exceeds `Days for shipment (scheduled)`. They disagree on **4,423** lines, and every one of them is `Shipping canceled`, which the flag marks 0. A cancel is not a delivery, so the 7,754 canceled lines stay out of the denominator, and the target stays the published flag.

What moves the rate is the promise, not the place. `Days for shipment (scheduled)` is a one to one relabeling of `Shipping Mode`, and on non-canceled lines First Class is late on **26,513 of 26,513**, because every one of those lines takes 2 days against a 1-day promise. Standard Class, on the other hand, has the most late lines (41,023) and the lowest late rate (about 39.8% of 103,153), with a median slip of 0 days. The median slip is 1 day and the median lead time 3 days in all 23 regions, and inside a shipping mode the five markets barely separate. This is a mix check, not a causal claim; it is, nonetheless, why the scorecard leads with the mode.

## What I checked

Ten data checks came first, and the KPIs were computed only on the population those checks justify. They cover the shape and the Latin-1 read; distinct `Order Id` against rows and whether the shipping outcome is constant inside an order; the flag against `Delivery Status`; the flag against real minus scheduled days, disagreements included; how the flag labels canceled lines; the class balance on non-canceled lines; nulls on the candidate features; whether scheduled days merely relabel `Shipping Mode`; the number of levels in the location, product and category columns; and the personal data columns.

## 1. Shape and encoding

| Check | Result |
|---|---|
| File | `03-data/01-raw/DataCoSupplyChainDataset.csv` |
| Encoding used | **latin-1** |
| UTF-8 | Raises `UnicodeDecodeError`, so the file isn't UTF-8 |
| Rows | **180,519** |
| Columns | **53** |
| `tokenized_access_logs.csv` | Not read |

The plan expected 180,519 rows by 53 columns, and that is the file; the script refuses any other shape.

## 2. Order Id is not the row

| Check | Result |
|---|---|
| Rows | 180,519 |
| Distinct `Order Id` | **65,752** |
| Distinct `Order Item Id` | **180,519** (0 duplicates) |
| Orders where `Shipping Mode` varies | **0** |
| Orders where `Late_delivery_risk` varies | **0** |
| Orders where real days vary | **0** |
| Orders where scheduled days vary | **0** |
| Orders where `Delivery Status` varies | **0** |
| Lines on an order | 1 to 5 |

An order spans one to five lines, and the shipping outcome does not change across them.

| Lines on the order | Orders | Line rows |
|---:|---:|---:|
| 1 | 19,850 | 19,850 |
| 2 | 11,447 | 22,894 |
| 3 | 11,398 | 34,194 |
| 4 | 11,704 | 46,816 |
| 5 | 11,353 | 56,765 |

The five order sizes add up to 65,752 orders and 180,519 lines.

Because lines on one order never disagree on the flag, the KPI stays at **line** grain. I still computed an unweighted order rate so that the choice is visible: on non-canceled orders it is 36,048 of 62,897, about 57.3%. That number lives in `05-order_grain_sensitivity.csv`, and it is **not** the KPI, since a five-line order counts five times in the line rate and once in the order rate. The two rates are close, but closeness is no reason to change the grain on which the flag is stored.

## 3. Flag against delivery status

These are full counts, and the rows are lines.

| Delivery Status | Flag 0 | Flag 1 | Lines |
|---|---:|---:|---:|
| Advance shipping | 41,592 | 0 | 41,592 |
| Late delivery | 0 | 98,977 | 98,977 |
| Shipping canceled | 7,754 | 0 | 7,754 |
| Shipping on time | 32,196 | 0 | 32,196 |
| All lines | 81,542 | 98,977 | 180,519 |

`Late_delivery_risk` equal to 1 is exactly `Delivery Status` equal to Late delivery, 98,977 lines and no others, while flag 0 covers the other three statuses. The plan's reading of the flag therefore holds on this file: early is not late, and a cancel is not flagged late either.

## 4. Flag against real days minus scheduled days

Slip is `Days for shipping (real)` minus `Days for shipment (scheduled)`; the day rule calls a line late when its slip is above 0; and a disagreement is any line on which the flag and that rule differ.

| Comparison | Lines |
|---|---:|
| Flag 1 and slip > 0 (agree) | 98,977 |
| Flag 0 and slip ≤ 0 (agree) | 77,119 |
| Flag 0 and slip > 0 (disagree) | 4,423 |
| Flag 1 and slip ≤ 0 (disagree) | 0 |
| All lines | 180,519 |

All 4,423 disagreements are `Shipping canceled`, and the flag is 0 on every one of them, so no line is flagged late when the shipment met or beat its promise. Every disagreement pattern is listed below rather than rolled up, and the eight rows add up to 4,423.

| Delivery Status | Shipping Mode | Flag | Real days | Scheduled days | Slip | Lines |
|---|---|---:|---:|---:|---:|---:|
| Shipping canceled | First Class | 0 | 2 | 1 | 1 | 1,301 |
| Shipping canceled | Same Day | 0 | 1 | 0 | 1 | 203 |
| Shipping canceled | Second Class | 0 | 3 | 2 | 1 | 306 |
| Shipping canceled | Second Class | 0 | 4 | 2 | 2 | 219 |
| Shipping canceled | Second Class | 0 | 5 | 2 | 3 | 280 |
| Shipping canceled | Second Class | 0 | 6 | 2 | 4 | 286 |
| Shipping canceled | Standard Class | 0 | 5 | 4 | 1 | 880 |
| Shipping canceled | Standard Class | 0 | 6 | 4 | 2 | 948 |

Advance shipping is not a disagreement, because it carries flag 0 with a negative slip, and it occurs only in Standard Class, whose promise is 4 days.

| Delivery Status | Shipping Mode | Flag | Real days | Scheduled days | Slip | Lines |
|---|---|---:|---:|---:|---:|---:|
| Advance shipping | Standard Class | 0 | 2 | 4 | -2 | 20,873 |
| Advance shipping | Standard Class | 0 | 3 | 4 | -1 | 20,719 |

Those two patterns add up to 41,592, and no other mode has an advance line. The only other negative slips belong to canceled Standard Class lines, 793 two days early and 981 one day early, which appear in the canceled table below; Same Day, First Class and Second Class have no negative slip on any line, canceled or not.

Shipping on time means flag 0 and a slip of 0, across three patterns and 32,196 lines.

| Delivery Status | Shipping Mode | Flag | Real days | Scheduled days | Slip | Lines |
|---|---|---:|---:|---:|---:|---:|
| Shipping on time | Same Day | 0 | 0 | 0 | 0 | 4,839 |
| Shipping on time | Second Class | 0 | 2 | 2 | 0 | 6,819 |
| Shipping on time | Standard Class | 0 | 4 | 4 | 0 | 20,538 |

Canceled lines that agree with the flag, without a positive slip and with flag 0, fall into five patterns, 3,331 lines in total; 3,331 plus the 4,423 disagreements makes the 7,754 canceled lines.

| Delivery Status | Shipping Mode | Flag | Real days | Scheduled days | Slip | Lines |
|---|---|---:|---:|---:|---:|---:|
| Shipping canceled | Same Day | 0 | 0 | 0 | 0 | 241 |
| Shipping canceled | Second Class | 0 | 2 | 2 | 0 | 319 |
| Shipping canceled | Standard Class | 0 | 2 | 4 | -2 | 793 |
| Shipping canceled | Standard Class | 0 | 3 | 4 | -1 | 981 |
| Shipping canceled | Standard Class | 0 | 4 | 4 | 0 | 997 |

These patterns cover the whole file (4,423 + 41,592 + 32,196 + 3,331 + 98,977 = 180,519). The late patterns that agree are not repeated here, because they form the day grid in the mode section, and a machine-readable copy of all 26 patterns is `03-flag_vs_day_patterns.csv`.

On the non-canceled lines the disagreement count is **0**, so the flag and the day rule are the same label on the population the KPI uses. The plan made the target conditional on this check; the check agrees, and the target stays.

## 5. Canceled lines

| Check | Result |
|---|---|
| `Delivery Status` = Shipping canceled | **7,754** lines |
| Distinct orders among those lines | **2,855** |
| Flag 1 among canceled lines | **0** |
| Flag 0 among canceled lines | **7,754** |
| Of those, a positive slip (the disagreements above) | **4,423** |
| Of those, no positive slip | **3,331** |

`Order Status` lines up with that delivery status exactly: `CANCELED` covers 3,692 lines and `SUSPECTED_FRAUD` 4,062, which add up to 7,754, and no other order status has a canceled line. The KPI filter therefore stays on `Delivery Status`, as the plan named it; a filter on `CANCELED` alone would miss the 4,062 suspected fraud lines. Leaving the 7,754 lines in the denominator would count them as on time, because their flag is 0, including the 4,423 whose real days missed the promise. The exclusion stands.

## 6. Class balance, which is the late rate

The denominator is non-canceled lines, and this is the first late rate the project states, computed here rather than borrowed from another notebook.

| Population | Lines | Late lines | On-time lines | Late rate | On-time rate |
|---|---:|---:|---:|---:|---:|
| Non-canceled lines (the KPI) | 172,765 | 98,977 | 73,788 | 57.3% | 42.7% |
| All lines, cancels counted as not late (not the KPI) | 180,519 | 98,977 | 81,542 | 54.8% | 45.2% |

The KPI population is 180,519 lines minus the 7,754 canceled ones, and its 73,788 on-time lines are the 41,592 advance lines plus the 32,196 shipped on time. Late is the majority class, so a baseline that predicts late for every line would be right on about 57.3% of them. The all-lines share of about 54.8% is what results if canceled lines stay in and count as not late; it is written to `04-kpi_overall.csv` as `not_the_kpi_all_lines` so that nobody reuses it by accident.

## 7. Nulls

Only four columns contain any null at all, and none of them is a candidate feature.

| Column | Nulls | Share of 180,519 | Candidate feature | Personal data |
|---|---:|---:|---:|---:|
| Product Description | 180,519 | 100% | No | No |
| Order Zipcode | 155,679 | 86.2% | No | No |
| Customer Lname | 8 | 8 / 180,519 | No | Yes |
| Customer Zipcode | 3 | 3 / 180,519 | No | No. Location field; not written. |

`Product Description` is empty on every row, so it cannot be a feature, and `Order Zipcode`, null on 155,679 of 180,519 lines, was never on the feature list. The 18 candidate feature columns, namely shipping mode, scheduled days, order region, market, order country, category name, department name, product name, customer segment, order quantity, the price fields (`Order Item Product Price` and `Product Price`), the sales fields (`Sales`, `Sales per customer` and `Order Item Total`), the discount fields (`Order Item Discount` and `Order Item Discount Rate`) and `order date (DateOrders)`, have **0 nulls**.

## 8. Scheduled days are the shipping mode

I checked this on all 180,519 lines, canceled included, because the promise is set whether or not a line is later canceled. Each mode has exactly one scheduled value, and each scheduled value belongs to exactly one mode.

| Shipping Mode | Days for shipment (scheduled) | Lines |
|---|---:|---:|
| Same Day | 0 | 9,737 |
| First Class | 1 | 27,814 |
| Second Class | 2 | 35,216 |
| Standard Class | 4 | 107,752 |

The two columns say the same thing, so a model that takes both counts the promise twice. Construct should use only one, and `Shipping Mode` is the one a fulfillment lead can say out loud.

## 9. Number of levels

I counted distinct values on the full file, before the cancel filter, because that is what a one-hot encoder would see if pointed at the column.

| Column | Distinct values |
|---|---:|
| Order Region | 23 |
| Market | 5 |
| Category Name | 50 |
| Department Name | 11 |
| Product Name | 118 |
| Order Country | 164 |
| Order City | 3,597 |
| Order State | 1,089 |
| Customer Segment | 3 |
| Shipping Mode | 4 |
| Delivery Status | 4 |
| Order Status | 9 |

The next table shows how rare the levels of the largest columns are, still on all lines. Where the two middle levels have different line counts, both are shown, rather than averaged into a level size nobody actually has.

| Column | Levels | Min lines | Median lines (low, high) | Max lines | Levels with 1 line | Levels with under 30 lines |
|---|---:|---:|---|---:|---:|---:|
| Product Name | 118 | 10 | 281, 282 | 24,515 | 0 | 7 |
| Order Country | 164 | 1 | 152, 163 | 24,840 | 2 | 41 |
| Order City | 3,597 | 1 | 20, 20 | 2,211 | 69 | 2,270 |
| Order State | 1,089 | 1 | 41, 41 | 6,722 | 16 | 459 |

`Order City` and `Order State` are not on the feature list, and a one-hot of 3,597 cities or 1,089 states would merely memorize rare places. `Order Country` is allowed and has 164 levels, 41 of them under 30 lines, and `Product Name` has 118 levels, 7 of them under 30 lines. 118 is not thousands; it is, however, a long one-hot beside category (50) and department (11).

Some stored labels carry a trailing or doubled space. Stripping and collapsing whitespace merges no levels, but the strings must be kept as stored, or a filter will miss them. Those that appear in the scorecard tables below are the categories `Cameras `, `Books `, `CDs `, `Baby ` and `As Seen on  TV!`, the department `Health and Beauty ` and the regions `West of USA `, `US Center ` and `South of  USA `; the product names with the same issue are listed in `19-whitespace_labels.csv`.

The hierarchy breaks in two places, both counted on the full file. `Category Name` Electronics is two ids in two departments, Category Id 13 in Footwear (1,127 lines) and Category Id 37 in Outdoors (2,029 lines), so a one-hot of the name glues them together while a one-hot of the id splits them; no other category name crosses a department. `Order Country` Estados Unidos is the only country in more than one region, spread across East of USA (6,915), `South of  USA ` (4,045), `US Center ` (5,887) and `West of USA ` (7,993), all in market USCA, and no region sits in more than one market. `Product Status` has a single value, so it cannot separate late from on time.

## 10. Personal data

These columns hold names, an email, a password or a street. They are not candidate features, and their values are not written to `03-data/02-processed/`; `16-null_counts.csv` records only the column name, the null count and the distinct count.

| Column | Nulls | Distinct non-null values | Written to `03-data/02-processed/` |
|---|---:|---:|---|
| Customer Fname | 0 | 782 | No |
| Customer Lname | 8 | 1,109 | No |
| Customer Email | 0 | 1 | No |
| Customer Password | 0 | 1 | No |
| Customer Street | 0 | 7,458 | No |

Customer email and customer password are each a single repeated value, so they would predict nothing even before the privacy rule applied; they remain personal data nonetheless, and they are not saved. Customer City, Customer State, Customer Country, Customer Zipcode, Latitude, Longitude and Order Zipcode are neither written nor used. The processed files are aggregates, the largest with 92 rows (`12-late_rate_by_mode_and_region.csv`), so nothing at row level was saved.

## KPIs

The population is every line whose `Delivery Status` is not Shipping canceled, at order line grain, and both choices are commented on every rate query in [05-sql/01-kpi_late_delivery.sql](../05-sql/01-kpi_late_delivery.sql). I ran the SQL on a SQLite table loaded from the scorecard columns only, without personal data, and it matched these line counts and late counts for mode, region, market, category, department and mode by market.

### Lead time and schedule slip

These are computed on the 172,765 non-canceled lines.

| KPI | Result |
|---|---|
| On-time delivery rate | 73,788 of 172,765, about 42.7% |
| Late rate | 98,977 of 172,765, about 57.3% |
| Median lead time (real days) | **3** |
| Mean lead time | 604,435 days over 172,765 lines, about 3.50 |
| Median schedule slip (real minus scheduled) | **1** |
| Mean schedule slip | 97,698 days over 172,765 lines, about 0.57 |

The line count is odd, so each median is a single middle line rather than an average of two, and the script stops if the two middle values ever differ. The median lead of 3 days describes the pooled line, not the median of any shipping mode, which are 0, 2, 4 and 4 below; a fulfillment lead who manages to '3 days, usually 1 day late' is therefore managing a mixture. The mean lead is about 3.50 against a median of 3 because the right tail of real days reaches 6, and the mean slip is about 0.57 against a median of 1 because Standard Class, the largest mode, has a mean slip just below 0 and pulls the pool down.

### Shipping mode

The table is sorted by late rate, and the line count sits beside the rate on purpose, because Standard Class has both the most late lines and the lowest late rate.

| Shipping Mode | Lines | Late lines | Late rate | Median slip | Mean slip | Median lead | Mean lead |
|---|---:|---:|---:|---:|---:|---:|---:|
| First Class | 26,513 | 26,513 | 100% | 1 | 1.0 | 2 | 2.0 |
| Second Class | 33,806 | 26,987 | 79.8% | 2 | 1.99 | 4 | 3.99 |
| Same Day | 9,293 | 4,454 | 47.9% | 0 | 0.48 | 0 | 0.48 |
| Standard Class | 103,153 | 41,023 | 39.8% | 0 | -0.01 | 4 | 3.99 |

The lines add up to 172,765, and the late lines to 98,977.

![Late rate by shipping mode](../02-visualizations/02-late_rate_by_shipping_mode.png)

First Class is not a high-risk slice inside a varying outcome; it does not vary at all. Scheduled days are 1 and real days are 2 on all 26,513 non-canceled First Class lines, so the slip and the flag are both 1 on every line. A shipping mode baseline that has seen First Class in training will label every later First Class line late and be right on this file, which is also why a model that 'beats' a naive accuracy score may be doing nothing more than reading the mode.

Same Day promises 0 days, and real days are either 0 or 1, so the slip equals real days, and the late rate, the mean slip and the mean lead are the same number: 4,454 of 9,293, about 47.9%. The median slip is 0, because 4,454 is under half of 9,293; the typical Same Day line meets its promise, and when one misses, it misses by a day.

Second Class promises 2 days, yet its median lead is 4, so its median slip is 2. It is late on 26,987 of 33,806 lines, about 79.8%, with a mean slip of about 1.99 days; its on-time lines are the 6,819 that took exactly 2 days.

Standard Class promises 4 days, and its median lead is 4, so the typical line meets the promise. The late rate is nonetheless about 39.8% (41,023 of 103,153), made up of the lines that took 5 or 6 days, and the mean slip sits just below zero, because the early lines outweigh the late ones in the sum of days though not in the count of lines. 'Lowest late rate' and 'usually on time' are both true; 'not a problem' is not, because 41,023 is the largest late count in the file.

This is the day grid that produces those rates, on non-canceled lines only.

| Shipping Mode | Scheduled | Real days | Delivery Status | Flag | Slip | Lines |
|---|---:|---:|---|---:|---:|---:|
| Same Day | 0 | 0 | Shipping on time | 0 | 0 | 4,839 |
| Same Day | 0 | 1 | Late delivery | 1 | 1 | 4,454 |
| First Class | 1 | 2 | Late delivery | 1 | 1 | 26,513 |
| Second Class | 2 | 2 | Shipping on time | 0 | 0 | 6,819 |
| Second Class | 2 | 3 | Late delivery | 1 | 1 | 6,759 |
| Second Class | 2 | 4 | Late delivery | 1 | 2 | 6,759 |
| Second Class | 2 | 5 | Late delivery | 1 | 3 | 6,772 |
| Second Class | 2 | 6 | Late delivery | 1 | 4 | 6,697 |
| Standard Class | 4 | 2 | Advance shipping | 0 | -2 | 20,873 |
| Standard Class | 4 | 3 | Advance shipping | 0 | -1 | 20,719 |
| Standard Class | 4 | 4 | Shipping on time | 0 | 0 | 20,538 |
| Standard Class | 4 | 5 | Late delivery | 1 | 1 | 20,231 |
| Standard Class | 4 | 6 | Late delivery | 1 | 2 | 20,792 |

![Actual shipping days by mode](../02-visualizations/03-real_days_by_shipping_mode.png)

Inside Second Class the four late day counts are 6,759, 6,759, 6,772 and 6,697, and inside Standard Class the five real day counts run from 20,231 to 20,873. The rate, in other words, is what results when real days land only on a short list of whole numbers and the promise is a single cut on that list. That is a description of these lines, not a property of any carrier outside this file.

### Order region and market

Every region has a median slip of **1** and a median lead of **3**, so the median does not rank regions. The late rate does, but its band is narrow beside the mode gap between First Class at 100% and Standard Class at about 39.8%.

| Order Region | Lines | Late lines | Late rate | Median slip | Mean slip | Median lead |
|---|---:|---:|---:|---:|---:|---:|
| Central Africa | 1,616 | 972 | 60.1% | 1 | 0.63 | 3 |
| Western Europe | 25,867 | 15,140 | 58.5% | 1 | 0.60 | 3 |
| `South of  USA ` | 3,855 | 2,256 | 58.5% | 1 | 0.60 | 3 |
| South Asia | 7,455 | 4,350 | 58.4% | 1 | 0.60 | 3 |
| East Africa | 1,781 | 1,036 | 58.2% | 1 | 0.59 | 3 |
| East of USA | 6,617 | 3,849 | 58.2% | 1 | 0.59 | 3 |
| Southeast Asia | 9,136 | 5,297 | 58.0% | 1 | 0.56 | 3 |
| West Asia | 5,746 | 3,322 | 57.8% | 1 | 0.58 | 3 |
| Eastern Europe | 3,785 | 2,182 | 57.6% | 1 | 0.59 | 3 |
| `US Center ` | 5,653 | 3,252 | 57.5% | 1 | 0.60 | 3 |
| South America | 14,184 | 8,111 | 57.2% | 1 | 0.56 | 3 |
| Central America | 27,174 | 15,518 | 57.1% | 1 | 0.56 | 3 |
| North Africa | 3,086 | 1,762 | 57.1% | 1 | 0.56 | 3 |
| Southern Europe | 9,030 | 5,129 | 56.8% | 1 | 0.51 | 3 |
| `West of USA ` | 7,595 | 4,313 | 56.8% | 1 | 0.56 | 3 |
| Eastern Asia | 6,973 | 3,955 | 56.7% | 1 | 0.56 | 3 |
| Central Asia | 542 | 306 | 56.5% | 1 | 0.63 | 3 |
| Oceania | 9,733 | 5,482 | 56.3% | 1 | 0.56 | 3 |
| Northern Europe | 9,408 | 5,292 | 56.2% | 1 | 0.54 | 3 |
| Southern Africa | 1,100 | 617 | 56.1% | 1 | 0.48 | 3 |
| Caribbean | 7,951 | 4,415 | 55.5% | 1 | 0.54 | 3 |
| West Africa | 3,571 | 1,953 | 54.7% | 1 | 0.55 | 3 |
| Canada | 907 | 468 | 51.6% | 1 | 0.38 | 3 |

The highest late rate belongs to Central Africa (972 of 1,616, about 60.1%) and the lowest to Canada (468 of 907, about 51.6%). The largest region by lines, Central America, sits at about 57.1%, near the overall rate rather than near the top, and Western Europe is second both by lines and by rate, at about 58.5%; a high rate on 1,616 lines is not the same fact as a high rate on 25,867. Mean slip is where Canada truly separates, at about 0.38 days against Central Africa's 0.63, even though the median slip reads 1 in both.

Market is the rollup, and its spread is narrower still.

| Market | Lines | Late lines | Late rate | Median slip | Mean slip | Median lead |
|---|---:|---:|---:|---:|---:|---:|
| Europe | 48,090 | 27,743 | 57.7% | 1 | 0.57 | 3 |
| USCA | 24,627 | 14,138 | 57.4% | 1 | 0.58 | 3 |
| Pacific Asia | 39,585 | 22,712 | 57.4% | 1 | 0.57 | 3 |
| LATAM | 49,309 | 28,044 | 56.9% | 1 | 0.55 | 3 |
| Africa | 11,154 | 6,340 | 56.8% | 1 | 0.56 | 3 |

The markets add up to 172,765. Europe has the highest market rate, about 57.7%, and Africa the lowest, about 56.8%, a range far smaller than the mode range from 100% to about 39.8%.

### Do region differences survive the mode mix?

This is a cross-tab, not a cause: the late rate by shipping mode inside each market, on the same non-canceled lines.

| Shipping Mode | Market | Lines | Late lines | Late rate | Median slip |
|---|---|---:|---:|---:|---:|
| First Class | Europe | 7,562 | 7,562 | 100% | 1 |
| First Class | LATAM | 7,471 | 7,471 | 100% | 1 |
| First Class | Pacific Asia | 5,991 | 5,991 | 100% | 1 |
| First Class | USCA | 3,814 | 3,814 | 100% | 1 |
| First Class | Africa | 1,675 | 1,675 | 100% | 1 |
| Same Day | LATAM | 2,528 | 1,273 | 50.4% | 1 |
| Same Day | Europe | 2,624 | 1,281 | 48.8% | 0 |
| Same Day | USCA | 1,372 | 637 | 46.4% | 0 |
| Same Day | Africa | 634 | 294 | 46.4% | 0 |
| Same Day | Pacific Asia | 2,135 | 969 | 45.4% | 0 |
| Second Class | Pacific Asia | 7,829 | 6,293 | 80.4% | 2 |
| Second Class | Europe | 9,470 | 7,596 | 80.2% | 2 |
| Second Class | Africa | 2,091 | 1,675 | 80.1% | 2 |
| Second Class | USCA | 4,918 | 3,913 | 79.6% | 2 |
| Second Class | LATAM | 9,498 | 7,510 | 79.1% | 2 |
| Standard Class | Pacific Asia | 23,630 | 9,459 | 40.0% | 0 |
| Standard Class | Africa | 6,754 | 2,696 | 39.9% | 0 |
| Standard Class | USCA | 14,523 | 5,774 | 39.8% | 0 |
| Standard Class | Europe | 28,434 | 11,304 | 39.8% | 0 |
| Standard Class | LATAM | 29,812 | 11,790 | 39.5% | 0 |

First Class is late on 100% of lines in all five markets. Standard Class runs only from about 39.5% in LATAM to about 40.0% in Pacific Asia, and Second Class from about 79.1% in LATAM to about 80.4% in Pacific Asia. Same Day, the smallest mode, has the widest market spread inside a mode, from about 45.4% in Pacific Asia to about 50.4% in LATAM; none of those gaps, however, resembles the gap between First Class and Standard Class.

![Late rate by mode inside each market](../02-visualizations/05-late_rate_by_mode_and_market.png)

I also compared each region's late rate with the rate its own mode mix implies, that is, the sum over modes of the region's share of each mode times that mode's overall rate. Since the overall mode rate includes the region itself, this is not a held-out adjustment. `13-region_rate_vs_mode_mix.csv` has all 23 regions, and the table shows the largest gap, Canada, beside the highest-rate region and the two largest regions, so that the comparison is not drawn from the tails alone.

| Order Region | Lines | Late rate | Rate implied by mode mix | Actual minus implied |
|---|---:|---:|---:|---:|
| Central Africa | 1,616 | 60.1% | 57.7% | +2.4 pts |
| Western Europe | 25,867 | 58.5% | 57.8% | +0.7 pts |
| Central America | 27,174 | 57.1% | 57.2% | -0.1 pts |
| Canada | 907 | 51.6% | 58.1% | -6.5 pts |

Central America sits within a tenth of a point of its mix, Western Europe about 0.7 points above and Central Africa about 2.4 points above on 1,616 lines, while Canada is about 6.5 points below on 907 lines. Canada, however, is not low because it avoids First Class, since its First Class lines are still all late; its miss against the mix shows up inside the modes.

![Actual late rate against the rate implied by the mode mix](../02-visualizations/06-region_rate_vs_mode_mix.png)

This is the worst region by late rate, Central Africa, by mode.

| Shipping Mode | Lines | Late lines | Late rate | Median slip |
| --- | ---: | ---: | ---: | ---: |
| First Class | 278 | 278 | 100% | 1 |
| Second Class | 291 | 241 | 82.8% | 2 |
| Standard Class | 968 | 429 | 44.3% | 0 |
| Same Day | 79 | 24 | 30.4% | 0 |

And this is the best, Canada, by mode.

| Shipping Mode | Lines | Late lines | Late rate | Median slip |
| --- | ---: | ---: | ---: | ---: |
| First Class | 170 | 170 | 100% | 1 |
| Second Class | 154 | 125 | 81.2% | 2 |
| Standard Class | 554 | 166 | 30.0% | -1 |
| Same Day | 29 | 7 | 24.1% | 0 |

Canada's Standard Class rate is about 30.0% (166 of 554) against about 39.8% overall, and it is the only region whose Standard Class median slip is not 0, being 1 day early on 554 lines. Central Africa's Standard Class rate is about 44.3% (429 of 968), and the Same Day cells, 24 of 79 in Central Africa and 7 of 29 in Canada, are small. In 8 of the 23 regions the Same Day median slip is 1 rather than 0, which happens whenever more than half of a region's Same Day lines took 1 day; it is the median of a two-point outcome crossing one half, not a separate regional clock.

Once the mode is held fixed, therefore, market carries no gap that would change the scorecard, and most regions sit near the rate their mode mix already implies. Canada is the exception, but it is 907 lines, and the part visible within a mode is 166 late Standard Class lines out of 554, which is no basis for a regional program. That said, this is not a claim that region has no association at all.

### Category and department

The median slip is 1 for 49 of 50 categories; the exception is Men's Golf Clubs, late on 135 of 274 lines (about 49.3%) with a median slip of 0. The median lead is 3 for 42 categories and 4 for the other 8 (As Seen on  TV!, Strength Training, Kids' Golf Clubs, Video Games, DVDs, Children's Clothing, Soccer and Computers). The rate ranking is real, but volume does not line up with it. The highest rate is Golf Bags & Carts, at 42 of 61 (about 68.9%), whereas the largest categories sit on the overall rate: Cleats at about 57.4% of 23,514 lines, Men's Footwear at about 57.0% of 21,263, Women's Apparel at about 57.0% of 20,116, Indoor/Outdoor Games at about 57.2% of 18,470 and Fishing at about 57.3% of 16,595. A category manager who starts with Golf Bags is starting with 61 lines.

![Category late rate against category size](../02-visualizations/09-category_rate_vs_lines.png)

| Category Name | Lines | Late lines | Late rate | Median slip | Median lead |
|---|---:|---:|---:|---:|---:|
| Golf Bags & Carts | 61 | 42 | 68.9% | 1 | 3 |
| Lacrosse | 329 | 206 | 62.6% | 1 | 3 |
| Pet Supplies | 472 | 290 | 61.4% | 1 | 3 |
| `Cameras ` | 562 | 344 | 61.2% | 1 | 3 |
| Accessories | 1,697 | 1,014 | 59.8% | 1 | 3 |
| Music | 417 | 248 | 59.5% | 1 | 3 |
| Fitness Accessories | 296 | 176 | 59.5% | 1 | 3 |
| Boxing & MMA | 402 | 238 | 59.2% | 1 | 3 |
| Crafts | 458 | 271 | 59.2% | 1 | 3 |
| `As Seen on  TV!` | 66 | 39 | 59.1% | 1 | 4 |
| Sporting Goods | 336 | 198 | 58.9% | 1 | 3 |
| Strength Training | 109 | 64 | 58.7% | 1 | 4 |
| `Books ` | 391 | 229 | 58.6% | 1 | 3 |
| Electronics | 3,024 | 1,770 | 58.5% | 1 | 3 |
| Trade-In | 926 | 542 | 58.5% | 1 | 3 |
| Golf Gloves | 1,029 | 602 | 58.5% | 1 | 3 |
| Girls' Apparel | 1,137 | 664 | 58.4% | 1 | 3 |
| Health and Beauty | 346 | 202 | 58.4% | 1 | 3 |
| Tennis & Racquet | 314 | 183 | 58.3% | 1 | 3 |
| Hunting & Shooting | 424 | 247 | 58.3% | 1 | 3 |
| Consumer Electronics | 409 | 238 | 58.2% | 1 | 3 |
| Women's Clothing | 631 | 367 | 58.2% | 1 | 3 |
| Golf Shoes | 502 | 291 | 58.0% | 1 | 3 |
| Garden | 466 | 270 | 57.9% | 1 | 3 |
| Basketball | 64 | 37 | 57.8% | 1 | 3 |
| Shop By Sport | 10,515 | 6,058 | 57.6% | 1 | 3 |
| Kids' Golf Clubs | 356 | 205 | 57.6% | 1 | 4 |
| Baseball & Softball | 607 | 349 | 57.5% | 1 | 3 |
| Toys | 507 | 291 | 57.4% | 1 | 3 |
| Cleats | 23,514 | 13,496 | 57.4% | 1 | 3 |
| Golf Balls | 1,403 | 805 | 57.4% | 1 | 3 |
| Fishing | 16,595 | 9,516 | 57.3% | 1 | 3 |
| Water Sports | 14,880 | 8,517 | 57.2% | 1 | 3 |
| Indoor/Outdoor Games | 18,470 | 10,565 | 57.2% | 1 | 3 |
| Men's Clothing | 198 | 113 | 57.1% | 1 | 3 |
| Women's Golf Clubs | 170 | 97 | 57.1% | 1 | 3 |
| Women's Apparel | 20,116 | 11,476 | 57.0% | 1 | 3 |
| Men's Footwear | 21,263 | 12,121 | 57.0% | 1 | 3 |
| Cardio Equipment | 11,948 | 6,805 | 57.0% | 1 | 3 |
| Camping & Hiking | 13,157 | 7,487 | 56.9% | 1 | 3 |
| Video Games | 804 | 455 | 56.6% | 1 | 4 |
| DVDs | 459 | 259 | 56.4% | 1 | 4 |
| Hockey | 588 | 329 | 56.0% | 1 | 3 |
| Children's Clothing | 622 | 348 | 55.9% | 1 | 4 |
| Soccer | 136 | 75 | 55.1% | 1 | 4 |
| `Baby ` | 198 | 109 | 55.1% | 1 | 3 |
| `CDs ` | 263 | 141 | 53.6% | 1 | 3 |
| Golf Apparel | 429 | 229 | 53.4% | 1 | 3 |
| Computers | 425 | 224 | 52.7% | 1 | 4 |
| Men's Golf Clubs | 274 | 135 | 49.3% | 0 | 3 |

Department is the rollup, and every department has a median slip of 1 and a median lead of 3. The highest rate is Pet Shop, at 290 of 472 (about 61.4%), but that department is simply the category Pet Supplies with the same lines, just as Book Shop is the category `Books ` and the department `Health and Beauty ` is the category Health and Beauty; those three rates are not a second fact. Fan Shop carries the volume, at about 57.2% of 64,033 lines, right beside the overall rate.

| Department Name | Lines | Late lines | Late rate | Median slip | Median lead |
|---|---:|---:|---:|---:|---:|
| Pet Shop | 472 | 290 | 61.4% | 1 | 3 |
| Book Shop | 391 | 229 | 58.6% | 1 | 3 |
| `Health and Beauty ` | 346 | 202 | 58.4% | 1 | 3 |
| Fitness | 2,374 | 1,377 | 58.0% | 1 | 3 |
| Outdoors | 9,267 | 5,375 | 58.0% | 1 | 3 |
| Technology | 1,396 | 806 | 57.7% | 1 | 3 |
| Golf | 31,768 | 18,198 | 57.3% | 1 | 3 |
| Footwear | 13,891 | 7,949 | 57.2% | 1 | 3 |
| Apparel | 46,884 | 26,825 | 57.2% | 1 | 3 |
| Fan Shop | 64,033 | 36,623 | 57.2% | 1 | 3 |
| Discs Shop | 1,943 | 1,103 | 56.8% | 1 | 3 |

Category lines add up to 172,765 and late lines to 98,977, and so do the department lines. Electronics sits inside the department table as one category even though its ids cross Footwear and Outdoors (section 9); I did not recompute the late rate on those two ids separately.

## Shipping date is an outcome field

The plan allows calendar parts of the order date and forbids the shipping date if it records when the goods moved, so I checked which it is.

| Check | Result |
|---|---|
| Order timestamp, earliest | 2015-01-01 00:00:00 |
| Order timestamp, latest | 2018-01-31 23:38:00 |
| Shipping timestamp, earliest | 2015-01-03 00:00:00 |
| Shipping timestamp, latest | 2018-02-06 22:14:00 |
| Shipping timestamp before the order timestamp | **0** |
| Calendar day gap equals real days | **180,519 of 180,519** |
| 24 hour truncation equals real days | **175,862 of 180,519** |
| Rows where the 24 hour truncation is 0 and real days are 1 | **4,657** |

Both timestamps parse with `%m/%d/%Y %H:%M` on every row, and the script stops if any value fails that format. The calendar day gap, the date part of the shipping timestamp minus the date part of the order timestamp, equals `Days for shipping (real)` on every row, whereas a truncation to whole 24-hour periods does not: 4,657 lines show a truncated gap of 0 and real days of 1. Those lines are not a second definition of lateness; they merely show why subtracting the timestamps and taking `.days` is the wrong way to rebuild the column. `shipping date (DateOrders)` is therefore the outcome clock, not a feature, while the calendar parts of `order date (DateOrders)`, known at order time, stay allowed.

## Decisions this stage locks

| Decision | Choice | Why |
|---|---|---|
| Target | `Late_delivery_risk` | On 172,765 non-canceled lines it matches real days greater than scheduled days with 0 disagreements, and the 4,423 disagreements are all canceled and all flagged 0. |
| KPI population | Drop `Shipping canceled` (7,754 lines, 2,855 orders) | The flag calls every one of them on time, including 4,423 that missed the day rule, and a cancel isn't an on-time delivery. |
| Grain | Order line | The flag doesn't vary inside an `Order Id`, and the order level sensitivity (36,048 of 62,897) isn't a second KPI. |
| Scheduled days | Same fact as `Shipping Mode` | They map one to one (0, 1, 2 and 4), so a model uses one column and not both. |
| Shipping date | Outcome field | The calendar day gap equals real days on all 180,519 rows. |
| What the scorecard leads with | Shipping mode | First Class is late on 26,513 of 26,513 lines, Standard Class has the low rate and the high late count, and the regional median slip doesn't move. |
| Personal data | Not in `03-data/02-processed/` | Names, email, password, street and the location fields listed in section 10. |
| Model | Not fit | The class balance is measured and the majority share is the late rate above. |
