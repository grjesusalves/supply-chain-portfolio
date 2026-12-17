# 03-data/01-raw

This folder is empty on GitHub by design, because the M5 files are too large to upload. To reproduce the work, download `sales_train_evaluation.csv`, `sales_train_validation.csv`, `calendar.csv` and `sell_prices.csv` from the M5 record on Zenodo (https://zenodo.org/records/12636070) and place them here. The code in `04-src/` reads them from this exact folder and nowhere else, so a misplaced file stops the pipeline instead of quietly feeding it the wrong data. The source and the license are described in [../README.md](../README.md).
