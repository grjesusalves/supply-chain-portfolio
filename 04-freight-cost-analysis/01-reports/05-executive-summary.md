# Executive summary: freight cost (USAID SCMS)

Do not book a saving. On the shipments where freight and weight were both real numbers, the typical rate is the median, **7.26 USD** per kilogram, not the mean of **38.93 USD**, and on that median air is the expensive mode. A logistics lead who wants a dollar figure receives a labeled what-if rather than a regression coefficient: weighed air notes at or above **1,054.5** kg, priced at the observed truck median on that same slice and counted only where the air rate is higher. That gap is **25.8 million USD** on **1,477** notes, and a quarter of it is **6.45 million USD**. Both numbers are upper bounds.

The longer page is the [business report](06-business-report.md), and the stage note is [Execute](04-execute.md).

## The rate I would plan from

On the **6,174** weighed shipments, that is, the delivery notes whose freight and weight, counted once per note, are both usable numbers, the median is **7.26 USD** per kilogram and the mean **38.93 USD**, a mean set by the tail: the 95th percentile is **67.65 USD**, and the maximum, about **31,088 USD** per kilogram, belongs to a 4 kg air charter. Freight runs at a median of **8.8%** of line item value on **6,186** shipments, and numeric freight, counted once, totals **68.8 million USD** on the priced set. The **593** notes whose freight is included in the commodity price and the **239** invoiced separately are excluded, not counted as zero, and every price dates from deliveries between 2006 and 2015.

![The median is the typical shipment; the mean is the tail](../02-visualizations/05-median_vs_mean_by_mode.png)

## Mode, vendor, country

| Mode | Shipments | Weighed n | Median freight per kg |
|---|---:|---:|---:|
| Air | 4,541 | 4,096 | $10.02 |
| (blank) | 226 | 211 | $4.65 |
| Air Charter | 494 | 423 | $4.32 |
| Truck | 1,442 | 1,162 | $2.50 |
| Ocean | 327 | 282 | $1.68 |

Inside the 500 to 5,000 kg band, air's median remains the high one, at **7.09 USD** on **1,971** weighed air notes. Orgenics, Ltd stays high there too, with **390** notes at a median of **15.12 USD** against that **7.09 USD**, whereas SCMS from RDC, the largest vendor in that air band (**612** of 1,971), sits below the reference at **5.66 USD**.

No country keeps its uncontrolled lead. Botswana has the highest country median, **38.94 USD** on **62** weighed shipments, yet inside air and the 500 to 5,000 kg band it has only **7**, too few to rank. Botswana is not called expensive.

## What the regression does and does not let me say

In the full log model, truck sits about 36% below air (exp(coefficient) minus 1 of **-0.359**), with an interval that excludes zero. Charter is the cautionary case: it looks cheap on the median because charters are heavier, it moves above air once log weight enters, to about 66% in the full model (**0.656**), and about 21% once rates over the 95th percentile are dropped; neither figure is a planning factor. Ocean's advantage over air disappears once INCO enters, and **193** of its **282** model rows are DDP. Orgenics stays about 77% above other vendors, with **599** of its **600** model rows on air; that is a rate to challenge, not money to take out of a contract.

## The what-if, with the assumption on it

Heavy weighed air, at or above **1,054.5** kg, repriced at the truck median on that same slice, **1.53 USD**, gives **1,477** notes, **4.76 million** kg and **33.1 million USD** of actual freight, and a gap of **25.8 million USD**, a quarter of which is **6.45 million USD**. Both assume that those kilograms could have moved by truck, and the other assumptions that could make the figure wrong are set out in [Execute](04-execute.md).

Granted, 25.8 million USD invites a budget line. It is, however, the price of an untested assumption, not a measured saving.

![A what-if upper bound, not a booked saving](../02-visualizations/08-what_if_upper_bound.png)

## Recommendation

Manage the rate you can see, and do not turn a coefficient into a budget cut. Use the median, about 7.26 USD per kilogram, to describe a typical weighed shipment, and challenge Orgenics on air. Do not plan a charter premium from the 66% figure; if a charter comparison is needed at all, the cautious association is the 95th percentile cut, about 21%, and even that is not a saving. Do not switch a lane to ocean merely because the ocean median is low. If a mode conversation does happen, start from the heavy-air what-if above, label even the 25% share as an upper bound, and stop wherever truck is not actually available.

The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/) shows these figures on one page.
