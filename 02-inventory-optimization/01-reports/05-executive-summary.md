# Executive summary: CA_3 food inventory

**Decision.** Set the reorder point and safety stock for each of the 558 class A items to the values already in `03-data/02-processed/06-policy.csv`, order seven days of that item's mean LightGBM forecast each time, and don't manage by cycle service, debias the forecast or claim a dollar saving.

The question was which reorder point and safety stock keep stockouts under 5% while holding as few units as possible, for the top food items at Walmart store CA_3. "Top" has a precise meaning here: class A from the holdout **2016-04-25 to 2016-05-22**, which is **558** items and **88,230** units, about **80.3%** of the **109,870** food units sold in that window. That isn't a short list of bestsellers, though, since the category has 1,437 food items in all, and classes B and C fall outside this decision.

![Share of items vs share of units by class](../02-visualizations/05-items_vs_units_by_class.png)

## What the holdout showed

Of the **88,230** units demanded, the policy leaves about **2,682** unfilled, so the unfilled share is about **3.0%**, comfortably under the 5% cap, and about **97.0%** of units were sold. Not one class A item missed the cap, and even the tightest one, `FOODS_2_266` at about 4.99%, stays under it.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

Units held are units, not money. Average on-hand across the 558 items adds up to about **14,461**, safety stock adds up to **4,079** and half the order quantity to **10,541.5**, which together give textbook units held of **14,620.5**. **193** of the 558 items need no safety stock at all and the other **365** need a positive integer. The order quantity is just seven days of each item's mean forecast in whole units, not a cost formula.

## What not to conclude

Cycle service isn't 95%. Of **2,819** replenishment cycles, **601** had a stockout, about **21%**, which leaves about **79%** of cycles with no stockout. A typical item also only has **4** cycles in this 28-day window, so that percentage rests on a thin count. The constraint that was actually met is the share of units unfilled, and that is what the shelf should be managed to.

I don't claim dollar savings, because the files have no unit cost, holding cost rate or order cost and the result names no supplier. Fewer units held is the objective I used, and it can't honestly be presented as a dollar figure.

There are assumptions under these numbers that deserve saying plainly. The lead time is an assumed **7 days**, since the data records none. Unmet demand is a lost sale, and an order goes out whenever the inventory position reaches the reorder point. The shelf opened on 2016-04-25 already at the reorder point, with the first receipt on 2016-05-02, and I didn't test a different opening balance even though it would change both the unfilled units and the units held. So this is a forward rule scored on one window, not a rebuild of what the store actually held.

The forecast was used as it is. On these class A items it runs low rather than high, by about **5,021** units or about **5.7%**, but it shouldn't be debiased before ordering, because the safety stocks were sized against the forecast as it stands. That is also why the biggest safety stock in the file, **193** units, belongs to `FOODS_3_681`, whose forecast is low, while the busiest item, `FOODS_3_090`, carries only 38.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

I didn't run Excel Solver. The quantities come from a Python search over whole-number safety stocks, written into `01-reports/07-construct-solver.xlsx`, and this page doesn't recompute them. The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) lets you look up any class A item.

So the policy meets its cap with room to spare on units, though not on cycles, and it should be adopted on exactly those terms. The planner page is [04-execute.md](04-execute.md) and the longer story is the [business report](06-business-report.md).
