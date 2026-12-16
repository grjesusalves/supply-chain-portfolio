# Data: demand forecasting (Walmart M5)

**Source.** Zenodo record 10.5281/zenodo.12636070 (https://zenodo.org/records/12636070), which is a straight re-upload of the Kaggle competition archive `m5-forecasting-accuracy.zip`. The original is https://www.kaggle.com/competitions/m5-forecasting-accuracy/data (Walmart and the University of Nicosia MOFC).

**License.** The Zenodo record lists CC BY 4.0, and the original data falls under the Kaggle M5 competition rules, so please cite Makridakis, Spiliotis and Assimakopoulos (2022), *The M5 competition*, IJF 38(4).

**Download date.** 2026-09-28.

**Download command.**

```
curl -L -o m5-forecasting-accuracy.zip https://zenodo.org/api/records/12636070/files/m5-forecasting-accuracy.zip/content && unzip m5-forecasting-accuracy.zip
```

## Notes

The competition archive normally sits behind a Kaggle login, and I had no API token, so I pulled the identical zip from Zenodo instead. I didn't take that on faith, though: the MD5 checks out as `86f57416a314197f40a17cc6fc60cbb4`, which matches the Zenodo metadata exactly. The zip itself sits next to the extracted CSVs, but nothing in the analysis reads it, so you can delete it and save 48 MB.

## Files in `01-raw/` (git-ignored)

| File | Size | Rows (excluding header) | Columns | Encoding |
|---|---|---|---|---|
| `calendar.csv` | 0.1 MB | 1,969 | 14 | utf-8 |
| `sales_train_evaluation.csv` | 121.7 MB | 30,490 | 1947 | utf-8 |
| `sales_train_validation.csv` | 120.0 MB | 30,490 | 1919 | utf-8 |
| `sample_submission.csv` | 5.2 MB | 60,980 | 29 | utf-8 |
| `sell_prices.csv` | 203.4 MB | 6,841,121 | 4 | utf-8 |

That is 450.5 MB of CSV in total, which is why none of it is committed.

## Files in `02-processed/`

These are the small tables the scripts write. Files 01 to 18 come from `04-src/01-analyze_ca.py` and describe the California slice, and files 19 and 20 come from `04-src/02-construct_forecast.py` and hold the holdout scores and the row-level forecasts that every chart and the dashboard are drawn from.
