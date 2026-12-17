start(
  "Olist · Brazil · 15 Sep 2016 – 29 Aug 2018",
  "Long-distance orders took 16.4 days, even with 89.6% on time.",
  "Review transit on routes of 1,000 km or more. Median transit rose from 2.0 to 13.2 days across distance bands, while seller handling stayed under two days.",
  `<div class="grid"><section class="panel" id="distance"><div class="flex"><h2 id="lead"></h2><div id="bandMetric"></div></div><p class="sub">Full period · Select a distance band to see time, reliability and freight together.</p><div id="bands"></div><div id="bandNote"></div></section>
 <section class="panel" id="bandProfile" aria-live="polite"></section></div>
 <div class="grid"><section class="panel" id="weekly"><h2>When did service slip?</h2><p class="sub">Dates filter this trend and the weekly table only. The purchase calendar extends beyond delivered orders. Gaps indicate missing observations.</p>
 <div class="tools" id="dates"></div><div class="tools"><div id="preset"></div><div id="measure"></div></div><div id="plot"></div><div id="rangeSummary"></div></section>
 <section class="panel" id="week" aria-live="polite"></section></div>
 <div class="twins"><section class="panel" id="coverage"><h2>Four states had customers and no sellers</h2><p class="sub">Select a state · Gold indicates no sellers. Darker purple indicates a larger customer share. Navy marks your selection.</p>
 <div id="brazil">${D.map}</div><small>Adapted from <a href="https://mapsvg.com/maps/brazil">MapSVG</a> via @svg-maps/brazil · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · Added data and selection.</small></section>
 <section class="panel"><div class="flex"><h2>State coverage</h2><select id="state" aria-label="State"></select></div><div id="stateDetail" aria-live="polite"></div></section></div>`,
  [
    [
      "Review long-distance transit",
      "The longest band took 11.5 more days door to door than the shortest. Compare carrier handoffs and route coverage. A generous promise can hide a long wait.",
    ],
    [
      "Check capacity near customers",
      "São Paulo has 59.7% of sellers and 41.9% of customers. Examine demand outside that hub. Seller counts do not measure capacity, and distance alone cannot justify repricing.",
    ],
  ],
  "Delivered orders use the farthest seller’s straight-line ZIP-centroid distance. Freight uses each item’s own distance. Handling and transit exclude negative intervals and their medians do not add to the median overall time. An order is on time if it arrived by the promised calendar date. Weekly totals use order counts. Medians are never averaged across weeks. State coverage counts unique customers and sellers. The three extracts have different levels of detail, so their filters are independent.",
);
$("#filters").innerHTML =
  '<span class="tag">Full period &nbsp; / &nbsp; Fixed reference</span><a class="btn" href="#weekly">Weekly trends ↓</a><a class="btn" href="#coverage">Brazil coverage ↓</a>';
$("#explore").innerHTML =
  '<section id="distances"></section><section id="states"></section><section id="weeks"></section>';
kpis([
  ["On time", "93.2%", "89,936 orders", "weekly"],
  ["Delivered", "96,470", "110,189 items", "weekly"],
  ["Door to door", "10.2 days", "Median per order", "distance"],
  ["Transit", "7.1 days", "Median per order", "distance"],
  ["Interstate", "63.8%", "70,328 items", "coverage"],
  ["Freight / item", "R$16.26", "Median · BRL", "distances"],
]);
const bands = D.bands.map((b) => ({
  ...b,
  n: +b.orders.replaceAll(",", ""),
  itemsN: +b.items.replaceAll(",", ""),
  door: +b.door,
  tran: +b.tran,
  hand: +b.hand,
  rate: parseFloat(b.ot) / 100,
  cost: +b.fr.slice(2),
}));
const day = (v) => fmt(v, 1) + " days",
  real = (v) => "R" + usd(v);
let measure = 0,
  selection = 4;
function bandView() {
  const r = bands[selection];
  $("#bandProfile").innerHTML =
    `<div class="tag">Selected band · ${r.short}</div><div class="big">${day(r.door)}</div><small>Median order time · ${r.orders} orders</small>` +
    stat("Seller handling", day(r.hand)) +
    stat("Transit", day(r.tran)) +
    stat("On time", r.ot) +
    stat("Median freight per item", r.fr) +
    note(
      "Distance uses the farthest seller for orders and each individual seller for item freight. Component medians are independent.",
    );
  $("#bandNote").innerHTML = note(
    `<b>${r.short}</b> &nbsp; ${sign(r.door - 10.2, 1)} days and ${sign(r.rate * 100 - 93.2, 1)} percentage points on time versus the full network.`,
  );
}
function bandChart() {
  const key = ["door", "tran", "rate", "cost"][measure];
  $("#lead").textContent = [
    "Delivery time more than triples",
    "Most extra time is in transit",
    "On-time rates slip by 6 points",
    "Long hauls cost more per item",
  ][measure];
  bars(
    "bands",
    bands.map((r, i) => [
      r.short,
      r[key],
      [day, day, pct, real][measure](r[key]),
      measure === 3 ? r.items + " items" : r.orders + " orders",
      i === selection,
    ]),
    (i) => {
      selection = i;
      bandView();
    },
    measure === 2 ? 1 : undefined,
  );
  bandView();
}
segment("bandMetric", ["Total time", "Transit", "On time", "Freight"], 0, (i) => {
  measure = i;
  bandChart();
});
bandChart();
table(
  "distances",
  "Distance and service",
  [
    ["Band", "short"],
    ["Orders", "n"],
    ["Handling days", "hand", (v) => fmt(v, 1)],
    ["Transit days", "tran", (v) => fmt(v, 1)],
    ["Total days", "door", (v) => fmt(v, 1)],
    ["On time %", "rate", pct],
    ["Items", "itemsN"],
    ["BRL/item", "cost", real],
  ],
  bands,
  {
    col: 4,
    info: "Full period · Median times and freight. Total freight across all items was R$2,202,835.80.",
  },
);
const states = D.states.map((s) => ({
  ...s,
  peopleN: +s.people.replaceAll(",", ""),
  sellerN: +s.sellers.replaceAll(",", ""),
  gap: (s.ps - s.ss) * 100,
}));
function stateView(code) {
  const r = states.find((s) => s.code === code);
  $("#state").value = code;
  all("#brazil path").forEach((p) => p.setAttribute("aria-pressed", p.id === code.toLowerCase()));
  $("#stateDetail").innerHTML =
    `<div class="big">${r.name}</div><small>${r.code} · Full-period customer and seller shares</small>` +
    stat("Customers", r.people + " · " + r.psl) +
    stat("Sellers", r.sellers + " · " + r.ssl) +
    stat("Customer minus seller share", sign(r.gap, 2) + " pp") +
    note(
      !r.sellerN
        ? "No sellers in this state. Verify inbound routes and lead times for these customers."
        : r.gap > 0
          ? "Customer share exceeds seller share. Check inbound coverage before assuming local capacity is insufficient."
          : "Seller share exceeds customer share. Review outbound capacity and carrier reach.",
    ) +
    '<p class="sub" style="margin-top:16px">No local sellers &nbsp;·&nbsp; Alagoas, Amapá, Roraima and Tocantins</p>';
}
$("#state").innerHTML = states
  .slice()
  .sort((a, b) => a.name.localeCompare(b.name))
  .map((r) => `<option value="${r.code}">${r.name} (${r.code})</option>`)
  .join("");
$("#state").onchange = (e) => stateView(e.target.value);
for (const s of states) {
  const p = $("#brazil #" + s.code.toLowerCase());
  p.setAttribute(
    "fill",
    !s.sellerN
      ? "#D4AF63"
      : s.ps > 0.1
        ? "#6750a4"
        : s.ps > 0.04
          ? "#9584c8"
          : s.ps > 0.01
            ? "#c1b6e0"
            : "#e3def2",
  );
  p.setAttribute("role", "button");
  p.setAttribute("tabindex", "0");
  p.innerHTML = `<title>${s.name} · ${s.people} customers · ${s.sellers} sellers</title>`;
  p.onclick = () => stateView(s.code);
  p.onkeydown = (e) => {
    if (["Enter", " "].includes(e.key)) {
      e.preventDefault();
      stateView(s.code);
    }
  };
}
stateView("SP");
table(
  "states",
  "Where customers and sellers are based",
  [
    ["State", "name"],
    ["Code", "code"],
    ["Customers", "peopleN"],
    ["Sellers", "sellerN"],
    ["Customer %", "ps", pct],
    ["Seller %", "ss", pct],
    ["Gap (pp)", "gap", (v) => sign(v, 2)],
  ],
  states,
  {
    info: "Full period · Select a state to locate it on the map.",
    col: 2,
    desc: true,
    select: (r) => {
      stateView(r.code);
      $("#coverage").scrollIntoView();
    },
  },
);
let first = 0,
  last = D.weeks.length - 1,
  metric = 0;
const metrics = ["On time", "Days", "Delivered", "Purchased"];
function weekly() {
  const a = D.weeks.slice(first, last + 1).map((r) => ({ ...r, rate: r.r == null ? null : r.r * 100 }));
  const key = ["rate", "m", "n", "p"][metric],
    ref = [93.2, 10.2, null, null][metric],
    total = sum(a, "n");
  const low = a.filter((w) => w.n >= 100).sort((r, s) => r.r - s.r)[0];
  const idx = low
    ? a.indexOf(low)
    : Math.max(
        0,
        a.findIndex((r) => r.n),
      );
  plot(
    "plot",
    a,
    [[key, metrics[metric] + " by purchase week", "#6750A4"]],
    metric ? "" : "%",
    (w) => {
      $("#week").innerHTML =
        `<div class="tag">Purchase week</div><div class="big">${w.lab.d}</div>` +
        stat("Purchased", fmt(w.p)) +
        stat("Delivered", fmt(w.n)) +
        stat("On time", pct(w.r)) +
        stat("Median delivery", w.m == null ? "—" : day(w.m)) +
        stat("Interstate items", w.it ? pct(w.ci / w.it) : "—") +
        note(
          w.s === "gap"
            ? "No purchases recorded."
            : !w.n
              ? "No delivered orders from this purchase week."
              : `${sign(w.r * 100 - 93.2, 1)} points on time versus the full period. ${w.n < 100 ? "Small sample. Interpret with caution." : ""}`,
        );
    },
    idx,
    ref,
  );
  $("#rangeSummary").innerHTML = note(
    `<b>${a[0].d} – ${a.at(-1).d}</b> · ${fmt(total)} delivered · ${total ? pct(sum(a, "o") / total) + " on time" : "No delivered orders"}. ${low ? "Lowest on-time rate among weeks with 100+ deliveries was " + pct(low.r) + " on " + low.lab.d + "." : ""} ${ref ? "Dashed line marks the full-period " + (metric ? "median of 10.2 days." : "rate of 93.2%.") : ""}`,
  );
  table(
    "weeks",
    "Weekly service detail",
    [
      ["Week", "d"],
      ["Purchased", "p"],
      ["Delivered", "n"],
      ["Median days", "m", (v) => fmt(v, 1)],
      ["On-time orders", "o"],
      ["On time %", "r", pct],
      ["Items", "it"],
      ["Interstate", "ci"],
    ],
    a,
    { info: "Selected date range · Blank cells indicate unavailable measures." },
  );
}
const presets = [D.presets.all, D.presets["2017"], D.presets["2018"]];
const range = dateRange(
  "dates",
  D.weeks.map((w) => w.d),
  (a, b) => {
    first = a;
    last = b;
    all("#preset button").forEach((el, i) =>
      el.setAttribute("aria-pressed", a === presets[i][0] && b === presets[i][1]),
    );
    weekly();
  },
);
segment("preset", ["All weeks", "2017", "2018"], 0, (i) => range(...presets[i]));
segment("measure", metrics, 0, (i) => {
  metric = i;
  weekly();
});
weekly();
