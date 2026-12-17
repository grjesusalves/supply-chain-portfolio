# Business report: freight cost on USAID SCMS shipments

A single 4 kg air charter in the USAID SCMS extract billed 124,351 USD in freight, and that one shipment explains why this report quotes medians rather than means. It speaks to a procurement lead, a logistics lead and a finance partner, and the one-page version is the [executive summary](05-executive-summary.md).

## Question

What drives freight cost across vendors, countries and shipping modes, and where could money come out?

The person who can act on the answer differs in each case. Procurement can challenge a vendor that stays expensive inside air and inside a weight band. Logistics can examine mode, but only on shipments heavy enough for a cheaper mode to be a genuine conversation. Finance can weigh a dollar figure only if the denominator, the dropped rows and the assumption are all on the page.

## Headline

The extract holds 10,324 line items on 7,030 delivery notes (`ASN/DN #`), and a freight charge can repeat on every line of a note, so freight and weight are read once per note, from the one line the file marks `First Line Designation` Yes. The **weighed set** is the **6,174** notes on which that freight and that weight are both usable numbers. Notes whose freight is 'included in commodity cost' (**593**) or 'invoiced separately' (**239**) are excluded, not counted as zero, because their freight is real but invisible on this file. Every dollar comes from deliveries between 2006 and 2015, so none of it is a current market rate.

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

| Mode | Shipments | Weighed n | Median freight per kg |
|---|---:|---:|---:|
| Air | 4,541 | 4,096 | $10.02 |
| (blank) | 226 | 211 | $4.65 |
| Air Charter | 494 | 423 | $4.32 |
| Truck | 1,442 | 1,162 | $2.50 |
| Ocean | 327 | 282 | $1.68 |

Air is the expensive named mode on the median, and charter's median sits below air's but above truck's and ocean's. That said, this unconditional order is not the regression, because charter's median weight on the model rows is far above air's: air's own median weight is **656** kg, whereas the weighed-set median across all modes is **1,054.5** kg.

![The median is the typical shipment; the mean is the tail](../02-visualizations/05-median_vs_mean_by_mode.png)

Inside a stated band of 500 to 5,000 kg inclusive, air still has the high median, **7.09 USD** on **1,971** shipments. That band is the scorecard's size control, not the savings population defined below.

## Vendor

Orgenics, Ltd is the vendor whose high median survives both air and the weight band: inside air and 500 to 5,000 kg, it has **390** weighed shipments at a median of **15.12 USD**, against the air-in-band reference of **7.09 USD**.

![Air vendors with at least 50 weighed air shipments](../02-visualizations/06-air_vendor_medians.png)

In the log model, the Orgenics indicator is **0.573**, with an HC1 interval of **0.495** to **0.650**, so exp(coefficient) minus 1 is **0.773**: about 77% higher than other vendors, holding mode, log weight and grouped INCO constant. Yet **599** of its **600** model rows are air, so the indicator is an air comparison plus one ocean shipment. I would tell procurement that the rate stayed high after those controls; I would not quote 77% as a contract reduction.

SCMS from RDC carries the bulk of that same air band, and it is not the expensive vendor: it accounts for **612** of the **1,971** weighed air notes in the band, the largest vendor count, at a median of **5.66 USD**, below the reference. A large volume is not a high rate.

## Country

No country keeps an uncontrolled lead.

On the weighed set, among countries with at least 20 weighed shipments, the highest median is Botswana's, **38.94 USD** on **62** shipments. Inside air and the 500 to 5,000 kg band, however, Botswana has only **7** weighed shipments, with a median of **4.94 USD**. A median on seven notes is not ranked, and Botswana is not called expensive; its uncontrolled lead stemmed from mix, mostly weight.

The same check lifts two other high uncontrolled medians over the rank threshold inside the band. Guyana has **155** weighed shipments at an uncontrolled median of **16.56**, and **22** in air and the band at **10.27**; Congo, DRC has **104** at **15.96**, and **28** at **9.97**. Both controlled medians are lower than the uncontrolled ones, both counts sit just over 20, and neither country is the uncontrolled leader, so neither margin justifies a country program. Sudan's air-and-band count is **0**, against **42** weighed shipments at an uncontrolled median of **37.07**, and South Sudan's is **10**.

Adding grouped country to the headline model lifts R-squared only from **0.666** to **0.688**. Place adds a little fit; it is not the story.

## What the regression says, and what it does not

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

![Log freight per kilogram versus Air, full model and the 95th percentile cut](../02-visualizations/07-construct_mode_coefficients.png)

## The savings what-if

A weighed Air shipment is in the population if its Yes-line weight is at or above the median Yes-line weight of the weighed set. Air's own median weight, **656** kg, would have been the wrong cut, since calling that 'heavy' would drag a typical air note into a mode-shift story. The weighed-set median, **1,054.5** kg, is the typical weighed shipment in the file, and Analyze had already set the floor of the comparison band at 500 kg precisely because that floor still contains this median. At or above **1,054.5** kg is therefore the heavy half of the weighed set; it includes the upper part of the 500 to 5,000 kg band and the air notes above 5,000 kg, and it excludes the 4 kg charter.

The cheaper mode is truck, not ocean, because truck's unconditional median is below air's and truck does not carry ocean's DDP problem. The counterfactual rate is the observed median freight per kilogram of weighed Truck shipments at or above the same **1,054.5** kg: **1.53 USD** on **793** truck notes, lower than the all-truck median of **2.50 USD** because the slice is the heavy half. The all-truck median would make a different scenario, and the 66% charter gap a third.

| | |
|---|---:|
| Weighed air notes with weight ≥ 1,054.5 kg | 1,664 |
| Kilograms on those 1,664 | 7.44 million |
| Actual freight on those 1,664, USD | $34.1 million |
| Of which the rate is not above the truck median | 187 |
| Notes in the dollar sum | 1,477 |
| Kilograms on those 1,477 | 4.76 million |
| Actual freight on those 1,477, USD | $33.1 million |
| Dollar difference, USD | $25.8 million |
| 25 percent of that difference, USD | $6.45 million |

The 1,477 notes come from the weighed set alone, so the 593 and 239 notes above are outside the sum. The figure assumes that those kilograms could have moved by truck at the heavy-truck median, that the INCO term did not hide part of the bill, and that prices from 2006 to 2015 still describe the lanes; none of the three has been checked.

![A what-if upper bound, not a booked saving](../02-visualizations/08-what_if_upper_bound.png)

## Recommendation

Fitting another model is not the place to start. The 1,477 notes should instead go to someone who knows the lanes, who can say which of them could actually move by truck, and only that list should be repriced at the truck median on this slice; the result will be smaller than **6.45 million USD**, or it will be zero. Orgenics belongs in a procurement conversation inside air, separate from any mode shift. No ocean business case should be built until the DDP notes with hidden freight become visible, and the dollars should not be updated to current tariffs from a file that ends in 2015.

Granted, a 25.8 million USD gap is a tempting number to put in a budget. It is, however, the price of an assumption nobody has tested, and the honest saving lies somewhere between that bound and zero. The lane list comes first; the money follows.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/) summarizes the weighed set.
