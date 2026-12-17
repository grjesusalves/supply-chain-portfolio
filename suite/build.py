"""Build the five self-contained dashboards from committed processed tables."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import json
import runpy
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECTS = runpy.run_path(str(ROOT / '01-visualizations/06-sync_visualizations.py'))['PROJECTS']
FILES = ['ca3_foods_dashboard', 'class_a_policy_dashboard', 'late_delivery_dashboard',
         'freight_dashboard', 'logistics_weekly']
TITLES = ['Supply Chain Analytics Portfolio', 'Demand forecasting', 'Inventory optimization',
          'Late delivery risk', 'Freight cost analysis', 'Logistics network']
THEMES = ['102A43 2457A7 60A5FA', '102A43 2457A7 60A5FA', '123D32 087F68 56BFA4',
          '591C31 A63450 D99B58', '46341C A47524 D4AF63', '302653 6750A4 A393D6']


def check(condition, message):
    if not condition:
        raise ValueError('Review dashboard conclusions before publishing: ' + message)


def read(project, name):
    folder = ROOT / PROJECTS[project - 1] / '03-data/02-processed'
    return pd.read_csv(folder / name)


def demand():
    df = read(1, '20-ca3_foods_holdout_predictions.csv')
    ref = read(1, '19-ca3_foods_metrics.csv').query('slice=="overall"').set_index('model')
    check(len(df) == 40236 and df.actual.sum() == 109870 and df.day.nunique() == 28, 'holdout')
    for key, model, wape in [('baseline', 'baseline_lag28', 77.7), ('lgbm', 'lightgbm', 64.9)]:
        err = df[key] - df.actual
        df[key+'Abs'] = err.abs()
        df[key+'Pct'] = err.abs() / df.actual.where(df.actual > 0)
        row = ref.loc[model]
        check(abs(err.abs().sum() - row.sum_abs_error) < .001 and
              abs(err.sum() - row.sum_error) < .001 and
              abs(df[key+'Pct'].mean() - row.mape) < .00001 and
              round(100 * row.wape, 1) == wape, model)
    df['positive'] = (df.actual > 0).astype(int)
    return df.groupby('day', as_index=False).sum(numeric_only=True).to_dict('records')


def inventory():
    df = read(2, '08-class_a_policy.csv')
    ref = read(2, '07-policy_summary.csv').iloc[0]
    check(len(df) == ref.n_items == 558 and df.safety_stock.sum() == 4079 and
          (df.fill_rate < .05).all() and df.cycles.sum() == 2819 and
          df.cycles_with_stockout.sum() == 601 and abs(df.units_short.sum() - ref.units_short) < .001,
          'policy totals')
    return df.to_dict('records')


def delivery():
    modes = read(3, '40-mode_scorecard.csv').iloc[1:]
    market = read(3, '11-late_rate_by_mode_and_market.csv')
    region = read(3, '13-region_rate_vs_mode_mix.csv')
    cats = read(3, '09-late_rate_by_category.csv')
    models = read(3, '25-construct_metrics.csv').iloc[1:]
    for table in (modes, market, region, cats):
        check(table.lines.sum() == 172765 and table.late_lines.sum() == 98977, 'delivery lines')
    return dict(modes=modes.to_dict('records'), markets=market.to_dict('records'),
                categories=cats.to_dict('records'), regions=region.to_dict('records'),
                models=models.to_dict('records'))


def freight():
    df = read(4, '53-shipment_weighed.csv')
    ref = read(4, '56-execute_scenario_result.csv').set_index('metric').value
    gap = float(ref.dollar_difference_usd)
    truck = float(ref.truck_slice_median_freight_per_kg)
    air = df[(df.shipment_mode == 'Air') & (df.weight_kg >= 1054.5) & (df.freight_per_kg > truck)]
    check(len(df) == 6174 and len(air) == 1477 and
          abs((air.freight_usd - air.weight_kg * truck).sum() - gap) < .01 and
          round(df.freight_per_kg.median(), 2) == 7.26, 'freight scenario')
    # Encode repeated labels once. Keep every rate and weight for the browser filters.
    labels = {}
    for col in ('vendor', 'country', 'shipment_mode'):
        df[col], names = pd.factorize(df[col])
        labels[col] = list(names)
    return dict(labels=labels, gap=gap,
                rows=df[['asn_dn', 'shipment_mode', 'country', 'vendor', 'weight_kg',
                         'freight_usd', 'freight_per_kg']].values.tolist())


def network():
    spec = spec_from_file_location('olist', ROOT / PROJECTS[-1] / '04-src/03-build_dashboard.py')
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    data = module.extract()
    data["map"] = (HERE / "brazil.svg").read_text(encoding="utf-8")
    return data


def render(i):
    data = [lambda: None, demand, inventory, delivery, freight, network][i]()
    css = (HERE / 'style.css').read_text(encoding='utf-8')
    js = (HERE / 'common.js').read_text(encoding='utf-8')
    detail = (HERE / f'{i}.js').read_text(encoding='utf-8')
    ink, brand, accent = THEMES[i].split()
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    page = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#{ink}"><link rel="icon" href="data:,">
<title>{TITLES[i]} | Guilherme Alves</title>
<style>:root{{--ink:#{ink};--brand:#{brand};--accent:#{accent}}}
{css}</style></head>
<body><a href="#main" class="skip">Skip to analysis</a>
<header></header><main id="main"><noscript>Enable JavaScript to explore this analysis.</noscript></main>
<footer></footer><script type="application/json" id="dataset">{payload}</script>
<script>
'use strict';
const project={i}, paths={json.dumps(PROJECTS)}, titles={json.dumps(TITLES)};
{js}
{detail}
</script></body></html>
"""
    if i:
        dest = ROOT / PROJECTS[i-1] / '02-visualizations' / ('01-' + FILES[i-1] + '.html')
        dest.write_text(page, encoding='utf-8')
    else:
        dest = ROOT / 'docs/index.html'
        dest.write_text(page, encoding='utf-8')
    print('Built', dest.name, len(page))


if __name__ == '__main__':
    for index in range(6):
        render(index)
    runpy.run_path(str(ROOT / '01-visualizations/06-sync_visualizations.py'), run_name='__main__')
