# 03-data/01-raw

This folder is empty on GitHub on purpose, because the M5 files are too big to upload. If you want to reproduce the work, download these files from the M5 record on Zenodo (https://zenodo.org/records/12636070) and put them here:

1. `sales_train_evaluation.csv`
2. `sales_train_validation.csv`
3. `calendar.csv`
4. `sell_prices.csv`

The code in `04-src/` reads them from this exact folder and nowhere else, which means a misplaced file stops the pipeline instead of quietly feeding it the wrong data. The source and license are in `../README.md`.
