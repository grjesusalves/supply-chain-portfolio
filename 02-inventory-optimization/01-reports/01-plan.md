# Plan: CA_3 food inventory policy (reorder point and safety stock)

PACE stage: **Plan**. This page settles the question, the scope, what the policy words mean and how a later stage keeps score. It computes no reorder point, no safety stock, no order quantity and no holding cost, because those belong to Analyze and Construct.

Read this page first and then the decisions at the bottom, which are the part the later stages actually lean on.

## Business question

For our top products, what reorder point and safety stock minimize holding costs while keeping stockouts under 5%?

That is the question the project started with, and the decisions at the end pin down two of its words: what I minimize is units held, not dollars, and the stockout cap is a unit fill rate. Project 1 answered a different question, which was how many units each FOODS item at store CA_3 would sell on each day of the holdout. A forecast feeds replenishment, but it isn't the replenishment decision, because someone still has to decide when to order and how many extra units to keep so an ordinary miss doesn't empty the shelf. That decision is this project, so the LightGBM forecast from Project 1 is the demand I plan from, not the answer.

## What the policy words mean

A **reorder point** is the inventory position that triggers a purchase order. Inventory position means units on hand plus units already on order, not whatever happens to be on the shelf at a given minute, so when the position falls to the reorder point I order instead of waiting for the shelf to empty. In the usual continuous-review form, the reorder point is expected demand over the lead time plus safety stock, with expected demand coming from the planning forecast. It is not the order quantity.

**Safety stock** is the margin of units above that expected lead-time demand. Its job is to absorb ordinary surprises, like a day that outsells the forecast or a delivery that shows up late, and it isn't stock I expect to sell. Every unit of it sits in the back room and costs money to hold, which means a bigger cushion buys fewer stockouts at a higher holding cost, and that trade-off is the reason this project exists.

The forecast I plan from runs **high**, not low. On the holdout, LightGBM beat the seasonal naive baseline on WAPE (64.9% against 77.7%) while running about 2.6% high in units. A high forecast already acts a bit like extra inventory, since the plan expects more sales than happened, so sizing safety stock as if the forecast were unbiased, let alone low, would stack a buffer on top of a forecast that is already above actual. That is why I use the forecast as it is and don't build safety stock as if it were low.

The **order quantity** is how many units to order once the reorder point is hit. The textbook answer is the economic order quantity (EOQ), which balances an order cost against a holding cost, but M5 has neither cost and I chose not to simulate dollar costs, so I don't use EOQ here. The order quantity is 7 days of the LightGBM forecast, which is one lead time of supply, in units, and it isn't a cost optimum. Order quantity and safety stock also aren't substitutes, because a store can order a sensible batch and still stock out if its reorder point is too low, so safety stock is the one lever the later search is allowed to move.

A **5% stockout cap** treats service as a constraint, not as a goal of perfect availability. Among the policies that stay under the cap, I want the one holding the fewest units, so a policy that almost never stocks out while holding a big buffer fails whenever a smaller buffer would still have stayed under 5%.

"Under 5%" isn't a formula yet, though, because the same words can describe three different scores that don't rank policies the same way. A **cycle service level** counts replenishment cycles, so under 5% means fewer than one cycle in twenty sees any stockout, even a one-unit miss. A **day-level stockout rate** counts the days the item is unavailable. A **unit fill rate** counts units, so under 5% means I fail to fill fewer than 5% of the units demanded. One bad day on a huge item barely moves a cycle count but moves a fill rate a lot. So the cap is a **unit fill rate** under 5%, and cycle service and the day-level stockout rate get reported next to it, not instead of it. A normal-distribution factor for 95% cycle service is one textbook reading, but it isn't this cap, and I haven't shown that lead-time demand is normal, so no service factor is calculated here.

The skill underneath all of this is the **trade-off between units held and service level**: fix how stockouts are measured (unit fill rate), fix the cap (5%), and only then spend inventory.

## Scope

In scope are store **CA_3**, category **FOODS**, and the **1,437** items in the Project 1 holdout file. The holdout window, **2016-04-25 to 2016-05-22**, is the period a policy gets checked on later, and 1,437 items × 28 days gives the file's **40,236** rows. The "top products" come from a rule I already fixed, ABC on unit volume using actual holdout units, where class A is the set of items that together reach 80% of holdout units (not retail value, and not a fixed count picked in advance). Analyze applies the rule, so this plan doesn't list the items. Each chosen item gets one policy, a reorder point, a safety stock and an order quantity of 7 days of the LightGBM forecast, and the objective is units held (cycle stock plus safety stock) under a unit fill rate cap of 5%.

Out of scope are HOBBIES, HOUSEHOLD, the other California stores, Texas and Wisconsin. So is a new demand forecast or a dollar-sales forecast, since Project 1 already built the unit forecast this policy uses, and so are multi-echelon inventory, warehouses and transfers between stores, because the M5 files show no distribution center. I won't claim that a price or a SNAP day caused a sales change; the calendar stays available in case a lead time covers a SNAP stretch, but it isn't a second model. And this file contains no computed policy at all, so no reorder point, safety stock, Solver solution or simulation result.

## Data I will use

There is no new download, because Project 2 reads Project 1. I checked the forecast file's columns, the Project 1 data notes and the headers of the two raw files a cost model would join, and the raw CSVs stay git-ignored.

The planning file is `01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`.

| Column | What it is |
|---|---|
| `item_id` | The FOODS item |
| `day` | The holdout date |
| `actual` | Units that sold that day |
| `baseline` | Project 1's seasonal naive, the same weekday four weeks earlier |
| `lgbm` | The LightGBM forecast, in units per day |

Every one of those is **daily unit sales, not dollars**. The planning forecast is **`lgbm`**, `baseline` is the comparison Project 1 already ran, and `actual` is what a later simulation scores a policy against. Treating `actual` as the demand I "expected" would mean planning with information no buyer had on 2016-04-24.

The five items with the most actual holdout units are context, not the assortment:

| Item | Holdout units (`actual`) |
|---|---|
| FOODS_3_090 | 3,357 |
| FOODS_3_586 | 1,883 |
| FOODS_3_120 | 1,617 |
| FOODS_3_252 | 1,405 |
| FOODS_3_681 | 1,253 |

A high-volume item isn't automatically worth a deep safety stock study if its forecast barely misses, while a smaller item can matter a lot if its misses are wide. ABC hasn't been run yet, so these five aren't selected.

Two more Project 1 files stay available for later stages, still in `01-demand-forecasting/03-data/01-raw/` and still uncommitted. `sell_prices.csv` holds `store_id`, `item_id`, `wm_yr_wk` and `sell_price`, the weekly shelf price per item-store-week, which is what the shopper paid. `calendar.csv` holds the date, Walmart week, weekday, event names and SNAP flags including `snap_CA`, so it can date the holdout, but it carries no supplier dates. The sales history in `sales_train_evaluation.csv` is what Project 1 already used, and the processed forecast file is enough for the holdout check, so I don't copy the raw sales file here.

## What I don't have

I looked for the following in the forecast columns, in `sell_prices.csv`, in `calendar.csv` and in the Project 1 data notes, and none of them are there. There is no **unit cost**, meaning what the retailer paid, and `sell_price` isn't that, so I won't use it as a stand-in or apply a cost-to-price ratio. There is no **holding cost rate** and no **order cost**, so there is nothing to build a dollar EOQ from. There is no **lead time** in days from order to receipt, and no record of how much it varies, so my working lead time is an assumed 7 days, fixed, not a column I found. Finally, there is no on-hand inventory, receipts or open purchase orders, so I can't rebuild the position CA_3 actually held in April 2016, which means the later policy is a forward rule scored on holdout demand rather than an account of what the store did.

A dollar holding cost written now would be a made-up number, so later stages compare policies in **units of inventory**, and I won't claim any dollar savings.

## How I will keep score

Construct runs two tests, and I define them here so the definitions can't drift.

**Stockouts under 5%.** The constraint is the unit fill rate, so on the holdout the simulated policy has to fill all but under 5% of the units demanded for the chosen items. I check it with a simple simulation rather than the formula alone, because the formula can promise 95% cycle service and still fail on lumpy food demand, on a forecast that sits high, or over a 28-day window. Cycle service and the day-level stockout rate are reported next to the fill rate but never replace the cap.

**Units held, minimized.** Among the policies that pass the cap, I keep the one holding the fewest units, cycle stock (about half the order quantity in the textbook average) plus safety stock. There is no dollar ranking. A policy that stocks out past the cap fails, and so does a policy that sits far under the cap with a big buffer if a smaller buffer would still clear 5%. WAPE isn't this project's score, since it already judged the forecast.

## Method I intend

Nothing below is calculated yet. These are the skills the later stages show, and why each one is on the list.

**ABC analysis** picks the top products by unit volume, using actual holdout units, with class A as the items that together reach 80% of holdout units. That is where a bad reorder point is expensive to explain, while class C is where a full safety stock write-up is hard to justify. Analyze shows the cumulative share and names the items that cross 80%.

**Safety stock math** turns uncertainty into a unit buffer. The textbook form multiplies the spread of demand over the lead time by a service factor tied to the cap, and that spread should come from this holdout's forecast errors (`lgbm` against `actual`), not from a guessed standard deviation. Since lead time is a fixed 7 days, only demand uncertainty goes in, and the forecast is used as it is, with its 2.6% high bias left in place.

**Order quantity** is 7 days of the LightGBM forecast in units, and I won't simulate an order cost or holding cost just to make an EOQ formula print. Solver doesn't change it.

**Simulation** is the check on the 5% cap. Python replays each chosen item, applying the reorder point, consuming demand, receiving the order after the assumed lead time, and counting stockouts and average inventory. Construct says whether the demand path is the holdout's `actual` series or a resample of residuals around `lgbm`. The simulation checks the formula, it isn't a new forecasting model.

**Excel Solver** shows the units versus service trade-off in a workbook an interviewer can open, using the same definitions as the Python path. Solver can only change safety stock, lowering units held without crossing a 5% unit fill rate, and it doesn't touch the order quantity or forecast anything.

## Assumptions the later stages have to write down

Expected daily demand is the LightGBM forecast as it is, and its high bias of about 2.6% of units stays in, even though the holdout that scores the policy is the same one that shows the bias. A zero in `actual` means zero units recorded as sold, which could be a true zero or a stockout Project 1 couldn't see, and I still can't tell the two apart. Review is continuous, because periodic review uses a different formula and I won't mix them.

The lead time is 7 days, one number, and it is an assumption since the data has no lead time, so there is no 3-day and 14-day scenario grid. It is also fixed, with no variability and no supplier history, and demand uncertainty over the lead time comes from the holdout errors. I will check whether those errors are close enough to normal for a service factor formula, and if they aren't, the simulation is the number I trust.

Unmet demand is a lost sale throughout the simulation. There is no case pack, supplier minimum or capacity limit unless I add one and say so, and there is one store, so a miss at CA_3 isn't filled from CA_1. The objective stays in units. The test rests on one 28-day origin, so a policy that survives May 2016 isn't proven for a holiday quarter, which I accept the same way Project 1 did. Holdout actuals score the policy, they never refit the forecast.

## What this stage does not do

This stage doesn't name the class A items, even though the rule is fixed. It produces no standard deviation, service factor, safety stock or reorder point, no order quantity, no Solver model, no simulation, no dashboard and no edit to the Project 1 forecast. Analyze stays descriptive, applying the class A rule and showing volume concentration and the size and direction of forecast errors without reopening the decisions below, then Construct builds the quantities, the workbook and the simulation, and Execute says what a planner should change.

## Decisions

These were open questions and they are now decided. The plan doesn't turn them into quantities, and it adds no number that isn't in this list.

1. **Top products.** ABC on unit volume using actual holdout units, with class A as the items that together reach 80% of holdout units.
2. **Stockout cap.** A unit fill rate under 5% is the constraint, with cycle service and the day-level stockout rate reported next to it.
3. **Lead time.** 7 days, one number, explicitly an assumption, with no 3-day and 14-day grid.
4. **Lead time variability.** None, and no supplier history.
5. **Unit value.** The analysis stays in units, with no `sell_price` stand-in and no cost-to-price ratio.
6. **Holding cost rate and order cost.** Neither is used, because I chose not to simulate dollar costs, so there is no dollar EOQ. The order quantity is 7 days of the LightGBM forecast (one lead time of supply), in units.
7. **Forecast bias.** The LightGBM forecast is used as it is, and its high bias of about 2.6% of units isn't removed.
8. **Review policy.** Continuous review, so an order goes out when the inventory position hits the reorder point.
9. **Unmet demand.** Lost sales.
10. **What Solver may change.** Safety stock only, with units held (cycle stock plus safety stock) as the objective and a unit fill rate under 5% as the constraint.

I won't claim dollar savings, because without a unit cost, a holding cost rate or an order cost there is no honest way to turn units held into dollars. What the plan does promise is narrower but easy to defend, which is a policy measured honestly in units against a clear service cap.
