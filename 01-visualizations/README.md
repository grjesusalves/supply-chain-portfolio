# Visualizations: every chart in the portfolio

Five projects produced five interactive dashboards and 38 PNG charts, and this folder gathers all of them in one place, one subfolder per project, each with its own gallery. The files here are copies. Each project's own `02-visualizations/` folder is the canonical home, because that is where its numbered scripts write, and [06-sync_visualizations.py](06-sync_visualizations.py) mirrors those folders into this one and copies each dashboard to `docs/` for GitHub Pages. Therefore, a chart is never edited here; it is redrawn in its project and synced.

| Project | Gallery | Live dashboard |
|---|---|---|
| 01. Demand forecasting | [01-demand-forecasting/](01-demand-forecasting/README.md) | [Open](https://grjesusalves.github.io/supply-chain-portfolio/01-demand-forecasting/) |
| 02. Inventory optimization | [02-inventory-optimization/](02-inventory-optimization/README.md) | [Open](https://grjesusalves.github.io/supply-chain-portfolio/02-inventory-optimization/) |
| 03. Late delivery risk | [03-late-delivery-risk/](03-late-delivery-risk/README.md) | [Open](https://grjesusalves.github.io/supply-chain-portfolio/03-late-delivery-risk/) |
| 04. Freight cost analysis | [04-freight-cost-analysis/](04-freight-cost-analysis/README.md) | [Open](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/) |
| 05. Logistics dashboard | [05-logistics-dashboard/](05-logistics-dashboard/README.md) | [Open](https://grjesusalves.github.io/supply-chain-portfolio/05-logistics-dashboard/) |

To refresh the mirrors after a project's scripts run, and then to confirm that nothing drifted:

```bash
python3 01-visualizations/06-sync_visualizations.py
python3 01-visualizations/06-sync_visualizations.py --check
```
