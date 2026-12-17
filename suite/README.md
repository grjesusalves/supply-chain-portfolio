# Supply Chain Intelligence Suite

Run `python suite/build.py` from the repository root with Python 3.10+ and pandas installed. It reads the committed processed tables, checks key figures, writes the standalone project pages and overview, then runs the existing mirror sync. No raw data, browser bundle or CDN is needed. The five project-level build_dashboard scripts remain entry points for individual canonical files. After an individual build run `python 01-visualizations/06-sync_visualizations.py` and then repeat with `--check`.

The shared HTML shell is in build.py. common.js provides chart, table, keyboard and CSV behavior. style.css controls the layout and print output. 0.js holds the overview and 1.js through 5.js hold the five project views. Update the executive copy, benchmark values and validation checks together when source periods change. Headlines and the recommended actions describe the full historical studies.

- Demand uses daily sufficient statistics from all 40,236 item-days. Summing absolute errors before aggregating prevents cancellation in WAPE.
- Inventory uses unrounded item-level simulation results. The source field fill_rate means the unfilled fraction.
- Delivery uses exact line counts. Market filters apply to modes and regions. Model and category results are independent extracts.
- Freight preserves all 6,174 weighed notes and recomputes medians within the selected population. Scenario sensitivity scales the fixed published dollar gap.
- Logistics retains the project's locked figures and separate weekly, distance and state populations. The state map uses [MapSVG](https://mapsvg.com/maps/brazil) via [@svg-maps/brazil](https://www.npmjs.com/package/@svg-maps/brazil), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The library adapted identifiers and attributes. This dashboard adds color, data and interactions.

## Browser checks

For optional regression testing install Playwright for Python and Chromium, then run `python suite/test_suite.py`. Set CHROME to a local Chromium binary if preferred. The suite checks six viewport widths, internal links, sort and search, pagination, CSV downloads, KPI targets, chart controls, print generation, scenario endpoints and cross-filtered figures. Review desktop, mobile and printed output visually after layout changes.
