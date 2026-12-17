# Data: inventory optimization

This project downloaded no new data, so it has no `01-raw/` folder. It rests on a single input, the project 01 forecast file, already committed:

`../01-demand-forecasting/03-data/02-processed/20-ca3_foods_holdout_predictions.csv`

Its 40,236 rows hold daily unit sales and both forecasts for 1,437 FOODS items at store CA_3 from 2016-04-25 to 2016-05-22, in the columns `item_id`, `day`, `actual`, `baseline` and `lgbm`. Its source and license are those of project 01, described in [../01-demand-forecasting/03-data/README.md](../../01-demand-forecasting/03-data/README.md).

Everything this project produces goes to [02-processed/](02-processed/), numbered in the order the scripts write it, not the order in which the reports cite it. The work stays in units from start to finish, because the data carries no unit cost, holding rate or order cost, and inventing them would lend the result a false precision. The 7-day lead time is likewise a labeled assumption, not something read from the data.

| File | What it holds |
|---|---|
| 01-abc_classes.csv | Every food item with its holdout units, cumulative share and class |
| 02-abc_class_summary.csv | Items and units by class |
| 03-forecast_errors.csv | Each item's actual units, forecast units, bias, MAE and daily error spread |
| 04-forecast_error_summary.csv | Bias, WAPE and error spread overall and for each class |
| 05-seven_day_blocks.csv | The four seven-day blocks of the holdout, with their start and end dates |
| 06-policy.csv | The policy, one row per class A item |
| 07-policy_summary.csv | The class A totals for the policy |
| 08-class_a_policy.csv | A slimmer copy of the policy table that also carries the filled share |

One naming trap deserves a warning. In `06-policy.csv`, `07-policy_summary.csv` and `08-class_a_policy.csv`, the `fill_rate` column is the unfilled share, units short over units demanded, not the filled share; a value of 0.03 therefore means that 3% of units went unfilled. Only `08-class_a_policy.csv` also carries `units_filled_share`, which is one minus it.
