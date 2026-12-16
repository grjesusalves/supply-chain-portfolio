# Executive summary: CA_3 food inventory

**Decision.** Load the reorder point and safety stock for each of the 558 class A items from `03-data/02-processed/06-policy.csv`, order seven days of each item's mean LightGBM forecast every time, and neither manage by cycle service, debias the forecast nor claim a dollar saving.

Of the **109,870** food units Walmart store CA_3 sold from **2016-04-25 to 2016-05-22**, **88,230**, about **80.3%**, came from **558** items. Those items are class A, and the question was which reorder point and safety stock keep their stockouts under 5% while holding as few units as possible. It is not a short list of bestsellers, given that the category has 1,437 items in all; classes B and C fall outside this decision.

![Share of items vs share of units by class](../02-visualizations/05-items_vs_units_by_class.png)

## What the holdout showed

Of the **88,230** units demanded, the policy leaves about **2,682** unfilled, an unfilled share of about **3.0%**, comfortably under the 5% cap. Not one class A item missed the cap, and even the tightest, `FOODS_2_266` at about 4.99%, stays under it.

![Unfilled share by class A item](../02-visualizations/07-unfilled_share_by_item.png)

Units held are units, not money. Average on-hand across the 558 items adds up to about **14,461**; safety stock adds up to **4,079** and half the order quantity to **10,541.5**, which together give textbook units held of **14,620.5**. **193** items need no safety stock at all, and the other **365** need a positive integer. The order quantity is seven days of each item's mean forecast in whole units, not a cost formula.

## What not to conclude

Cycle service is not 95%. Of **2,819** replenishment cycles, **601** had a stockout, about **21%**, which leaves about **79%** without one. A typical item, moreover, has only **4** cycles in this 28-day window, so that percentage rests on a thin count. The constraint actually met is the share of units unfilled, and that is what the shelf should be managed to.

No dollar saving is claimed, because the files record no unit cost, holding cost rate or order cost.

Three assumptions sit beneath these numbers and deserve saying plainly. First, the lead time is an assumed **7 days**, since the data records none. Second, unmet demand is a lost sale, and an order goes out whenever the inventory position reaches the reorder point. Third, the shelf opened on 2016-04-25 already at the reorder point, with the first receipt on 2016-05-02, and a different opening balance, which I did not test, would change both the unfilled units and the units held. This is therefore a forward rule scored on one window, not a rebuild of what the store actually held.

The forecast was used as it stands. On class A it runs low rather than high, by about **5,021** units or about **5.7%**, yet it should not be debiased before ordering, because the safety stocks were sized against it. That is also why the largest safety stock in the file, **193** units, belongs to `FOODS_3_681`, whose forecast is low, while the busiest item, `FOODS_3_090`, carries only 38.

![Safety stock against volume and against the forecast miss](../02-visualizations/08-safety_stock_vs_forecast_miss.png)

I did not run Excel Solver. The quantities come from a Python search over whole-number safety stocks, written into `01-reports/07-construct-solver.xlsx`. The [interactive dashboard](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) looks up any class A item.

The policy meets its cap with room to spare on units, though not on cycles, and it should be adopted on exactly those terms. The planner page is [Execute](04-execute.md), and the longer story is the [business report](06-business-report.md).
