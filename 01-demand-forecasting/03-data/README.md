# Data: demand forecasting (Walmart M5)

The data comes from Zenodo record 10.5281/zenodo.12636070 (https://zenodo.org/records/12636070), a byte-for-byte re-upload of the Kaggle competition archive `m5-forecasting-accuracy.zip`, whose original home is https://www.kaggle.com/competitions/m5-forecasting-accuracy/data (Walmart and the University of Nicosia MOFC). The Zenodo record lists a CC BY 4.0 license, and the original data falls under the Kaggle M5 competition rules; please cite Makridakis, Spiliotis and Assimakopoulos (2022), *The M5 competition*, IJF 38(4).

I downloaded it on 2026-09-28 with this command:

```
curl -L -o m5-forecasting-accuracy.zip https://zenodo.org/api/records/12636070/files/m5-forecasting-accuracy.zip/content && unzip m5-forecasting-accuracy.zip
```

The competition archive normally sits behind a Kaggle login, and without an API token I took the identical zip from Zenodo instead. I did not take its identity on faith: the MD5, `86f57416a314197f40a17cc6fc60cbb4`, matches the Zenodo metadata exactly. The zip sits beside the extracted CSVs, but nothing in the analysis reads it, so it can be deleted to save 48 MB.

## Files in 01-raw/ (git-ignored)

| File | Size | Rows (excluding header) | Columns | Encoding |
|---|---|---|---|---|
| `calendar.csv` | 0.1 MB | 1,969 | 14 | utf-8 |
| `sales_train_evaluation.csv` | 121.7 MB | 30,490 | 1947 | utf-8 |
| `sales_train_validation.csv` | 120.0 MB | 30,490 | 1919 | utf-8 |
| `sample_submission.csv` | 5.2 MB | 60,980 | 29 | utf-8 |
| `sell_prices.csv` | 203.4 MB | 6,841,121 | 4 | utf-8 |

Together they amount to 450.5 MB of CSV, which is why none of it is committed.

## Files in 02-processed/

These are the small tables the scripts write, numbered in the order the scripts write them rather than the order in which the reports cite them, so a report may point to a higher number before a lower one. Files 01 to 18 come from `04-src/01-analyze_ca.py` and describe the California slice; files 19 and 20 come from `04-src/02-construct_forecast.py` and hold the holdout scores and the row-level forecasts from which every chart and the dashboard are drawn.
