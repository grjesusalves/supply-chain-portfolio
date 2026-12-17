start(
  "Walmart M5 · CA_3 foods · 25 Apr – 22 May 2016",
  "LightGBM cut forecast error by 12.8 percentage points.",
  "Use LightGBM for planning. It overforecast demand by 2.6%, so check excess units before replenishing.",
  `<div class="grid"><section class="panel" id="timeline"><div class="flex"><h2 id="trend"></h2><div id="view"></div></div>
 <p class="sub">Daily store totals in units · Select a legend entry to hide a line. Hover or tap a date to inspect it.</p><div id="plot"></div><div id="finding"></div></section>
 <section class="panel"><div class="tag">Daily breakdown</div><div id="day" aria-live="polite"></div></section></div>
 <section class="panel" id="scores"><h2 id="winner"></h2><p class="sub">WAPE weights absolute errors by total demand. MAPE excludes days with zero sales per item. Results cover 1,437 food items · Lower error is better. A positive bias means excess planned units.</p><div id="models" class="tablebox"></div></section>`,
  [
    [
      "Use the four-week benchmark",
      "On the full holdout, the model reduced WAPE from 77.7% to 64.9%. Repeat this comparison on each new window before expanding beyond CA_3.",
    ],
    [
      "Monitor excess orders",
      "The model planned 2,825 extra units versus 1,175 for the benchmark. Check stock on hand before ordering. Store totals can hide shortages for individual items.",
    ],
  ],
  "Weighted absolute percentage error (WAPE) divides summed absolute item-day errors by total demand. MAPE averages absolute percentage errors on positive-sales item-days only. Bias is net error divided by actual units. Lag 28 copies sales from four weeks earlier. The daily line chart aggregates items, so opposing errors can cancel. SNAP benefit days in this window run from May 1 through May 10.",
);
$("#filters").innerHTML =
  '<div class="tools" id="dates"></div><div id="days"></div><span class="meta">Headline and actions cover the full holdout.</span>';
$("#explore").innerHTML = '<section id="daily"></section>';
let lo = 0,
  hi = 27,
  mode = 0;
const data = D.map((r) => ({
  ...r,
  d: r.day,
  lerr: r.lgbm - r.actual,
  berr: r.baseline - r.actual,
  zero: 0,
}));
function draw() {
  const a = data.slice(lo, hi + 1),
    actual = sum(a, "actual");
  const scores = ["lgbm", "baseline"].map((k) => ({
    total: sum(a, k),
    bias: sum(a, k) / actual - 1,
    wape: sum(a, k + "Abs") / actual,
    mape: sum(a, k + "Pct") / sum(a, "positive"),
    abs: sum(a, k + "Abs"),
  }));
  const [m, b] = scores;
  kpis([
    ["Model WAPE", pct(m.wape), "Lag 28 · " + pct(b.wape), "scores"],
    ["Actual demand", fmt(actual), a.length + " days · units", "timeline"],
    ["Model forecast", fmt(m.total), sign(m.total - actual) + " net units", "daily"],
    ["Model MAPE", pct(m.mape), "Positive sales only", "scores"],
    ["Model bias", sign(m.bias * 100, 1) + "%", "Lag 28 · " + sign(b.bias * 100, 1) + "%", "scores"],
  ]);
  $("#winner").textContent =
    (b.wape >= m.wape ? "LightGBM" : "Lag 28") +
    " has lower WAPE by " +
    fmt(Math.abs(b.wape - m.wape) * 100, 1) +
    " percentage points";
  $("#models").innerHTML =
    "<table><thead><tr><th>Forecast</th><th>Units</th><th>WAPE</th><th>MAPE</th><th>Bias</th><th>Absolute error</th><th>Net error</th></tr></thead><tbody>" +
    scores
      .map(
        (r, i) =>
          `<tr><td>${i ? "Lag 28" : "LightGBM"}</td><td>${fmt(r.total)}</td><td>${pct(r.wape)}</td><td>${pct(r.mape)}</td><td>${sign(r.bias * 100, 1)}%</td><td>${fmt(r.abs, 1)}</td><td>${sign(r.total - actual, 1)}</td></tr>`,
      )
      .join("") +
    "</tbody></table>";
  const worst = a.reduce((x, y) => (Math.abs(x.lerr) > Math.abs(y.lerr) ? x : y));
  $("#trend").textContent = mode ? "Daily forecast minus sales" : "Sales vs. daily forecasts";
  $("#finding").innerHTML = note(
    `<b>Largest daily miss &nbsp;·&nbsp; ${shortDate(worst.d)}</b> &nbsp; LightGBM forecast ${fmt(Math.abs(worst.lerr))} units too ${worst.lerr > 0 ? "many" : "few"}. It ran high on ${a.filter((r) => r.lerr > 0).length} of ${a.length} days.`,
  );
  plot(
    "plot",
    a,
    [
      ...(mode ? [] : [["actual", "Actual", "#102A43"]]),
      [mode ? "lerr" : "lgbm", "LightGBM", "#2563cf"],
      [mode ? "berr" : "baseline", "Lag 28", "#a15c07", "6 4"],
    ],
    "",
    (r) => {
      $("#day").innerHTML =
        `<div class="big">${shortDate(r.d)}</div><small>${r.d >= "2016-05-01" && r.d <= "2016-05-10" ? "SNAP benefit day" : "Outside SNAP window"} · Units</small>` +
        stat("Actual sales", fmt(r.actual)) +
        stat("LightGBM", fmt(r.lgbm)) +
        stat("Lag 28", fmt(r.baseline)) +
        stat("Model error", sign(r.lerr)) +
        stat("Lag 28 error", sign(r.berr)) +
        note(
          `${Math.abs(r.lerr) < Math.abs(r.berr) ? "LightGBM" : "Lag 28"} was closer by ${fmt(Math.abs(Math.abs(r.lerr) - Math.abs(r.berr)))} units on this day.`,
        );
    },
    a.indexOf(worst),
  );
  table(
    "daily",
    "Daily demand and forecast errors",
    [
      ["Date", "d"],
      ["Actual", "actual"],
      ["LightGBM", "lgbm"],
      ["Model error", "lerr", (v) => sign(v)],
      ["Lag 28", "baseline"],
      ["Lag error", "berr", (v) => sign(v)],
    ],
    a,
    { info: "Positive values indicate overforecasting. Errors are computed before rounding." },
  );
}
const range = dateRange(
  "dates",
  data.map((r) => r.d),
  (a, b) => {
    lo = a;
    hi = b;
    draw();
    all("#days button").forEach((el, i) =>
      el.setAttribute("aria-pressed", i ? lo === 6 && hi === 15 : lo === 0 && hi === 27),
    );
  },
);
segment("days", ["Full period", "SNAP days"], 0, (i) => (i ? range(6, 15) : range(0, 27)));
segment("view", ["Levels", "Errors"], 0, (i) => {
  mode = i;
  draw();
});
draw();
