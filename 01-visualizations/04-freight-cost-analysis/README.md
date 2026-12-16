# Visualizations: freight cost analysis

Every chart for this project lives in this folder, numbered in the order the reports use them. The interactive dashboard comes first, and it is also published on GitHub Pages at https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/, where a mode picker reads each mode's median and mean and the vendor tables sort with a click.

| # | File | Made by |
|---|---|---|
| 01 | [01-freight_dashboard.html](01-freight_dashboard.html) | Written by hand from the tables in `03-data/02-processed` ([live version](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/)) |
| 02 to 04 | Analyze charts | `04-src/01-analyze_freight.py` |
| 05 and 06 | Summary charts | `04-src/04-make_charts.py`, which reads only `03-data/02-processed` |
| 07 | Construct chart | `04-src/02-construct_freight.py` |
| 08 | Summary chart | `04-src/04-make_charts.py` |

## 02. Freight text patterns by shipment

On 1,299 of 7,030 delivery notes the freight string is not the same on every line, usually because one line carries the number and the others point to it; that disagreement is why the Yes line became the rule.

![Freight text patterns by shipment](02-freight_text_patterns_by_shipment.png)

## 03. Freight text class on every line

Of 10,324 lines, 6,198 carry a number, and the rest point to another note, sit inside the commodity price or were invoiced separately. This chart counts lines, not dollars.

![Freight text class on every line](03-freight_class_by_line.png)

## 04. Median freight per kilogram by mode

Air's weighed median is $10.02 per kilogram, against $2.50 for truck and $1.68 for ocean, on the weighed set alone.

![Median freight per kilogram by mode](04-freight_per_kg_by_mode.png)

## 05. Median against mean by mode

The median is the typical shipment, and the mean is the tail; air charter shows the widest gap, a median of $4.32 against a mean of $162.33.

![Median against mean by mode](05-median_vs_mean_by_mode.png)

## 06. Air vendors with at least 50 weighed air shipments

Orgenics leads the twelve air vendors that clear the count, at $17.33 per kilogram on 599 shipments.

![Air vendors with at least 50 weighed air shipments](06-air_vendor_medians.png)

## 07. Mode coefficients versus air

Holding weight, INCO term and Orgenics constant, truck sits about 36% below air; air charter's premium shrinks from about 66% to about 21% once the top 5% of rates are dropped.

![Mode coefficients versus air](07-construct_mode_coefficients.png)

## 08. The what-if upper bound

1,477 heavy air notes cost $33.1 million in freight, and pricing them at the heavy-truck median would close a gap of at most $25.8 million. That is an upper bound, not a booked saving.

![The what-if upper bound](08-what_if_upper_bound.png)
