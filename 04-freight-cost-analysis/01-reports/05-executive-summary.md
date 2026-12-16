# Executive summary: freight cost (USAID SCMS)

Do not book a saving. On the shipments where freight and weight were both real numbers, the typical rate is the median, **7.26 USD** per kilogram, not the mean of **38.93 USD**, and on that median air is the expensive mode. A logistics lead who wants a dollar figure receives a labeled what-if rather than a regression coefficient: weighed air notes at or above **1,054.5** kg, priced at the observed truck median on that same slice and counted only where the air rate is higher. That gap is **25.8 million USD** on **1,477** notes, and a quarter of it is **6.45 million USD**. Both numbers are upper bounds, and the prices are historical, delivered to client from **2006-05-02** to **2015-09-14**.

The longer page is the [business report](06-business-report.md), and the stage note is [Execute](04-execute.md).

## The rate I would plan from

The weighed set holds **6,174** shipments, one row per `ASN/DN #`, with freight and weight taken from the single First Line Designation Yes line and weight above zero. The median freight per kilogram is **7.26 USD**, the mean **38.93 USD**, and that mean is the tail: the maximum, about **31,088 USD** per kilogram, belongs to `DN-1683`, an air charter of **4** kg carrying freight of **124,351 USD**, while the 95th percentile of the weighed set is **67.65 USD**.

![The median is the typical shipment; the mean is the tail](../02-visualizations/06-median_vs_mean_by_mode.png)

Freight as a share of line item value, where the value sum is positive, has a median of **8.8%** on **6,186** shipments. Numeric Yes-line freight, counted once, totals **68.8 million USD** on the priced set and **68.7 million USD** on the weighed set; insurance is in neither figure.

Five groups are excluded from the rate, and none is treated as a zero: **593** included in price, **239** invoiced separately, **0** See pointers on the Yes line, **23** with a non-numeric weight and **1** zero-weight note (`ASN-22365`).

## Mode, vendor, country

| Mode | Shipments | Weighed n | Median freight per kg |
|---|---:|---:|---:|
| Air | 4,541 | 4,096 | $10.02 |
| (blank) | 226 | 211 | $4.65 |
| Air Charter | 494 | 423 | $4.32 |
| Truck | 1,442 | 1,162 | $2.50 |
| Ocean | 327 | 282 | $1.68 |

Shipment counts come from the Analyze scorecard (`03-data/02-processed/04-kpi_by_mode.csv`), and the weighed counts and medians were recomputed from `03-data/02-processed/42-shipment_weighed.csv` after this stage checked that file against the Yes-line rollup. Blank is not a mode.

Inside the 500 to 5,000 kg band, air's median remains the high one, at **7.09 USD** on **1,971** weighed air notes. Orgenics, Ltd stays high there too, with **390** notes at a median of **15.12 USD** against that **7.09 USD**, whereas SCMS from RDC, the largest vendor in that air band (**612** of 1,971), sits below the reference at **5.66 USD**.

No country keeps its uncontrolled lead. The highest country median on the weighed set, among countries with at least 20 weighed shipments, is Botswana's, **38.94 USD** on **62** shipments; inside air and the 500 to 5,000 kg band, however, that count falls to **7**, under the rank threshold of 20. Botswana is not called expensive.

## What the regression does not let me say

**5,963** rows, the weighed set minus **211** blank modes, enter an OLS of log(freight per kilogram), with HC1 95% intervals, named modes only and Air (**4,096**) as the reference. This stage refit that model, and its R-squared is **0.666**.

Truck against air has a coefficient of **-0.444**, interval **-0.513** to **-0.375**, so exp(coefficient) minus 1 is **-0.359**: about 36% lower, with an interval that excludes zero.

Air charter against air has a coefficient of **0.504**, interval **0.400** to **0.609**, so exp(coefficient) minus 1 is **0.656**, about 66% higher. That 66% should not serve as a planning factor. Charter looks cheap on the median because charter shipments are heavier; the mode-only log model places charter below air (coefficient **-0.413**), and only once log weight enters does charter move above air. Dropping rates above the weighed-set 95th percentile leaves **5,658** rows and shrinks the charter coefficient to **0.192**, so that exp(coefficient) minus 1 is **0.211**, about 21%. That is the cautious figure, and it is still not dollars.

Ocean against air in the full model has a coefficient of **0.078**, interval **-0.046** to **0.203**, which includes zero; with mode and log weight only, ocean is still about 36% below air (exp(coefficient) minus 1 of **-0.360**). That said, **193** of the **282** ocean rows in the model are DDP, and a DDP row enters the model only because its Yes line showed a number.

Orgenics against every other vendor has a coefficient of **0.573**, interval **0.495** to **0.650**, so exp(coefficient) minus 1 is **0.773**, about 77% higher, and **599** of its **600** model rows are air. That is not money to take out of a contract.

Log weight has a coefficient of **-0.505**, interval **-0.521** to **-0.489**. The per-kilogram rate is lower on heavier shipments, which is not, however, a lever to ship heavier freight.

## The what-if, with the assumption on it

A weighed Air shipment enters the scenario if its Yes-line weight is at or above the median Yes-line weight of the weighed set (**1,054.5** kg), and it adds to the dollar gap only when its freight per kilogram exceeds the observed median freight per kilogram of weighed Truck shipments on that same slice. That truck median is **1.53 USD**, on **793** truck notes; it is neither the all-truck median, nor the ocean median, nor the charter coefficient.

| | |
|---|---:|
| Heavy air notes (weight ≥ 1,054.5 kg) | 1,664 |
| Of which the air rate is above the truck median | 1,477 |
| Kilograms on those 1,477 notes | 4.76 million |
| Actual freight on those 1,477 notes, USD | $33.1 million |
| Dollar difference, USD | $25.8 million |
| 25 percent of that difference, USD | $6.45 million |

**187** of the 1,664 heavy air notes already sit at or below the truck median, so they contribute nothing. The 25% figure is a quarter of the dollar gap, not a list of chosen lanes. Both figures assume that those kilograms could have moved at the truck median, and four further assumptions could make the number wrong. First, truck may be infeasible for the lane, the lead time, the cold chain or the commodity. Second, INCO terms can hide freight inside the goods price, and the 593 included-in-price and 239 invoiced-separately shipments are absent from this figure rather than set to zero. Third, `ASN-22365` and blank mode are not in it; charter is not moved, although **301** weighed charters sit at or above 1,054.5 kg; and ocean is not the counterfactual, although **250** weighed ocean notes sit at or above the cutoff. Fourth, the dollars are prices from 2006 to 2015, and the Yes-line rule takes one freight string per note. The 4 kg charter is not in this scenario at all, its weight being far below the cutoff.

![A what-if upper bound, not a booked saving](../02-visualizations/08-what_if_upper_bound.png)

## Recommendation

Manage the rate you can see, and do not turn a coefficient into a budget cut. Use the median, about 7.26 USD per kilogram, to describe a typical weighed shipment, and challenge Orgenics on air. Do not plan a charter premium from the 66% figure; if a charter comparison is needed at all, the cautious association is the 95th percentile cut, about 21%, and even that is not a saving. Do not switch a lane to ocean merely because the ocean median is low. If a mode conversation does happen, start from the heavy-air what-if above, label even the 25% share as an upper bound, and stop wherever truck is not actually available.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/) shows these figures on one page.

## How I would say this in an interview

I would not open with the model. I would say that the typical shipment in this extract cost **7.26 USD** per kilogram, and that the mean of **38.93 USD** is a tail, one that includes a 4 kg air charter at about **31,088 USD** per kilogram. On the median, air is the expensive mode, at **10.02 USD**, against truck at **2.50 USD** and ocean at **1.68 USD**.

Charter looks cheaper than air until weight is held constant. The full log model puts it about 66% above air, and I would not plan on that; once rates above the 95th percentile are dropped, the same contrast is about 21%. Orgenics stays high, about 77% in that log model, with **599** of its **600** rows on air, and I would take that to procurement as a rate to challenge, not as a dollar to remove.

Nor would I call a country expensive on the strength of the uncontrolled median. Botswana leads that list, yet it has only **7** weighed air shipments inside the weight band used as a control. Ocean's cheap median, meanwhile, is tangled with DDP, which enters only when freight was a visible number.

The only dollar figure I would put on a slide is the what-if: weighed air at or above **1,054.5** kg, priced at the truck median on that same slice, **1.53 USD**, and only where air is actually higher. That comes to **1,477** notes, **4.76 million** kg, **33.1 million USD** of actual freight and a difference of **25.8 million USD**, a quarter of which is **6.45 million USD**. Both are upper bounds. Truck may not be feasible, the invoice can hide freight, and these prices run from 2006-05-02 to 2015-09-14.
