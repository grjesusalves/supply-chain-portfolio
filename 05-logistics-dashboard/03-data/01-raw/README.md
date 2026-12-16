# 03-data/01-raw

This folder is empty on GitHub by design, because the nine Olist CSVs are git-ignored. Download them from the Olist repository, which holds the same files as Kaggle `olistbr/brazilian-ecommerce`, and place them here:

```bash
git clone --depth 1 https://github.com/olist/work-at-olist-data.git
cp work-at-olist-data/datasets/*.csv 03-data/01-raw/
```

The code in `04-src/` reads the CSVs from this exact folder, and [../README.md](../README.md) gives the file list, the row counts and the license, which is non-commercial with attribution.
