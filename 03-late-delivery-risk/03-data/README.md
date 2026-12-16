# Data: late delivery risk (DataCo)

The data is the DataCo Smart Supply Chain record on Mendeley Data (DOI 10.17632/8gx2fvg2k6.5, https://data.mendeley.com/datasets/8gx2fvg2k6/5), also mirrored on Kaggle as shashwatwork/dataco-smart-supply-chain-for-big-data-analysis. It is licensed CC BY 4.0, so it should be cited as Constante, F., Silva, F. and Pereira, A. (2019), DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS, Mendeley Data, V5.

I downloaded it on 2026-09-28 through the Mendeley public API, which needs no login, using the per-file `download_url` values listed at https://data.mendeley.com/public-api/datasets/8gx2fvg2k6/files?folder_id=root&version=5; the 'Download All' button on the dataset page works as well. The SHA-256 of all three files matched the Mendeley metadata. `DataCoSupplyChainDataset.csv` is Latin-1 encoded, so it must be read with `encoding='latin-1'`.

The files go in `03-data/01-raw/`, which is git-ignored, because together they weigh about 191 MB.

| File | Size | Rows (without header) | Columns | Encoding |
|---|---|---|---|---|
| `DataCoSupplyChainDataset.csv` | 95.9 MB | 180,519 | 53 | latin-1 |
| `DescriptionDataCoSupplyChain.csv` | 3.4 KB | 52 | 2 | utf-8 |
| `tokenized_access_logs.csv` | 95.4 MB | 469,977 | 8 | utf-8 |

Everything the scripts write goes to [02-processed/](02-processed/), numbered in the order the scripts write it, not the order in which the reports cite it, so a report may mention file 05 before file 03. Files 01 to 23 come from `04-src/01-analyze_late_delivery.py`, files 24 to 39 from `04-src/02-construct_late_delivery.py`, and file 40, the mode scorecard the dashboard reads, from `04-src/03-make_charts.py`. Those files are aggregates only; no row-level or personal data is committed.
