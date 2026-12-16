# Plan: California demand forecasting (Walmart M5)

PACE stage: **Plan**. Before I fit a single model, I want the question, the scope, the score and the baseline written down, so this page fits nothing, tunes nothing and reports no accuracy number. That work belongs to Analyze and Construct, and keeping it off this page is the whole point, because once the rules are fixed here no later result can quietly bend them.

If you are reading in order, go through this page and then the list in [What Analyze will check](#what-analyze-will-check), which is the bridge into the next stage.

## Business question

How many units will each item sell, in each California Walmart store, on each of the next 28 days?

Two people use that answer, and they need it at different grains. A **replenishment planner** needs it at **item-store-day**, because that is the series the shelf is actually ordered from. A **category manager** needs the same forecast **rolled up to category-store-week**, because that is the view that ends up in an executive meeting. I am not building a second model for that view. I just add up the item-store-day forecasts (bottom-up), which means the weekly chart is the same forecast, summed.

So the question is not "what is the dollar sales forecast". Dollar sales mix price and units, and replenishment orders units, so price is something I may use as a feature later but never as the target.

## Why accuracy matters (units of safety stock, not dollars)

A forecast feeds inventory, it is not the inventory decision itself. Turning error into a reorder point is the job of **project 02**, so here I only need to get the direction right.

Safety stock is the extra stock you hold so that ordinary forecast misses don't empty the shelf. In the usual textbook form it grows with how wide the forecast errors are over the lead time, so a bigger typical miss means **more units** of buffer for the same service level and a tight forecast means fewer. That is the link between accuracy and inventory, and I am stating it in units rather than money.

Bias has a direction, and that direction matters more than any single average error. A forecast that is **biased high** sits above actual demand on average, so the store orders as if it will sell more than it does and on-hand inventory goes up, and putting safety stock on top of an already high forecast makes the excess bigger, not smaller. A forecast that is **biased low** sits below demand, so the store orders too little and shelves run empty even when the absolute error looks modest, because all the misses point the same way.

I am **not** turning any of this into dollars. A dollar figure needs a holding cost rate and a margin, and this dataset has neither, which means any dollar number at this stage would be made up. Service level and inventory cost only come into scope in project 02.

## Scope, and why it is this wide

| Decision | Choice | Why |
|---|---|---|
| Geography | California only | M5 covers three states (CA, TX, WI) and ten stores. California is four stores, which is enough to see store differences and small enough to run on a laptop. |
| Stores | `CA_1`, `CA_2`, `CA_3`, `CA_4` | These are the four California stores in the file, and no other CA store ids exist in M5. |
| Horizon | Next **28 days** | This is M5's official horizon: four weeks, produced from one forecast origin. I am not forecasting one day ahead and rolling forward inside the test window. |
| Target | Daily **unit** sales | The evaluation series (`sales_train_evaluation`) is in units, not dollars. |
| Forecast grain | Item-store-day | One row of the sales file is already one item in one store. Expected size is 3,049 items × 4 stores = **12,196 series**, and Analyze confirms the filter. |
| Executive grain | Category-store-week | The sum of the item-store-day forecasts. A week here is Walmart's week (`wm_yr_wk`), which runs Saturday to Friday (`wday` 1 is Saturday), not Monday to Sunday. |
| What I will not forecast | The other six stores, dollar sales, and a separate model at the weekly grain | See [Out of scope](#out-of-scope). |

The full competition has 3,049 products × 10 stores = 30,490 series and about 450 MB of CSV. Cutting to California brings that down to about 40% of the file (4 of 10 stores) without throwing away the hard part, which is intermittent item-level demand.

## Train and test

All scoring uses data I already have. I do **not** forecast the Kaggle days whose actuals were never published (`d_1942` to `d_1969`, 2016-05-23 to 2016-06-19), because those actuals aren't in the files, so they couldn't be scored anyway.

The **test window** is the last 28 days of `sales_train_evaluation`, which means columns `d_1914` to `d_1941` and, from `calendar.csv`, the dates **2016-04-25 (Monday) to 2016-05-22 (Sunday)**. The **train window** is every day before that, columns `d_1` to `d_1913`, or **2011-01-29 to 2016-04-24**. That is exactly the span of `sales_train_validation`, which holds the same history with the test days removed, so Analyze checks that the two files agree on `d_1` to `d_1913` for the California rows and I am not quietly mixing two histories.

The design is one origin and one 28-day block. No actual from inside the test window is ever used to forecast a later day in that window, and that rule, more than anything else, is what makes the baseline below the right naive model.

The holdout is also not a quiet four weeks. The calendar already shows several events inside those 28 days (Pesach End, Orthodox Easter, Cinco de Mayo and Mother's Day) plus a run of `snap_CA = 1` days from 2016-05-01 to 2016-05-10. The window doesn't line up with Walmart weeks either: `wm_yr_wk` 11613 only contributes Monday to Friday, 11614 to 11616 are full Saturday to Friday weeks, and 11617 only contributes Saturday and Sunday, so Analyze has to treat the partial weeks as partial when it rolls up. None of this is a fitted result. It is just the calendar read carefully, so I don't pretend the test window is a typical, anonymous month.

## Metrics

I will report four numbers. Each one answers a different question, and none of them is computed at this stage.

### MAPE

Mean absolute percentage error. For each scored row I take the absolute gap between forecast and actual, divide it by the actual, and average those ratios, then multiply by 100 to read it as a percent. So a row with actual 10 and forecast 12 contributes `|12 - 10| / 10 = 0.20` (20%), and MAPE is the average of all those ratios.

The problem is that **MAPE blows up, or stops being defined, when actual is 0**, because the formula divides by actual. M5 has a huge number of zero-sales days, so a MAPE that silently drops them, or divides by zero and goes to infinity, is not a usable score. My rule for zero-sales days is to publish MAPE **only on days whose actual units are above zero**, and to publish next to it the **share of test days that were excluded** for being zero, because hiding that share would make MAPE look better than the business really is. I also publish a sensitivity, the same MAPE with a **floor of 1 unit in the denominator**, so a zero-actual day contributes `|forecast - 0| / 1`. That stops the explosion without pretending the day never happened, but it stays a sensitivity and not the headline MAPE.

### WAPE

Weighted absolute percentage error: add up the absolute gaps, divide by the sum of actual units, and multiply by 100 to read it as a percent.

`WAPE = (sum of |forecast - actual|) / (sum of actual)`

WAPE stays defined as long as total actual units aren't zero. A day with actual 0 still adds `|forecast|` to the top (a forecast of 3 units on a day that sold nothing is a 3-unit error) while adding nothing to the bottom, which is exactly why it is the right partner for MAPE, so I compute WAPE on **all** test days, zeros included.

WAPE is not an average of percentages. One bad day on a huge item moves it more than many bad days on a tiny one, which is what a conversation about volume needs, and that is also why I still show MAPE next to it.

### Volume-weighted MAPE

Plain MAPE lets a tiny, intermittent item count as much as a high-volume grocery item, so a hobby SKU that sells twice a month can post a 200% MAPE and pull the average just as hard as a food SKU at 10%.

To fix that, I compute MAPE **per item-store series** on the test window, on positive-actual days only under the same rule as above, and then take a weighted average of those series MAPEs where each weight is the series' **total actual units** in the test window. A series that sold 1 unit barely moves the number while a series that sold 1,000 units moves it a lot, which makes this the MAPE a category manager should watch. The unweighted MAPE, on the other hand, is the one that tells me whether I am consistently bad at slow items.

If you weight each *day's* percentage error by that day's actual units instead, the weights cancel and the result collapses toward WAPE (and zero-actual days drop out, since their weight is zero). I will **not** call that volume-weighted MAPE. Here, volume-weighted MAPE means **series-level MAPE weighted by series volume**, and WAPE gets reported separately under its own name, so the two never get confused.

### Bias

Bias is average forecast minus average actual, divided by average actual, times 100 so it reads as a percent of actual. A **positive** bias means the forecast is too high on average and inventory inflates, and a **negative** bias means it is too low and the shelf runs out.

I report bias both in percent and in units (average forecast minus average actual, not divided), at item-store over the 28 days and again after the category-store-week rollup. A model can win on MAPE and still be badly biased, which is why both numbers stay on the scorecard.

I am not using the M5 competition metric (WRMSSE) as the decision metric. It is a weighted, scaled error across the whole hierarchy and all ten stores, which is the right score for a Kaggle leaderboard but a poor one for explaining a replenishment miss to a planner. I may compute it later as a footnote, but it is not what this project is built around.

## Baseline and the stronger model

Nothing in this section is fitted. These are the methods Construct is allowed to build, and the reason each one is on the list.

### Baseline: seasonal naive, lag-28

For each item-store and each test day, the forecast is the **actual unit sales on the same weekday four weeks earlier**.

The lag is 28 because 28 is divisible by 7, so the weekday always matches and a Saturday forecast comes from a Saturday. Retail demand repeats every week, Saturday is nothing like Tuesday, and a method that ignores that will lose to a one-line baseline.

It is 28 and not 7 because of the horizon rule. I forecast all 28 days from one origin, the day before the test window, and I can't use actuals from inside that window. A lag-7 forecast for the last day of the horizon would need the actual from seven days earlier, which is still inside the test window and unknown at origin time. A lag-28 forecast for every day in the window only uses the 28 days **before** the window (the last four weeks of training), and those actuals are known, so lag-28 is the seasonal naive that respects the M5 horizon. Lag-7 would only make sense if I updated the forecast every day with new actuals, which I am not doing.

This baseline needs no fitting at all, so if LightGBM can't beat it on WAPE and on bias, the model isn't earning its complexity. It is also a single observation, not an average of the last four weeks, so it shouldn't be called a four-week moving average. That would be a different baseline and it would blur the weekday.

### Stronger model: LightGBM

LightGBM (gradient-boosted trees) gets trained only on features known before the horizon: **lags and rolling history** of unit sales computed from training actuals, **calendar** fields (weekday, month, Walmart week, event name and event type), the California **SNAP** flag `snap_CA` rather than the Texas or Wisconsin ones, and **price**, meaning `sell_price` for that item, store and Walmart week plus a simple change versus a recent week.

The case for it is that one learner can share patterns across 12,196 series, it takes lags and calendar flags without me hand-building a seasonality formula, and it runs fast enough for four stores on a laptop. Construct fits it, Plan doesn't.

I am writing the leakage rule down now so Construct can't "accidentally" break it: a feature for a test day may only use information that would have been known on 2016-04-24. Price for a future Walmart week is allowed only because the posted `sell_prices` row counts as known (the file contains it), and actual units from `d_1914` onward are never a feature.

### Prophet, category level only

Prophet is a check, not the item-level model. I fit it on **category-store-day** series (3 categories × 4 stores = 12 series) as a classic trend plus weekly seasonality comparison. I won't fit Prophet once per item-store, which would mean about 12,196 separate models, because that is too slow at this grain and it gives up the cross-series structure that makes LightGBM the better item-level tool.

The Excel file below is a third view of the same baseline for someone who won't open a notebook, not a fourth modeling approach.

## Excel version

A lot of interviewers open a spreadsheet and nothing else, so Construct adds one workbook. It covers **one category in one store**, and Analyze picks the pair under one rule, which is that the series can't be mostly zeros, so a seasonal pattern is actually visible. FOODS is the likely category, but Plan doesn't pick the store. The workbook has two forecast columns over the same 28-day holdout, the **lag-28 seasonal naive** and one **simple Excel forecast** (Excel's forecast function or something equivalent whose formula a reviewer can see), and it scores them with the same metrics as the Python path, so the spreadsheet and the code can't disagree about a definition.

It is a teaching and interview file, not the model I would trust for 12,196 series.

## Data on hand

Nothing new needs downloading. The raw files already sit in `03-data/01-raw/` and are git-ignored, and [`03-data/README.md`](../03-data/README.md) records the source, the license, the download date (2026-09-28) and the row counts. This is what each file is for:

| File | What it is | How this project uses it |
|---|---|---|
| `sales_train_evaluation.csv` | One row per item-store, with identity columns (`id`, `item_id`, `dept_id`, `cat_id`, `store_id`, `state_id`) and daily unit sales `d_1` to `d_1941` (2011-01-29 to 2016-05-22). 30,490 rows in the full file. | **Target.** Filtered to `state_id = CA` (stores `CA_1` to `CA_4`). The last 28 day columns are the test actuals and the earlier ones are the training actuals. |
| `sales_train_validation.csv` | The same identity columns and item-store rows, but the day columns stop at `d_1913` (2016-04-24). | The training window as its own file. Analyze checks that it matches evaluation on the overlapping days, and if it does I don't need it as a second source of truth. |
| `calendar.csv` | One row per date from 2011-01-29, with `d` (the day column name), `wm_yr_wk`, `weekday`, `wday`, `month`, `year`, event name and type (two slots), and `snap_CA`, `snap_TX`, `snap_WI`. | Joins a `d_` column to a real date and supplies weekday, events and the California SNAP flag. It also defines the Walmart weeks for the executive rollup. |
| `sell_prices.csv` | `store_id`, `item_id`, `wm_yr_wk`, `sell_price`, with one price per item-store-week, not per day. | Price feature only, never the target. A week with no row is a week I have no price for (often a week the item wasn't offered). |
| `sample_submission.csv` | Kaggle's submission template for the unpublished horizon. | **Not used**, because the test actuals are already in the evaluation file. |

`m5-forecasting-accuracy.zip` is just the archive those CSVs came from, not an input to the analysis.

The categories in the file are `HOBBIES`, `HOUSEHOLD` and `FOODS`, with departments under them (`HOBBIES_1`, `HOBBIES_2`, `HOUSEHOLD_1`, `HOUSEHOLD_2`, `FOODS_1`, `FOODS_2`, `FOODS_3`). The executive rollup is by category, but department stays available in case Analyze shows one department behaving differently from the rest of its category.

## Out of scope

**Inventory optimization** (safety stock and reorder points) belongs to project 02, so this plan only states the direction from bias and error to units of inventory. I am also not running **causal promo experiments**: price and event flags can be features, but I won't claim a price change *caused* a sales change, because the data is observational. **All 10 stores, Texas and Wisconsin** stay out, since adding them would just restate the full competition and I don't need them to show store differences. **Dollar-sales forecasts and made-up dollar impact** are out, and so is **the unpublished Kaggle horizon** (`d_1942` to `d_1969`). There is no **second, independent forecast at category-week**, because the executive view is a sum, and **model fitting, hyperparameter search and accuracy tables** don't belong in Plan at all.

## Risks

**Intermittent demand.** Many item-store series sell on only a small share of days. The first rows of the evaluation file, all hobby items, are long runs of zeros with the odd 1 or 2 units, so a point forecast of "0.2 units" is a rate, not a shelf quantity. That is why Analyze has to show the share of zero days by category and store **before** any model gets praised, because a method that predicts zero every day can look fine on a badly defined MAPE while missing every day that matters.

**Zeros and MAPE.** I covered this above, but it matters enough to repeat once: if Construct reports a MAPE without the share of zero-actual days, the number can't be read. WAPE is on the scorecard so those days still count as error.

**SNAP days in California.** `snap_CA` marks the days SNAP benefits are issued in California, and food demand often jumps on those days. It is not the same series as `snap_TX` or `snap_WI`, so a California model that ignores it, or borrows another state's flag, will pile its food error onto the SNAP calendar. The test window itself has ten straight SNAP days in early May 2016. That is a feature of this holdout, not a reason to drop it, but it is a reason for Analyze to plot FOODS against `snap_CA` before Construct fits anything.

**Events in this test window.** Religious and retail holidays fall inside the 28 days, as listed above, and a single 28-day holdout can flatter or punish a model depending on how it handles them. I am not adding more cutoffs in Plan. Instead, I will label the events on the error charts so a bad week doesn't get mistaken for a bad model.

**Partial Walmart weeks.** The executive week runs Saturday to Friday, while this holdout starts on a Monday and ends on a Sunday, so two of the five `wm_yr_wk` values it touches are partial, and summing them as if each were "a week" would understate volume. Analyze flags the partial weeks and the weekly score either marks them or uses complete weeks only, while the daily score uses all 28 days either way.

**Missing prices.** `sell_prices` is weekly and it isn't a complete grid, so an item can be missing a price row for a store-week. Construct may not fill a hole like that with a future actual, or with a price from inside a gap in any way that draws on the test outcome, and Analyze measures how often a California item-store-week has no price.

**A hierarchy that doesn't add up.** I avoid this by construction, since I forecast at the bottom and sum upward. I won't average a weekly model with a daily one and hope they match.

**One holdout.** A single origin can't prove the model works in November the way it does in May, and I accept that. A rolling origin would be a Construct extension, though, not a reason to move the test window, which stays at the last 28 days so the split matches the one M5 itself used between the validation and evaluation files.

## Assumptions

I treat the evaluation file's unit columns as demand. A zero can mean "didn't sell" or "wasn't in stock", and since stockouts aren't visible separately, Analyze shouldn't call every zero a demand zero without saying so. I also assume all four California stores sell the same item list, which follows from the M5 layout (every item appears in every store) and which Analyze confirms on the filtered rows. The forecast origin is the morning of 2016-04-25, with history through 2016-04-24 and no later actuals, and the Walmart week is the unit of rollup because price and the calendar are already keyed to `wm_yr_wk`. Finally, the bar LightGBM has to clear to be kept is beating lag-28 on WAPE without a worse bias, so a model that only wins on unweighted MAPE by fitting noise on tiny items doesn't clear it.

## What Analyze will check

Analyze stays descriptive, so it fits neither LightGBM nor Prophet.

1. **Filter check.** Count rows after filtering `store_id` to `CA_1` to `CA_4`, expecting 12,196, and confirm that no other `state_id = CA` store exists and that item counts match across the four stores.
2. **File agreement.** For those rows, confirm that `sales_train_validation` matches `sales_train_evaluation` on `d_1` to `d_1913`.
3. **Zero-sales share** by store and by category, and by department where a category is mixed, because this is the number that tells me whether MAPE is even a fair headline.
4. **Weekday profile.** Mean units by `wday` for each category, so the weekly repeat that justifies lag-28 is visible.
5. **SNAP.** Mean FOODS units on `snap_CA = 1` days versus other days, by store, next to HOBBIES and HOUSEHOLD, which should move less, and the same plot again for the test window alone, since it is SNAP-heavy.
6. **Events inside the holdout.** Mark 2016-04-30, 2016-05-01, 2016-05-05 and 2016-05-08 on a daily total chart and decide whether any category-store pair is an outlier on those dates before the Excel pair is chosen.
7. **Partial weeks.** Confirm the `wm_yr_wk` split above (11613 and 11617 partial, 11614 to 11616 complete) and decide how the weekly executive table labels them.
8. **Price coverage.** Measure the share of item-store-weeks in the California training span with no `sell_prices` row.
9. **Excel pair.** Pick one category and one store based on the zero-share results and lock that choice in the Analyze write-up.
10. **A printed lag-28 example for one series**, worked by hand or in a sheet, so the baseline definition is visible before any model code exists. It is a worked example of a decision in this plan, not a model comparison.

## What the next stages are for

Analyze writes up the checks above, still without a model leaderboard. Construct builds the lag-28 baseline, LightGBM under the leakage rule, the 12-series Prophet check and the one-category Excel workbook, and reports MAPE (with the zero-day share), volume-weighted MAPE, bias and WAPE. Execute then says what a planner should do with a biased-high versus a biased-low result, in units, and hands inventory policy over to project 02.

Plan stops on purpose before any of that fitting starts. Its value isn't a number, it's the rules, and now that they are written down here, no later result can quietly rewrite them.
