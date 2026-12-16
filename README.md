# Supply Chain Analytics Portfolio

Five projects, one discipline — and a single question underneath all of them: what should the person responsible for the shelf, the shipment or the freight bill actually do next? This portfolio was assembled by a Business Analytics student at **UMass Amherst** with **entry-level Supply Chain Analyst** roles in view. Each project follows the PACE framework (Plan, Analyze, Construct, Execute), and each closes with an executive summary written for the person who has to make the decision rather than for the person who wrote the code.

| # | Project | Business question | Dataset | Key skills |
|---|---|---|---|---|
| 01 | [Demand Forecasting](01-demand-forecasting/) | Forecast 28-day item-store demand for Walmart | M5 Forecasting Accuracy (Walmart) | Time series, feature engineering, forecast accuracy (WRMSSE/MAPE) |
| 02 | [Inventory Optimization](02-inventory-optimization/) | Set safety stock / reorder points / EOQ for target service level | Output of Project 01 | Inventory policy, service level, cost trade-offs |
| 03 | [Late Delivery Risk](03-late-delivery-risk/) | Predict and explain late deliveries | DataCo Smart Supply Chain (Mendeley) | Classification, feature importance, SQL |
| 04 | [Freight Cost Analysis](04-freight-cost-analysis/) | What drives freight cost and where to save | USAID SCMS Shipment Pricing Data | Regression, cost drivers, spend analysis |
| 05 | [Logistics Dashboard](05-logistics-dashboard/) | Where customers sit relative to sellers, and how distance affects delivery time and freight | Olist Brazilian E-Commerce | SQL joins, geographic analysis, interactive HTML dashboard (GitHub Pages) |

## Repository structure
Consistency is not a cosmetic choice here. Every project shares the same layout, which means that a reader who has navigated one project can navigate all five without a map:
```
NN-project/
├── README.md          # executive summary (PACE)
├── 03-data/
│   ├── README.md      # source, license, download date, file list, row counts
│   ├── raw/           # original downloads (git-ignored — see 03-data/README.md to re-download)
│   └── processed/     # cleaned / derived data
├── notebooks/  05-sql/  04-src/  01-reports/  02-visualizations/  02-visualizations/
```

## Reproducing
Raw data is not committed, and the reason is mundane: the files are simply too large for the repository. That said, nothing is left to guesswork. Each `03-data/README.md` records the exact source URL and the download command, which means that every result in this portfolio can be rebuilt from the original source — and checked by anyone who doubts it.
