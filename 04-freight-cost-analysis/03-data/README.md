# Data: freight cost analysis (USAID SCMS shipments)

The data is USAID's 'Supply Chain Shipment Pricing Data', published as data.usaid.gov dataset a3rc-nmf6 and as usaid.gov/opengov/developer/datasets/SCMS_Delivery_History_Dataset_20150929.csv. The copy actually used is the GitHub mirror at https://github.com/mudar-hussain/Shipping-Time-Prediction/blob/main/Dataset/SCMS_Delivery_History_Dataset.csv (commit fb7aceea, 2022-10-10). The original is U.S. government work, in the public domain without copyright restrictions, and the mirror repository is MIT-licensed.

I downloaded it on 2026-09-28 with:

```bash
curl -L -o SCMS_Delivery_History_Dataset.csv https://raw.githubusercontent.com/mudar-hussain/Shipping-Time-Prediction/main/Dataset/SCMS_Delivery_History_Dataset.csv
```

By that date every official source had vanished. data.usaid.gov no longer resolved, the usaid.gov opengov CSV URL redirected to the usaid.gov homepage, the dataset had left catalog.data.gov, data.world required a login and had retired its community in July 2026, and the Internet Archive was temporarily offline. The mirror matches the published profile of the official file, that is, 10,324 rows by 33 columns, about 3.82 MB, with the same columns as SCMS_Delivery_History_Dataset_20150929.csv. A second, independent mirror (suheb1231/SCMS-Delivery-History-Dataset) has the same shape but was re-saved, with UTF-8 mojibake and reformatted dates, so the unmodified-looking mudar-hussain copy was kept. The file is Latin-1 encoded, and it should be checked again against an official copy if one becomes available.

The file goes in `03-data/01-raw/`, which is git-ignored.

| File | Size | Rows (without header) | Columns | Encoding |
|---|---|---|---|---|
| `SCMS_Delivery_History_Dataset.csv` | 3.8 MB | 10,324 | 33 | latin-1 |

Everything the scripts write goes to [02-processed/](02-processed/). The file numbers follow the order in which the scripts write the files, running `01-analyze_freight.py`, `02-construct_freight.py` and `03-execute_freight.py` in turn, so a lower number was always written first. Report citations may therefore reach these files out of numeric order.
