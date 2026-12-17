start(
  "USAID SCMS · 2006–2015 · USD",
  "A typical shipment cost $7.26/kg. Outliers pushed the mean to $38.93.",
  "Benchmark on the median. Review Orgenics air rates, then test whether heavy air shipments could travel by truck.",
  `<div class="grid"><section class="panel" id="cost"><div class="flex"><h2 id="lead"></h2><div id="lens"></div></div><p class="sub">USD per kilogram · Select a mode to examine its distribution and shipment records.</p><div id="bars"></div><div id="comparison"></div></section>
 <section class="panel" id="dist" aria-live="polite"></section></div>
 <div class="twins"><section class="panel" id="vendor"><h2 id="vtitle"></h2><p class="sub">Air shipments · Selected weight range · Median USD/kg</p><div id="bench"></div></section>
 <section class="panel" id="scenario"><h2>$25.8M is a theoretical ceiling</h2><p class="sub">Fixed scenario · 1,477 air shipments weighing at least 1,054.5 kg and priced above the heavy-truck median of $1.53/kg.</p>
 <label for="share">Illustrative share of the dollar gap &nbsp; <b id="percent"></b></label>
 <input id="share" type="range" min="0" max="100" value="25" step="1"><div class="big" id="gap" aria-live="polite"></div>
 <small>Illustration only · Proportion of the gap, independent of the chart filters.</small>
 ${stat("Operationally validated", "Unverified") + stat("Realized savings", "Unmeasured")}</section></div>`,
  [
    [
      "Challenge the air premium",
      "At 500–5,000 kg, the Orgenics median was $15.12/kg versus $7.09 for air overall. Compare lane, product and service requirements before renegotiating.",
    ],
    [
      "Validate routes before changing mode",
      "Repricing heavy air freight at the heavy-truck median assumes trucking is feasible. Check geography, urgency and cold-chain requirements before budgeting any reduction.",
    ],
  ],
  "Each observation is a delivery note with numeric freight and weight. The mean and median use shipment-level USD/kg. Modes differ in weight and terms. The full regression associates truck with a 36% lower rate than air, conditional on model inputs. Charter moves above air after controlling for weight. Neither result proves a causal saving. The scenario uses the unrounded heavy-truck median from 793 notes and only positive differences. All values are historical USD.",
);
const data = D.rows.map(([id, m, c, v, kg, cost, rate]) => ({
  id,
  mode: D.labels.shipment_mode[m].replace("(blank)", "Unspecified"),
  country: D.labels.country[c],
  vendor: D.labels.vendor[v],
  kg,
  cost,
  rate,
}));
const quantile = (a, p = 0.5, k = "rate") => {
  const s = a.map((r) => r[k]).sort((x, y) => x - y),
    idx = p * (s.length - 1),
    j = Math.floor(idx);
  return s[j] + (s[Math.ceil(idx)] - s[j]) * (idx - j);
};
$("#filters").innerHTML =
  '<span class="tag">Shipment weight</span><div id="weights"></div><span class="meta">Headline and actions cover the full study.</span>';
$("#explore").innerHTML = '<section id="vendors"></section><section id="notes"></section>';
let lens = 0,
  weight = 0,
  mode = "All modes";
function scenario() {
  const s = +$("#share").value;
  $("#percent").textContent = s + "%";
  $("#gap").textContent = "$" + fmt((D.gap * s) / 1e8, 2) + "M";
}
$("#share").oninput = scenario;
scenario();
function draw() {
  const a = data.filter((r) => !weight || (weight === 1 ? r.kg >= 500 && r.kg <= 5000 : r.kg >= 1054.5));
  const air = a.filter((r) => r.mode === "Air"),
    truck = a.filter((r) => r.mode === "Truck");
  const med = quantile(a),
    mean = sum(a, "rate") / a.length;
  const groups = ["Air", "Air Charter", "Truck", "Ocean", "Unspecified"]
    .map((name) => {
      const g = a.filter((r) => r.mode === name);
      return { name, g, value: lens ? sum(g, "rate") / g.length : quantile(g), kg: quantile(g, 0.5, "kg") };
    })
    .sort((x, y) => y.value - x.value);
  kpis([
    ["Median / kg", usd(med), "Typical shipment", "cost"],
    ["Mean / kg", usd(mean), fmt(mean / med, 1) + "× median", "dist"],
    ["Weighed notes", fmt(a.length), "Selected weight", "notes"],
    ["Air median", usd(quantile(air)), fmt(air.length) + " shipments", "vendor"],
    ["Truck median", usd(quantile(truck)), fmt(truck.length) + " shipments", "cost"],
    ["Upper bound", "$25.8M", "Fixed · hypothetical", "scenario"],
  ]);
  $("#lead").textContent = groups[0].name + " has the highest " + (lens ? "mean" : "median") + " rate";
  $("#comparison").innerHTML = note(
    `<b>${fmt(mean / med, 1)}×</b> &nbsp; The mean is ${usd(mean - med)}/kg above the median. Compare weights before comparing modes.`,
  );
  function inspect() {
    const g = mode === "All modes" ? a : a.filter((r) => r.mode === mode);
    const top = rank(g, "rate")[0];
    $("#dist").innerHTML =
      `<div class="flex"><span class="tag">${mode} · USD/kg</span><button id="clear">All modes</button></div><div class="big">${usd(quantile(g))}</div><small>Median across ${fmt(g.length)} shipments</small>` +
      stat("25th percentile", usd(quantile(g, 0.25))) +
      stat("75th percentile", usd(quantile(g, 0.75))) +
      stat("95th percentile", usd(quantile(g, 0.95))) +
      stat("Mean", usd(sum(g, "rate") / g.length)) +
      note(
        `<b>Highest rate &nbsp;·&nbsp; ${top.id}</b><br>${usd(top.rate)}/kg on a ${fmt(top.kg, 1)} kg ${top.mode.toLowerCase()} shipment to ${esc(top.country)}.`,
      );
    $("#clear").onclick = () => {
      mode = "All modes";
      draw();
    };
    table(
      "notes",
      mode + " · Shipment detail",
      [
        ["Note", "id"],
        ["Mode", "mode"],
        ["Country", "country"],
        ["Vendor", "vendor"],
        ["Weight (kg)", "kg", (v) => fmt(v, 1)],
        ["Freight (USD)", "cost", usd],
        ["USD/kg", "rate", usd],
      ],
      g,
      {
        col: 6,
        desc: true,
        info: "Selected weight and mode · Highest rates first. Small shipments can generate extreme rates.",
      },
    );
  }
  bars(
    "bars",
    groups.map((r) => [
      r.name,
      r.value,
      usd(r.value),
      fmt(r.g.length) + " notes · " + fmt(r.kg) + " kg median",
      r.name === mode,
    ]),
    (i) => {
      mode = groups[i].name;
      inspect();
    },
  );
  inspect();
  const org = air.filter((r) => r.vendor === "Orgenics, Ltd"),
    peer = air.filter((r) => r.vendor !== "Orgenics, Ltd"),
    ratio = quantile(org) / quantile(peer);
  $("#vtitle").textContent = "Orgenics costs " + fmt(ratio, 2) + "× the peer median";
  $("#bench").innerHTML =
    stat("Orgenics · " + fmt(org.length) + " notes", usd(quantile(org))) +
    stat("Other air vendors · " + fmt(peer.length), usd(quantile(peer))) +
    stat("All air notes", usd(quantile(air))) +
    note(
      `The Orgenics median exceeds pooled peers by <b>${usd(quantile(org) - quantile(peer))}/kg</b>. Check the mix of destinations and terms before attributing the gap to the vendor.`,
    );
  const vendors = Array.from(new Set(air.map((r) => r.vendor)))
    .map((name) => {
      const g = air.filter((r) => r.vendor === name);
      return {
        name,
        n: g.length,
        median: quantile(g),
        kg: quantile(g, 0.5, "kg"),
        gap: quantile(g) - quantile(air),
      };
    })
    .filter((r) => r.n >= 50);
  table(
    "vendors",
    "Air vendor benchmarks",
    [
      ["Vendor", "name"],
      ["Notes", "n"],
      ["Median USD/kg", "median", usd],
      ["Median kg", "kg", (v) => fmt(v, 1)],
      ["Gap vs air (USD/kg)", "gap", (v) => sign(v, 2)],
    ],
    vendors,
    {
      col: 2,
      desc: true,
      info: "At least 50 air notes within the selected weight range. The mode selection only changes shipment detail.",
    },
  );
}
segment("weights", ["All weights", "500–5,000 kg", "≥ 1,054.5 kg"], 0, (i) => {
  weight = i;
  draw();
});
segment("lens", ["Median", "Mean"], 0, (i) => {
  lens = i;
  draw();
});
draw();
