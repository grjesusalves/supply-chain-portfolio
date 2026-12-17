start(
  "DataCo · Jan 2015 – Jan 2018 · Non-canceled lines",
  "First Class missed every promise. Standard had the most misses.",
  "Review the one-day First Class commitment. It took two days on all 26,513 lines. Keep the shipping-mode rule for triage.",
  `<div class="grid"><section class="panel" id="modes"><div class="flex"><h2 id="leader"></h2><div id="lens"></div></div><p class="sub">Select a mode to compare its share of missed promises with its share of volume.</p><div id="bars"></div><div id="summary"></div></section>
 <section class="panel" id="detail" aria-live="polite"></section></div>
 <section id="timing" class="panel"><h2>First and Second Class both took twice the promised time</h2><p class="sub">All markets · Delivery times in days · Same Day is scheduled for day zero.</p><div id="times" class="tablebox"></div></section>`,
  [
    [
      "Audit the service promises",
      "Second Class missed 79.8% of its commitments. Check cutoffs and handoffs for both expedited options. Use the Standard backlog to prioritize volume recovery.",
    ],
    [
      "Keep triage simple",
      "At equal alert volume the mode rule identified 13,828 late lines, ahead of both classifiers. Revalidate if service commitments change.",
    ],
  ],
  "Each row represents an order line. A line is late if actual days exceed scheduled days. Canceled lines are excluded. The regional benchmark weights mode-specific rates by each region’s mode mix. The holdout covers 34,272 lines including 19,722 late lines. ROC AUC measures how well a score ranks late lines above on-time lines. Average precision focuses on the precision and recall trade-off.",
);
$("#filters").innerHTML =
  '<div id="markets"></div><span class="meta">Filters affect mode exposure and regions. Headline and actions cover all markets.</span>';
$("#explore").innerHTML =
  '<section id="regions"></section><section id="categories"></section><section id="models"></section>';
let market = "All markets",
  lens = 0;
function draw() {
  const region = D.regions.filter((r) => market === "All markets" || market === r.Market);
  const a = D.modes.map((m) => {
    const r =
      market === "All markets"
        ? m
        : D.markets.find((x) => x.Market === market && x["Shipping Mode"] === m.shipping_mode);
    return { ...r, name: m.shipping_mode };
  });
  const late = sum(a, "late_lines"),
    n = sum(a, "lines"),
    fc = a.find((r) => r.name === "First Class");
  const byRate = rank(a, "late_rate"),
    byCount = rank(a, "late_lines"),
    sorted = lens ? byCount : byRate;
  const best = sorted[0],
    key = lens ? "late_lines" : "late_rate";
  kpis([
    ["Late rate", pct(late / n), market, "modes"],
    ["On time", pct(1 - late / n), fmt(n - late) + " lines", "modes"],
    ["Late lines", fmt(late), "Of " + fmt(n), "modes"],
    ["First Class late", pct(fc.late_rate), fmt(fc.lines) + " lines", "timing"],
    ["Mode rule AUC", "0.738", "All markets · holdout", "models"],
  ]);
  $("#leader").textContent = best.name + (lens ? " has the most late lines" : " has the highest late rate");
  function inspect(r) {
    $("#detail").innerHTML =
      `<div class="tag">${market} · Exposure</div><h2 style="margin-top:10px">${r.name}</h2><div class="big">${pct(r.late_rate)} late</div>` +
      stat("Late lines", fmt(r.late_lines)) +
      stat("Total lines", fmt(r.lines)) +
      stat("Median delay", r.median_slip + (r.median_slip === 1 ? " day" : " days")) +
      stat("Share of all lines", pct(r.lines / n)) +
      stat("Share of late lines", pct(r.late_lines / late)) +
      note(
        `Late rate is ${fmt(Math.abs(r.late_rate - late / n) * 100, 1)} points ${r.late_rate > late / n ? "above" : "below"} the selected average.`,
      );
  }
  bars(
    "bars",
    sorted.map((r, i) => [
      r.name,
      r[key],
      lens ? fmt(r.late_lines) : pct(r.late_rate),
      lens ? pct(r.late_rate) + " late" : fmt(r.late_lines) + " late lines",
      i === 0,
    ]),
    (i) => inspect(sorted[i]),
    lens ? best.late_lines : 1,
  );
  inspect(best);
  $("#summary").innerHTML = note(
    `<b>${byCount[0].name}</b> accounts for ${pct(byCount[0].late_lines / late)} of all late lines in this selection. ${byRate[0].name} has the greatest risk per line.`,
  );
  table(
    "regions",
    "Regional performance vs. shipping mix",
    [
      ["Region", "Order Region"],
      ["Market", "Market"],
      ["Lines", "lines"],
      ["Late lines", "late_lines"],
      ["Late %", "late_rate", pct],
      ["Expected %", "rate_implied_by_mode_mix", pct],
      ["Gap (pp)", "gap", (v) => sign(v, 2)],
    ],
    region.map((r) => ({ ...r, gap: r.gap_actual_minus_implied * 100 })),
    {
      col: 6,
      desc: true,
      info:
        market +
        " · Positive gaps indicate more late deliveries than the shipping mix implies. Check volume before prioritizing small regions.",
    },
  );
}
$("#times").innerHTML =
  "<table><thead><tr><th>Mode</th><th>Scheduled</th><th>Median actual</th><th>Median delay</th><th>Late lines</th><th>Late rate</th></tr></thead><tbody>" +
  D.modes
    .map(
      (m) =>
        `<tr><td>${m.shipping_mode}</td><td>${m.scheduled_days}</td><td>${m.median_real_days}</td><td>${m.median_slip}</td><td>${fmt(m.late_lines)}</td><td>${pct(m.late_rate)}</td></tr>`,
    )
    .join("") +
  "</tbody></table>";
const markets = ["All markets", ...new Set(D.markets.map((r) => r.Market))];
segment("markets", markets, 0, (i) => {
  market = markets[i];
  draw();
});
segment("lens", ["Late rate", "Late lines"], 0, (i) => {
  lens = i;
  draw();
});
table(
  "categories",
  "Category exposure",
  [
    ["Category", "Category Name"],
    ["Lines", "lines"],
    ["Late lines", "late_lines"],
    ["Late %", "late_rate", pct],
    ["Median delay (days)", "median_slip"],
  ],
  D.categories,
  {
    col: 2,
    desc: true,
    info: "All markets · Compare the number of misses before acting on a high rate in a small category.",
  },
);
table(
  "models",
  "The shipping-mode rule caught the most late lines",
  [
    ["Model", "name"],
    ["ROC AUC", "roc_auc", (v) => fmt(v, 3)],
    ["Avg. precision", "average_precision", (v) => fmt(v, 3)],
    ["Flagged", "flagged_at_rate_matched"],
    ["Late caught", "tp_at_rate_matched"],
    ["Recall %", "recall_at_rate_matched", pct],
  ],
  D.models.map((m, i) => ({ ...m, name: ["Shipping mode", "Logistic regression", "Random forest"][i] })),
  {
    col: 4,
    desc: true,
    info: "All markets · 34,272 held-out lines. Both classifiers improved average precision, but neither improved recall at the same alert volume.",
  },
);
draw();
