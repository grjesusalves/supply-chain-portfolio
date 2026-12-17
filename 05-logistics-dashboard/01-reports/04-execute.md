# Execute: logistics network and executive dashboard (Olist)

The longest distance band is 89.6% on time with a median wait of 16.4 days, and that pairing is the heart of what a logistics lead needs to hear. This page neither recomputes a median, nor moves a distance band, nor attaches a reais figure to a recommendation, because the counts come from Analyze and the page from Construct, and both are used as published. Nothing here is new arithmetic.

## What we deliver

Three deliverables, all of them in this repository, reach the weekly reader. First, the weekly page, already published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>, whose repo copy is [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html). Second, the recommendation below, in which coverage, transit and the promise are three conversations, and freight a fourth that does not end in a price change. Third, the SQL that defines every number the page uses: `05-sql/01-kpi_definitions.sql`, `05-sql/02-kpi_analyze.sql` and `05-sql/03-kpi_construct.sql`.

## Question

Where are our customers relative to our sellers, how does distance sit next to delivery time and freight cost, and what does leadership need to see weekly?

## Answer

Customers and sellers do not sit in the same places, the extra wait accumulates in transit, and the weekly page must therefore show days beside the on-time rate.

| What leadership asked | What this extract shows |
|---|---|
| Where are the people, and where are the sellers? | SP is 41.9% of people and 59.7% of sellers. RJ is 12.9% of people and 5.5% of sellers. PR is 5.1% of people and 11.3% of sellers. AL, TO, AP, and RR have customers and no seller. |
| How much volume crosses a state? | 70,328 / 110,189 delivered items = 63.8%. |
| Does a longer haul show up as a slower delivery? | Transit median 2.0 days under 50 km, 13.2 days at 1,000 km or more. Handling stays 1.7 to 1.9 days. |
| Does "on time" mean fast? | No. 93.2% on time overall. About 89.6% on time in the longest band, where the median wait is 16.4 days. |
| Does freight rise with distance? | Median freight per item rises across every longer band, from R$9.06 to R$25.38. Freight per kilogram does not. It dips, then rises. |

**1,275** delivered orders have more than one seller, and their delivery time uses the farthest seller while freight stays on the item. **538** delivered items and **478** delivered orders have no distance; they stay in the weekly totals and out of the band table.

## Recommendation

Run four checks off the weekly page, and turn none of them into a savings target.

**Coverage.** Keep customers by state next to sellers by state. São Paulo holds most of the sellers, Rio de Janeiro has a larger share of people than of sellers, Paraná is the reverse, and four states have customers and no seller at all, while **63.8%** of delivered items already cross a state. A logistics lead uses that picture to discuss coverage; however, this extract does not choose a city for a new building.

![Seller share does not follow customer share](../02-visualizations/05-customers_vs_sellers_by_state.png)

**Transit, not handling.** When the wait is long, look at the haul rather than at seller handling, since handling is flat and the extra days are in transit. The **11.5-day** gap in median purchase-to-door and the **11.2-day** gap in median transit are differences inside this extract, not a promise that moving a seller would give those days back.

![Transit rises across the bands. Handling does not.](../02-visualizations/03-median_days_by_distance_band.png)

**The promise.** Report median purchase-to-door days and median transit days next to the on-time rate, every week. **93.2%** on time, and about **89.6%** in the longest band, can sit on top of a **16.4-day** wait, so the network should never be managed to the rate alone. The estimate is already looser where the haul is longer.

![The wait more than triples across the bands; the on-time rate slips only a few points](../02-visualizations/08-band_on_time_vs_median_days.png)

**Freight.** Read median freight per item next to the band, and do not reprice from that slope. The medians rise from **R$9.06** to **R$25.38**, yet freight per kilogram dips in the 50 to 200 km band before rising, the weight-mix pattern [Analyze](02-analyze.md) describes. A finance partner looking for a saving will not find one here, because none is estimated.

![Freight per item rises. Freight per kilogram dips, then rises.](../02-visualizations/04-median_freight_by_distance_band.png)

## What we deliberately did not do

There is no warehouse and no routing solver, since uneven coverage is a fact about these states rather than a site recommendation. The five cuts stayed frozen, and no new distance was built. Nor is there a review score; the page holds the seven items Construct already published.

## Where the dashboard is

The weekly page is published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>, and its repo copy is [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html). Tooltips, the weekly date range, band highlighting and the state picker change only the view, because the KPI cards stay full-period.

The extracts behind the page are `03-data/02-processed/09-weekly_scorecard.csv`, `03-data/02-processed/10-distance_bands.csv` and `03-data/02-processed/11-state_coverage.csv`, and `04-src/05-make_charts.py` draws the weekly and band charts from the same files.

## Where to look

The one-page version is the [executive summary](05-executive-summary.md), and the [business report](06-business-report.md) is the full story. The scorecard lives in [02-analyze.md](02-analyze.md), the page and the frozen bands in [03-construct.md](03-construct.md), and the weekly HTML in [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html).
