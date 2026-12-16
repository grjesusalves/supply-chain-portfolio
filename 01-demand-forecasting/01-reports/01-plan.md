# Plan: California demand forecasting (Walmart M5)

PACE stage: **Plan**. The M5 file holds 30,490 item-store series across ten Walmart stores and more than five years of daily sales; before any model touches them, the question, the scope, the score and the baseline must be written down. This page therefore fits nothing, tunes nothing and reports no accuracy figure. Its value lies elsewhere: once the rules are fixed here, no later result can quietly bend them.

If you are reading in order, this page leads into [What Analyze will check](#what-analyze-will-check), the list of checks the next stage runs.

## Business question

How many units will each item sell, in each California Walmart store, on each of the next 28 days?

Two people use that answer, and they need it at different grains. A **replenishment planner** works at **item-store-day**, because that is the series from which a shelf is actually ordered; a **category manager** works at **category-store-week**, because that is the view that reaches an executive meeting. I do not build a second model for the second view. The weekly figure is simply the sum of the item-store-day forecasts, built from the bottom up, so the two readers look at one forecast, not two.

The question, then, is not a dollar forecast. Dollar sales blend price with units, whereas replenishment orders units; price may therefore serve as a feature, but never as the target.

## Why accuracy matters: units of safety stock, not dollars

A forecast feeds inventory; it is not the inventory decision itself. Turning error into a reorder point is the job of **project 02**, and this page only has to establish the direction of the link.

Safety stock is the buffer that keeps ordinary forecast misses from emptying the shelf. In its textbook form it grows with the spread of the errors over the lead time, so a wider typical miss means **more units** of buffer for the same service level, and a tighter forecast means fewer. Bias matters even more than spread, because it has a direction. A forecast **biased high** sits above demand on average; the store orders as if it will sell more than it does, inventory swells, and safety stock placed on top of that forecast enlarges the excess rather than correcting it. A forecast **biased low** does the opposite: the store orders too little, and shelves run empty even when the absolute error looks modest, given that every miss points the same way.

I do not translate any of this into dollars. A dollar figure requires a holding cost rate and a margin, and the dataset holds neither; any dollar number at this stage would be invented.

## Scope, and why it is this wide

| Decision | Choice | Why |
|---|---|---|
| Geography | California only | M5 covers three states (CA, TX and WI) and ten stores. California's four stores are enough to reveal store differences and small enough to run on a laptop. |
| Stores | `CA_1`, `CA_2`, `CA_3`, `CA_4` | These are the only California store ids in the file. |
| Horizon | The next **28 days** | M5's official horizon: four weeks produced from a single forecast origin, with no rolling forward inside the test window. |
| Target | Daily **unit** sales | The evaluation series (`sales_train_evaluation`) is recorded in units, not dollars. |
| Forecast grain | Item-store-day | One row of the sales file is already one item in one store; 3,049 items in 4 stores gives an expected **12,196 series**, which Analyze confirms. |
| Executive grain | Category-store-week | The sum of the item-store-day forecasts. The week is Walmart's (`wm_yr_wk`), which runs from Saturday to Friday (`wday` 1 is Saturday). |
| Not forecast | The other six stores, dollar sales and a separate weekly model | See [Out of scope](#out-of-scope). |

The full competition spans 30,490 series and about 450 MB of CSV. Restricting it to California keeps roughly 40% of the file, four stores out of ten, without discarding the hard part, which is intermittent demand at the item level.

## Train and test

Every score in this project uses data already in hand. I do **not** forecast the Kaggle days whose actuals were never published (`d_1942` to `d_1969`, 2016-05-23 to 2016-06-19), given that those actuals are absent from the files and could not be scored.

The **test window** is the last 28 days of `sales_train_evaluation`, that is, columns `d_1914` to `d_1941`, which `calendar.csv` maps to **2016-04-25 (a Monday) to 2016-05-22 (a Sunday)**. The **train window** is every earlier day, `d_1` to `d_1913`, or **2011-01-29 to 2016-04-24**. That span matches `sales_train_validation` exactly, which holds the same history without the test days; Analyze therefore checks that the two files agree on the California rows, so that two histories are never quietly mixed.

The design is one origin and one 28-day block. No actual from inside the test window may forecast a later day in that window, and this rule, more than any other, is what makes the baseline below the right naive model.

Moreover, the holdout is not a quiet month. The calendar places Pesach End, Orthodox Easter, Cinco de Mayo and Mother's Day inside those 28 days, together with a run of `snap_CA = 1` days from 2016-05-01 to 2016-05-10. Nor does the window align with Walmart weeks: `wm_yr_wk` 11613 contributes only Monday to Friday, 11614 to 11616 are full Saturday to Friday weeks, and 11617 contributes only Saturday and Sunday, so any weekly rollup must treat the partial weeks as partial. None of this is a fitted result. It is the calendar, read carefully.

## Metrics

I report four numbers, each answering a different question; none is computed at this stage.

### MAPE

Mean absolute percentage error takes, for every scored row, the absolute gap between forecast and actual, divides it by the actual and averages those ratios. A row with an actual of 10 and a forecast of 12 therefore contributes `|12 - 10| / 10 = 0.20`, or 20%.

The difficulty is that **MAPE explodes, or stops being defined, whenever the actual is zero**, because the formula divides by the actual. M5 is full of zero-sales days, so a MAPE that silently drops them, or that divides by zero, is not a usable score. My rule is to publish MAPE **only on days with positive actual units**, and to publish beside it the **share of test days excluded** for being zero, since hiding that share would flatter the business. As a sensitivity, I also report the same MAPE with a **floor of one unit in the denominator**, so that a zero-actual day contributes `|forecast - 0| / 1`; it contains the explosion without pretending the day never happened, but it remains a sensitivity, not the headline.

### WAPE

Weighted absolute percentage error sums the absolute gaps and divides by the sum of actual units:

`WAPE = (sum of |forecast - actual|) / (sum of actual)`

WAPE stays defined as long as total actual units are not zero. A zero-actual day still adds `|forecast|` to the numerator (three units forecast on a day that sold nothing is a three-unit error) while adding nothing to the denominator, which is precisely why it is the right partner for MAPE; I therefore compute WAPE on **all** test days, zeros included. Moreover, WAPE is not an average of percentages, so one bad day on a large item moves it more than many bad days on a small one. That is the arithmetic a conversation about volume requires.

### Volume-weighted MAPE

Plain MAPE lets a slow, intermittent item count as much as a high-volume grocery item; a hobby SKU that sells twice a month can post a 200% MAPE and pull the average as hard as a food SKU at 10%.

To correct for that, I compute MAPE **for each item-store series** on the test window, on positive-actual days only, and then average those series MAPEs with weights equal to each series' **total actual units** in the window. A series that sold one unit barely moves the result; a series that sold a thousand moves it a great deal. This is the MAPE a category manager should watch, whereas the unweighted MAPE reveals whether the model is consistently poor on slow items.

One distinction deserves to be explicit. Weighting each *day's* percentage error by that day's units makes the weights cancel, and the result collapses toward WAPE. I do **not** call that volume-weighted MAPE: here the term means **series-level MAPE weighted by series volume**, and WAPE is reported separately, under its own name.

### Bias

Bias is average forecast minus average actual, divided by average actual and expressed as a percent. A **positive** bias means the forecast runs high and inventory inflates; a **negative** bias means it runs low and the shelf empties. I report it in percent and in units, both at item-store over the 28 days and after the category-store-week rollup, because a model can win on MAPE and still be badly biased.

I do not adopt the M5 competition metric as the decision metric. It is a weighted, scaled error across the whole hierarchy and all ten stores, which suits a Kaggle leaderboard but explains a replenishment miss to a planner poorly.

## Baseline and the stronger model

Nothing in this section is fitted. These are the methods Construct may build, and the reason each one earns its place.

### Baseline: seasonal naive at lag 28

For each item-store and each test day, the forecast is the **actual unit sales on the same weekday four weeks earlier**.

The lag is 28 because 28 is divisible by 7, so the weekday always matches and a Saturday is forecast from a Saturday. Retail demand repeats every week, and Saturday bears no resemblance to Tuesday; a method that ignores that will lose to a one-line baseline. The lag is 28 rather than 7 because of the horizon rule. Every test day is forecast from one origin, the day before the window, and actuals from inside the window are unknown at that moment; a lag-7 forecast for the last day would need an actual from inside the window, whereas a lag-28 forecast only draws on the four weeks **before** it. Lag 28, in other words, is the seasonal naive that respects the M5 horizon.

The baseline requires no fitting at all, so if LightGBM cannot beat it on WAPE and on bias, the model is not earning its complexity. It is also a single observation rather than an average of the last four weeks, and calling it a four-week moving average would describe a different baseline that blurs the weekday.

### Stronger model: LightGBM

LightGBM, a gradient-boosted tree learner, is trained only on features known before the horizon: **lags and rolling history** of unit sales drawn from training actuals; **calendar** fields such as weekday, month, Walmart week, event name and event type; the California **SNAP** flag `snap_CA`, not the Texas or Wisconsin flags; and **price**, meaning `sell_price` for that item, store and week, together with a simple change against a recent week. Its case is threefold. One learner can share patterns across 12,196 series; it absorbs lags and calendar flags without a hand-built seasonality formula; and it runs fast enough for four stores on a laptop.

The leakage rule is written here so that Construct cannot break it by accident: a feature for a test day may only use information known on 2016-04-24. A future week's price is allowed only because the posted `sell_prices` row counts as known, and actual units from `d_1914` onward are never a feature.

### Prophet, at category level only

Prophet is a check, not the item-level model. I fit it on **category-store-day** series, 3 categories in 4 stores, that is, 12 series, as a classic comparison of trend and weekly seasonality. Fitting it once per item-store would mean about 12,196 separate models, which is both too slow at this grain and blind to the cross-series structure that makes LightGBM the better item-level tool.

## Excel version

Many interviewers open a spreadsheet and nothing else, so Construct adds one workbook. It covers **one category in one store**, chosen by Analyze under a single rule: the series must not be mostly zeros, so that a seasonal pattern is visible. The workbook holds two forecast columns over the same holdout, the **lag-28 seasonal naive** and one **simple Excel forecast** whose formula a reviewer can read, and scores both with the same metrics as the Python path, so that the spreadsheet and the code cannot disagree about a definition. It is a teaching file, not the model I would trust with 12,196 series.

## Data on hand

Nothing new needs downloading. The raw files sit in `03-data/01-raw/`, git-ignored, and [03-data/README.md](../03-data/README.md) records the source, the license, the download date (2026-09-28) and the row counts.

| File | What it is | How this project uses it |
|---|---|---|
| `sales_train_evaluation.csv` | One row per item-store, with identity columns (`id`, `item_id`, `dept_id`, `cat_id`, `store_id`, `state_id`) and daily unit sales `d_1` to `d_1941` (2011-01-29 to 2016-05-22); 30,490 rows in the full file. | **Target.** Filtered to `state_id = CA`. The last 28 day columns are the test actuals and the earlier ones the training actuals. |
| `sales_train_validation.csv` | The same rows, with day columns ending at `d_1913` (2016-04-24). | The training window as a separate file, checked against the evaluation file on the overlapping days. |
| `calendar.csv` | One row per date from 2011-01-29, with `d`, `wm_yr_wk`, `weekday`, `wday`, `month`, `year`, two event slots and `snap_CA`, `snap_TX` and `snap_WI`. | Maps each `d_` column to a date and supplies weekday, events, the California SNAP flag and the Walmart weeks. |
| `sell_prices.csv` | `store_id`, `item_id`, `wm_yr_wk` and `sell_price`, one price per item-store-week. | Price feature only. A week without a row is a week without a price, often one in which the item was not offered. |
| `sample_submission.csv` | Kaggle's template for the unpublished horizon. | **Not used**, given that the test actuals already sit in the evaluation file. |

`m5-forecasting-accuracy.zip` is merely the archive those files came from. The categories are `HOBBIES`, `HOUSEHOLD` and `FOODS`, with departments beneath them (`HOBBIES_1`, `HOBBIES_2`, `HOUSEHOLD_1`, `HOUSEHOLD_2`, `FOODS_1`, `FOODS_2` and `FOODS_3`); the executive rollup is by category, but department stays available should one behave differently from the rest of its category.

## Out of scope

Inventory optimization, that is, safety stock and reorder points, belongs to project 02. Causal promotion experiments are excluded as well: price and event flags may serve as features, but the data is observational, and I will not claim that a price change *caused* a sales change. Texas, Wisconsin and the six stores outside California stay out, because adding them would merely restate the full competition. Dollar forecasts, invented dollar impact and the unpublished Kaggle horizon are out too, and there is no independent forecast at category-week, given that the executive view is a sum. Model fitting, hyperparameter search and accuracy tables do not belong in Plan at all.

## Risks

**Intermittent demand.** Many item-store series sell on only a small share of days; the first rows of the evaluation file, all hobby items, are long runs of zeros broken by the odd one or two units. A point forecast of 0.2 units is therefore a rate, not a shelf quantity, and Analyze must report the share of zero days by category and store **before** any model is praised, because a method that predicts zero every day can look respectable on a badly defined MAPE while missing every day that matters.

**Zeros and MAPE.** A MAPE reported without the share of zero-actual days cannot be read, which is why WAPE stays on the scorecard and keeps those days in the error.

**SNAP days in California.** `snap_CA` marks the days on which California issues SNAP benefits, and food demand often jumps on them. A California model that ignores the flag, or borrows another state's, will concentrate its food error on the SNAP calendar; moreover, the test window itself contains ten consecutive SNAP days in early May 2016. That is a feature of this holdout, not a reason to drop it, but it is a reason for Analyze to plot FOODS against `snap_CA` before Construct fits anything.

**Events in the test window.** Religious and retail holidays fall inside the 28 days, and a single holdout can flatter or punish a model depending on how it treats them. Rather than adding cutoffs, I label the events on the error charts, so that a bad week is not mistaken for a bad model.

**Partial Walmart weeks.** The holdout starts on a Monday and ends on a Sunday, whereas the executive week runs from Saturday to Friday, so two of the five weeks it touches are partial. Summing them as if each were a full week would understate volume; the weekly score therefore marks them or uses complete weeks only, while the daily score uses all 28 days.

**Missing prices.** `sell_prices` is weekly and incomplete, so an item can lack a price row for a store-week. Construct may not fill such a gap with anything that draws on the test outcome, and Analyze measures how often a California item-store-week has no price.

**A hierarchy that does not add up.** Forecasting at the bottom and summing upward avoids this by construction; I will not average a weekly model with a daily one and hope they agree.

**One holdout.** A single origin cannot prove that a model works in November as it does in May, and I accept that limit. A rolling origin would be an extension of Construct, not a reason to move the test window, which stays at the last 28 days so that the split matches the one M5 itself drew between its validation and evaluation files.

## Assumptions

I treat the evaluation file's unit columns as demand. A zero can mean either that nothing sold or that nothing was on the shelf, and since stockouts are not recorded separately, no zero should be called a demand zero without saying so. I assume all four California stores carry the same item list, which follows from the M5 layout and which Analyze confirms. The forecast origin is the morning of 2016-04-25, with history through 2016-04-24 and nothing later, and the Walmart week is the unit of rollup because price and the calendar are already keyed to `wm_yr_wk`. Finally, LightGBM is kept only if it beats lag 28 on WAPE without a worse bias. A model that wins on unweighted MAPE by fitting noise on tiny items does not clear that bar.

## What Analyze will check

Analyze stays descriptive and fits neither LightGBM nor Prophet. It confirms the 12,196-row California filter and that item counts match across stores; checks that the validation file equals the evaluation file on `d_1` to `d_1913`; measures the zero-sales share by store, category and, where needed, department; profiles mean units by weekday; compares FOODS on SNAP and non-SNAP days, by store and for the holdout alone; marks 2016-04-30, 2016-05-01, 2016-05-05 and 2016-05-08 on a daily total chart; confirms which Walmart weeks are partial; measures price coverage; picks the Excel category and store; and prints one lag-28 example by hand.

## What the next stages are for

Analyze writes up those checks without a model leaderboard. Construct then builds the lag-28 baseline, LightGBM under the leakage rule, the twelve-series Prophet check and the Excel workbook, and reports MAPE with its zero-day share, volume-weighted MAPE, bias and WAPE; Execute states what a planner should do with the result, in units, and hands inventory policy to project 02.

Plan stops before any fitting on purpose. Its value is not a number; it is the rules.
