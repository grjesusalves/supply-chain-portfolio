# Business report: freight cost on USAID SCMS shipments

This report is written for a procurement lead, a logistics lead and a finance partner. The one-page version is the [executive summary](05-executive-summary.md), and the stage note is [Execute](04-execute.md). Nothing here treats a regression coefficient as money saved.

## Question

What drives freight cost across vendors, countries and shipping modes, and where could money come out?

The person who can act on the answer differs in each case. Procurement can challenge a vendor that stays expensive inside air and inside a weight band. Logistics can examine mode, but only on shipments heavy enough for a cheaper mode to be a genuine conversation. Finance can weigh a dollar figure only if the denominator, the dropped rows and the assumption are all on the page.

Deliveries to client run from **2006-05-02** to **2015-09-14**. This is a public historical extract of USAID supply chain shipments of antiretrovirals and HIV lab commodities, not USAID's internal decision file, and these are not current market rates.

## What a row is

A row in the file is a line item; the money is not. Freight is one charge on a delivery note, and the note is `ASN/DN #`.

The rule, accepted on 2026-09-29 and not reopened here, is one row per ASN/DN, with the freight and weight strings taken from the single line marked First Line Designation Yes. Line item value is summed, while freight is neither summed nor averaged across lines. This stage did not parse the strings a second way; `04-src/03-execute_freight.py` calls the Yes-line rollup in `04-src/01-analyze_freight.py`. Insurance is not in the rate, and manufacturing site is not on the scorecard, given that it varies within a note and the rule picks no site.

## Who is in the rate, and who is out

| Step | Shipments | What happened |
|---|---:|---|
| Yes-line rollup | 7,030 | One row per ASN/DN |
| Included in commodity cost | 593 | Out. Not zero |
| Invoiced separately | 239 | Out. Not zero |
| See pointer on the Yes line | 0 | Counted. None |
| Weight captured separately | 23 | Freight parsed. No denominator |
| Weight not positive | 1 | `ASN-22365`, weight 0 |
| Weighed set | 6,174 | The rate's population |
| Blank mode, weighed | 211 | Not a mode. Out of the regression. Not imputed |

The rows add up to 7,030. Priced shipments, with numeric freight, number **6,198**, and freight-to-value, with numeric freight and a positive value sum, covers **6,186**.

A blank shipment mode is a missing label, not a fifth mode. It covers **226** shipments, **211** of them weighed, at a median of **4.65 USD** per kilogram, and those shipments stay out of every mode comparison and out of the savings scenario.

## Headline

On the weighed set:

| | |
|---|---:|
| Median freight per kg | $7.26 |
| Mean freight per kg | $38.93 |
| 95th percentile | $67.65 |
| Maximum | $31,088 |
| Median freight / line-item value | 8.8% |
| Numeric freight, priced set, USD | $68.8 million |
| Numeric freight, weighed set, USD | $68.7 million |

The maximum is `DN-1683`, an Air Charter weighing **4** kg with freight of **124,351 USD**; one light charter is enough to pull a mean. A logistics lead acts on the median and treats the tail as a tail, so 38.93 USD per kilogram is not what a shipment costs.

## Mode

The weighed medians below were recomputed from `03-data/02-processed/42-shipment_weighed.csv` after this stage confirmed that the file is the weighed set, 6,174 rows; shipment counts come from `03-data/02-processed/04-kpi_by_mode.csv`.

| Mode | Shipments | Weighed n | Median freight per kg |
|---|---:|---:|---:|
| Air | 4,541 | 4,096 | $10.02 |
| (blank) | 226 | 211 | $4.65 |
| Air Charter | 494 | 423 | $4.32 |
| Truck | 1,442 | 1,162 | $2.50 |
| Ocean | 327 | 282 | $1.68 |

Air is the expensive named mode on the median, and charter's median sits below air's but above truck's and ocean's. That said, this unconditional order is not the regression, because charter's median weight on the model rows is far above air's: air's own median weight is **656** kg, whereas the weighed-set median across all modes is **1,054.5** kg.

![The median is the typical shipment; the mean is the tail](../02-visualizations/06-median_vs_mean_by_mode.png)

Inside a stated band of 500 to 5,000 kg inclusive, air still has the high median, **7.09 USD** on **1,971** shipments. That band is the scorecard's size control, not the savings population defined below.

## Vendor

Orgenics, Ltd is the vendor whose high median survives both air and the weight band: inside air and 500 to 5,000 kg, it has **390** weighed shipments at a median of **15.12 USD**, against the air-in-band reference of **7.09 USD**.

![Air vendors with at least 50 weighed air shipments](../02-visualizations/07-air_vendor_medians.png)

In the log model, the Orgenics indicator is **0.573**, with an HC1 interval of **0.495** to **0.650**, so exp(coefficient) minus 1 is **0.773**: about 77% higher than other vendors, holding mode, log weight and grouped INCO constant. Yet **599** of its **600** model rows are air, so the indicator is an air comparison plus one ocean shipment. I would tell procurement that the rate stayed high after those controls; I would not quote 77% as a contract reduction.

SCMS from RDC carries the bulk of that same air band, and it is not the expensive vendor: it accounts for **612** of the **1,971** weighed air notes in the band, the largest vendor count, at a median of **5.66 USD**, below the reference. A large volume is not a high rate.

## Country

No country keeps an uncontrolled lead.

On the weighed set, among countries with at least 20 weighed shipments, the highest median is Botswana's, **38.94 USD** on **62** shipments. Inside air and the 500 to 5,000 kg band, however, Botswana has only **7** weighed shipments, with a median of **4.94 USD**. A median on seven notes is not ranked, and Botswana is not called expensive; its uncontrolled lead stemmed from mix, mostly weight.

The same check lifts two other high uncontrolled medians over the rank threshold inside the band. Guyana has **155** weighed shipments at an uncontrolled median of **16.56**, and **22** in air and the band at **10.27**; Congo, DRC has **104** at **15.96**, and **28** at **9.97**. Both controlled medians are lower than the uncontrolled ones, both counts sit just over 20, and neither country is the uncontrolled leader, so neither margin justifies a country program. Sudan's air-and-band count is **0**, against **42** weighed shipments at an uncontrolled median of **37.07**, and South Sudan's is **10**.

The country regression was not refit at this stage. `03-data/02-processed/43-construct_metrics.csv` records an R-squared of **0.688** when grouped country is added to the headline model, against **0.666** without it, and this stage's refit returned that same **0.666**. Place adds a little fit; it is not the story.

## What the regression says, and what it does not

The outcome is log(freight per kilogram), not raw dollars, so the coefficients are log points, and a mode gap quoted in percent is exp(coefficient) minus 1, never a dollar saving.

The sample comprises **5,963** weighed shipments with a named mode, the **211** blank modes being dropped rather than imputed. The reference mode is Air, **4,096**, and the reference INCO term is `N/A - From RDC`. Vendor enters as one indicator, Orgenics against everyone else, and the intervals use HC1. This stage refit the headline formula with the Construct functions, and the point estimates match `43-construct_metrics.csv`; a few coefficients print one binary digit longer than in the Construct write-up, which reflects the same fit, not a new model.

The fit climbs in three steps: mode alone reaches an R-squared of **0.171**, mode and log weight **0.625**, and the full model, with grouped INCO and Orgenics, **0.666**.

| Versus Air, full model | Coefficient | HC1 95% interval | exp(coefficient) minus 1 | Contains 0? |
|---|---:|---|---:|---|
| Truck | -0.44 | -0.513 to -0.375 | -0.36 | No |
| Air Charter | 0.50 | 0.400 to 0.609 | 0.66 | No |
| Ocean | 0.08 | -0.046 to 0.203 | 0.08 | Yes |

Log weight has a coefficient of **-0.505**, interval **-0.521** to **-0.489**.

Charter flips once weight enters. With mode alone, charter against air is **-0.413**, about 34% lower (exp(coefficient) minus 1 of **-0.339**), with an interval that excludes zero; after log weight the coefficient becomes **0.393** (exp(coefficient) minus 1 of **0.481**). Charters are heavier, and at a given weight the charter rate is higher. The full model, which also holds INCO and Orgenics constant, puts the gap at about 66%, a figure the tail inflates.

Dropping weighed rates above **67.65 USD** leaves **5,658** model rows, and charter against air shrinks to **0.192**, interval **0.102** to **0.281**, so exp(coefficient) minus 1 is **0.211**: still above air, at about 21%. That is the figure to give if someone forces a charter comparison, whereas 66% should never become a planning factor. Truck stays below air, ocean's interval still contains zero, and Orgenics stays high (coefficient **0.599**).

Ocean is the result most easily misused. With mode and log weight only, ocean against air is **-0.447**, so exp(coefficient) minus 1 is **-0.360**, about 36% lower, with an interval that excludes zero; once INCO is added, the full-model interval includes zero. **193** of the **282** ocean rows in the model are DDP, and a DDP shipment whose Yes line says the freight is inside the commodity price never entered the regression at all. A low ocean median is therefore not a cheap mode to switch onto, nor is it the counterfactual in the scenario below.

![Log freight per kilogram versus Air, full model and the 95th percentile cut](../02-visualizations/05-construct_mode_coefficients.png)

The regression does not say what would happen if a note changed mode; it is a partial association in this extract. Raw-rate OLS is not interpreted (R-squared **0.029**), and a log-dollar model, being mostly weight, was not interpreted either.

## The savings what-if

This is not a coefficient. The plan said to take heavy air above a stated weight, price it at a cheaper mode's observed median freight per kilogram, and show the difference beside who was excluded and what would make it wrong; it named neither the kilograms nor the share.

A weighed Air shipment is in the population if its Yes-line weight is at or above the median Yes-line weight of the weighed set. Air's own median weight, **656** kg, would have been the wrong cut, since calling that 'heavy' would drag a typical air note into a mode-shift story. The weighed-set median, **1,054.5** kg, is the typical weighed shipment in the file, and Analyze had already set the floor of the comparison band at 500 kg precisely because that floor still contains this median. At or above **1,054.5** kg is therefore the heavy half of the weighed set; it includes the upper part of the 500 to 5,000 kg band and the air notes above 5,000 kg, and it excludes the 4 kg charter.

The cheaper mode is truck, not ocean, because truck's unconditional median is below air's and truck does not carry ocean's DDP problem. The counterfactual rate is the observed median freight per kilogram of weighed Truck shipments at or above the same **1,054.5** kg: **1.53 USD** on **793** truck notes, lower than the all-truck median of **2.50 USD** because the slice is the heavy half. The all-truck median would make a different scenario, and the 66% charter gap a third.

A heavy air note contributes its kilograms times the gap between its rate and **1.53 USD** only when its rate exceeds that truck median; notes already at or below it contribute zero, rather than being flipped into a negative 'saving'.

| | |
|---|---:|
| Weighed air notes with weight ≥ 1,054.5 kg | 1,664 |
| Kilograms on those 1,664 | 7.44 million |
| Actual freight on those 1,664, USD | $34.1 million |
| Of which the rate is not above the truck median | 187 |
| Notes in the dollar sum | 1,477 |
| Kilograms on those 1,477 | 4.76 million |
| Actual freight on those 1,477, USD | 33.1 million |
| Dollar difference, USD | $25.8 million |
| 25 percent of that difference, USD | $6.45 million |

The 25% share is a straight quarter of the full dollar difference, neither the cheapest quartile nor a list of destinations that already have a truck, and it is labeled an upper bound in the same way as the full gap. The full gap assumes that every one of the 1,477 notes could have moved at the truck median; the quarter assumes that a quarter of that gap could have. Neither assumption was tested against a lane, a temperature requirement or a promised date.

![A what-if upper bound, not a booked saving](../02-visualizations/08-what_if_upper_bound.png)

Six groups are absent from the dollar figure. The **593** included-in-price shipments are not free, merely bundled into the commodity price; the **239** invoiced-separately shipments have a bill that is not in the extract and was not set to zero; `ASN-22365`, with zero weight, yields no per-kilogram rate; blank mode is not air, although **79** weighed blank notes sit at or above 1,054.5 kg; air charter is not moved, although **301** weighed charters sit at or above the cutoff; and ocean is not the counterfactual, although **250** weighed ocean notes sit at or above it, because most ocean model rows are DDP.

Five things would make the number wrong. First, truck may not be feasible for the lane, the lead time, the cold chain or the commodity; the file has no urgency flag, and product group, a weak proxy, is not used as one. Second, an INCO term can hide the real freight inside the goods price, so a note that looks like a gap may not be a gap the shipper pays. Third, the prices are what this extract recorded from 2006-05-02 to 2015-09-14, not a current rate card. Fourth, the Yes-line rule takes one freight string and one weight string without averaging lines, and if that rule were wrong, the dollars would move with it. Fifth, the tail that pulls the mean, `DN-1683` at about **31,088 USD** per kilogram, is not in this scenario, since its 4 kg sit far below the cutoff; restricting to heavy air keeps that note out, but it does not turn the remaining gap into a forecast.

The inputs are `03-data/02-processed/54-execute_scenario_air_notes.csv`, the 1,664 heavy air notes with a flag for the 1,477 that enter the sum, and `55-execute_scenario_truck_notes.csv`, the 793 truck notes whose median is the counterfactual; the result rows are in `56-execute_scenario_result.csv`. Python is the source of truth, and no new SQL file was added, because `05-sql/01-kpi_freight.sql` already checks the Yes-line rates and a SQL copy of this scenario would amount to a second estimate.

## Caveats

The fit is observational: switching a shipment onto truck is the scenario above, with its assumption written on it, not the truck coefficient. Excluded notes are missing, not zero. The log and the HC1 intervals handle a heavy tail; they are not a causal claim. Orgenics is one vendor indicator, not a full vendor model, and country is a check whose uncontrolled leaders do not keep their lead. The dashboard summarizes the weighed set rather than a savings column, because a summed counterfactual on a dashboard would look like an invoice.

## Recommendation

Fitting another model is not the place to start. The 1,477 notes should instead go to someone who knows the lanes, who can say which of them could actually move by truck, and only that list should be repriced at the truck median on this slice; the result will be smaller than **6.45 million USD**, or it will be zero. Orgenics belongs in a procurement conversation inside air, separate from any mode shift. No ocean business case should be built until the DDP notes with hidden freight become visible, and the dollars should not be updated to current tariffs from a file that ends in 2015.

## How this was delivered

Plan locked the grain, the exclusions and the rule that a saving is a scenario ([Plan](01-plan.md)). Analyze built the Yes-line scorecard without fitting a model ([Analyze](02-analyze.md)), and Construct fit the log model without pricing a scenario ([Construct](03-construct.md)). This page supplies the scenario and the recommendation.

The interactive dashboard, [02-visualizations/01-freight_dashboard.html](../02-visualizations/01-freight_dashboard.html), is served by GitHub Pages at <https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/>, and it summarizes `03-data/02-processed/42-shipment_weighed.csv`.

## How I would say this in an interview

The business asked where freight money could come out. I would split that into a scorecard and a what-if, and I would not let the model answer the second.

The scorecard is the median, **7.26 USD** per kilogram on **6,174** weighed shipments; the mean, **38.93 USD**, reflects one 4 kg charter at about **31,088 USD** per kilogram and the rest of the tail. Air's median is **10.02 USD**, truck's **2.50 USD** and ocean's **1.68 USD**. The **593** included-in-price and **239** invoiced-separately shipments were dropped without being called free.

Holding weight constant, truck stays below air, by about 36% in the log model, while charter flips from cheaper than air to dearer, because charters are heavier. I would not plan on the 66% charter gap; once the tail is cut at the 95th percentile, that gap is about 21%, and it remains an association. Orgenics stays about 77% higher, almost all of it on air, with a median of **15.12 USD** inside the weight band against **7.09 USD**. Botswana looks expensive until mode and weight are held, at which point it has **7** notes in the band. Ocean looks cheap, yet **193** of **282** ocean rows in the model are DDP.

The dollar figure I would defend is a what-if: air at or above **1,054.5** kg, the median weight of the weighed set rather than air's own lighter median of **656** kg, priced at the truck median on that same slice, **1.53 USD**, rather than at a coefficient or at ocean. **1,477** notes clear that rate, carrying **4.76 million** kg and **33.1 million USD** of actual freight, and the difference is **25.8 million USD**; a quarter of it is **6.45 million USD**, and both are upper bounds. Truck may not be feasible, the commercial term may be hiding the real bill, and the prices stop in 2015.
