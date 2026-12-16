# Supply chain analytics portfolio

Five projects answer five supply chain questions, from Walmart demand to Brazilian freight, and underneath all of them sits a single question: what should the person responsible for the shelf, the shipment or the freight bill actually do? I assembled this portfolio as a Business Analytics student at **UMass Amherst**, with **entry-level supply chain analyst** roles in view. Each project follows the PACE framework (Plan, Analyze, Construct, Execute), and each closes with an executive summary written for the person who has to make the decision rather than for the person who wrote the code.

| # | Project | Business question | Dataset | Headline result | Key skills |
|---|---|---|---|---|---|
| 01 | [Demand Forecasting](01-demand-forecasting/) | Forecast 28 days of item-level food demand at Walmart store CA_3 | M5 Forecasting Accuracy (Walmart) | On the CA_3 foods holdout, Apr 25 to May 22, 2016, LightGBM's WAPE is 64.9% against 77.7% for a seasonal naive copy | Time series, feature engineering, forecast accuracy (WAPE and MAPE) |
| 02 | [Inventory Optimization](02-inventory-optimization/) | Set safety stock and reorder points that keep unfilled demand under 5% | Output of Project 01 | 558 class A items hold about 3.0% unfilled with 4,079 units of safety stock, ordering one week of forecast at a time | Inventory policy, service level, simulation in units |
| 03 | [Late Delivery Risk](03-late-delivery-risk/) | Predict and explain late deliveries | DataCo Smart Supply Chain (Mendeley) | 57.3% of deliveries arrive late, and the shipping mode explains it; no classifier beats a rule that knows only the mode | Classification, feature importance, SQL |
| 04 | [Freight Cost Analysis](04-freight-cost-analysis/) | What drives freight cost, and where could money come out | USAID SCMS Shipment Pricing Data | The typical weighed shipment costs $7.26 per kg; Orgenics stays high on air, and the only dollar figure is a $25.8 million upper bound | Regression, cost drivers, spend analysis |
| 05 | [Logistics Dashboard](05-logistics-dashboard/) | Where customers sit relative to sellers, and how distance affects delivery time and freight | Olist Brazilian E-Commerce | 63.8% of items cross a state line, and the extra days sit in transit, 2.0 to 13.2 days, not in seller handling | SQL joins, geographic analysis, interactive HTML dashboard (GitHub Pages) |

## Dashboards

Every project has an interactive dashboard on GitHub Pages, built from that project's processed tables, and the [dashboard index](https://grjesusalves.github.io/supply-chain-portfolio/) lists all five: [01 demand forecasting](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/), [02 inventory optimization](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/), [03 late delivery risk](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/), [04 freight cost analysis](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/) and [05 logistics dashboard](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/). The PNG charts sit in each project's `02-visualizations/` folder, drawn by numbered scripts in `04-src/`. [01-visualizations/](01-visualizations/README.md) gathers every chart and dashboard in the portfolio in one place, as copies that `01-visualizations/06-sync_visualizations.py` keeps in step with each project's canonical folder.

## Repository structure

Every project shares the same layout, and that consistency is not cosmetic: a reader who has navigated one project can navigate all five without a map. Files and folders are numbered, and each number follows one plain rule: reports run in the order the work was done, which is also the order each project's 'Start here' list follows; charts run in the order the reports first use them; and data files run in the order the scripts write them.

```
NN-project/
├── README.md            the project in one page, PACE by PACE
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report
├── 02-visualizations/   dashboard HTML and every chart
├── 03-data/
│   ├── README.md        source, license, download date, file list and row counts
│   ├── 01-raw/          original downloads (git-ignored; 03-data/README.md says how to fetch them)
│   └── 02-processed/    derived tables, numbered in the order the scripts write them
├── 04-src/              Python scripts, numbered in the order they run
└── 05-sql/              SQL definitions and checks, where a project uses SQL
```

## Reproducing

Raw data is not committed, for a mundane reason: the files are too large for the repository. That said, nothing is left to guesswork. Each `03-data/README.md` records the exact source URL and the download command, so every result in this portfolio can be rebuilt from the original source, and checked by anyone who doubts it.
