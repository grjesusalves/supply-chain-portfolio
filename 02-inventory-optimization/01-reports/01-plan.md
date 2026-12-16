# Plan: CA_3 food inventory policy (reorder point and safety stock)

Project 01 left behind a LightGBM forecast for 1,437 food items at Walmart store CA_3, accurate on volume and about 2.6% high in total, and this page decides how that forecast becomes a reorder point and a safety stock. It settles the question, the scope, the meaning of the policy terms and the way the policy is scored; it computes no reorder point, no safety stock, no order quantity and no holding cost.

The [decisions at the bottom](#decisions) are the part on which everything after this page leans.

## Business question

For our top products, what reorder point and safety stock minimize holding costs while keeping stockouts under 5%?

That is the question the project began with, and two of its words need pinning down: what I minimize is units held, not dollars, and the stockout cap is a unit fill rate. Project 01 answered a different question, namely how many units each FOODS item at CA_3 would sell on each holdout day. A forecast feeds replenishment, but it is not the replenishment decision; someone must still decide when to order and how many extra units to keep so that an ordinary miss does not empty the shelf. That decision is this project. The LightGBM forecast is therefore the demand I plan from, not the answer.

## What the policy terms mean

A **reorder point** is the inventory position that triggers a purchase order. Inventory position means units on hand plus units already on order, not whatever sits on the shelf at a given minute; when the position falls to the reorder point, I order rather than wait for the shelf to empty. In the usual continuous review form, the reorder point equals expected demand over the lead time plus safety stock, with expected demand taken from the planning forecast.

**Safety stock** is the margin of units above that expected lead time demand. It absorbs ordinary surprises, such as a day that outsells the forecast, and it is not stock I expect to sell. Every unit of it sits in the back room and costs money to hold; a larger cushion therefore buys fewer stockouts at a higher holding cost. That trade-off is the reason this project exists.

The forecast I plan from runs **high**, not low. On the holdout, LightGBM beat the seasonal naive on WAPE, 64.9% against 77.7%, while running about 2.6% high in units. A high forecast already behaves a little like extra inventory, since the plan expects more sales than occurred; sizing safety stock as though the forecast were unbiased, let alone low, would stack a buffer on top of a forecast already above actual. I therefore use the forecast as it stands.

The **order quantity** is how many units to order once the reorder point is reached. The textbook answer, the economic order quantity, balances an order cost against a holding cost; M5 records neither, and I chose not to invent them. The order quantity is therefore 7 days of the LightGBM forecast, one lead time of supply, in units. It is a rule, not a cost optimum. Moreover, order quantity and safety stock are not substitutes, because a store can order a sensible batch and still stock out if its reorder point is too low; safety stock is thus the one lever the search moves.

A **5% stockout cap** treats service as a constraint rather than as a goal of perfect availability. Among the policies under the cap, I want the one that holds the fewest units, so a policy that almost never stocks out while holding a large buffer fails whenever a smaller buffer would also have stayed under 5%.

'Stockouts under 5%' can be scored in three ways, and they do not rank policies alike. A **cycle service level** counts replenishment cycles, so under 5% means fewer than one cycle in twenty sees any stockout, even a one-unit miss. A **day-level stockout rate** counts the days an item is unavailable. A **unit fill rate** counts units, so under 5% means failing to fill fewer than 5% of the units demanded. One bad day on a large item barely moves a cycle count, yet it moves a fill rate considerably. The cap is therefore a **unit fill rate** under 5%, with cycle service and the day-level rate reported beside it, not instead of it. A normal-distribution factor for 95% cycle service is one textbook reading, but it is not this cap, and I have not shown that lead time demand is normal; no service factor is computed here.

The skill underneath all of this is the **trade-off between units held and service**: fix how stockouts are measured, fix the cap, and only then spend inventory.

## Scope

In scope are store **CA_3**, category **FOODS** and the **1,437** items in the project 01 holdout file. The holdout window, **2016-04-25 to 2016-05-22**, is the period on which the policy is tested, and 1,437 items over 28 days gives the file's **40,236** rows. The 'top products' come from a rule fixed in advance: ABC on unit volume, using actual holdout units, where class A is the set of items that together reach 80% of holdout units, rather than retail value or a count picked beforehand. Each chosen item receives one policy, that is, a reorder point, a safety stock and an order quantity of 7 days of forecast, and the objective is units held, cycle stock plus safety stock, under the 5% cap.

Out of scope are HOBBIES, HOUSEHOLD, the other California stores, Texas and Wisconsin; so is any new forecast, given that project 01 already built the unit forecast this policy uses; and so are warehouses and transfers between stores, because the M5 files show no distribution center. Nor will I claim that a price or a SNAP day caused a sales change.

## Data

Project 02 reads project 01, so there is no new download. The planning file is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`.

| Column | What it is |
|---|---|
| `item_id` | The FOODS item |
| `day` | The holdout date |
| `actual` | Units that sold that day |
| `baseline` | Project 1's seasonal naive, the same weekday four weeks earlier |
| `lgbm` | The LightGBM forecast, in units per day |

Every one of those columns is **daily unit sales, not dollars**. The planning forecast is **`lgbm`**; `baseline` is the comparison project 01 already ran; and `actual` is what the simulation scores a policy against. Treating `actual` as the demand I 'expected' would mean planning with information no buyer held on 2016-04-24.

The five items with the most actual holdout units are context, not the assortment.

| Item | Holdout units (`actual`) |
|---|---|
| FOODS_3_090 | 3,357 |
| FOODS_3_586 | 1,883 |
| FOODS_3_120 | 1,617 |
| FOODS_3_252 | 1,405 |
| FOODS_3_681 | 1,253 |

A high-volume item does not automatically deserve a deep safety stock study if its forecast barely misses, whereas a smaller item can matter a great deal if its misses are wide. ABC has not yet been run, so these five are not selected.

Two more project 01 files remain available, still git-ignored in `01-demand-forecasting/03-data/01-raw/`. `sell_prices.csv` holds the weekly shelf price per item and store, which is what the shopper paid; `calendar.csv` dates the holdout but carries no supplier dates.

## What I do not have

I searched the forecast columns, `sell_prices.csv`, `calendar.csv` and the project 01 data notes, and four things are absent. There is no **unit cost**, that is, what the retailer paid, and `sell_price` is not that, so I will neither use it as a stand-in nor apply a cost-to-price ratio. There is no **holding cost rate** and no **order cost**. There is no **lead time** from order to receipt, nor any record of how it varies, so the working lead time is an assumed 7 days, fixed. Finally, there is no on-hand inventory, receipt or open purchase order, so I cannot rebuild the position CA_3 actually held in April 2016; the policy is therefore a forward rule scored on holdout demand, not an account of what the store did.

Given those gaps, every comparison stays in **units of inventory**. No dollar savings are claimed anywhere in this project.

## How the policy is scored

**Stockouts under 5%.** The constraint is the unit fill rate: on the holdout, the simulated policy must fill all but under 5% of the units demanded for the chosen items. I test it with a simulation rather than with the formula alone, because a formula can promise 95% cycle service and still fail on lumpy food demand, on a high forecast or over a 28-day window.

**Units held, minimized.** Among the policies that pass the cap, I keep the one that holds the fewest units, cycle stock (about half the order quantity on the textbook average) plus safety stock. A policy that breaks the cap fails, and so does a policy far under the cap whose buffer could be smaller and still clear 5%.

## Method

Nothing below is calculated on this page.

**ABC analysis** selects the top products by unit volume, because class A is where a poor reorder point is expensive to explain and class C is where a full safety stock study is hard to justify.

**Safety stock math** turns uncertainty into a unit buffer. The textbook form multiplies the spread of demand over the lead time by a service factor tied to the cap, and that spread should come from this holdout's forecast errors, `lgbm` against `actual`, rather than from a guessed standard deviation. Since the lead time is fixed, only demand uncertainty enters. In the event the formula served only as a benchmark: Construct tested it item by item, it failed the cap on 186 items, and safety stock was set by a direct search instead.

**Simulation** is the test of the 5% cap. Python replays each chosen item, applying the reorder point, consuming demand, receiving each order after the assumed lead time, and counting stockouts and average inventory. It checks the formula; it is not a new forecasting model.

**Excel Solver** was meant to show the trade-off between units and service in a workbook any reader can open, using the same definitions as the Python path, with safety stock as the only cell it may change. The workbook, `07-construct-solver.xlsx`, was built on exactly that setup, but Solver itself was never run, because no Solver binary was available; the decision cells hold the Python search result instead.

## Assumptions

Expected daily demand is the LightGBM forecast as it stands. A zero in `actual` means zero units recorded as sold, which may be a true zero or a stockout project 01 could not see. Review is continuous, because periodic review uses a different formula and I will not mix the two. The lead time is 7 days, one number, an assumption without variability or supplier history; demand uncertainty over that lead time comes from the holdout errors, and if those errors are not close enough to normal for a service factor, the simulation is the number I trust.

Unmet demand is a lost sale. There is no case pack, supplier minimum or capacity limit, and there is one store, so a miss at CA_3 is not filled from CA_1. The test rests on one 28-day origin, so a policy that survives May 2016 is not proven for a holiday quarter. Holdout actuals score the policy; they never refit the forecast.

## What the plan leaves out

The plan names no class A item, although the rule is fixed, and it produces no standard deviation, service factor, safety stock, reorder point, Solver model, simulation or dashboard.

## Decisions

These were open questions, and they are now closed.

1. **Top products.** ABC on unit volume using actual holdout units, with class A as the items that together reach 80% of those units.
2. **Stockout cap.** A unit fill rate under 5% is the constraint, with cycle service and the day-level stockout rate reported beside it.
3. **Lead time.** 7 days, one number, explicitly an assumption.
4. **Lead time variability.** None.
5. **Unit value.** The analysis stays in units, with no `sell_price` stand-in.
6. **Holding cost rate and order cost.** Neither is used; the order quantity is 7 days of the LightGBM forecast, in units.
7. **Forecast bias.** The forecast is used as it stands.
8. **Review policy.** Continuous review.
9. **Unmet demand.** Lost sales.
10. **What Solver may change.** Safety stock only, minimizing units held under a unit fill rate below 5%.

The promise is narrower than a dollar saving, but it is defensible: a policy measured honestly in units against a clear service cap.
