# Plan: freight cost (USAID SCMS)

PACE stage: **Plan**. The USAID supply chain extract holds 10,324 line items, and a single freight charge can repeat on every line of a delivery note; this page decides how that money is counted before anyone ranks a vendor. It settles the question, the unit of analysis, which dollar figures deserve trust and what a later model may explain. It computes no freight rate, fits no regression and recommends no mode shift.

The checks Analyze will run are listed at the bottom.

## How I would say this in an interview

The business is not asking for a model. It is asking what drives freight and shipment cost across vendors, countries and shipping modes, and where money could come out. That question splits into two jobs which draw on the same file and must not be confused.

The first job is a scorecard. Across the shipments in this extract, what did freight actually cost, per kilogram and as a share of cargo value, and which mode, country or vendor accounts for the expensive shipments? That is descriptive work, and the comparison is fair only if a large shipment and a small one are not treated as the same kind of bill, and only if one delivery note's freight charge is not counted once for every line on that note.

The second job is an explanation. Once weight, value and mode are held constant, do vendor, country or INCO term still move the bill? That is a regression. A coefficient, however, is not a savings promise; the savings figure, if one is published, is a scenario with its assumption written on it.

Plan is where those rules are written down, before a chart proclaiming that 'air is expensive' can tempt me to skip the grain problem.

## Business question

What drives freight and shipment cost across vendors, countries and shipping modes, and where could we save money?

Three readers use the answer, each differently. A **procurement lead** uses the scorecard to decide which vendors and lanes to challenge; a vendor that looks expensive only because it ships light freight by air calls for a different conversation from a vendor that is expensive inside the same mode and weight band. A **logistics lead** uses the mode comparison, where the actionable case is a lane heavy enough for a cheaper mode and not obviously an emergency; air against ocean is not a moral ranking but a cost ranking that must still respect what the shipment was. A **finance partner** uses the savings scenario, and only if the denominator, the dropped rows and the assumption are on the page; a single dollar figure without a line such as 'this excludes freight bundled into the product price' will not survive that meeting.

This is a public historical extract of USAID supply chain shipments of antiretrovirals and HIV lab commodities, not USAID's internal decision file, and it should be described as such.

## The file

The source, and the reason this copy exists, are in `03-data/README.md`. In short, the official data.usaid.gov file no longer resolves; the copy on disk is the mudar-hussain GitHub mirror of `SCMS_Delivery_History_Dataset`, kept because it matches the published profile of the 2015-09-29 SCMS extract. It is U.S. government work, in the public domain, and it should be checked again against an official file if one returns.

Verified on the project copy, read as Latin-1, the file has **10,324 data rows and 33 columns**; that count is a file check, not a finding about freight.

A row is a **line item** on a delivery, not a shipment, and the shipment identifier is `ASN/DN #`. The question draws on four groups of fields: who and where (`Country`, `Vendor`, `Manufacturing Site`, `Managed By`, `Fulfill Via`); the commercial terms (`Vendor INCO Term`, `Shipment Mode`); what moved (`Product Group`, `Sub Classification`, `Item Description`, `Molecule/Test Type`, `Line Item Quantity`, `Line Item Value`); and the money and the weight (`Weight (Kilograms)`, `Freight Cost (USD)`, `Line Item Insurance (USD)`).

The dates describe the window of the extract; they are not the question. USAID's own description of this dataset warns that conclusions about the cost of moving a specific line item, and about lead time, will not be accurate, so no lead time recommendation is built on top of that warning.

`Line Item Insurance (USD)` is not freight, and the headline metric stays freight. Folding insurance in would silently change the question to 'landed logistics extras', which I will not do unless a second metric is labeled.

## Unit of analysis

**Decision.** Freight money is analyzed at **shipment** grain, one row per `ASN/DN #`. Line items stay in the work only to describe what was on the shipment: product group, total quantity, total line item value, vendor, country, mode and INCO term.

This is a decision rather than a preference. `Freight Cost (USD)` is one field on every line; if the same delivery note charge is repeated on every line, averaging the lines counts a five-line shipment five times and lets multi-line shipments dominate the mean. USAID's note that line-item freight conclusions will not be accurate is the same warning in their words.

Analyze must prove that the field behaves this way before it is rolled up, by testing whether `Freight Cost (USD)` and `Weight (Kilograms)` are constant within each `ASN/DN #`. If both are, the shipment takes that one freight figure and that one weight, and line item value is **summed**; if they are not, the work stops and a new rule is written, rather than conflicting freight strings being averaged.

**Decision.** Rows whose freight or weight is not a number do not receive a zero. They leave the per-kilogram metric, and the report states how many shipments that drop removes. A zero on 'freight included in commodity cost' would make those shipments look free.

The field is text in the file, and the published description of the extract says as much; the non-numeric cases to look for are phrases such as freight included in the commodity cost, invoiced separately, and a pointer to another delivery note ('see DN'). Weight suffers from the same problem, with 'weight captured separately' and pointers to another note. Those are labels to classify; Analyze counts them, and Plan borrows no count from someone else's notebook.

## KPIs and their formulas

None of these numbers is calculated at this stage. The formulas are fixed now so that Analyze cannot quietly change the denominator.

The population for every freight KPI is the set of shipments whose freight parsed as a number, the **priced set**. A second, stricter set, the **weighed set**, also requires weight to parse as a number. Per-kilogram metrics use the weighed set; dollar totals use the priced set, and they always appear beside the count of shipments excluded and the reason.

**Freight per kilogram.** Numeric freight divided by numeric weight, on the weighed set, at shipment grain. I report the **median**, with the mean beside it, because a few very expensive light shipments pull a mean upward, whereas a logistics lead acts on the typical shipment, which the median captures, and on the tail, at which the mean hints.

**Freight as a share of cargo value.** Numeric freight divided by the sum of `Line Item Value` on that shipment, which requires a numeric freight and a positive value sum. It answers how heavy the freight bill was relative to the goods, which per-kilogram cannot.

**Mode, vendor and country comparisons.** Median freight per kilogram, median freight-to-value, total numeric freight and shipment count, cut by `Shipment Mode`, `Country`, `Vendor` and `Vendor INCO Term`, with `Manufacturing Site` as a secondary cut, because origin can be the real driver hiding inside a vendor name.

A high freight **total** is not a high freight **rate**. The largest vendors will carry the largest totals simply because they have the most shipments; the scorecard therefore leads with the median rate and shows the shipment count and dollar total beside it. Moreover, a vendor is not 'expensive' on the scorecard unless it is high inside a comparison that holds mode and shipment size roughly constant, which in Analyze means a weight band or a simple split, stated in the write-up rather than applied as a silent filter.

Three averages are ruled out: a line-level mean of `Freight Cost (USD)`, a mean that treats 'included in commodity cost' as zero, and a freight total that sums the line-level field without first collapsing to `ASN/DN #`.

## What I expect, stated as hypotheses

These are not findings, and later stages are free to reject every one of them.

First, air, and air charter if it appears, will show a higher median freight per kilogram than ocean or truck. Second, weight and cargo value will move the dollar bill, and mode will still matter once weight is held roughly constant; if it does not, the honest story is 'you pay for kilograms', not 'you pay for air'. Third, `Vendor INCO Term` changes what freight is even visible, since EXW and DDP do not put the same cost on the invoice; a term that often reads 'included in commodity cost' is not a cheap term but one where the freight hides in the product price, and it stays out of the priced set. Fourth, a vendor, site or country can look expensive merely because of mix, that is, light shipments, air or a small count, so the recommendation waits until the mix is separated from the rate. Fifth, the savings case, if the data supports one, is a mode shift on lanes heavy enough for a cheaper mode and not obviously urgent; urgency cannot be inferred from a column that does not exist, and product group and first-line designation, the closest proxies in this file, are weak ones.

## What a later regression may explain

The rule is written now so that the model cannot wander. The outcome is shipment freight per kilogram on the weighed set, not the raw dollar bill, because raw dollars mostly rediscover that heavier shipments cost more, which is known before anything is fitted.

The candidate inputs are `Shipment Mode`, `Vendor INCO Term`, `Country`, `Vendor`, a measure of shipment size (weight or line item value, not both if they are the same fact), and `Manufacturing Site` only if its cardinality is something a regression can carry. The freight field itself, insurance, line item identifiers and any column already used to build the outcome are not inputs.

A coefficient is not savings. The savings figure is a scenario: take a stated share of priced air shipments that also sit above a stated weight, price them at the median freight per kilogram of a cheaper mode actually observed, and show the difference. Beside it go the excluded shipments and what would make the scenario wrong, namely goods that could not move by that mode, an INCO term under which the invoice is not the real cost, and an extract a decade old.

## Scope

| Decision | Choice | Why |
|---|---|---|
| Dataset | SCMS delivery history mirror, 10,324 × 33, Latin-1 | Official URL is gone. See `03-data/README.md`. File check done on the project copy. |
| Grain for money | One row per `ASN/DN #` | Freight on a delivery note is not a line-item cost. |
| Grain for product mix | Line items, summed onto the shipment | The question still needs to say what moved. |
| Headline outcome | Median freight per kg, weighed set | Typical shipment, not a mean pulled by outliers, and not a fake zero. |
| Second outcome | Freight / sum of line-item value | Rate versus the goods, not only versus weight. |
| Insurance | Out of the headline | Different question. |
| Lead time | Context dates only, no recommendation | USAID says line-item lead-time conclusions will not be accurate. |
| Model | Later, in Construct: regression of freight per kg | Explanation after the scorecard, not instead of it. |
| Tools | Python for the rollup and the model; SQL for the grouped rates | Same split as the other projects in this portfolio. |
| Dashboard | Not in this stage | Tableau Public starts in Construct, once a clean shipment table exists, and the published story is Execute. |

## Out of scope

Demand and freight forecasting are out. So is a lead time or on-time delivery scorecard, since project 03 already owns late delivery on a different dataset; so is rebuilding a vendor's price list, because pack price and unit price describe the commodity, not the freight. Nor is this extract a guide to current market rates: the file is the 2015 SCMS delivery history, so any dollar figure is historical. Tableau Public, the executive summary and the business report are out of scope at this stage.

## What Analyze will check

1. Reconfirm 10,324 rows, 33 columns and a Latin-1 read.
2. Count distinct `ASN/DN #` against rows.
3. Within one `ASN/DN #`, test whether `Freight Cost (USD)` and `Weight (Kilograms)` are constant; this is the gate for the shipment rollup.
4. Classify freight strings into numeric, included in price, invoiced separately, see another note, and anything else, and do the same for weight, publishing the counts without coercing text to zero.
5. Count nulls and blank `Shipment Mode`.
6. List distinct `Shipment Mode` and `Vendor INCO Term` with shipment counts, before any ranking.
7. Count distinct `Vendor`, `Country` and `Manufacturing Site`.
8. Find the earliest and latest delivery dates, so that the write-up can state which years the extract covers.
9. Confirm that line item value sums to a positive number on the shipments kept.

## Decisions locked here

Money sits at `ASN/DN #` grain, subject to the constancy check; if freight is not constant inside a delivery note, the work stops and the rule is rewritten. Non-numeric freight is excluded, never zeroed, and the exclusion is reported. The headline metric is median freight per kilogram on the weighed set, with freight-to-value beside it and insurance left out. Vendor and country comparisons must survive a control for mode and shipment size before anyone is called expensive. The regression explains freight per kilogram; it does not produce the savings figure, which is a labeled scenario. No Tableau and no executive write-up come before a clean shipment table exists; Tableau Public comes in at Construct.

## Before Analyze

Nothing needs downloading. `SCMS_Delivery_History_Dataset.csv` already sits in `03-data/01-raw/` on the project machine, git-ignored because of its size, and Tableau Public is not needed until Construct.

Send **A** for Analyze. Any wish to keep the grain at line item, or to fold insurance into the headline cost, should be raised before sending A; otherwise both decisions stand.
