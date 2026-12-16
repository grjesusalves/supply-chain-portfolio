# Analyze: freight cost (USAID SCMS)

PACE stage: **Analyze**. On the typical weighed shipment in this extract, freight cost about 7.26 USD per kilogram, yet the mean is above 38, because a single 4 kg air charter billed 124,351 USD; this page explains how those numbers were earned and why the median, not the mean, is the figure to quote. It checks the grain, classifies the freight and weight text, records that the raw-string gate failed, and then computes the scorecard under the Yes-line rule accepted on 2026-09-29. It publishes median freight per kilogram on the weighed set, with the mean beside it, and freight divided by the sum of line item value. It fits no regression, prices no savings scenario and builds no dashboard.

The checks below are the ones [the plan](01-plan.md) said Analyze would confirm. Every figure comes from one run of `04-src/01-analyze_freight.py` on the local raw file. Aggregate tables are in `03-data/02-processed/`; the line-level classes, the constancy counts and the Yes-line rates that SQLite can express are in `05-sql/01-kpi_freight.sql`; and the charts are in `02-visualizations/`. The raw CSV stays git-ignored.

## How I would say this in an interview

The question is what freight cost, per kilogram and against the value of the goods, and whether mode, country or vendor is where the expensive shipments sit. The raw field, however, is neither a number on every line nor the same string on every line of a delivery note; the scorecard applies one accepted rule to that problem, and it states what the rule left out.

There are **10,324 lines** and **7,030 distinct `ASN/DN #`**. Freight is not the same string on **1,299** of those shipments, and weight is not the same string on **1,322**. That raw-string gate failed, and the failure remains on record. The disagreement, however, is not two bills: **0** shipments carry two different numeric freight strings, and **0** carry two different numeric weights. All **2,445** See pointers name their own `ASN/DN #` and cite the one line marked `First Line Designation` Yes, and every shipment has exactly one Yes line. On **2026-09-29** I accepted that Yes line as the shipment's freight string and weight string. A number is never averaged with a pointer, and text is never turned into zero.

The priced set comprises the **6,198** shipments whose Yes-line freight is a plain decimal. **593** say freight is included in the commodity cost and **239** say invoiced separately, while **0** Yes lines are See pointers; those 832 stay out, and they stay counted. The weighed set is the priced set restricted to a Yes-line weight that parses and exceeds zero: **6,174** shipments. The other **24** priced shipments are **23** whose weight reads captured separately, plus **ASN-22365** (`ID` **23750**), whose weight is **0** against a freight of 1,002.35 USD; a zero is not a denominator.

On those 6,174 shipments, median freight per kilogram is about **7.26** USD, and the mean beside it is about **38.93**. The mean is the tail, not the typical shipment: the 95th percentile is about **67.65**, the maximum about **31,088** (`DN-1683`, air charter, 4 kg, freight 124,350.82 USD), and the mean of the **5,865** shipments at or below the 95th percentile is about **10.19**. Freight divided by the sum of line item value, where freight is numeric and the sum positive, covers **6,186** shipments, with a median of about **0.088** and a mean of about **23.8**. Fifteen shipments have a value sum that is not positive, and the **12** of them that are priced form the drop from the ratio. The mean of the ratio, moreover, is driven by a value of **0.01** on `ASN-29746` (freight 1,344.94 USD, ratio 134,494), not by a typical share of cargo value, and **429** of the 6,186 ratios exceed 1.

Air is the most common mode (**4,541** shipments, **4,096** weighed) and carries the high median, about **10.02**, against ocean at about **1.68** and truck at about **2.50**. Air charter's median, about **4.32**, sits above ocean and truck, while its mean, about **162.33**, belongs to that 4 kg charter. Inside a stated band of **500 kg to 5,000 kg** inclusive, air still has the high median (about **7.09**, on **1,971** shipments), against air charter at about **6.43**, truck at about **3.28** and ocean at about **2.25**. Botswana, Sudan, South Sudan, Orasure, Roche, Bio-Rad and Aspen are not called expensive: their uncontrolled medians lead the ranking, yet their weighed count inside air and that weight band is under 20, and Sudan's is 0. Orgenics is the vendor whose high median survives both controls, with **390** weighed air shipments in the band at a median of about **15.12**, against the reference median of about **7.09**. Manufacturing site is still not on the scorecard, since **880** of the 7,030 notes mix sites, and insurance is not in the rate. Delivered-to-client dates run from **2006-05-02** to **2015-09-14**, so the dollars are historical.

## What was checked

The plan's nine checks follow. Check 3 failed on the raw strings; that failure forms the gate section, and it is not deleted. The rate cuts were computed after it, under the Yes-line rule.

1. Row and column count, and a Latin-1 read.
2. Distinct `ASN/DN #` against rows.
3. Whether `Freight Cost (USD)` and `Weight (Kilograms)` are constant inside one `ASN/DN #`; this is the gate.
4. Freight strings classified as numeric, included in price, invoiced separately, see another note or anything else, and the same for weight, at line grain.
5. Nulls, and blank `Shipment Mode`.
6. Distinct `Shipment Mode` and `Vendor INCO Term` with line counts.
7. The cardinality of `Vendor`, `Country` and `Manufacturing Site`.
8. The earliest and latest delivery dates, as context for the extract rather than a trend.
9. Whether line item value is a positive number on the shipments kept.

## 1. Shape and encoding

| Check | Result |
|---|---|
| File | `03-data/01-raw/SCMS_Delivery_History_Dataset.csv` |
| Encoding used | **latin-1** |
| UTF-8 | Raises `UnicodeDecodeError`. The file is not UTF-8. |
| Rows | **10,324** |
| Columns | **33** |

The plan expected 10,324 rows by 33 columns, and that is the file; the script refuses any other shape. Every column was read as text, because a numeric dtype would have turned `See ASN-10007 (ID#:23194)` into a null, and the classification would have become a silent drop (`16-shape_check.csv`).

## 2. ASN/DN # is not the row

| Check | Result |
|---|---|
| Rows | 10,324 |
| Distinct `ASN/DN #` | **7,030** |
| Distinct `ID` | **10,324** (0 duplicate IDs) |
| Shipments with one line | **5,580** |
| Shipments with more than one line | **1,450** |

The 5,580 one-line shipments and the 1,450 multi-line notes make 7,030 shipments; the one-line shipments account for 5,580 rows, and the other 4,744 rows sit on the 1,450 multi-line notes.

| Lines on the shipment | Shipments | Line rows |
|---:|---:|---:|
| 1 | 5,580 | 5,580 |
| 2 | 819 | 1,638 |
| 3 | 312 | 936 |
| 4 | 120 | 480 |
| 5 | 67 | 335 |
| 6 | 41 | 246 |
| 7 | 15 | 105 |
| 8 | 14 | 112 |
| 9 | 6 | 54 |
| 10 | 10 | 100 |
| 11 | 4 | 44 |
| 12 | 2 | 24 |
| 13 | 7 | 91 |
| 14 | 9 | 126 |
| 15 | 9 | 135 |
| 16 | 6 | 96 |
| 17 | 5 | 85 |
| 19 | 1 | 19 |
| 26 | 1 | 26 |
| 38 | 1 | 38 |
| 54 | 1 | 54 |

The shipment column sums to 7,030 and the line-row column to 10,324 (`17-grain_check.csv`, `18-lines_per_asn.csv`).

A one-line shipment is constant by definition. The gate in the next section therefore concerns the 1,450 notes that have something to disagree about, and whether that disagreement is large enough to refuse a rollup for the whole file. It is.

## 3. Constancy gate

**The gate did not pass.**

A shipment is constant on a column when every line on that `ASN/DN #` carries the same string, a null counting as its own value. Freight and weight form the money gate; the other columns are those a rollup would also have had to copy, and they appear here so that no later stage takes them for granted.

| Column | Shipments | Not constant | Constant | Money gate |
|---|---:|---:|---:|---|
| Freight Cost (USD) | 7,030 | **1,299** | 5,731 | Yes |
| Weight (Kilograms) | 7,030 | **1,322** | 5,708 | Yes |
| Shipment Mode | 7,030 | **0** | 7,030 | No |
| Vendor | 7,030 | **0** | 7,030 | No |
| Country | 7,030 | **0** | 7,030 | No |
| Vendor INCO Term | 7,030 | **0** | 7,030 | No |
| Manufacturing Site | 7,030 | **880** | 6,150 | No |
| First Line Designation | 7,030 | **1,450** | 5,580 | No |
| Managed By | 7,030 | **0** | 7,030 | No |
| Fulfill Via | 7,030 | **0** | 7,030 | No |
| Product Group | 7,030 | **0** | 7,030 | No |

Each pair of counts adds up to 7,030. The 1,450 shipments on which `First Line Designation` is not constant are precisely the 1,450 multi-line shipments (`19-constancy_by_column.csv`).

Mode, vendor, country and INCO term need no tie-break. Each carries one value per note on all 7,030, including notes whose mode is blank, since a blank is never mixed with a named mode inside the same `ASN/DN #`. Manufacturing site, on the other hand, is mixed on 880 shipments, while product group is not mixed at all.

`20-shipment_rollup_status.csv` holds the decision row.

| Field | Value |
|---|---|
| gate_passed | **0** |
| shipments | 7,030 |
| shipments, freight not constant | 1,299 |
| shipments, weight not constant | 1,322 |
| shipments with two distinct numeric freight strings | **0** |
| shipments with two distinct numeric weight strings | **0** |
| median freight per kg | blank on this row |
| mean freight per kg | blank on this row |
| weighed shipments | blank on this row |
| accepted_rule | yes_line |
| accepted_rule_date | 2026-09-29 |

The reason stored on that row reads: raw-string gate failed; freight or weight is not the same string on every line of the ASN/DN. The blank rate cells are deliberate. This file is the gate, and placing the Yes-line median here would make a failed gate look as though it had produced the rate.

### What the disagreement looks like

The pattern table counts shipments by the set of freight labels and the set of weight labels on each note. It picks no dollar, and it covers every shipment.

| Freight pattern | Weight pattern | Shipments | Line rows |
|---|---|---:|---:|
| constant_numeric | constant_numeric | 4,942 | 4,942 |
| mixed_numeric_and_see | mixed_numeric_and_see | 1,233 | 3,551 |
| constant_included_in_price | constant_captured_separately | 397 | 1,217 |
| constant_invoiced_separately | constant_captured_separately | 181 | 181 |
| constant_included_in_price | constant_numeric | 173 | 173 |
| mixed_invoiced_and_see | mixed_captured_and_see | 57 | 161 |
| constant_included_in_price | mixed_captured_and_numeric | 23 | 52 |
| constant_numeric | constant_captured_separately | 15 | 15 |
| mixed_numeric_and_see | mixed_captured_and_see | 8 | 30 |
| mixed_invoiced_and_see | mixed_numeric_and_see | 1 | 2 |

The shipments add up to 7,030 and the line rows to 10,324. The column `shipments_with_two_numeric_freights` is 0 on every row of `21-text_pattern_by_shipment.csv`, and the same holds for weight.

The freight patterns, rolled up from that table, are still text, not a rate.

| Freight text on the shipment | Shipments | Line rows |
|---|---:|---:|
| Constant numeric | 4,942 + 15 = **4,957** | 4,957 |
| Constant `Freight Included in Commodity Cost` | 397 + 173 + 23 = **593** | 1,217 + 173 + 52 = **1,442** |
| Constant `Invoiced Separately` | **181** | 181 |
| Mixed: a number and a See pointer | 1,233 + 8 = **1,241** | 3,551 + 30 = **3,581** |
| Mixed: `Invoiced Separately` and a See pointer | 57 + 1 = **58** | 161 + 2 = **163** |

They add up to 7,030. The 1,299 non-constant freight shipments are 1,241 plus 58, and the 5,731 constant ones are 4,957 plus 593 plus 181, matching the constancy table. Every constant-numeric freight shipment is a single line, and so is every constant-invoiced shipment. The included-in-price phrase is never mixed with a See pointer: all 1,442 included lines sit on the 593 shipments where that phrase is the only freight string.

The weight patterns come from the same table.

| Weight text on the shipment | Shipments | Line rows |
|---|---:|---:|
| Constant numeric | 4,942 + 173 = **5,115** | 4,942 + 173 = 5,115 |
| Constant `Weight Captured Separately` | 397 + 181 + 15 = **593** | 1,217 + 181 + 15 = 1,413 |
| Mixed: a number and a See pointer | 1,233 + 1 = **1,234** | 3,551 + 2 = 3,553 |
| Mixed: captured separately and a See pointer | 57 + 8 = **65** | 161 + 30 = 191 |
| Mixed: captured separately and a number | **23** | 52 |

They add up to 7,030, and the 1,322 non-constant weight shipments are 1,234, 65 and 23. The 23 are the case the freight gate would have missed on its own: freight is the constant phrase `Freight Included in Commodity Cost`, while weight is not constant.

![Freight strings agree on most notes and disagree on 1,299](../02-visualizations/02-freight_text_patterns_by_shipment.png)

The chart draws constant freight strings in blue and the 1,299 shipments whose freight strings disagree in red. It shows shipment counts of text, not a freight rate.

### Four shipments, so that the strings are visible

The smallest shipment in each mixed pattern is shown below, which is not a sample of dollars (`22-disagreement_examples.csv`).

Numeric freight on the Yes line and a See pointer on the other line: `ASN-10007`, Air, two lines.

| ID | First line | Freight Cost (USD) | Weight (Kilograms) | Line item value |
|---|---|---|---|---:|
| 23194 | Yes | 1082.89 | 43 | 1120 |
| 69881 | No | See ASN-10007 (ID#:23194) | See ASN-10007 (ID#:23194) | 2850 |

`Invoiced Separately` on the Yes line and a See pointer on the other line: `ASN-2513`, Air, two lines.

| ID | First line | Freight Cost (USD) | Weight (Kilograms) | Line item value |
|---|---|---|---|---:|
| 3360 | Yes | Invoiced Separately | Weight Captured Separately | 75 |
| 9939 | No | See ASN-2513 (ID#:3360) | See ASN-2513 (ID#:3360) | 140 |

Freight constant, weight not: `ASN-130`, Air, two lines. Both lines say the freight is included in the commodity cost, yet the weights disagree.

| ID | First line | Freight Cost (USD) | Weight (Kilograms) | Line item value |
|---|---|---|---|---:|
| 44 | Yes | Freight Included in Commodity Cost | 328 | 4374 |
| 7968 | No | Freight Included in Commodity Cost | Weight Captured Separately | 64,461.24 |

Numeric freight, weight captured separately, and a See pointer: `ASN-21679`, Air, two lines.

| ID | First line | Freight Cost (USD) | Weight (Kilograms) | Line item value |
|---|---|---|---|---:|
| 13900 | Yes | 1090.87 | Weight Captured Separately | 8658 |
| 71241 | No | See ASN-21679 (ID#:13900) | See ASN-21679 (ID#:13900) | 250 |

Averaging 1,082.89 with the text `See ASN-10007 (ID#:23194)` is not a defined operation, and replacing the text with zero would declare that line free. Neither was done.

### Where the non-pointer text sits

`First Line Designation` Yes appears on exactly one line of every shipment, 7,030 of 7,030 (`24-first_line_designation.csv`). The See check comes from `23-see_pointer_check.csv`.

| Check | Lines |
|---|---:|
| Freight lines in the see class | 2,445 |
| Of those, weight string identical to the freight string | 2,445 |
| Pointer names this row's own `ASN/DN #` | 2,445 |
| Cited `ID` exists in the file | 2,445 |
| Cited `ID` is the Yes line on that same `ASN/DN #` | 2,445 |
| See lines that are themselves the Yes line | **0** |

The next table gives the class of the text on that Yes line, one shipment per row. It describes where the text lives; it is neither the priced set nor the weighed set, and it divides no kilogram.

| Yes-line freight text | Yes-line weight text | Shipments |
|---|---|---:|
| numeric | numeric | 6,175 |
| included_in_price | captured_separately | 397 |
| invoiced_separately | captured_separately | 238 |
| included_in_price | numeric | 196 |
| numeric | captured_separately | 23 |
| invoiced_separately | numeric | 1 |

The rows add up to 7,030 (`25-yes_line_text_class.csv`). The 6,175 numeric-and-numeric shipments include `ASN-22365`, whose weight is 0, so the weighed set is 6,174; that drop is counted in the scorecard.

The table reconciles to the line classes. The file holds 6,198 numeric freight lines, and the numeric Yes lines number 6,175 plus 23, also 6,198, so every numeric freight string sits on a Yes line. Included Yes lines total 593, matching the constant-included shipments, which hold all 1,442 included lines; invoiced Yes lines total 239, every invoiced line in the file.

On the mixed freight shipments the arithmetic states the same fact. The mixed numeric-and-see pattern covers 1,241 shipments and 3,581 lines: one numeric line per shipment and 2,340 See pointers. The mixed invoiced-and-see pattern covers 58 shipments and 163 lines: one invoiced line per shipment and 105 See pointers. Together, 2,340 and 105 make 2,445, every See line in the file.

That is the rule I accepted on 2026-09-29, and the scorecard below uses it. The freight string and the weight string come from the Yes line, given that the other lines either repeat a non-numeric phrase or point at that line's `ID` on the same note, and given that no note contains two different numeric freight strings or two different numeric weights. Accepting the Yes line does not change `gate_passed` from 0; the gate section above remains the record that the raw strings failed.

## 4. Freight and weight classes, line grain

A plain decimal matches `^[0-9]+(\.[0-9]+)?$`; no commas, scientific notation or leading sign appeared. Text that fails that test stays text: neither Python's `float` nor SQLite's `CAST` is applied to a See pointer, because the cast would return 0.

There is no `other` bucket and no blank freight or weight cell, and the script exits if either appears. The four freight labels and three weight labels below cover the whole file.

Freight, on every line, over a denominator of 10,324:

| Class | What the cell says | Lines | Share of 10,324 |
|---|---|---:|---:|
| numeric | a plain decimal | 6,198 | 60.0% |
| see_another_note | `See ASN-… (ID#:…)` or `See DN-… (ID#:…)` | 2,445 | 23.7% |
| included_in_price | `Freight Included in Commodity Cost` | 1,442 | 14.0% |
| invoiced_separately | `Invoiced Separately` | 239 | 2.3% |

The counts add up to 10,324, and the shares are those counts over 10,324 (`26-freight_class_counts.csv`). The chart below counts lines, and its title states that it is not a cost rate.

![Freight text class on every line, not a cost rate](../02-visualizations/03-freight_class_by_line.png)

Weight, on every line, over the same denominator:

| Class | What the cell says | Lines | Share of 10,324 |
|---|---|---:|---:|
| numeric | a plain decimal | 6,372 | 61.7% |
| see_another_note | the same See pointer as the freight cell on that row | 2,445 | 23.7% |
| captured_separately | `Weight Captured Separately` | 1,507 | 14.6% |

The counts add up to 10,324 (`27-weight_class_counts.csv`). The 2,445 weight pointers are the same strings as the 2,445 freight pointers, not a second population.

### Line class inside mode and INCO term

These are line counts, so a multi-line note contributes one row per line; the included-in-price phrase repeats on every line of those notes, and a See line is not a second freight bill. A share in this section is therefore neither a shipment share nor a rate.

Freight class by `Shipment Mode`, where blank mode is a null rather than a mode name, and each row totals its mode's lines:

| Shipment Mode | Included | Invoiced | Numeric | See | Lines |
|---|---:|---:|---:|---:|---:|
| (blank) | 49 | 0 | 211 | 100 | 360 |
| Air | 334 | 190 | 4,115 | 1,474 | 6,113 |
| Air Charter | 71 | 2 | 424 | 153 | 650 |
| Ocean | 30 | 15 | 282 | 44 | 371 |
| Truck | 958 | 32 | 1,166 | 674 | 2,830 |
| All lines | 1,442 | 239 | 6,198 | 2,445 | 10,324 |

Each row adds up to its mode's line count (`28-freight_class_by_mode.csv`).

Freight class by `Vendor INCO Term`, at the same grain and with the same warning:

| Vendor INCO Term | Included | Invoiced | Numeric | See | Lines |
|---|---:|---:|---:|---:|---:|
| CIF | 1 | 0 | 2 | 0 | 3 |
| CIP | 97 | 0 | 163 | 15 | 275 |
| DAP | 4 | 0 | 3 | 2 | 9 |
| DDP | 1,123 | 0 | 303 | 17 | 1,443 |
| DDU | 12 | 0 | 3 | 0 | 15 |
| EXW | 16 | 138 | 2,167 | 457 | 2,778 |
| FCA | 3 | 25 | 352 | 17 | 397 |
| N/A - From RDC | 186 | 76 | 3,205 | 1,937 | 5,404 |
| All lines | 1,442 | 239 | 6,198 | 2,445 | 10,324 |

The DDP lines add up to 1,443, the EXW lines to 2,778 and the RDC lines to 5,404 (`29-freight_class_by_inco.csv`).

On this line grain, the most common freight string on DDP lines is `Freight Included in Commodity Cost` (1,123 of 1,443), whereas the most common on EXW lines is a plain decimal (2,167 of 2,778). That is the plan's INCO hypothesis expressed as a description of the text: a term can hide the freight inside the product price, and since that phrase was not coded as zero, those lines do not register as a cheap rate. It is not, however, a finding that DDP shipments are expensive or cheap.

### Edges of the numeric strings

This is neither a mean nor a per-kilogram rate; it is counted so that a zero denominator is not discovered later (`37-numeric_range_notes.csv`).

| Column | Numeric lines | Min | Max | Negative | Zero | Positive |
|---|---:|---:|---:|---:|---:|---:|
| Freight Cost (USD) | 6,198 | 0.75 | 289,653.2 | 0 | 0 | 6,198 |
| Weight (Kilograms) | 6,372 | 0 | 857354 | 0 | **1** | 6,371 |

The one zero weight is a genuine numeric zero, not a parse failure (`38-zero_weight_lines.csv`).

| ID | ASN/DN # | First line | Mode | Weight | Freight | Line item value |
|---|---|---|---|---:|---:|---:|
| 23750 | ASN-22365 | Yes | Air | 0 | 1002.35 | 96 |

It is a single line, so its strings are constant, yet it would still be illegal in a per-kilogram denominator; the weighed set drops it deliberately and counts the drop.

## 5. Nulls and blank shipment mode

Three columns contain any null, and freight and weight are not among them. On this file, a blank string and a null yield the same count, over a denominator of 10,324.

| Column | Nulls | Blank or null | Share of 10,324 |
|---|---:|---:|---:|
| Dosage | 1,736 | 1,736 | 16.8% |
| Shipment Mode | **360** | **360** | 3.5% |
| Line Item Insurance (USD) | 287 | 287 | 2.8% |

The other 30 columns have no null and no blank string (`30-null_counts.csv`). Dosage is not an input to this question, and insurance is not the headline metric; the 287 null insurance values were neither filled with zero nor added to freight.

Blank `Shipment Mode` covers 360 of 10,324 lines: 211 numeric freight, 100 See pointers and 49 included in price. They are not a mode.

## 6. Shipment mode and INCO term, line counts

These tables count lines, not shipments, over a denominator of 10,324.

| Shipment Mode | Lines | Share of 10,324 |
|---|---:|---:|
| Air | 6,113 | 59.2% |
| Truck | 2,830 | 27.4% |
| Air Charter | 650 | 6.3% |
| Ocean | 371 | 3.6% |
| (blank) | 360 | 3.5% |

Four named modes plus blank make 10,324 (`33-mode_line_counts.csv`).

| Vendor INCO Term | Lines | Share of 10,324 |
|---|---:|---:|
| N/A - From RDC | 5,404 | 52.3% |
| EXW | 2,778 | 26.9% |
| DDP | 1,443 | 14.0% |
| FCA | 397 | 3.8% |
| CIP | 275 | 2.7% |
| DDU | 15 | 0.1% |
| DAP | 9 | 0.1% |
| CIF | 3 | 0.0% |

Eight terms make 10,324 (`34-inco_line_counts.csv`).

These line counts rank nothing by cost. Air having the most lines does not, by itself, make air the expensive mode; the shipment-level comparison comes in the scorecard section, on the weighed set.

## 7. Cardinality

The counts are distinct non-null labels, a null not being a level (`31-cardinality.csv`).

| Column | Distinct non-null | Nulls |
|---|---:|---:|
| Vendor | **73** | 0 |
| Country | **43** | 0 |
| Manufacturing Site | **88** | 0 |
| Shipment Mode | 4 | 360 |
| Vendor INCO Term | 8 | 0 |
| Product Group | 5 | 0 |
| Sub Classification | 6 | 0 |
| Managed By | 4 | 0 |
| Fulfill Via | 2 | 0 |
| First Line Designation | 2 | 0 |

73 vendors, 43 countries and 88 manufacturing sites: that is the cardinality a one-hot encoding would have to carry. Whitespace does not split a vendor into two (`32-whitespace_labels.csv`).

| Column | Rows with an internal double space | Distinct raw | Distinct if internal whitespace is collapsed |
|---|---:|---:|---:|
| Vendor | 70 | 73 | 73 |
| Manufacturing Site | 23 | 88 | 88 |
| Country | 0 | 43 | 43 |
| Shipment Mode | 0 | 4 | 4 |

Collapsing internal whitespace leaves the counts unchanged, and the cardinality above uses the raw string.

Manufacturing site is the column that is not constant. The number of distinct sites sharing one note comes from `39-manufacturing_site_mix.csv`.

| Distinct sites on the shipment | Shipments |
|---:|---:|
| 1 | 6,150 |
| 2 | 580 |
| 3 | 194 |
| 4 | 60 |
| 5 | 23 |
| 6 | 11 |
| 7 | 3 |
| 8 | 2 |
| 9 | 4 |
| 10 | 1 |
| 11 | 2 |

The rows add up to 7,030, and the 880 shipments with more than one site match the constancy count. No rule was chosen for which site would represent the note.

## 8. Delivery dates

The three delivery columns all use `dd-Mon-yy` (`2-Jun-06`), and the script parses them with that format alone rather than letting a parser guess. There were no unparseable values.

`%y` maps 00 to 68 onto 2000 to 2068 and 69 to 99 onto 1969 to 1999, so a year outside 2000 to 2068 would mean the pivot had placed a date in the wrong century. That count is 0 on all three columns.

| Column | Rows | Parsed | Unparseable | Min | Max | Years outside 2000 to 2068 |
|---|---:|---:|---:|---|---|---:|
| Scheduled Delivery Date | 10,324 | 10,324 | **0** | 2006-05-02 | 2015-12-31 | 0 |
| Delivered to Client Date | 10,324 | 10,324 | **0** | 2006-05-02 | 2015-09-14 | 0 |
| Delivery Recorded Date | 10,324 | 10,324 | **0** | 2006-05-02 | 2015-09-14 | 0 |

Delivered-to-client dates run from 2 May 2006 to 14 September 2015, and scheduled delivery dates run to 31 December 2015 (`35-date_window.csv`). That is the window of the extract, neither a trend nor a lead time result. The extract is historical, and a rate from these years is not a current market rate.

`PQ First Sent to Client Date` and `PO Sent to Vendor Date` do not define the window, since they mix slash dates with sentinel labels. The slash dates were counted but not parsed into an earliest and a latest date, and the sentinels were not dropped.

| Column | Slash-shaped strings (not parsed) | Not a slash date |
|---|---:|---:|
| PQ First Sent to Client Date | 7,643 | 2,681 |
| PO Sent to Vendor Date | 4,592 | 5,732 |

Each column adds up to 10,324. The non-slash labels come from `36-non_delivery_date_labels.csv`.

| Column | Label | Lines |
|---|---|---:|
| PQ First Sent to Client Date | Pre-PQ Process | 2,476 |
| PQ First Sent to Client Date | Date Not Captured | 205 |
| PO Sent to Vendor Date | N/A - From RDC | 5,404 |
| PO Sent to Vendor Date | Date Not Captured | 328 |

## 9. Line item value

At line grain, every `Line Item Value` is a plain decimal (`40-line_item_value_check.csv`).

| Check | Result |
|---|---:|
| Lines | 10,324 |
| Plain numbers | 10,324 |
| Positive | 10,307 |
| Zero (the string `0`) | **17** |
| Negative | **0** |
| Shipments kept for freight-to-value | **6,186** |
| Rule those 6,186 were kept under | yes_line |

The kept count reflects the Yes-line rule, that is, numeric freight on the Yes line and a positive sum of line item value. The sum covers every line on the note, and freight is not summed to build it. Of 7,030 shipments, **15** have a value sum at or below zero and **7,015** a positive one. Of the 15, **12** are priced, and those 12 are the drop from freight-to-value, which leaves **6,186**; all 12 also sit in the weighed set, while the other 3 were already out because their Yes-line freight is not a number. A non-positive sum is counted; it is never used as a denominator.

## The accepted rule

I accepted the Yes-line rule on 2026-09-29. The gate story above stands, and `gate_passed` is still 0; the rates in this section are the rule applied after the gate, and the script writes both.

One shipment stands for each `ASN/DN #`. The freight string and the weight string come from the single `First Line Designation` Yes line. Mode, vendor, country and INCO term are copied, given that each is already constant on all 7,030 notes. Manufacturing site is not copied, since it varies on 880 notes and the rule picks no site; there is accordingly no site column on `02-shipment_rollup.csv` and no `kpi_by_site` file.

Line item value is summed across the lines of the note; freight is not. A See line is neither a second freight bill nor a zero, and neither `Freight Included in Commodity Cost` nor `Invoiced Separately` is a zero either.

`04-src/01-analyze_freight.py` keeps the raw-string gate, writes it to `20-shipment_rollup_status.csv` and then builds the rollup. If a shipment ever carries two different numeric freight strings, two different numeric weights or anything other than exactly one Yes line, the script stops. Those are the facts on which the rule was accepted, and a rate computed after they ceased to hold would amount to a silent change of rule.

## Shipment rollup

`02-shipment_rollup.csv` holds one row per `ASN/DN #`, 7,030 rows. The exclusion reason explains why a shipment sits outside the weighed set, and `kept` means it is in the weighed set.

| exclusion_reason | Shipments | What it means |
|---|---:|---|
| kept | 6,174 | Yes-line freight parses, Yes-line weight parses, weight > 0 |
| included_in_price | 593 | Yes line says `Freight Included in Commodity Cost`. Not zero. |
| invoiced_separately | 239 | Yes line says `Invoiced Separately`. The bill is not in this extract. Not zero. |
| see_another_note | **0** | No Yes line is a See pointer. Counted so the bucket is not a silent skip. |
| weight_not_numeric | 23 | Freight parses. Weight says `Weight Captured Separately`. |
| weight_not_positive | 1 | `ASN-22365`, `ID` 23750, Air, weight 0, freight 1002.35 |

The rows add up to 7,030. The priced set, where freight parses, is 6,174 plus 23 plus 1, that is, **6,198**; the text exclusions are 593 plus 239, that is, **832**; and together they make 7,030.

The 23 weight-text shipments and the one zero-weight shipment sit in the priced dollar total but outside freight per kilogram. Their freight sums to **131,091.49** USD, which is exactly the priced total (68,817,849.41) minus the weighed total (68,686,757.92): the same dollars, not a second population.

## Headline rates

There are two denominators; they are not the same set, and neither is 7,030.

**Freight per kilogram** is Yes-line freight divided by Yes-line weight, on the weighed set alone, 6,174 shipments.

| | Value |
|---|---:|
| Median | **7.26** |
| Mean | **38.93** |
| p95 | 67.65 |
| Maximum | 31,087.71 |
| Shipments at or below p95 | 5,865 |
| Mean of those 5,865 | 10.19 |

The 5,865 shipments at or below the 95th percentile and the 309 above it make 6,174, and those 309 are why the mean is about 38.93 while the median is about 7.26. The maximum is `DN-1683`, an air charter from vendor `SCMS from RDC` weighing 4 kg, with freight of 124,350.82 USD and a rate of about 31,088 per kilogram. One light charter is not the typical shipment. The median is the headline, and the mean sits beside it so that the tail remains visible (`03-kpi_overall.csv`).

**Freight over the sum of line item value** requires numeric Yes-line freight and a positive value sum, but no weight, and covers 6,186 shipments.

| | Value |
|---|---:|
| Median | **0.09** |
| Mean | **23.80** |
| p95 | 1.38 |
| Maximum | 134,494.0 |
| Shipments at or below p95 | 5,876 |
| Mean of those 5,876 | 0.16 |

The median says that freight is about 8.8% of the goods on the typical priced shipment; the mean says nothing of the kind. `ASN-29746` is Air, with freight of 1,344.94 USD, a value sum of 0.01, a weight of 60 kg and a ratio of 134,494. The value sum parsed and was kept, because the rule drops only a non-positive sum, and 0.01 is positive. **429** of the 6,186 ratios exceed 1. The mean of freight-to-value reflects that thin denominator, just as the mean of freight per kilogram reflects the 4 kg charter; the median is the figure to quote.

Total numeric freight on the priced set, with the Yes line counted once per shipment, is **68,817,849.41** USD, and the weighed subset of that total is **68,686,757.92** USD. A large total is not a high rate, which is why the cuts below place the count beside the median.

## By mode

The population is all 7,030 shipments, with the rate computed on the weighed subset. Blank mode is a null, labeled `(blank)`, not a fifth mode anyone chose; it stays in the table because 211 weighed shipments would otherwise vanish (`04-kpi_by_mode.csv`). Rows are sorted with rank-eligible rows first, by median freight per kilogram, and every mode here has at least 20 weighed shipments, so nothing in this cut is suppressed.

| Shipment mode | Shipments | Weighed n | Median freight per kg | Mean freight per kg | Median freight-to-value | Total numeric freight | Included | Invoiced | Weight not numeric | Weight not positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Air | 4,541 | 4,096 | 10.02 | 33.52 | 0.11 | 43,038,623.5 | 236 | 190 | 18 | 1 |
| (blank) | 226 | 211 | 4.65 | 55.84 | 0.05 | 1,396,700.41 | 15 | 0 | 0 | 0 |
| Air Charter | 494 | 423 | 4.32 | 162.33 | 0.06 | 8,926,108.48 | 68 | 2 | 1 | 0 |
| Truck | 1,442 | 1,162 | 2.50 | 14.44 | 0.04 | 11,865,688.23 | 244 | 32 | 4 | 0 |
| Ocean | 327 | 282 | 1.68 | 20.66 | 0.03 | 3,590,728.79 | 30 | 15 | 0 | 0 |

The shipments add up to 7,030 and the weighed shipments to 6,174; the included shipments make 593, the invoiced 239 and the weight-text 23, and the single non-positive weight is `ASN-22365`, on Air.

Air's median is the high one. Air charter's median sits above truck and ocean and far below its own mean, and ocean has the low median. Blank sits between air and air charter on the median, and it is not interpreted as a mode.

The chart below shows median freight per kilogram by shipment mode, on the weighed set alone, with a title naming the weighed set and the Yes-line rule. The bar labels give the medians, rounded for the axis, and the weighed counts; blank appears so that the weighed set is complete.

![Median freight per kilogram by shipment mode, weighed set](../02-visualizations/04-freight_per_kg_by_mode.png)

The freight-to-value count is not the weighed count. Air's freight-to-value count is 4,104: the 4,096 weighed shipments, minus 11 weighed air shipments with a non-positive value sum, plus the 18 weight-text shipments and the 1 zero-weight shipment, all of which have numeric freight and a positive value sum. The twelfth non-positive priced shipment is on Truck.

## Quantiles

`15-kpi_freight_per_kg_quantiles.csv` gives freight per kilogram on the weighed set, where the 50th percentile is the median, and the script checks that the two match.

| Slice | n | Mean | p10 | p25 | p50 | p75 | p90 | p95 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Weighed set | 6,174 | 38.93 | 1.21 | 3.05 | 7.26 | 14.92 | 31.50 | 67.65 | 31,087.71 |
| Air | 4,096 | 33.52 | 2.51 | 5.39 | 10.02 | 17.88 | 38.43 | 75.14 | 19,480.97 |
| (blank) | 211 | 55.84 | 2.88 | 3.54 | 4.65 | 7.70 | 15.87 | 32.11 | 9789.07 |
| Air Charter | 423 | 162.33 | 1.27 | 2.06 | 4.32 | 14.75 | 75.65 | 199.22 | 31,087.71 |
| Ocean | 282 | 20.66 | 0.82 | 1.14 | 1.68 | 2.87 | 8.62 | 16.36 | 1951.90 |
| Truck | 1,162 | 14.44 | 0.66 | 1.08 | 2.50 | 5.67 | 11.63 | 20.76 | 5220.79 |
| Weight 500 to 5,000 kg | 2,856 | 7.31 | 1.53 | 3.09 | 5.71 | 9.84 | 15.20 | 18.55 | 86.12 |

Air charter is the lesson of mean against median within a single mode. Half of its 423 shipments sit at or below about 4.32 USD per kilogram, yet its 95th percentile is about 199.22, and its maximum is the 4 kg charter. Inside the 500 to 5,000 kg band, by contrast, the mean (about 7.31) and the median (about 5.71) are close, and the maximum is about 86.1 rather than 31,088. The gap therefore stems from the light tail and a few extreme bills, not from a second typical rate.

![The median is the typical shipment; the mean is the tail](../02-visualizations/06-median_vs_mean_by_mode.png)

The chart sets each named mode's median beside its mean, and air charter shows the widest gap, a median of about 4.32 against a mean of about 162.33.

Freight-to-value, on 6,186 priced shipments with a positive value sum, has the same shape: about 0.016 at the 10th percentile, 0.036 at the 25th, 0.088 at the median, 0.20 at the 75th, 0.66 at the 90th, 1.38 at the 95th, and a maximum of 134,494. The median is the figure; the mean is the right tail.

## By country, vendor and INCO term

The columns match the mode cut, on every shipment. The full files are `05-kpi_by_country.csv` (43 countries), `06-kpi_by_vendor.csv` (73 vendors) and `07-kpi_by_inco.csv` (8 terms). A row is **rank-eligible** when it has at least **20** weighed shipments; rows under that threshold stay in those files, marked `rank_eligible` 0, and are repeated in `01-kpi_small_n.csv` (172 rows), so that a sort by median is not mistaken for a ranking of a handful of shipments. The threshold is a count, not a p-value.

Among the uncontrolled cuts, **21** vendors and **24** countries are rank-eligible; the other 52 vendors and 19 countries sit in the small-n file. Three INCO terms fall under the threshold, DDU (2 weighed shipments), DAP (3) and CIF (2), so they are not ranked.

The rank-eligible INCO terms follow. A low median does not mean that a term is cheap, because a term that mostly reads included in price has already left the priced set.

| INCO term | Shipments | Priced | Weighed | Median freight per kg | Mean | Median freight-to-value | Total numeric freight | Included | Invoiced | Weight not numeric |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FCA | 380 | 352 | 352 | 11.62 | 24.60 | 0.23 | 2,039,273.45 | 3 | 25 | 0 |
| EXW | 2,320 | 2,167 | 2,163 | 11.38 | 32.01 | 0.11 | 28,248,651.19 | 15 | 138 | 3 |
| CIP | 252 | 163 | 163 | 5.55 | 14.64 | 0.06 | 1,170,620.66 | 89 | 0 | 0 |
| N/A - From RDC | 3,440 | 3,205 | 3,193 | 5.05 | 46.84 | 0.07 | 34,854,520.36 | 159 | 76 | 12 |
| DDP | 616 | 303 | 296 | 1.44 | 35.17 | 0.03 | 2,499,186.51 | 313 | 0 | 7 |

The shipments add up to 7,030, counting the three small terms. DDP's weighed median is the lowest of the eligible terms, yet **313** of its **616** shipments never entered the priced set, because their Yes line says the freight is in the commodity cost; that low median describes only the DDP shipments whose freight was a number. EXW runs the other way: 15 included and 138 invoiced separately out of 2,320, with a weighed median of about 11.38 on 2,163 shipments. The plan's point now holds at shipment grain, not merely at line grain: a term that hides freight is excluded, not coded as a low rate.

`SCMS from RDC` makes up the bulk of the weighed set, with 3,193 shipments at a median of about 5.05, below the overall median. The largest vendor is not the high rate.

## Mode control and the weight band

The most common mode by shipment count is **Air**, with 4,541 shipments, 4,096 of them weighed (`13-kpi_controls.csv`).

The size control is one stated band: **weight from 500 kg to 5,000 kg**, inclusive, on the weighed set. The edges are fixed in the script rather than re-estimated from a quantile on each run, and the reasoning behind them was measured on `02-shipment_rollup.csv`. The weighed-set weight median is about **1,055** kg, the 25th percentile about **210** and the 75th about **3,336**, while the maximum is **857,354** kg. Shipments at or under 100 kg number **1,026**, and their median freight per kilogram is about **30.43**, against 7.26 overall; that left tail rests on a small denominator. 500 kg starts above it while still containing the median weight, and 5,000 kg sits above the 75th percentile and well below the long right tail. Inside the band every named mode still has at least 20 weighed shipments, the condition the script checks before it uses the band as a control.

| Mode inside 500 to 5,000 kg | Weighed n | Median freight per kg | Mean |
|---|---:|---:|---:|
| Air | 1,971 | 7.09 | 8.42 |
| Air Charter | 172 | 6.43 | 9.01 |
| (blank) | 102 | 3.67 | 3.98 |
| Truck | 506 | 3.28 | 3.79 |
| Ocean | 105 | 2.25 | 3.78 |

The band holds **2,856** shipments (`12-kpi_by_mode_weight_band.csv`). Its population is already weighed, so the exclusion columns are 0. Air's median remains above air charter, truck and ocean, so holding weight inside this band does not reduce the mode gap to 'you only pay for kilograms'. The air mean and median are close here (about 8.42 and 7.09); the wild air mean of about 33.5 came from shipments outside this band.

The reference median for a vendor or a country is therefore the air median inside the band: about **7.09**, on **1,971** shipments.

Country and vendor medians inside all Air shipments are in `08-kpi_by_country_within_top_mode.csv` and `09-kpi_by_vendor_within_top_mode.csv`; the same medians inside Air and the weight band are in `10-kpi_by_country_within_top_mode_weight_band.csv` and `11-kpi_by_vendor_within_top_mode_weight_band.csv`; and `14-kpi_control_survival.csv` places the three medians on one row for every vendor and country with at least 20 weighed shipments on the whole file.

Before the weight band is applied, the twelve air vendors with at least 50 weighed air shipments rank as follows, with Orgenics at the top.

![Air vendors with at least 50 weighed air shipments](../02-visualizations/07-air_vendor_medians.png)

A high uncontrolled median **does not survive** unless at least 20 weighed shipments sit inside Air and the band. Once that count is met, 'above the reference' means the controlled median is higher than that of the typical air shipment of similar weight. It is still not a savings figure.

### Looks expensive only from mix

These names lead the uncontrolled ranking, yet none has 20 weighed shipments inside Air and the 500 to 5,000 kg band. The mode control does not rescue them, since they already ship by air; it is the weight control they fail, and they are not called expensive.

| | Uncontrolled weighed n | Uncontrolled median | Air weighed n | Air median | Air and band n |
|---|---:|---:|---:|---:|---:|
| Botswana | 62 | 38.94 | 58 | 47.96 | **7** |
| Sudan | 42 | 37.07 | 42 | 37.07 | **0** |
| Orasure Technologies Inc. | 44 | 31.13 | 44 | 31.13 | **1** |
| South Sudan | 59 | 20.86 | 58 | 21.36 | **10** |
| Hoffmann-La Roche ltd Basel | 21 | 18.28 | 21 | 18.28 | **1** |
| BIO-RAD LABORATORIES (FRANCE) | 25 | 17.25 | 25 | 17.25 | **11** |
| Namibia | 80 | 13.91 | 76 | 15.91 | **18** |
| ASPEN PHARMACARE | 29 | 10.99 | 29 | 10.99 | **1** |

Sudan has no weighed air shipment in the band at all, so there is no controlled median to quote. Namibia, at 18, falls under the threshold by design, because a median on 18 shipments is not a ranking.

### What stays above the reference

Six vendors have at least 20 weighed shipments inside Air and the band and a median above the reference, marked `above_reference_median` 1 in the survival file.

| Vendor | Uncontrolled n | Uncontrolled median | Air + band n | Air + band median |
|---|---:|---:|---:|---:|
| Orgenics, Ltd | 600 | 17.23 | 390 | **15.12** |
| Trinity Biotech, Plc | 267 | 15.04 | 87 | 10.51 |
| SHANGHAI KEHUA BIOENGINEERING CO.,LTD.  (KHB) | 70 | 12.11 | 39 | 10.05 |
| Standard Diagnostics, Inc. | 93 | 10.58 | 56 | 8.34 |
| CHEMBIO DIAGNOSTIC SYSTEMS, INC. | 103 | 9.38 | 50 | 7.66 |
| ABBVIE LOGISTICS (FORMERLY ABBOTT LOGISTICS BV) | 307 | 11.53 | 102 | 7.28 |

Orgenics is the vendor whose high median survives both controls: 390 shipments at a median of about 15.12 against a reference of about 7.09, with an uncontrolled median of about 17.23, so the level is not an artifact of a few light shipments. It is the one vendor I would call high on this scorecard. Trinity Biotech and Shanghai Kehua stay above the reference on 87 and 39 shipments, so they are not merely mix, although the controlled gap is smaller than the uncontrolled ranking suggests; their medians are reported without the same word. Standard Diagnostics, Chembio and Abbvie clear the reference by less; Abbvie's controlled median of about 7.28 against 7.09 does not make it an expensive vendor.

Twelve vendors clear the count threshold inside the control and sit **at or below** the reference, including `SCMS from RDC` (612 shipments, median about 5.66). Surviving the control is not the same as being high.

Ten countries have at least 20 weighed shipments inside Air and the band and a median above the reference, none of them the uncontrolled leader. Botswana, Sudan and South Sudan lead the uncontrolled list, and they appear in the mix table above.

| Country | Uncontrolled n | Uncontrolled median | Air + band n | Air + band median |
|---|---:|---:|---:|---:|
| Nigeria | 763 | 7.82 | 221 | 11.58 |
| Zimbabwe | 319 | 4.82 | 70 | 10.61 |
| Guyana | 155 | 16.56 | 22 | 10.27 |
| Congo, DRC | 104 | 15.96 | 28 | 9.97 |
| Kenya | 91 | 9.86 | 62 | 9.95 |
| Zambia | 516 | 4.00 | 131 | 9.60 |
| Haiti | 395 | 11.49 | 115 | 9.56 |
| Rwanda | 349 | 9.95 | 145 | 9.04 |
| Cameroon | 55 | 10.99 | 31 | 8.80 |
| Burundi | 56 | 13.83 | 21 | 7.68 |

Guyana and Congo, DRC are the two uncontrolled leaders that still clear the threshold and still sit above the reference. Their controlled medians (about 10.27 and 9.97) are lower than the uncontrolled ones (about 16.56 and 15.96), so part of that lead was lighter freight; what remains rests on counts of 22 and 28, just over the threshold, and neither country is called expensive on that margin. Nigeria has the highest eligible median inside the control (about 11.58, on 221 shipments), while its uncontrolled median, about 7.82, sat beside the overall median; mix hid a higher air mid-weight rate, yet that does not make Nigeria the expensive country, and it is not relabeled as one. Zimbabwe and Zambia move the other way, from uncontrolled medians of about 4.82 and 4.00 to controlled medians of about 10.61 and 9.60: mix made them look cheap.

No country is called expensive. The names that looked expensive on the uncontrolled median do not survive the weight band.

## Hypotheses from the plan

These were descriptive claims the plan allowed this stage to support or reject; they are neither causal nor a regression.

First, air and air charter would show a higher median freight per kilogram than ocean or truck. **Supported on the weighed set.** Air at about 10.02 (4,096 shipments) and air charter at about 4.32 (423) both sit above truck at about 2.50 (1,162) and ocean at about 1.68 (282), although air charter is not above air; the same order holds inside the 500 to 5,000 kg band, where air stands at about 7.09, air charter 6.43, truck 3.28 and ocean 2.25.

Second, weight and cargo value move the dollar bill, and mode still matters once weight is held roughly constant. **Supported as a description, inside one band.** The light tail, at or under 100 kg, has a median of about 30.43 per kilogram, while inside the band the mean and the median move together and the mode order does not collapse.

Third, `Vendor INCO Term` changes what freight is visible, and a term that often says included in the commodity cost is not a cheap term. **Supported at shipment grain.** On DDP, 313 of 616 shipments are included in price and out of the priced set, so the weighed median of about 1.44 describes the 296 DDP shipments with numeric freight, not a cheap DDP rate; on EXW, only 15 of 2,320 are included, with a weighed median of about 11.38 on 2,163.

Fourth, a vendor, site or country can look expensive only because of mix. **Supported for the names in the mix table**: Botswana, Sudan, South Sudan, Namibia, Orasure, Hoffmann-La Roche, BIO-RAD and Aspen. Site was not tested, since manufacturing site is not on the scorecard, and Orgenics does not fit the hypothesis, its high median persisting inside air and the weight band.

Fifth, a savings case on a mode shift. **Out of scope for this stage**; it requires someone to state which shipments could actually change mode.

## SQL

`05-sql/01-kpi_freight.sql` opens with the line-level classification and the raw-string gate, which explain why no rate on the raw string appears in the file; its second half implements the Yes-line rollup.

SQLite has no `MEDIAN()` aggregate, so the median in the file is the middle value, or the average of the two middle values, ordered by the rate, which is the rule pandas uses. `CAST` is applied only after the plain-decimal test, and to `Line Item Value`, which is a plain decimal on every row; it is never applied to a See pointer.

This run matched the SQL to the Python scorecard (`41-sql_check_match.csv`, `matched_python` 1) on the Yes-line rows and distinct `ASN/DN #` (7,030 each), the priced 6,198, the weighed 6,174, the freight-to-value 6,186, the 593 included, the 239 invoiced, the 0 See pointers on the Yes line, the 23 non-numeric weights, the 1 non-positive weight, the 15 non-positive value sums with 12 of them priced, the priced freight total, the weighed median and mean of freight per kilogram, the freight-to-value median and mean, and the weighed count, median and mean by shipment mode, blank included. The class counts, the gate and the line-level mode and INCO counts match as well.

The SQL does not compute the country and vendor rankings, the weight band, the quantiles other than the median, or the small-n file, all of which live in the Python scorecard. Nor does it compute the delivery date window, because SQLite's `date()` cannot parse `2-Jun-06`.

## What this stage still does not do

There is no regression, no savings scenario, no dashboard and no executive summary; Key Findings, Recommendation and Impact on the project README remain empty by design, as they belong to Execute.

Manufacturing site remains deliberately unresolved, since 880 of 7,030 shipments have more than one site and the scorecard picks none. Insurance is not in the headline, blank shipment mode is not a mode, and non-numeric freight is not a zero. The weight band is one stated control, not every possible way to hold size constant.

## Before Construct

The rollup rule is no longer the open question. What remains open are the questions Construct must answer without quietly changing the denominator.

The outcome of a regression, if one is fit, is freight per kilogram on the weighed set of 6,174, neither the raw dollar bill nor a mean filled in with zeros for the 593 included and 239 invoiced shipments. Those 832 shipments, the 23 captured-separately weights and `ASN-22365` stay out of that outcome and stay counted; they are not a residual to impute. Freight-to-value, if used as a second description, keeps the 6,186 and does not divide by the 12 non-positive priced sums, and its median, not its mean, is the target. Manufacturing site needs its own rule before it can become a feature, whereas mode, vendor, country and INCO term do not; the cardinality is still 73 vendors, 43 countries and 88 sites, and the threshold of 20 weighed shipments is a scorecard rule, not yet a pooling rule for a model. Orgenics is the vendor whose high median survived air and the 500 to 5,000 kg band; that is a description, and a coefficient is not a saving. A mode-shift scenario belongs to Execute, on a stated set of shipments, beside the shipments excluded and beside the fact that the extract covers deliveries from 2006-05-02 to 2015-09-14. The dollars are historical; nothing on this page is a current lane rate.
