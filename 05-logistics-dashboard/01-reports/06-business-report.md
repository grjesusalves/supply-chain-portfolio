# Business report: where customers sit, and what distance shows up as

São Paulo hosts 59.7% of Olist's sellers but only 41.9% of its customers, and almost two thirds of delivered items cross a state line before they reach a door. That imbalance runs into delivery days and into freight, and a logistics lead, a fulfillment lead and a finance partner each own a piece of it. The two-minute page is [04-execute.md](04-execute.md), and the one-page decision is [05-executive-summary.md](05-executive-summary.md). Nothing here is a saving, and nothing here is in dollars.

## Question

Where are our customers relative to our sellers, how does distance sit next to delivery time and freight, and what should leadership look at every week?

The person who can act on the answer differs for each part. Coverage is a logistics conversation. A long wait that grows with kilometers is a network conversation, whereas a long wait inside one city would have been a seller conversation; freight, finally, is a finance conversation, and only if weight is in the room.

## What we looked at

Purchases in the file run from **4 Sep 2016** to **17 Oct 2018**, and the completed deliveries used below were purchased from **15 Sep 2016** to **29 Aug 2018**. The file counts **96,096** customer people, **99,441** orders and **3,095** sellers; delivery time and freight rely on **96,470** delivered orders and **110,189** items. The file is a historical extract, not a live feed.

A few definitions carry the rest of the page. An order is one `order_id`, and its delivery clock runs on the order, while freight and the seller sit on each item. Purchase-to-door runs from purchase to the customer's door, handling from approval to the carrier handoff, and transit from the handoff to the door. On time means delivered on or before Olist's estimated delivery date. Distance is the straight-line (haversine) kilometers between the customer's and the seller's zip-prefix centroids, not road distance; an order with more than one seller, which is true of **1,275** delivered orders, takes its farthest seller for delivery time, while each item keeps its own distance for freight. The **538** items and **478** orders with no distance stay in the totals and out of the five bands. The full rules sit in the [plan](01-plan.md) and are measured in [Analyze](02-analyze.md).

None of what follows is a causal claim. The extract shows what moves together, not what moves what.

## What we found

### Customers and sellers are not in the same places

Customers are in **27** states, sellers in **23**.

| State | Share of people | Share of sellers | What it means |
|---|---:|---:|---|
| São Paulo | 41.9% (40,302 / 96,096) | 59.7% (1,849 / 3,095) | Most of the sellers, and a large but smaller share of the people |
| Rio de Janeiro | 12.9% | 5.5% | More of the customers than of the sellers |
| Paraná | 5.1% | 11.3% | Seller-heavy |

Four states, Alagoas, Tocantins, Amapá and Roraima, have customers and no seller, and together they account for **786** people and **807** orders, from Alagoas with 401 people and 413 orders down to Roraima with 45 and 46. The gap is real. It is simply not where most of the volume sits.

![Seller share does not follow customer share](../02-visualizations/05-customers_vs_sellers_by_state.png)

**70,328 of 110,189** delivered items, or **63.8%**, go to a customer in a different state from the seller. Short hauls stay mostly inside one state, while the 1,000 km or more band is entirely cross-state in this extract. This is a coverage picture, not a recommendation to open a building.

### The extra days are in transit

| | Median |
|---|---:|
| Purchase-to-door, 96,470 delivered orders | 10.2 days |
| Transit, carrier to door | 7.1 days |
| Handling, approval to carrier | 1.8 days |

| Band | Orders | Median purchase-to-door | Median transit | Median handling | On time |
|---|---:|---:|---:|---:|---|
| Under 50 km | 11,672 | 4.9 days | 2.0 days | 1.7 days | 11,153 / 11,672 = 95.6% |
| 50 to 200 km | 12,832 | 6.5 | 3.4 | 1.8 | 12,234 / 12,832 = 95.3% |
| 200 to 500 km | 30,258 | 10.0 | 7.0 | 1.8 | 28,323 / 30,258 = 93.6% |
| 500 to 1,000 km | 25,829 | 12.1 | 8.8 | 1.9 | 24,000 / 25,829 = 92.9% |
| 1,000 km or more | 15,401 | 16.4 | 13.2 | 1.9 | 13,792 / 15,401 = 89.6% |

The bands hold the 95,992 delivered orders that have a distance; the other **478** remain in the 10.2-day median and out of this table.

Handling does not move, staying between **1.7 and 1.9 days**, whereas transit climbs from **2.0 days** under 50 km to **13.2 days** at 1,000 km or more. The shortest and longest bands therefore differ by **11.5 days** of purchase-to-door, by **11.2 days** of transit and by only **0.2 days** of handling. That is a difference in this extract, not days the business would get back.

![Transit rises across the bands. Handling does not.](../02-visualizations/03-median_days_by_distance_band.png)

### On time is not the same as fast

**89,936 of 96,470** delivered orders, or **93.2%**, meet the promised calendar date, which leaves **6,534** orders, or **6.8%**, late.

The longest band is still about **89.6%** on time, 13,792 of 15,401 orders, yet its median customer waits **16.4 days**; the shortest band is **95.6%** on time with a wait of **4.9 days**. The promise moves with the haul. A weekly review that shows only the rate will call both of those weeks a success.

![The wait more than triples across the bands; the on-time rate slips only a few points](../02-visualizations/08-band_on_time_vs_median_days.png)

### Freight per item rises, but that is not a price list

Total freight on the **110,189** delivered items is **R$2,202,835.80**, and the median item costs **R$16.26**.

| Band | Items | Median freight per item | Median freight per kg | Median weight |
|---|---:|---:|---:|---:|
| Under 50 km | 13,449 | R$9.06 | R$18.33 | 500 g |
| 50 to 200 km | 14,708 | R$11.92 | R$17.27 | 610 g |
| 200 to 500 km | 34,748 | R$15.70 | R$20.13 | 800 g |
| 500 to 1,000 km | 29,495 | R$17.75 | R$23.88 | 710 g |
| 1,000 km or more | 17,251 | R$25.38 | R$36.92 | 650 g |

Median freight per item is higher in every longer band, and the medians at the two ends sit **R$16.32** apart. That is not money left on the table. Two medians are not a bill.

Freight per kilogram is the check on weight, and its median across items with a positive weight is **R$22.22**. Within the bands, it falls from **R$18.33** to **R$17.27** in the 50 to 200 km band, where the median item is heavier, at **610 g** against **500 g**, and only then rises; past that band, both item freight and per-kilogram freight are higher. That pattern is consistent with a weight mix, and it is neither a rate card nor a cause. The **538** items with no distance sit inside the total and outside the band table, so their freight is not a second total.

![Freight per item rises. Freight per kilogram dips, then rises.](../02-visualizations/04-median_freight_by_distance_band.png)

## What we recommend

Granted, a 93.2% on-time rate and a freight curve that climbs with distance both invite a quick fix: celebrate the first, reprice the second. However, the rate hides a 16.4-day wait, and the curve hides the weight of what is shipped. Use the weekly page as four checks instead, and stop wherever a check would require a number this file does not have.

**Coverage.** Read customers by state beside sellers by state. São Paulo is seller-heavy, Rio de Janeiro has a larger share of people than of sellers, Paraná has a larger share of sellers than of people, and four states have no seller at all, while **63.8%** of delivered items cross a state. That belongs in a coverage conversation, not in a site-selection model.

**Where the days sit.** If a destination is slow, look at transit, and open no seller-handling program for a pattern absent from a handling column that is flat at **1.7 to 1.9 days**. The **11.5-day** and **11.2-day** gaps are differences of medians in this extract, not a target for days saved.

**The promise.** Put median purchase-to-door days and median transit days on the same page as the on-time rate. **93.2%** on time, and about **89.6%** in the longest band, still leaves a **16.4-day** median wait, so the rate alone is no way to manage the network.

![Weekly median days and on-time rate](../02-visualizations/07-weekly_days_and_on_time.png)

Week to week, the on-time rate swings far more than the full-period 93.2% suggests, which is one more reason to read it beside the days.

**Freight.** Show median freight per item by band, but do not reprice from that slope, because weight moves too, and freight per kilogram dips before it rises. Book no saving; none was estimated.

## Where the dashboard is

The dashboard is one interactive HTML page, published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>, and its repo copy is [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html).
