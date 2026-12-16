# Construct: logistics network and executive dashboard (Olist)

PACE stage: **Construct**. The weekly page reads 101 purchase weeks, five frozen distance bands and 27 customer states, and none of those rows is a new analysis; this page freezes the bands and builds the page the plan already specified. It reopens neither the grain, nor the haversine, nor the delivered-order population, and it writes no recommendation.

The path through the page runs from what was built, to why each extract has its grain, to the bands now that they are frozen, and finally to what Execute still has to do.

## How I would say this in an interview

Analyze already answered the three questions: customers and sellers do not sit in the same states, and a longer haul shows up in transit days and in freight per item. The weekly page therefore presents those answers on one page, with the same denominators, for someone who will never read the SQL.

I froze the five bands Analyze proposed, and I did not move a cut after the chart was drawn. Fifty kilometers stays in the 50 to 200 band, and the tail stays in 1,000 kilometers or more.

The order count on the page covers every purchase that week, while the days and the on-time rate cover delivered orders alone, so a week that was purchased and never delivered receives no door time of zero. Freight stays on the item; the band for a delivery time is the farthest seller's, and the band for a freight bill is that item's own distance.

The page is one self-contained HTML file, served by GitHub Pages.

## What was built

`04-src/02-construct_logistics.py` loads the raw CSVs with the Analyze loader, runs `05-sql/02-kpi_analyze.sql`, and then runs `05-sql/03-kpi_construct.sql` in the same SQLite connection. The centroid and the haversine are the expressions in the Analyze file, so this stage defines no second version, and `band_of` is imported from `01-analyze_logistics.py`, with a check that its labels still match `order_band`. They do, on all 95,992 orders that have a distance.

The script writes three extracts and one page.

| Output | What it is | Rows |
|---|---|---:|
| `03-data/02-processed/09-weekly_scorecard.csv` | One row per purchase week | 101 |
| `03-data/02-processed/10-distance_bands.csv` | The frozen bands | 5 |
| `03-data/02-processed/11-state_coverage.csv` | Customers and sellers by state | 27 |
| `02-visualizations/01-logistics_weekly.html` | The weekly page | n/a |

Each exhibit on the page reads exactly one of those extracts, and `04-src/05-make_charts.py` draws the weekly and band charts from the same files.

Delivered purchases run from 15 Sep 2016 to 29 Aug 2018, and all purchases in the file from 4 Sep 2016 to 17 Oct 2018. The page is a weekly operating review of that historical extract, not a live feed.

The script stops if a total disagrees with Analyze, rather than rewriting a denominator to make the page match. This run produced no disagreement.

## Why the grain of each extract matches the plan

The plan said the seven items on the weekly page do not share one row, and the extracts follow that rule.

| Page item | Grain | Who is in it |
|---|---|---|
| Orders purchased that week | Order | Every status. The week is the week of `order_purchase_timestamp`. |
| Median purchase-to-door, median transit, on-time rate | Order | Delivered, door timestamp present and after purchase. |
| Total freight, median freight per item, cross-state share | Item | Delivered items. Freight and the seller live on the item. |
| Distance-band order count and the two day medians | Order | Farthest seller. Orders with no distance are not in a band. |
| Median freight in the band table | Item | That item's own distance. Not the farthest seller. |
| Customers by state | Person | `customer_unique_id`, all customers, not only delivered orders. |
| Sellers by state | Seller row | The seller table. Not a warehouse, and not only sellers with a delivered item. |

The week starts on Monday. SQLite's day of week is 0 on Sunday, so days since Monday are `(w + 6) % 7`, and a purchase on Monday stays on that Monday; this is not an ISO week number, so no week splits on 1 January. The earliest purchase falls on Sunday 4 Sep 2016, so the first row is the Monday of that week, 29 Aug 2016, and the last purchase week starts on 15 Oct 2018. The first and last weeks are partial, and they are kept.

101 weeks have at least one purchase. Eleven Mondays between the first and the last have none; they are not rows, and on the chart they appear as gaps, not zeros. Ten of the 101 weeks have purchases but no delivered order, and those weeks keep an order count while their days, on-time rate, freight and cross-state share stay blank.

![Weekly orders purchased; Mondays with no purchase are gaps](../02-visualizations/06-weekly_orders.png)

![Weekly median days and on-time rate](../02-visualizations/07-weekly_days_and_on_time.png)

The weekly charts leave blank every week with fewer than 100 delivered orders, because a median of a handful of orders is noise rather than a week's service; the weekly extract itself keeps them.

Medians use the same two-central-row rule as Analyze. A weekly median is never averaged across weeks to produce the extract median; the extract median is computed on the orders, and the page titles use that number.

Negative transit, on 23 orders, is excluded from the transit median only, and those orders stay in the purchase-to-door median, the delivered order count and the on-time rate. The weekly transit denominator therefore sums to 96,446, which is 96,470 minus 1 order with no carrier timestamp and minus those 23.

## The bands are frozen

Analyze proposed five cuts from the distance distribution, and they are frozen here, right-open, with the last band holding the tail and the 8,678 km point among it.

| Band | Orders | Median purchase-to-door | Median transit | Items | Median freight per item |
|---|---:|---:|---:|---:|---:|
| 0 to 50 km | 11,672 | 4.9 days | 2.0 days | 13,449 | R$9.06 |
| 50 to 200 km | 12,832 | 6.5 | 3.4 | 14,708 | R$11.92 |
| 200 to 500 km | 30,258 | 10.0 | 7.0 | 34,748 | R$15.70 |
| 500 to 1,000 km | 25,829 | 12.1 | 8.8 | 29,495 | R$17.75 |
| 1,000 km or more | 15,401 | 16.4 | 13.2 | 17,251 | R$25.38 |

The order counts sum to 95,992, every delivered order with a distance; the other 478 delivered orders stay in the weekly time metrics and out of this table. The item counts sum to 109,651, every delivered item with a distance, and the other 538 items stay in the weekly freight total, inside the R$2,202,835.80 rather than in a second total.

![The wait more than triples across the bands; the on-time rate slips only a few points](../02-visualizations/08-band_on_time_vs_median_days.png)

The order columns follow the farthest seller, while the freight column follows the item, so an order can have items in different bands. That is the plan, and the SQL groups by Analyze's `order_band` and `item_band` rather than cutting the kilometers again. The same medians, at full precision, match `res_med_p2d_band`, `res_med_transit_band` and `res_med_freight_band`; the page rounds days to one decimal and freight to cents, while the CSV keeps the full value.

## What the page shows

`02-visualizations/01-logistics_weekly.html` is one interactive executive page, with a KPI strip, the weekly trend, the band exhibits, and customers next to sellers by state, plus tooltips, a weekly date range, band highlighting and a state picker. `04-src/03-build_dashboard.py` draws it from the three extracts, inlining `04-src/04-dashboard-assets/`, and `02-construct_logistics.py` calls that script at the end of its run. The interactions change only the view, because the KPI cards stay full-period. Median handling appears only per band, from the Analyze band table, to show that the days sit in transit; there is no weekly handling series, no freight per kilogram, no review score and no map.

The seven items read as follows. First, **orders purchased that week**: 99,441 orders across every status. Second, **median purchase-to-door and median transit**, 10.2 days and 7.1 days on the delivered orders, with transit measured on 96,446 of them. Third, the **on-time rate by calendar date**, 89,936 of 96,470, or 93.2%, where a weekly rate reflects that week's orders and is never averaged across weeks to reach the total. Fourth, **total freight and median freight per item**, R$2,202,835.80 on 110,189 delivered items with a median of R$16.26, zero freight and items without a distance included. Fifth, the **cross-state share**, 70,328 of 110,189 delivered items, or 63.8%. Sixth, **the band table** above. Seventh, **customers by state next to sellers by state**, 96,096 people and 3,095 sellers across 27 states, with São Paulo holding 41.9% of the people and 59.7% of the sellers; the state rows sum to 96,136 people, because 39 people appear in more than one state, while the share uses 96,096. Alagoas, Amapá, Roraima and Tocantins have customers and no sellers, and the chart matches Analyze's `res_state` on both people and sellers.

These are the figures of [02-analyze.md](02-analyze.md), and Construct did not recompute them on a different population.

## What Execute still has to do

The README executive summary is still the placeholder, and the recommendation and impact lines remain empty; this file does not fill them. Execute writes the executive summary, the business report and the recommendation, and it is the stage that says what a logistics lead, a fulfillment lead or a finance partner should do with the page.

Execute should not retune the bands to make a bar smoother, add review score, freight per kilogram or a weekly handling series to the weekly page, convert reais, or treat a week with no delivery as zero days.

## How to reproduce

From the project folder:

```bash
python3 04-src/02-construct_logistics.py
```

The script needs the raw CSVs in `03-data/01-raw/` and the packages Analyze already used, namely pandas, NumPy and matplotlib. It reads `05-sql/02-kpi_analyze.sql` and `05-sql/03-kpi_construct.sql`, and it does not commit.
