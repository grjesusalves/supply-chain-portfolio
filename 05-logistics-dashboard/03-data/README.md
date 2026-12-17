# Data: logistics performance dashboard (Olist Brazilian e-commerce)

The data is the Brazilian E-Commerce Public Dataset by Olist, nine CSVs and about 125 MB, the same files and row counts as the Kaggle release olistbr/brazilian-ecommerce, with 99,441 orders in each. With no Kaggle login available, I pulled them from the publisher's own GitHub repository, https://github.com/olist/work-at-olist-data, folder datasets/, at commit d9e49802 of 2022-03-04. The Kaggle page licenses the data as CC BY-NC-SA 4.0, whereas the Olist repository is MIT; the safe reading is therefore non-commercial use, with attribution.

I downloaded the files on 2026-09-28 with:

```bash
git clone --depth 1 https://github.com/olist/work-at-olist-data.git && cp work-at-olist-data/datasets/*.csv 03-data/01-raw/
```

The files go in `03-data/01-raw/`, which is git-ignored.

| File | Size | Rows (without header) | Columns | Encoding |
|---|---|---|---|---|
| `olist_customers_dataset.csv` | 8.6 MB | 99,441 | 5 | utf-8 |
| `olist_geolocation_dataset.csv` | 61.3 MB | 1,000,163 | 5 | utf-8 |
| `olist_order_items_dataset.csv` | 15.0 MB | 112,650 | 7 | utf-8 |
| `olist_order_payments_dataset.csv` | 5.6 MB | 103,886 | 5 | utf-8 |
| `olist_order_reviews_dataset.csv` | 14.5 MB | 99,224 | 7 | utf-8 |
| `olist_orders_dataset.csv` | 17.7 MB | 99,441 | 8 | utf-8 |
| `olist_products_dataset.csv` | 2.4 MB | 32,951 | 9 | utf-8 |
| `olist_sellers_dataset.csv` | 0.2 MB | 3,095 | 4 | utf-8 |
| `product_category_name_translation.csv` | 2.6 KB | 71 | 2 | utf-8 |

The total CSV size is 125.1 MB. Everything the scripts write goes to [02-processed/](02-processed/). The file numbers follow the order in which the scripts write the files: `01-analyze_logistics.py` writes 01 to 08 and `02-construct_logistics.py` writes 09 to 11, so a lower number was always written first.
