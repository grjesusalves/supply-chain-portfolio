# Construct: freight cost (USAID SCMS)

PACE stage: **Construct**. Holding weight, INCO term and one vendor constant, truck freight runs about 36% cheaper per kilogram than air, air charter about 66% dearer, and ocean cannot be told apart from air; this page shows the regression behind those statements and why none of them is a saving. The outcome is freight per kilogram on the weighed set, and the model interpreted is OLS of the log of that rate. It prices no savings scenario, writes no executive summary and publishes no dashboard; the dashboard and the summary charts live in `02-visualizations/`.

Every figure below comes from one run of `04-src/02-construct_freight.py` on the local raw file (Latin-1). The shipment table is the Yes-line rollup from `04-src/01-analyze_freight.py`; this stage neither parses freight a second way nor chooses a new grain. Metric tables are the `construct` files in `03-data/02-processed/`, the chart is `02-visualizations/05-construct_mode_coefficients.png`, and the dashboard extract is `03-data/02-processed/42-shipment_weighed.csv`. The raw CSV stays git-ignored.

## How I would say this in an interview

The question is the rate, not the dollar bill. Freight per kilogram is defined on the weighed set, where Yes-line freight is a plain decimal and Yes-line weight a plain decimal above zero: **6,174** shipments. Included in price, invoiced separately and missing weights are never entered as zero, and `ASN-22365`, whose weight is 0, stays out.

Blank shipment mode is not a mode, so those **211** weighed shipments leave the regression, counted rather than imputed, and the model has **5,963** rows.

Air is the reference, because it is the most common named mode, **4,096** of the 5,963. The distribution is heavy-tailed: the median rate is about **7.26** USD per kilogram and the mean about **38.93**, while one air charter, `DN-1683`, runs about **31,088** per kilogram on 4 kg. The headline model is therefore fitted not to the raw rate but to **log(freight per kilogram)**. A log coefficient approximates a percent change only when it is small; the mode gaps are not small, so I also report exp(coefficient) minus 1, and neither figure is quoted as dollars saved.

Holding log weight, grouped INCO term and an Orgenics indicator constant, truck is lower than air and air charter higher. Ocean is not distinguished from air, its 95% interval crossing zero. The per-kilogram rate falls as shipments grow heavier, and Orgenics, Ltd stays high, with 599 of its 600 model rows on air.

That ocean sentence describes the full model; it does not mean that ocean costs the same. With mode and log weight only, ocean is still lower than air, and the interval excludes zero; the gap disappears only when INCO term is added. **193** of the **282** ocean rows in the model are DDP, and a DDP row is here only because its Yes line showed a number, while hundreds of DDP shipments never entered, their freight sitting inside the commodity price. A low DDP coefficient is therefore not a cheap term.

Mode alone yields an R-squared of about **0.17**; the full model, about **0.67**. Weight, INCO and Orgenics supply the fit. Country, left out of the headline and checked with a minimum of 50 model rows, moves R-squared from about 0.67 to about **0.69**. Place is not nothing; it is simply not the story.

A log-dollar model on the same 5,963 rows reaches an R-squared of about **0.53** from log weight alone, and adding mode raises it to about **0.57**. Raw dollars mostly rediscover weight, and that model is not the one I interpret.

Dropping rates above the weighed-set 95th percentile shrinks the charter premium without flipping any sign I would say out loud: truck stays lower, charter stays higher, ocean still crosses zero, and Orgenics stays high. The dollars are historical, delivered to client from **2006-05-02** to **2015-09-14**. Nothing here is a saving.

## What was built

| File | What it is |
|---|---|
| `04-src/02-construct_freight.py` | The sample, the OLS fits, the chart, the dashboard extract |
| `03-data/02-processed/47-construct_sample.csv` | Who is in the weighed set, who is dropped, and why there is no holdout |
| `03-data/02-processed/43-construct_metrics.csv` | n, R-squared, and the formula for each fit |
| `03-data/02-processed/44-construct_coefficients.csv` | Coefficients, HC1 95% intervals, classical intervals, exp(coefficient) - 1 on log outcomes |
| `03-data/02-processed/45-construct_reference_levels.csv` | The level each dummy is compared with |
| `03-data/02-processed/48-construct_grouping.csv` | INCO terms and countries kept or pooled, with the model-row count |
| `03-data/02-processed/46-construct_sensitivity.csv` | Full model versus the same formula at or below the weighed-set p95 |
| `03-data/02-processed/49-construct_wald.csv` | HC1 Wald tests: beyond mode, and the country block |
| `03-data/02-processed/51-construct_mode_weight.csv` | Median weight and median rate by named mode, model rows |
| `03-data/02-processed/52-construct_inco_by_mode.csv` | Grouped INCO term by mode, model rows |
| `03-data/02-processed/50-construct_orgenics_by_mode.csv` | Where the 600 Orgenics rows sit |
| `03-data/02-processed/53-construct_run.csv` | Library version and the headline formula |
| `02-visualizations/05-construct_mode_coefficients.png` | Mode coefficients versus Air, full model and the p95 cut |
| `03-data/02-processed/42-shipment_weighed.csv` | Weighed set, one row per ASN/DN, which the dashboard and the summary charts summarize |

No SQL file was added. `05-sql/01-kpi_freight.sql` already defines the Yes-line grouped rates, and Analyze matched them; a SQL regression would be a second, fake estimate. The coefficients come from statsmodels **0.14.4+dfsg**, with pandas **3.0.6**.

The covariance for every interval quoted is **HC1**, and the point estimates are OLS. WLS is not used, because weighting by kilograms would answer for the typical kilogram and let the heaviest shipments dominate, whereas the scorecard's headline is the typical shipment. The log handles the tail, and HC1 then handles unequal variance across modes; the classical intervals, in the coefficient file, do not change which headline intervals contain zero.

There is no train and test split. This is an explanation of the shipments in the extract, not a predictor, and a random holdout would not say whether mode still lines up with the rate after weight; `47-construct_sample.csv` records `holdout_split` as none.

## The sample

The rollup is `yes_line_rollup`: one row per `ASN/DN #`, with the freight and weight strings taken from the single `First Line Designation` Yes line. The script stops if that yields anything other than 7,030 shipments, if the weighed set is not 6,174, if included in price is not 593, if invoiced separately is not 239, if non-numeric weight is not 23, or if `ASN-22365` appears inside the weighed set. Manufacturing site is not a column, and insurance is not read.

| Step | Shipments | What happened |
|---|---:|---|
| Yes-line rollup | 7,030 | One row per ASN/DN |
| Included in commodity cost | 593 | Out. Not zero |
| Invoiced separately | 239 | Out. Not zero |
| See pointer on the Yes line | 0 | Counted. None |
| Weight captured separately | 23 | Freight parsed. No denominator |
| Weight not positive | 1 | `ASN-22365`, weight 0, freight 1002.35 |
| Weighed set | 6,174 | The outcome's population |
| Blank mode, weighed | 211 | Dropped from the model. Not imputed |
| Model rows | 5,963 | Named mode |

The rows add up to 7,030, and the weighed set minus the 211 blank modes leaves 5,963.

Blank is a null that the rollup labels `(blank)`, never mixed with a named mode inside a note; keeping it as a level would publish a coefficient for a label nobody chose. The 211 remain in `03-data/02-processed/42-shipment_weighed.csv`, with `in_regression_sample` 0, so that a dashboard can still see them.

The maximum rate, `DN-1683`, is an air charter from vendor `SCMS from RDC` weighing 4 kg with freight of 124,350.82 USD, and it sits inside the model, because its mode is named. The 95th percentile of the weighed set, blank mode included, is about **67.65**, the same cut Analyze reported, recomputed here rather than copied into the script as a constant.

## Why the outcome is a log, and why the raw rate is not

The headline formula is:

`log_rate ~ C(mode, Treatment(reference='Air')) + log_weight + C(inco_grouped, Treatment(reference='N/A - From RDC')) + orgenics`

`log_rate` is log(freight per kilogram), and `log_weight` is log(weight in kilograms); freight dollars are not on the right-hand side. Given that the rate already divides by weight, log weight is a size control, not a second copy of the denominator. A negative coefficient means the per-kilogram rate is lower on heavier shipments, not that the dollar bill is lower; in the dollar comparison below, log dollars still rise with log weight, only less than one for one, and that shortfall is precisely this coefficient.

The same right-hand side fitted to the raw rate, which I do not interpret, has an R-squared of about **0.029**. Its air charter coefficient is about 198.3, with an HC1 interval from about **-11.6 to 408.2**, which contains zero, on a rate whose median is about 7. Dropping `DN-1683` alone moves that charter coefficient to about 112.1 (interval about **-14.0 to 238.1**, still containing zero) and the raw-rate R-squared to about **0.034**. A single shipment is enough to shove a raw-rate coefficient by tens of dollars per kilogram, which is why the headline is the log. exp(coefficient) minus 1 is blank on those raw-rate rows, because it is not a percent when the outcome is not a log.

## What is in, and what is out

| Input | Decision |
|---|---|
| Shipment mode | In. Reference = Air, the most common mode on the model rows. 4,096 rows. |
| log(weight) | In. Size control on the rate. See above. |
| Vendor INCO term | In, after pooling. Reference = `N/A - From RDC`, 2,983 model rows. |
| Orgenics, Ltd | In, as one indicator versus every other vendor. 600 model rows. Not a 73-level vendor factor. |
| Country | Out of the headline. A separate check pools countries with fewer than 50 model rows. |
| Manufacturing site | Out. Mixed on 880 notes. Not copied. |
| Insurance | Out. Not read. |
| Raw freight | Out of every rate formula. |
| Blank mode | Out of the model. Counted. |

INCO grouping is counted on the 5,963 model rows, not on the 7,030 notes. A term is kept with at least **50** model rows, and the rest are pooled as `Other`; fifty sits above the scorecard's rank threshold of 20, because a level large enough to rank a median is still a noisy dummy. The script stops if a real level is already named Other.

| INCO term | Model rows | In the model as |
|---|---:|---|
| N/A - From RDC | 2,983 | itself, and the reference |
| EXW | 2,163 | itself |
| FCA | 352 | itself |
| DDP | 296 | itself |
| CIP | 163 | itself |
| DAP | 3 | Other |
| DDU | 2 | Other |
| CIF | 1 | Other |

The pooled terms make 6 rows. The Other coefficient is estimated, but a coefficient on 6 shipments is not a finding, and it is not quoted as a commercial term. `N/A - From RDC` is large, so it stays, and it is the reference because it is the most common grouped term.

Vendor is not a 73-level factor. The indicator is 1 when the vendor is `Orgenics, Ltd` and 0 otherwise, and the non-Orgenics reference covers 5,363 rows.

Country poses the same cardinality problem, with 43 countries on the file, and the headline model omits it. The check keeps any country with at least 50 model rows and pools the rest as Other, which retains **20** countries and pools **18** countries, **211** model rows; that 211 is the pooled tail, not the 211 blank-mode shipments. The reference for the check is Nigeria, the most common kept country, with **748** model rows.

## Mode, before the other controls

The rows are model rows only, and the medians match the weighed-set mode cut for these four names, since no named mode was dropped (`51-construct_mode_weight.csv`).

| Mode | n | Median weight, kg | Mean weight, kg | Median freight per kg | Mean freight per kg |
|---|---:|---:|---:|---:|---:|
| Air | 4,096 | 656.0 | 1992.92 | 10.02 | 33.52 |
| Air Charter | 423 | 3289.0 | 7686.46 | 4.32 | 162.33 |
| Truck | 1,162 | 2673.0 | 6404.72 | 2.50 | 14.44 |
| Ocean | 282 | 5687.0 | 6877.39 | 1.68 | 20.66 |

The rows add up to 5,963. Air is light: ocean's median weight is about 8.67 times air's, and charter's about 5.01 times. A low unconditional rate on ocean or charter therefore partly reflects a heavy shipment, and the mean rates, especially charter's 162.33 against a median of 4.32, are the tail.

The mode-only OLS of log(freight per kilogram), with Air as reference and HC1 95% intervals, reports exp(coefficient) minus 1 as the multiplicative change, on 5,963 rows, with an R-squared of about **0.171**.

| Versus Air | n | Coefficient | HC1 95% interval | exp(coefficient) minus 1 | Contains 0? |
|---|---:|---:|---|---:|---|
| Air Charter | 423 | -0.41 | -0.579 to -0.248 | -0.34 | No |
| Ocean | 282 | -1.55 | -1.700 to -1.403 | -0.79 | No |
| Truck | 1,162 | -1.32 | -1.401 to -1.238 | -0.73 | No |

Without controls, charter is about 34% lower than air, ocean about 79% lower and truck about 73% lower, and all three intervals exclude zero. This is the scorecard written as a regression, and it serves as the baseline. It is not, however, the model I would leave with a hiring manager, because it ignores how much heavier those modes are.

## What log weight does, and what INCO then does

These two fits are bridges, marked `interpreted` 0, so that the ocean result in the headline model is not mistaken for a weight result.

Mode and log weight reach an R-squared of about **0.625**.

| Term | Coefficient | HC1 95% interval | exp(coefficient) minus 1 | Contains 0? |
|---|---:|---|---:|---|
| Air Charter vs Air | 0.39 | 0.290 to 0.495 | 0.48 | No |
| Ocean vs Air | -0.45 | -0.561 to -0.333 | -0.36 | No |
| Truck vs Air | -0.56 | -0.625 to -0.499 | -0.43 | No |
| log(weight) | -0.50 | -0.519 to -0.487 | -0.40 | No |

Holding weight constant, the charter sign flips. Charter was lower than air because charter shipments are heavier; at a given weight, charter's rate is higher, by about 48%. Ocean remains about 36% lower than air, its interval still excluding zero, while truck is about 43% lower. Weight, in other words, does not make ocean and air the same.

The log-weight coefficient is an elasticity: a shipment 1% heavier lines up with a rate about 0.50% lower. For a doubling of weight in this bridge model, ln(2) times -0.503 gives about -0.349, and exp(-0.349) minus 1 gives a rate about 29% lower. Neither number is a recommendation to ship heavier freight.

Adding grouped INCO raises R-squared to about **0.654**. Ocean's coefficient becomes about **-0.005**, with an interval from about **-0.132 to 0.122**, which contains zero. Charter stays higher (about 0.495, interval 0.391 to 0.600), and truck stays lower (about -0.447, interval -0.516 to -0.378).

INCO is why ocean loses its gap, as the model rows in `52-construct_inco_by_mode.csv` show.

| Mode | CIP | DDP | EXW | FCA | N/A - From RDC | Other |
|---|---:|---:|---:|---:|---:|---:|
| Air | 163 | 103 | 2,063 | 350 | 1,411 | 6 |
| Air Charter | 0 | 0 | 17 | 0 | 406 | 0 |
| Ocean | 0 | 193 | 82 | 2 | 5 | 0 |
| Truck | 0 | 0 | 1 | 0 | 1,161 | 0 |

The ocean rows add up to 282, so about 68.4% of ocean is DDP. Truck is about 99.9% `N/A - From RDC`, the INCO reference, so truck's coefficient does not reflect an INCO mix; charter is about 96.0% the same reference term. Air is the only mode that genuinely spans the terms.

DDP's own coefficient in this bridge is about -0.611, interval -0.734 to -0.487, and it describes only the DDP shipments whose freight was a number. Analyze counted 313 DDP shipments kept out because their Yes line says the freight is in the commodity cost, and those 313 are absent from this coefficient. Calling the visible DDP rows cheap would repeat the very mistake the plan forbade.

## The model I interpret

The full model holds mode, log weight, grouped INCO and the Orgenics indicator, on **5,963** rows, with an R-squared of about **0.666** and an adjusted R-squared of about **0.665**. It has ten regressors besides the intercept, namely three modes, log weight, five INCO dummies and Orgenics, with HC1 95% intervals.

| Term | Level n | Coefficient | HC1 95% interval | exp(coefficient) minus 1 | Contains 0? |
|---|---:|---:|---|---:|---|
| Air Charter vs Air | 423 | 0.50 | 0.400 to 0.609 | 0.66 | No |
| Ocean vs Air | 282 | 0.08 | -0.046 to 0.203 | 0.08 | **Yes** |
| Truck vs Air | 1,162 | -0.44 | -0.513 to -0.375 | -0.36 | No |
| log(weight kg) | 5,963 | -0.50 | -0.521 to -0.489 | -0.40 | No |
| CIP vs N/A - From RDC | 163 | -0.74 | -0.943 to -0.533 | -0.52 | No |
| DDP vs N/A - From RDC | 296 | -0.66 | -0.786 to -0.542 | -0.49 | No |
| EXW vs N/A - From RDC | 2,163 | 0.16 | 0.105 to 0.214 | 0.17 | No |
| FCA vs N/A - From RDC | 352 | -0.01 | -0.109 to 0.080 | -0.01 | **Yes** |
| Orgenics vs everyone else | 600 | 0.57 | 0.495 to 0.650 | 0.77 | No |

In words, truck's rate is lower than air's by about 36% after weight, INCO and Orgenics, and the interval excludes zero. Air charter's rate is higher than air's by about 66% on the same controls, and that interval excludes zero as well. Ocean's point estimate is a small positive number whose interval contains zero, so ocean is not distinguished from air in this model; nor is FCA distinguished from `N/A - From RDC`.

EXW is higher than `N/A - From RDC` by about 17%, while CIP and DDP are lower, by about 52% and about 49%, on the shipments that had numeric freight. That said, I would not walk into a meeting and call CIP or DDP a saving. The shipments on which those terms hid the freight are not in the regression; they were not set to zero, and Analyze counted them: 89 included in price on CIP at shipment grain, and 313 on DDP. The Other INCO coefficient, on six shipments, stays in the file unused.

The log-weight coefficient is about -0.505, interval -0.521 to -0.489. The rate falls as shipments grow heavier: a 1% difference in weight lines up with about a 0.505% difference in the rate, in the opposite direction. For a doubling, ln(2) times -0.505 gives about -0.350, and exp(-0.350) minus 1 gives a rate about 30% lower at twice the weight, holding mode, INCO and Orgenics constant. That describes this extract; it is not a lever.

The chart below shows these three mode coefficients, the full model in blue and the 95th percentile cut in red, with zero standing for Air. Its title names log freight per kilogram and the named-mode weighed sample, and states that it is not a dollar saving.

![Log freight per kilogram versus Air, full model and the 95th percentile cut](../02-visualizations/05-construct_mode_coefficients.png)

### Orgenics

The coefficient is about **0.573**, interval about **0.495 to 0.650**, so exp(coefficient) minus 1 is about **0.773**: about 77% higher than other vendors, holding mode, log weight and INCO constant, with an interval that excludes zero. It is neither a dollar saving nor the scorecard's median gap, since the scorecard compared medians inside air and a weight band, whereas this coefficient is a log-rate gap with a continuous weight control and an INCO control.

Where the 600 rows sit comes from `50-construct_orgenics_by_mode.csv`.

| Mode | Orgenics n | Other n | Orgenics median rate | Other median rate |
|---|---:|---:|---:|---:|
| Air | 599 | 3,497 | 1733.4% | 877.2% |
| Ocean | 1 | 281 | 402.1% | 168.1% |
| Air Charter | 0 | 423 |  | 431.8% |
| Truck | 0 | 1,162 |  | 250.3% |

About 99.8% of the rows are air, so the indicator is an air comparison plus one ocean shipment. This is not, however, a vendor that is expensive merely because it flies: mode is in the model, and inside air the Orgenics median is still about 17.33 against about 8.77. I would tell a procurement lead that Orgenics stayed high after mode, weight and INCO; I would not quote 77% as money to take out of a contract.

### Does anything beyond mode add fit?

It does. The mode-only R-squared is about 0.171 and the full model's about 0.666, a difference of about **0.495**. Almost all of that arrives with log weight, since mode and log weight already reach about 0.625; grouped INCO and the Orgenics indicator account for the rest.

The joint HC1 Wald test that log weight, the five INCO dummies and Orgenics are all zero yields a statistic of about **5,028** on 7 restrictions. statsmodels stored the p-value as **0.0**, which is underflow at this statistic, not a test that failed to run (`49-construct_wald.csv`). The extra terms add fit; the p-value is not a causal claim.

## Country, as a check rather than the headline

On the same 5,963 rows, countries with at least 50 model rows stay named and the rest fall into Other (211 rows), with Nigeria (748) as the reference. R-squared reaches about **0.688**, adjusted about **0.687**, a gain of about **0.022** over the headline model.

The HC1 Wald test that the 20 country coefficients are jointly zero yields a statistic of about **413.8** on 20 restrictions, with a p-value of about **2.8 × 10⁻⁷⁵**. Country therefore adds something, but that something is small beside the 0.495 that weight, INCO and Orgenics add beyond mode. I neither one-hot 43 countries nor call Botswana or South Sudan expensive on the strength of this check; each has 59 model rows, which clears the pool rule and is still not a procurement ranking. The coefficients sit in `44-construct_coefficients.csv` under `full_log_rate_plus_country`; they are not the model I interpret.

## The short dollar comparison

On the same 5,963 rows, with log(freight dollars) as the outcome, the following fits are not interpreted.

| Model | R-squared | log(weight) coefficient | HC1 95% interval |
|---|---:|---:|---|
| log weight only | 0.53 | 0.47 | 0.456 to 0.482 |
| log weight and mode | 0.57 | 0.50 | 0.481 to 0.513 |

Mode adds about **0.040** of R-squared on top of weight. The dollar elasticity is about 0.47 to 0.50, not 1: heavier shipments cost more dollars, but not in proportion. On the matching rate regression, with mode and log weight, the weight coefficient is about -0.503, and the dollar model's weight coefficient minus 1 is also about -0.503. It is the same fact in two outcomes. A model of raw dollars mostly finds weight, as the plan expected; that is why the headline is the rate.

## Sensitivity: rates at or below the weighed-set 95th percentile

The cut removes freight per kilogram **above about 67.65**, the 95th percentile of all 6,174 weighed shipments, blank mode included. Applied to the model rows, it drops **305** shipments, 232 Air, 47 Air Charter, 20 Truck and 6 Ocean, and leaves **5,658**. Four blank-mode weighed shipments also sit above that percentile, but they were already out of the model. The formula and the reference levels are not re-picked on the trimmed sample.

| Term | Full model | At or below p95 | What changes |
|---|---|---|---|
| Air Charter vs Air | 0.504 (0.400 to 0.609) | 0.192 (0.102 to 0.281) | Shrinks. Still above air. Interval still excludes zero. n at this level 376, from 423 |
| Ocean vs Air | 0.078 (-0.046 to 0.203) | -0.073 (-0.184 to 0.038) | Point estimate changes sign. **Both intervals contain zero** |
| Truck vs Air | -0.444 (-0.513 to -0.375) | -0.527 (-0.593 to -0.461) | Still lower. Interval still excludes zero |
| log(weight) | -0.505 (-0.521 to -0.489) | -0.409 (-0.425 to -0.393) | Still negative. The slope is flatter. Interval still excludes zero |
| Orgenics | 0.573 (0.495 to 0.650) | 0.599 (0.525 to 0.674) | Still higher. 567 of the 600 Orgenics rows remain |

R-squared on the trimmed sample is about **0.609**. It is not comparable as a contest with 0.666, because the outcome's tail was cut; the comparison that matters is between the coefficients.

Air is the reference, so the air gap is expressed through these contrasts. The charter premium is the one that moves, from about 0.504 down to about 0.192, which takes exp(coefficient) minus 1 from about 66% down to about 21%. The tail, the 4 kg charter included, inflates how large that premium looks; it does not create the premium. Truck, the weight slope and Orgenics tell the same story as before, and ocean, already indistinguishable from air, remains so.

## Assumptions I would say out loud

The fit is observational, so a coefficient is a partial association in this extract, not the effect of switching a shipment onto another mode, vendor or INCO term. The window is historical, with delivery to client from 2006-05-02 to 2015-09-14, so these are not current market rates. INCO term changes what freight is visible: included-in-price and invoiced-separately shipments are missing from the outcome, not cheap, and DDP and CIP look low here because the hidden bills never entered. Excluded notes are missing, not zero, which covers the 593, the 239, the 23 captured-separately weights, `ASN-22365` and, for the regression alone, the 211 blank modes. The log and the HC1 intervals are concessions to a heavy tail; they claim neither normal residuals nor causation. Finally, Orgenics is one vendor indicator, not a full vendor model, and country is a check, not a lane ranking.

## Dashboard extract

`03-data/02-processed/42-shipment_weighed.csv` is the weighed set, **6,174** rows, one per ASN/DN, with the columns `asn_dn`, `shipment_mode`, `country`, `vendor`, `vendor_inco_term`, `weight_kg`, `freight_usd`, `freight_per_kg`, `line_item_value_sum` and `in_regression_sample`, which is 1 on the 5,963 model rows and 0 on the 211 blank-mode rows. There is no manufacturing site, no insurance and no savings column, and the included and invoiced shipments are absent from the file rather than zeros. The interactive dashboard, [02-visualizations/01-freight_dashboard.html](../02-visualizations/01-freight_dashboard.html), and the summary charts drawn by `04-src/04-make_charts.py` read this file's aggregates rather than its rows.

## What Execute still has to do

A **savings scenario**, if one is published at all, must take a stated share of priced air shipments above a stated weight, price them at a cheaper mode's observed median freight per kilogram, and show them beside the excluded shipments and the reasons the scenario could be wrong: the goods may be unable to move by that mode, the INCO term may mean the invoice is not the real cost, and the extract covers deliveries from 2006-05-02 to 2015-09-14. The charter and ocean coefficients above are not inputs to a dollar saving, and since ocean is not distinguished from air once INCO is held constant, any 'air to ocean' dollar figure that ignores terms deserves suspicion. The **executive summary** and the **business report** remain to be written, and Key Findings, Recommendation and Impact in the project README stay empty by design. The dashboard and the summary charts already exist in `02-visualizations/`.

## Before Execute

The regression rules from the plan are those this page fitted: freight per kilogram rather than raw dollars as the headline, no manufacturing site, no insurance, no zero-filled text, no 73 vendor coefficients and no 43 country coefficients in the model I interpret. Send **E** for Execute if this sample and this log model are the ones to carry forward.
