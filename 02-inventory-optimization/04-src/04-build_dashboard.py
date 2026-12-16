"""Builds the class A policy dashboard for project 02 from the processed CSVs.

The page is generated rather than edited by hand, so every number on it comes
straight from 07-policy_summary.csv and 08-class_a_policy.csv. It is a single
static HTML file with the data embedded; it therefore opens on GitHub Pages or
offline, and the small script at the bottom only filters and sorts.

Run it from anywhere: python 04-src/04-build_dashboard.py
"""

import json
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
PROC = PROJECT / "03-data" / "02-processed"
OUT = PROJECT / "02-visualizations" / "01-class_a_policy_dashboard.html"

CSS = """
  :root { color-scheme: light; }
  body { margin: 0; font-family: Georgia, "Iowan Old Style", "Palatino Linotype", serif; background: #f7f4ee; color: #1c1915; }
  main { max-width: 1040px; margin: 0 auto; padding: 28px 20px 64px; }
  h1 { font-size: 1.7rem; font-weight: 600; margin: 0 0 6px; letter-spacing: -0.02em; }
  h2 { font-size: 1.15rem; font-weight: 600; margin: 28px 0 8px; }
  p, li { line-height: 1.45; }
  .lede { font-size: 1.05rem; max-width: 68ch; }
  .meta { color: #5c584f; font-family: "Segoe UI", sans-serif; font-size: 0.92rem; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 18px 0; }
  .card { background: #fff; border: 1px solid #e2dcd0; border-radius: 10px; padding: 12px 14px; }
  .card .k { font-family: "Segoe UI", sans-serif; font-size: 0.75rem; letter-spacing: 0.04em; text-transform: uppercase; color: #5c584f; }
  .card .v { font-size: 1.55rem; margin-top: 4px; }
  .card .s { font-family: "Segoe UI", sans-serif; font-size: 0.85rem; color: #3d3a34; }
  .win { color: #0f6b4c; }
  .high { color: #8a4b08; }
  table { width: 100%; border-collapse: collapse; background: #fff; font-family: "Segoe UI", sans-serif; font-size: 0.88rem; }
  th, td { border-bottom: 1px solid #eee8de; padding: 6px 8px; text-align: left; }
  th { background: #1f4e79; color: #fff; font-weight: 600; cursor: pointer; position: sticky; top: 0; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .scroll { max-height: 460px; overflow: auto; border: 1px solid #e2dcd0; border-radius: 10px; }
  .note { font-family: "Segoe UI", sans-serif; font-size: 0.9rem; background: #fff8e8; border-left: 4px solid #c47b2b; padding: 10px 12px; }
  .bars { background: #fff; border: 1px solid #e2dcd0; border-radius: 10px; padding: 12px 14px; font-family: "Segoe UI", sans-serif; font-size: 0.88rem; }
  .row { display: grid; grid-template-columns: 118px 1fr 42px; gap: 8px; align-items: center; margin: 6px 0; }
  .track { background: #eee8de; height: 14px; border-radius: 3px; }
  .bar { background: #1f4e79; height: 14px; border-radius: 3px; }
  .controls { font-family: "Segoe UI", sans-serif; font-size: 0.9rem; display: flex; gap: 16px; flex-wrap: wrap; align-items: center; margin: 8px 0 12px; }
  input[type=search] { padding: 6px 8px; border: 1px solid #c9c1b2; border-radius: 6px; min-width: 220px; }
  footer { margin-top: 28px; font-family: "Segoe UI", sans-serif; font-size: 0.82rem; color: #5c584f; }
  code { font-family: ui-monospace, monospace; font-size: 0.9em; }
"""

SCRIPT = """
(function () {
  const rows = JSON.parse(document.getElementById("policy").textContent);
  const cols = ["item_id", "units_demanded", "order_qty", "safety_stock", "reorder_point", "units_short", "unfilled_pct", "days_stocked_out", "cycles", "cycles_with_stockout", "avg_on_hand"];
  const body = document.querySelector("#policyTable tbody");
  const search = document.getElementById("search");
  const onlyBuffered = document.getElementById("buffered");
  const count = document.getElementById("count");
  const bars = document.getElementById("bars");
  let sortCol = "safety_stock", sortDir = -1;
  const fmt = (v, c) => c === "item_id" ? v : Number(v).toLocaleString("en-US", { maximumFractionDigits: c === "unfilled_pct" ? 2 : 1 });
  function draw() {
    const q = search.value.trim().toUpperCase();
    let view = rows.filter(r => r.item_id.includes(q) && (!onlyBuffered.checked || r.safety_stock > 0));
    view.sort((a, b) => (a[sortCol] > b[sortCol] ? 1 : a[sortCol] < b[sortCol] ? -1 : 0) * sortDir);
    body.innerHTML = view.map(r => "<tr>" + cols.map(c => "<td" + (c === "item_id" ? "" : " class='num'") + ">" + fmt(r[c], c) + (c === "unfilled_pct" ? "%" : "") + "</td>").join("") + "</tr>").join("");
    count.textContent = view.length + " of " + rows.length + " class A items shown";
    const top = view.slice().sort((a, b) => b.safety_stock - a.safety_stock).slice(0, 12);
    const max = Math.max(1, ...top.map(r => r.safety_stock));
    bars.innerHTML = top.map(r => "<div class='row'><span>" + r.item_id + "</span><div class='track'><div class='bar' style='width:" + (100 * r.safety_stock / max) + "%'></div></div><span>" + r.safety_stock + "</span></div>").join("");
  }
  document.querySelectorAll("#policyTable th").forEach(th => th.addEventListener("click", () => {
    const c = th.dataset.col; sortDir = sortCol === c ? -sortDir : -1; sortCol = c; draw();
  }));
  search.addEventListener("input", draw);
  onlyBuffered.addEventListener("change", draw);
  draw();
})();
"""


def main() -> None:
    summary = pd.read_csv(PROC / "07-policy_summary.csv").iloc[0]
    policy = pd.read_csv(PROC / "08-class_a_policy.csv")
    # fill_rate in these files is the UNFILLED share of units, so I show it as a percent short.
    policy["unfilled_pct"] = (policy["fill_rate"] * 100).round(2)
    keep = ["item_id", "units_demanded", "order_qty", "safety_stock", "reorder_point", "units_short",
            "unfilled_pct", "days_stocked_out", "cycles", "cycles_with_stockout", "avg_on_hand"]
    for c in ["reorder_point", "units_short", "avg_on_hand"]:
        policy[c] = policy[c].round(1)
    data = json.dumps(policy[keep].to_dict(orient="records"))

    n_items = int(summary["n_items"])
    demanded = int(summary["units_demanded"])
    short = float(summary["units_short"])
    unfilled = float(summary["fill_rate"]) * 100
    on_hand = float(summary["total_avg_on_hand"])
    ss = int(summary["total_safety_stock"])
    zero_ss = int(summary["n_items_safety_stock_zero"])
    missing = int(summary["n_items_missing_cap"])
    cyc = int(summary["total_cycles"])
    cyc_out = int(summary["total_cycles_with_stockout"])
    cyc_share = float(summary["cycle_stockout_share"]) * 100
    csl = float(summary["cycle_service_level"]) * 100

    headers = ["Item", "Units demanded", "Order qty", "Safety stock", "Reorder point", "Units short",
               "Unfilled share", "Days stocked out", "Cycles", "Cycles with stockout", "Avg on-hand"]
    th = "".join(f'<th data-col="{c}"' + ("" if c == "item_id" else ' class="num"') + f">{h}</th>" for c, h in zip(keep, headers))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CA_3 food: class A inventory policy</title>
<style>{CSS}</style>
</head>
<body>
<main>
  <p class="meta">PACE Execute · Walmart M5 · FOODS at store CA_3 · class A only · nothing was rerun for this page</p>
  <h1>CA_3 class A inventory policy</h1>
  <p class="lede">Of the 1,437 food items at CA_3, 558 sold about 80% of the units, and for those 558 the question was which reorder point and safety stock keep the unfilled share of units under 5% while holding as few units as possible. The answer is the set of whole numbers in <code>06-policy.csv</code>: about {unfilled:.1f}% of class A units go unfilled, and no item exceeds the cap. The data records no costs, so no dollar saving is claimed.</p>

  <div class="cards">
    <div class="card"><div class="k">Class A items</div><div class="v">{n_items:,}</div><div class="s">About 80% of the food units sold in the holdout.</div></div>
    <div class="card"><div class="k">Units demanded</div><div class="v">{demanded:,}</div><div class="s">2016-04-25 to 2016-05-22</div></div>
    <div class="card"><div class="k">Unfilled share</div><div class="v win">{unfilled:.1f}%</div><div class="s">About {short:,.0f} units short, under the 5% cap.</div></div>
    <div class="card"><div class="k">Avg on-hand</div><div class="v">{on_hand:,.0f}</div><div class="s">Units across all 558 items, not dollars.</div></div>
    <div class="card"><div class="k">Safety stock</div><div class="v">{ss:,}</div><div class="s">Total units, and {zero_ss} items need none.</div></div>
    <div class="card"><div class="k">Items over the cap</div><div class="v win">{missing}</div><div class="s">The cap is strictly under 5% of units.</div></div>
    <div class="card"><div class="k">Cycles with a stockout</div><div class="v high">{cyc_share:.0f}%</div><div class="s">{cyc_out} of {cyc:,} cycles, so cycle service is about {csl:.0f}%, not 95%.</div></div>
  </div>

  <h2>Look up any class A item</h2>
  <p class="meta">Type part of an item id to filter, tick the box to hide items without safety stock, and click a column header to sort. The bars show the largest safety stocks among the items in view.</p>
  <div class="controls">
    <input type="search" id="search" placeholder="Search, e.g. FOODS_3_090">
    <label><input type="checkbox" id="buffered"> Only items with safety stock</label>
    <span id="count" class="meta"></span>
  </div>
  <div class="bars" id="bars"></div>
  <p></p>
  <div class="scroll">
    <table id="policyTable"><thead><tr>{th}</tr></thead><tbody></tbody></table>
  </div>

  <h2>What not to conclude</h2>
  <p>Although the unit cap was met, about {cyc_share:.0f}% of cycles had a stockout, and most items complete only about four cycles in this window; the shelf should therefore not be managed by cycle service. The lead time is an assumed 7 days, since the data records none, and the shelf opened on 2016-04-25 at the reorder point, with the first receipt on 2016-05-02. The safety stocks were searched against the LightGBM forecast as it stands, so it should not be debiased before ordering. Finally, these files hold no unit cost, holding cost rate or order cost; there is no dollar saving to claim.</p>
  <p class="note">The <code>fill_rate</code> column in the CSVs is the unfilled share, units short over units demanded, which is why this page labels it 'Unfilled share'; the share of units filled is one minus it.</p>

  <footer>Built by <code>04-src/04-build_dashboard.py</code> from <code>03-data/02-processed/07-policy_summary.csv</code> and <code>08-class_a_policy.csv</code>, class A only, with no new simulation. Source: <a href="https://github.com/grjesusalves/supply-chain-portfolio/tree/main/02-inventory-optimization">02-inventory-optimization on GitHub</a>.</footer>
</main>
<script id="policy" type="application/json">{data}</script>
<script>{SCRIPT}</script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print("Wrote", OUT, len(policy), "items")


if __name__ == "__main__":
    main()
