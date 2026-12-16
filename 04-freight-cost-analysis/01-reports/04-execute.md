# Execute: freight cost (USAID SCMS)

PACE stage: **Execute**. The typical weighed shipment cost 7.26 USD per kilogram, and the largest dollar figure this project will put on a slide, 25.8 million USD, is an upper bound on a what-if, not a saving; this page ties together that scenario, the two write-ups and the dashboard. It fits no new formula and publishes no workbook. The scorecard comes from Analyze and the log model from Construct, and both were checked again in `04-src/03-execute_freight.py`; where this run prints a coefficient one digit longer than [Construct](03-construct.md), the value comes from that fit, and the headline model's R-squared matched `43-construct_metrics.csv` at **0.666**.

## What I deliver

A hiring manager receives three things, beside the dashboard described below.

1. The one-page decision, in the [executive summary](05-executive-summary.md).
2. The longer scorecard, model and scenario, in the [business report](06-business-report.md).
3. A reproducible what-if, not a coefficient, in `04-src/03-execute_freight.py`, with the note-level inputs in `03-data/02-processed/54-execute_scenario_air_notes.csv` and `55-execute_scenario_truck_notes.csv` and the printed metrics in `56-execute_scenario_result.csv`.

## The scenario

The population is every weighed Air shipment whose Yes-line weight is at or above the median Yes-line weight of the weighed set, **1,054.5** kg. Given that air's own median weight is **656** kg, this cut is heavier than a typical air note, and **1,664** weighed air notes clear it.

The counterfactual is the observed median freight per kilogram of weighed Truck shipments on that same weight slice, **1.53 USD**, on **793** shipments; it is neither ocean, nor the charter coefficient, nor the all-truck median of **2.50 USD**.

The dollar difference is the sum of weight times the air rate minus that truck median, counted only where the air rate is higher. **187** heavy air notes already sit at or below the truck median, and they add nothing.

| | |
|---|---:|
| Notes in the sum | 1,477 |
| Kilograms | 4.76 million |
| Actual freight, USD | $33.1 million |
| Dollar difference, USD | $25.8 million |
| 25 percent of that difference, USD | $6.45 million |

![A what-if upper bound, not a booked saving](../02-visualizations/08-what_if_upper_bound.png)

The 25% share is not a selected subset of notes, and the plan named no share. Both figures are upper bounds.

Several groups are excluded from the sum, and none is treated as a zero: the 593 included in price, the 239 invoiced separately, the 23 non-numeric weights and `ASN-22365`, whose weight is 0. Blank mode is not in it, although **79** weighed blank notes sit at or above the cutoff; charter is not moved, although **301** weighed charters sit at or above it; and ocean is not the counterfactual, with **250** weighed ocean notes at or above the cutoff and most ocean model rows on DDP.

Five things could make the figure wrong. First, truck may not be feasible for the lane, the lead time, the cold chain or the commodity. Second, INCO terms can hide freight in the goods price. Third, the dollars date from 2006 to 2015. Fourth, the Yes-line rule itself is a choice. Fifth, and in the scenario's favor, the 4 kg charter (`DN-1683`, about **31,088 USD** per kilogram) sits outside this weight cut and is not the source of the gap.

## Where the dashboard fits

`03-data/02-processed/42-shipment_weighed.csv` is the weighed set, **6,174** rows, which this stage checked against the Yes-line rollup. It was not rewritten, and it carries no savings column, because a summed counterfactual on that file would look like an invoice; the what-if stays in the scenario CSVs.

The interactive dashboard, [02-visualizations/01-freight_dashboard.html](../02-visualizations/01-freight_dashboard.html), summarizes that file with a mode picker and sortable tables, and GitHub Pages serves it at <https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/>; the summary charts come from `04-src/04-make_charts.py`.

## Where to look

The [executive summary](05-executive-summary.md) is the one-page version, the [business report](06-business-report.md) the full one, [Analyze](02-analyze.md) the scorecard, [Construct](03-construct.md) the log model, and [04-src/03-execute_freight.py](../04-src/03-execute_freight.py) the scenario script.
