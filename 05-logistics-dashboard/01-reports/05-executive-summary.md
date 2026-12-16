# Executive summary: logistics network (Olist)

**Decision.** **93.2%** of delivered orders arrive on time, and that rate is the wrong number to manage this network by. Coverage is uneven, the extra days accumulate in transit, and the promise already stretches with distance; therefore, neither the on-time rate nor the rise in freight per item should drive a decision on its own. No saving is claimed, and the currency stays in reais.

The interactive weekly page is the decision tool: <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>. It reads a historical extract, not a live feed, with delivered purchases from **15 Sep 2016** to **29 Aug 2018**.

## What to do

**Talk about coverage, not a new building.** São Paulo accounts for **41.9%** of the **96,096** customer people, yet it hosts **1,849 of 3,095** sellers, or **59.7%**. Rio de Janeiro holds **12.9%** of the people and only **5.5%** of the sellers, while Paraná is seller-heavy, with **5.1%** of the people and **11.3%** of the sellers, and Alagoas, Tocantins, Amapá and Roraima have customers and no seller at all. **70,328 of 110,189** delivered items, or **63.8%**, cross a state. That is the coverage picture. A centroid, after all, is not a warehouse.

![Seller share does not follow customer share](../02-visualizations/05-customers_vs_sellers_by_state.png)

**Send a long wait to transit, not to seller handling.** On **96,470** delivered orders, median purchase-to-door is **10.2 days**, median transit **7.1 days** and median handling **1.8 days**. Handling stays between **1.7 and 1.9** days across the frozen bands, whereas transit climbs from **2.0 days** under 50 km to **13.2 days** at 1,000 km or more, and the longest and shortest bands differ by **11.5 days** of purchase-to-door and **11.2 days** of transit. That is a difference in this extract, not a forecast of days saved.

![Transit rises across the bands. Handling does not.](../02-visualizations/03-median_days_by_distance_band.png)

**Keep days next to the on-time rate.** **89,936 of 96,470** delivered orders arrived on time by calendar date, and the longest band is still about **89.6%** on time with a median wait of **16.4 days**. A high rate is not a short wait.

![The wait more than triples across the bands; the on-time rate slips only a few points](../02-visualizations/08-band_on_time_vs_median_days.png)

**Do not reprice from the freight slope.** Total freight is **R$2,202,835.80**, and median freight per item, **R$16.26** overall, rises through **R$9.06, R$11.92, R$15.70, R$17.75 and R$25.38** across the five bands. Freight per kilogram, however, dips in the 50 to 200 km band before rising, so weight is in that mix, and the **R$16.32** gap between the longest and shortest bands is a difference of two medians, not a saving.

## What not to conclude

Distance is not shown to cause the extra days or the higher freight, the file names no carrier, and there is no dollar impact. **538** delivered items and **478** delivered orders have no distance and stay out of the band table, and the **1,275** multi-seller delivered orders keep the farthest-seller rule for the clock. The HTML page is the dashboard.

The stage note is [04-execute.md](04-execute.md), and the longer story is [06-business-report.md](06-business-report.md).
