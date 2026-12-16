# Execute: logistics network and executive dashboard (Olist)

PACE stage: **Execute**. The longest distance band is 89.6% on time with a median wait of 16.4 days, and that pairing is the heart of what a logistics lead needs to hear. This is the page I would walk through with one; it neither recomputes a median, nor moves a distance band, nor attaches a reais figure to a recommendation, because the counts come from Analyze and the page from Construct, and both are used as published.

## How I would say this in an interview

Leadership is not asking for a map. I would tell them three things, and I would not put a saving next to any of them.

Coverage is uneven. Customers sit in **27** states and sellers in **23**, and São Paulo holds **41.9%** of the **96,096** customer people but **59.7%** of the **3,095** sellers; Rio de Janeiro holds **12.9%** of the people and only **5.5%** of the sellers, while Paraná is seller-heavy, and Alagoas, Tocantins, Amapá and Roraima have customers and no seller at all. **63.8%** of delivered items cross a state line. The conversation, then, is coverage, not a new building.

The extra days show up in transit, not in seller handling. On **96,470** delivered orders, median handling stays between **1.7 and 1.9 days** across the frozen bands, whereas median transit rises from **2.0 days** under 50 km to **13.2 days** at 1,000 km or more. The reported median purchase-to-door time is **16.4 days** in the longest band and **4.9 days** in the shortest, a difference of **11.5 days**, and transit accounts for **11.2** of it while handling accounts for **0.2**. Those are differences between medians already on the page. They are not a forecast of days saved if a seller moved.

The promise already stretches, so the on-time rate hides the wait. **93.2%** of delivered orders arrived on or before the promised calendar date, and the longest band is still about **89.6%** on time with that 16.4-day median. I would not let 93% close the meeting; days belong next to the rate.

Freight per item rises with distance, but it is not a rate card. Total freight on delivered items is **R$2,202,835.80**, and the band medians run **R$9.06, R$11.92, R$15.70, R$17.75 and R$25.38**, so the longest band sits **R$16.32** above the shortest. That is a difference of two medians, not a surcharge to remove; freight per kilogram dips in the 50 to 200 km band, where the median item is heavier, before it rises, so weight is in the mix. I would neither reprice from the raw slope nor quote a saving, and I would leave the currency in reais.

## What we deliver

A weekly reader receives three things, all of them in this repository. First, the weekly page, already published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>, whose repo copy is [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html). Second, the recommendation below, in which coverage, transit and the promise are three conversations, and freight a fourth that does not end in a price change. Third, the SQL that defines every number the page uses: `05-sql/01-kpi_definitions.sql`, `05-sql/02-kpi_analyze.sql` and `05-sql/03-kpi_construct.sql`.

The one-page version is [05-executive-summary.md](05-executive-summary.md), and the longer write-up is [06-business-report.md](06-business-report.md). The file is a historical extract, not a live feed, with delivered purchases from **15 Sep 2016** to **29 Aug 2018** and all purchases from **4 Sep 2016** to **17 Oct 2018**.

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

**The promise.** Report median purchase-to-door days and median transit days next to the on-time rate, every week. **93.2%** on time, and about **89.6%** in the longest band, can sit on top of a **16.4-day** wait, so the network should never be managed to the rate alone. The estimate is already looser where the haul is longer, although this file does not say how it was built.

![The wait more than triples across the bands; the on-time rate slips only a few points](../02-visualizations/08-band_on_time_vs_median_days.png)

**Freight.** Read median freight per item next to the band, and do not reprice from that slope. The medians rise from **R$9.06** to **R$25.38**, yet freight per kilogram dips in the 50 to 200 km band before rising, and the median item there is heavier. That is consistent with a weight mix, not a cause. A finance partner looking for a saving will not find one here, because none is estimated.

![Freight per item rises. Freight per kilogram dips, then rises.](../02-visualizations/04-median_freight_by_distance_band.png)

## What we deliberately did not do

There is no dollar impact and no conversion to dollars, since the file is in Brazilian reais and a dollar figure would rest either on an invented exchange rate or on a saving the bands do not support. There is no causal claim, because the bands are a cross-section of this extract and the file names no carrier. There is no warehouse and no routing solver, since uneven coverage is a fact about these states rather than a site recommendation. The five cuts stayed frozen, and no new distance was built. Nor is there a review score or a live feed; the page holds the seven items Construct already published.

## Where the dashboard is

The dashboard is the interactive HTML page, published at <https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/>. Tooltips, the weekly date range, band highlighting and the state picker change only the view, because the KPI cards stay full-period.

The extracts behind the page are `03-data/02-processed/09-weekly_scorecard.csv`, `03-data/02-processed/10-distance_bands.csv` and `03-data/02-processed/11-state_coverage.csv`, and `04-src/05-make_charts.py` draws the weekly and band charts from the same files.

## Where to look

The one-page version is the [executive summary](05-executive-summary.md), and the [business report](06-business-report.md) is the full story. The scorecard lives in [02-analyze.md](02-analyze.md), the page and the frozen bands in [03-construct.md](03-construct.md), and the weekly HTML in [02-visualizations/01-logistics_weekly.html](../02-visualizations/01-logistics_weekly.html).
