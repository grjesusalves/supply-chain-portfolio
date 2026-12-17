"""Builds the late delivery dashboard for project 03 from the processed CSVs.

The page is generated rather than edited by hand, so every number on it comes
straight from the Analyze and Construct tables in 03-data/02-processed. It is
one static HTML file with the data embedded; it therefore opens on GitHub
Pages or offline, and the small script at the bottom only filters, sorts and
redraws.

Run it from anywhere: python 04-src/04-build_dashboard.py
"""

import json
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
PROC = PROJECT / "03-data" / "02-processed"
OUT = PROJECT / "02-visualizations" / "01-late_delivery_dashboard.html"
REPO = "https://github.com/grjesusalves/supply-chain-portfolio/tree/main/03-late-delivery-risk"
MODES = ["First Class", "Second Class", "Same Day", "Standard Class"]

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

CSS += """
  .tabs { display: flex; gap: 6px; flex-wrap: wrap; margin: 8px 0 12px; font-family: "Segoe UI", sans-serif; }
  .tabs button { border: 1px solid #c9c1b2; background: #fff; border-radius: 16px; padding: 4px 12px; cursor: pointer; font-size: 0.85rem; }
  .tabs button.on { background: #1f4e79; color: #fff; border-color: #1f4e79; }
  .row { grid-template-columns: 130px 1fr 150px; }
"""

SCRIPT = """
(function () {
  const D = JSON.parse(document.getElementById("data").textContent);
  const pct = v => (v * 100).toFixed(1) + "%";
  const bars = document.getElementById("modeBars");
  const tabs = document.getElementById("marketTabs");
  function drawModes(market) {
    const rows = market === "All markets" ? D.modes : D.modeMarket.filter(r => r.market === market);
    bars.innerHTML = D.modeOrder.map(m => {
      const r = rows.find(x => x.mode === m);
      return "<div class='row'><span>" + m + "</span><div class='track'><div class='bar' style='width:" + (r.late_rate * 100) + "%'></div></div><span>" + pct(r.late_rate) + " of " + r.lines.toLocaleString("en-US") + " lines</span></div>";
    }).join("");
    tabs.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.textContent === market));
  }
  ["All markets"].concat(D.markets).forEach(m => {
    const b = document.createElement("button"); b.textContent = m; b.onclick = () => drawModes(m); tabs.appendChild(b);
  });
  drawModes("All markets");

  function sortable(tableId, rows, cols, fmt, filterId) {
    const body = document.querySelector("#" + tableId + " tbody");
    const filter = filterId ? document.getElementById(filterId) : null;
    let key = cols[1], dir = -1;
    function draw() {
      const q = filter ? filter.value.trim().toLowerCase() : "";
      const view = rows.filter(r => !q || String(r[cols[0]]).toLowerCase().includes(q))
        .sort((a, b) => (a[key] > b[key] ? 1 : a[key] < b[key] ? -1 : 0) * dir);
      body.innerHTML = view.map(r => "<tr>" + cols.map((c, i) => "<td" + (i ? " class='num'" : "") + ">" + fmt(c, r[c]) + "</td>").join("") + "</tr>").join("");
    }
    document.querySelectorAll("#" + tableId + " th").forEach((th, i) => th.addEventListener("click", () => {
      const c = cols[i]; dir = key === c ? -dir : -1; key = c; draw();
    }));
    if (filter) filter.addEventListener("input", draw);
    draw();
  }
  const fmt = (c, v) => typeof v !== "number" ? v : (c.indexOf("rate") >= 0 || c === "implied") ? pct(v) : c === "gap" ? (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + " pts" : v.toLocaleString("en-US");
  sortable("catTable", D.categories, ["name", "lines", "late_lines", "late_rate", "median_slip"], fmt, "catSearch");
  sortable("regTable", D.regions, ["name", "lines", "late_rate", "implied", "gap"], fmt, null);
})();
"""


def main() -> None:
    sc = pd.read_csv(PROC / "40-mode_scorecard.csv")
    overall = sc[sc["shipping_mode"] == "All non-canceled"].iloc[0]
    modes = sc[sc["shipping_mode"].isin(MODES)].set_index("shipping_mode").loc[MODES].reset_index()
    mm = pd.read_csv(PROC / "11-late_rate_by_mode_and_market.csv")
    cat = pd.read_csv(PROC / "09-late_rate_by_category.csv")
    reg = pd.read_csv(PROC / "13-region_rate_vs_mode_mix.csv")
    met = pd.read_csv(PROC / "25-construct_metrics.csv").set_index("model")

    data = {
        "modeOrder": MODES,
        "markets": sorted(mm["Market"].unique().tolist()),
        "modes": [{"mode": r.shipping_mode, "lines": int(r.lines), "late_rate": round(float(r.late_rate), 4)} for r in modes.itertuples()],
        "modeMarket": [{"mode": r[2], "market": r[1], "lines": int(r[3]), "late_rate": round(float(r[5]), 4)} for r in mm.itertuples()],
        "categories": [{"name": r[1].strip(), "lines": int(r[2]), "late_lines": int(r[3]), "late_rate": round(float(r[5]), 4), "median_slip": int(r[6])} for r in cat.itertuples()],
        "regions": [{"name": r[1].strip(), "lines": int(r[3]), "late_rate": round(float(r[5]), 4), "implied": round(float(r[6]), 4), "gap": round(float(r[7]), 4)} for r in reg.itertuples()],
    }

    lines, late, on_time = int(overall["lines"]), int(overall["late_lines"]), int(overall["on_time_lines"])
    fc = modes[modes["shipping_mode"] == "First Class"].iloc[0]
    sec = modes[modes["shipping_mode"] == "Second Class"].iloc[0]
    auc = {k: float(met.loc[k, "roc_auc"]) for k in ["shipping_mode_baseline", "logistic_regression", "random_forest"]}
    caught = {k: int(met.loc[k, "tp_at_rate_matched"]) for k in auc}
    test_late = int(met.loc["shipping_mode_baseline", "late_lines"])
    test_lines = int(met.loc["shipping_mode_baseline", "test_lines"])
    flagged = int(met.loc["shipping_mode_baseline", "flagged_at_rate_matched"])

    mode_rows = "".join(
        f"<tr><td>{r.shipping_mode}</td><td class='num'>{int(r.lines):,}</td><td class='num'>{int(r.late_lines):,}</td>"
        f"<td class='num'>{r.late_rate * 100:.1f}%</td><td class='num'>{int(r.median_slip)}</td>"
        f"<td class='num'>{int(r.scheduled_days)}</td><td class='num'>{int(r.median_real_days)}</td></tr>"
        for r in modes.itertuples()
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DataCo: late delivery by shipping mode</title>
<style>{CSS}</style>
</head>
<body>
<main>
  <p class="meta">PACE Execute · DataCo supply chain · non-canceled order lines · no model was refit for this page</p>
  <h1>Late delivery is the shipping mode</h1>
  <p class="lede">First Class is late on every one of its {int(fc.lines):,} lines, and on held-out orders neither model beat a rule that knows only the shipping mode. The question was which order lines miss the promised date and whether a classifier can rank them better than the mode; it cannot, so the answer is to manage the mode.</p>

  <div class="cards">
    <div class="card"><div class="k">Late rate</div><div class="v high">{late / lines * 100:.1f}%</div><div class="s">{late:,} of {lines:,} non-canceled lines.</div></div>
    <div class="card"><div class="k">On-time rate</div><div class="v">{on_time / lines * 100:.1f}%</div><div class="s">{on_time:,} lines arrived on time or early.</div></div>
    <div class="card"><div class="k">First Class</div><div class="v high">{fc.late_rate * 100:.0f}% late</div><div class="s">It promises {int(fc.scheduled_days)} day and takes {int(fc.median_real_days)} on every line.</div></div>
    <div class="card"><div class="k">Classifier</div><div class="v">Do not deploy</div><div class="s">Test ROC AUC {auc['shipping_mode_baseline']:.3f} for the mode rule, {auc['logistic_regression']:.3f} logistic, {auc['random_forest']:.3f} forest.</div></div>
  </div>

  <h2>Late rate by shipping mode</h2>
  <p class="meta">Pick a market to see the same four modes inside it. The modes barely move from one market to the next, and that is precisely the point.</p>
  <div class="tabs" id="marketTabs"></div>
  <div class="bars" id="modeBars"></div>

  <h2>The four modes</h2>
  <table>
    <thead><tr><th>Shipping mode</th><th class="num">Lines</th><th class="num">Late lines</th><th class="num">Late rate</th><th class="num">Median slip (days)</th><th class="num">Scheduled days</th><th class="num">Median real days</th></tr></thead>
    <tbody>{mode_rows}</tbody>
  </table>
  <p class="meta">Slip is real days minus scheduled days. Standard Class has both the most late lines and the lowest late rate.</p>

  <h2>What the models did</h2>
  <p>On {test_lines:,} held-out test lines, {test_late:,} of them late, each rule flagged the same {flagged:,} lines. The mode rule caught {caught['shipping_mode_baseline']:,} late lines, the logistic regression {caught['logistic_regression']:,} and the random forest {caught['random_forest']:,}; the extra fields, namely region, category, segment, calendar, quantity, price and discount, added nothing the mode did not already know.</p>

  <h2>Regions against their mode mix</h2>
  <p class="meta">Each region's late rate appears beside the rate its own mix of shipping modes implies; click a header to sort. Canada is the largest gap, on only 907 lines.</p>
  <div class="scroll"><table id="regTable"><thead><tr><th>Region</th><th class="num">Lines</th><th class="num">Late rate</th><th class="num">Implied by mode mix</th><th class="num">Gap</th></tr></thead><tbody></tbody></table></div>

  <h2>Categories</h2>
  <p class="meta">Search a category and click a header to sort. The highest rates sit on the smallest categories, whereas the large ones sit on the overall rate.</p>
  <div class="controls"><input type="search" id="catSearch" placeholder="Search, e.g. Cleats"></div>
  <div class="scroll"><table id="catTable"><thead><tr><th>Category</th><th class="num">Lines</th><th class="num">Late lines</th><th class="num">Late rate</th><th class="num">Median slip</th></tr></thead><tbody></tbody></table></div>

  <h2>What to do</h2>
  <p>Fix the First Class promise or the operation behind it, because the promise is 1 day and delivery takes 2 on all {int(fc.lines):,} non-canceled First Class lines. Second Class is the other mode to manage, late on {int(sec.late_lines):,} of {int(sec.lines):,} lines with a median slip of {int(sec.median_slip)} days. Deploy neither classifier, and set no threshold on one. The file records no cost for a late day, so there is no dollar figure here.</p>

  <footer>Built by <code>04-src/04-build_dashboard.py</code> from the tables in <code>03-data/02-processed</code>, with no model refit. Source: <a href="{REPO}">03-late-delivery-risk on GitHub</a>.</footer>
</main>
<script id="data" type="application/json">{json.dumps(data)}</script>
<script>{SCRIPT}</script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
