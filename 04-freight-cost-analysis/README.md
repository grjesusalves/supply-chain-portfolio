# 04. Freight cost analysis: USAID SCMS shipments

**Live dashboard:** [https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/)

On 6,174 weighed shipments of HIV medicines and lab supplies, the median freight was 7.26 USD per kilogram, while the mean, 38.93 USD, belonged to a tail that includes a single 4 kg air charter that cost 124,351 USD in freight, about 31,088 USD per kilogram. The question was what drives freight cost across modes, vendors and countries, and where money could come out. The answer is weight and mode first, one vendor second, and no country at all; the only dollar figure is an upper bound on a what-if, not a saving.

## Start here

The reports are numbered in the order the work was done, and the list below follows those numbers. A reader in a hurry can open the [executive summary](01-reports/05-executive-summary.md) alone, since it stands on its own.

1. This README, which gives the question and the main findings.
2. [01-reports/01-plan.md](01-reports/01-plan.md), the question, the rules and the reasoning behind each choice.
3. [01-reports/02-analyze.md](01-reports/02-analyze.md), the data cleaning, the median rates and the mode, vendor and country comparisons.
4. [01-reports/03-construct.md](01-reports/03-construct.md), the regression.
5. [01-reports/04-execute.md](01-reports/04-execute.md), the savings what-if.
6. [01-reports/05-executive-summary.md](01-reports/05-executive-summary.md), the story and the recommendation on one page.
7. [01-reports/06-business-report.md](01-reports/06-business-report.md), the full write-up.
8. [02-visualizations/](02-visualizations/README.md), the dashboard (file 01) and every chart in one place, together with the [live dashboard](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/), which has a mode picker and sortable vendor tables.
9. [03-data/README.md](03-data/README.md), where the data came from and where the download goes.
10. The code in [04-src/](04-src/), numbered in the order it runs, and the rate checks in [05-sql/01-kpi_freight.sql](05-sql/01-kpi_freight.sql).

## Executive summary

**Business question.** What drives freight cost per kilogram and per shipment, across mode, country, vendor, INCO term and weight, and where can freight spend be reduced?

**Result.** Air's weighed median is 10.02 USD per kilogram, against truck at 2.50 USD and ocean at 1.68 USD. A log model that holds weight constant puts truck about 36% below air and air charter about 66% above it; that 66%, however, shrinks to about 21% once rates above the weighed-set 95th percentile are dropped. Orgenics stays about 77% higher, with 599 of its 600 model rows on air. No country keeps an uncontrolled lead, and ocean's cheap median is tangled with DDP terms, on 193 of 282 ocean model rows.

**Recommendation.** Describe a typical shipment by the median, not the mean, and challenge Orgenics on air. Plan on neither the 66% charter gap nor ocean's low median, and treat every dollar figure as an upper bound.

**What it does not cover.** The 593 included-in-price and 239 invoiced-separately shipments are absent from every rate, rather than zeroed, and the prices are historical, delivered from 2006-05-02 to 2015-09-14.

## Data

[03-data/README.md](03-data/README.md) gives the source, the license and the file inventory.

## Approach (PACE: Plan, Analyze, Construct, Execute)

**Plan** ([01-plan.md](01-reports/01-plan.md)) fixes the question, the shipment grain and the freight metrics that deserve trust, before any rate exists.

**Analyze** ([02-analyze.md](01-reports/02-analyze.md)) records that the raw-string gate failed, adopts the Yes line of each delivery note as the accepted rule on 2026-09-29, and publishes median freight per kilogram on the weighed set, with the mean beside it.

**Construct** ([03-construct.md](01-reports/03-construct.md)) fits OLS of log freight per kilogram on the weighed shipments that carry a named mode, and prices no scenario.

**Execute** ([04-execute.md](01-reports/04-execute.md), the [executive summary](01-reports/05-executive-summary.md) and the [business report](01-reports/06-business-report.md)) supplies the heavy-air what-if and the recommendation.

## Key findings

On the weighed set, median freight per kilogram is 7.26 USD on 6,174 shipments, against a mean of 38.93 USD, so the mean describes the tail rather than a typical shipment; the 95th percentile alone is 67.65 USD. Botswana leads the uncontrolled country ranking. However, it has only 7 weighed air shipments inside the 500 to 5,000 kg band; therefore, no country is called expensive.

The what-if is not a coefficient. 1,477 weighed air notes at or above 1,054.5 kg, and above the heavy-truck median of 1.53 USD per kilogram, account for a gap of 25.8 million USD, and a 25% share of that gap is 6.45 million USD. Both are upper bounds.

## Recommendation and impact

No saving is booked. That said, if a mode conversation does take place, it should start from the heavy-air what-if, and even the 25% share must still clear lane, lead time, cold chain and INCO before any of it becomes real.

## Tools

Python with pandas and statsmodels, plus SQL for the Analyze rate checks. The dashboard is one interactive HTML page, [02-visualizations/01-freight_dashboard.html](02-visualizations/01-freight_dashboard.html), published on [GitHub Pages](https://grjesusalves.github.io/supply-chain-portfolio/04-freight-cost-analysis/), and the summary charts come from `04-src/04-make_charts.py`, which reads only `03-data/02-processed/`.

## Folder layout

```
04-freight-cost-analysis/
├── README.md
├── 01-reports/          plan, analyze, construct, execute, executive summary, business report
├── 02-visualizations/   dashboard HTML and every PNG chart
├── 03-data/
│   ├── README.md        source, license, download date and file list
│   ├── 01-raw/          SCMS download (the CSV is git-ignored)
│   └── 02-processed/    output tables, numbered in the order the scripts write them
├── 04-src/              01-analyze_freight.py, 02-construct_freight.py, 03-execute_freight.py, 04-make_charts.py
└── 05-sql/              01-kpi_freight.sql
```

## How to reproduce

1. Download the raw data into `03-data/01-raw/`, following `03-data/README.md`; the file stays git-ignored.
2. Run the scripts in `04-src/` in order, `01-analyze_freight.py`, `02-construct_freight.py`, `03-execute_freight.py` and `04-make_charts.py`, either from this folder or from the repo root as `python 04-freight-cost-analysis/04-src/03-execute_freight.py`. The SQL checks are in `05-sql/`.
3. Processed outputs land in `03-data/02-processed/`, charts and the dashboard in `02-visualizations/`, and the write-ups in `01-reports/`. To refresh the copies in the root `01-visualizations/` folder and on GitHub Pages, run `python 01-visualizations/06-sync_visualizations.py` from the repo root.
