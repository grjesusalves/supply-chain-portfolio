const fill = (v) => (v >= 0.0495 && v < 0.05 ? fmt(v * 100, 2) + "%" : pct(v));
start(
  "Walmart M5 · CA_3 foods · 25 Apr – 22 May 2016",
  "Only 3% of demand went unfilled, yet 21% of cycles ran short.",
  "Keep the proposed buffers for all 558 Class A items. Review repeated stockouts before increasing safety stock.",
  `<div class="grid"><section class="panel" id="rank"><div class="flex"><h2 id="rankTitle"></h2><div id="measure"></div></div><p class="sub">Seven highest values in the selection · Choose a bar for the item’s ordering policy.</p><div id="bars"></div></section>
 <section class="panel" id="profile" aria-live="polite"></section></div>
 <div class="twins"><section class="panel" id="distribution"><h2>Where are buffers concentrated?</h2><p class="sub">Safety stock in units · Select a range to filter the entire analysis.</p><div id="bins"></div><div id="concentration"></div></section>
 <section class="panel" id="service"><h2>Unit fill and cycle service measure different risks</h2><div id="serviceData"></div></section></div>`,
  [
    [
      "Prioritize repeated misses",
      "Across the simulation, 601 of 2,819 replenishment cycles had a stockout. Review demand and lead times for repeat offenders before changing the policy.",
    ],
    [
      "Keep orders tied to forecast demand",
      "Use the item reorder points and order seven days of mean forecast demand. All items met the unit cap over four weeks. Recheck over a longer window before rollout.",
    ],
  ],
  "Class A covers the 558 items responsible for 80.3% of food demand. The policy simulation minimizes whole units of safety stock under a strict 5% unfilled-demand cap per SKU. Units short are simulated and may be fractional. Cycle service counts cycles with no stockout. The tables contain quantities only, so carrying cost cannot be inferred.",
);
const names = ["Units short", "Safety stock", "Stockout cycles", "Reorder point"],
  keys = ["units_short", "safety_stock", "cycles_with_stockout", "reorder_point"];
const bins = [
  "All buffers",
  "No buffer",
  "1–5 units",
  "6–10 units",
  "11–20 units",
  "21+ units",
  "Any positive buffer",
];
const bucket = (x) => (x === 0 ? 1 : x <= 5 ? 2 : x <= 10 ? 3 : x <= 20 ? 4 : 5);
$("#filters").innerHTML =
  `<input aria-label="Find item" type="search" id="sku" placeholder="Find SKU, e.g. FOODS_3_090" size="26"><select aria-label="Safety stock" id="buffer">${bins.map((v, i) => `<option value="${i}">${v}</option>`).join("")}</select><span class="meta" id="matches"></span>`;
$("#explore").innerHTML = '<section id="policy"></section>';
let metric = 0;
function profile(r) {
  $("#profile").innerHTML =
    `<div class="tag">Selected item</div><h2 style="margin:9px 0 12px">${r.item_id}</h2>` +
    stat("Demand", fmt(r.units_demanded) + " units") +
    stat("Safety stock", fmt(r.safety_stock)) +
    stat("Reorder point", fmt(r.reorder_point, 1)) +
    stat("Order quantity", fmt(r.order_qty)) +
    stat("Average on hand", fmt(r.avg_on_hand, 1)) +
    stat("Units short", fmt(r.units_short, 1)) +
    stat("Unfilled share", fill(r.fill_rate)) +
    stat("Days stocked out", r.days_stocked_out) +
    stat("Cycles with stockouts", r.cycles_with_stockout + " of " + r.cycles) +
    note(
      `Reorder ${r.order_qty} units when inventory position reaches ${fmt(r.reorder_point, 1)} units. The buffer is included in this threshold.`,
    );
}
function draw() {
  const base = D.filter((r) => r.item_id.includes($("#sku").value.trim().toUpperCase()));
  const filter = +$("#buffer").value,
    a = base.filter(
      (r) => !filter || (filter === 6 ? r.safety_stock > 0 : bucket(r.safety_stock) === filter),
    );
  const ranked = rank(a, keys[metric]),
    top = ranked.slice(0, 7),
    safety = sum(a, "safety_stock"),
    demand = sum(a, "units_demanded"),
    cycles = sum(a, "cycles"),
    short = sum(a, "units_short"),
    out = sum(a, "cycles_with_stockout");
  $("#matches").textContent = a.length + " of 558 items · Headline and actions cover the full policy.";
  $("#rankTitle").textContent = [
    "Most units short",
    "Largest safety stocks",
    "Most cycles with stockouts",
    "Highest reorder points",
  ][metric];
  kpis([
    ["Unfilled demand", demand ? fill(short / demand) : "—", "Target below 5%", "service"],
    ["Stockout cycles", cycles ? pct(out / cycles) : "—", out + " of " + fmt(cycles), "service"],
    ["Class A items", a.length, fmt(demand) + " units requested", "policy"],
    ["Safety stock", fmt(safety), "Buffer units", "distribution"],
    ["Avg. on hand", fmt(sum(a, "avg_on_hand")), "Units across selection", "rank"],
    ["At or above cap", a.filter((r) => r.fill_rate >= 0.05).length, "Items ≥ 5% unfilled", "policy"],
  ]);
  bars(
    "bars",
    top.map((r, i) => [
      r.item_id,
      r[keys[metric]],
      fmt(r[keys[metric]], metric === 0 || metric === 3 ? 1 : 0),
      fill(r.fill_rate) + " unfilled",
      i === 0,
    ]),
    (i) => profile(top[i]),
  );
  if (a.length) profile(top[0]);
  else {
    $("#profile").innerHTML = note("No matching items. Clear the search or change the buffer range.");
    $("#bars").innerHTML = "";
  }
  bars(
    "bins",
    bins.slice(1, 6).map((l, i) => {
      const n = base.filter((r) => bucket(r.safety_stock) === i + 1).length;
      return [l, n, n + " SKUs", "", i + 1 === filter];
    }),
    (i) => {
      $("#buffer").value = filter === i + 1 ? 0 : i + 1;
      draw();
    },
  );
  $("#concentration").innerHTML = note(
    safety
      ? `Top ${Math.min(10, a.length)} items hold <b>${pct(sum(rank(a, "safety_stock").slice(0, 10), "safety_stock") / safety)}</b> of selected safety stock.`
      : "No safety stock in this selection.",
  );
  $("#serviceData").innerHTML = demand
    ? stat("Unit fill rate", pct(1 - short / demand)) +
      stat("Units short", fmt(short, 1) + " of " + fmt(demand)) +
      stat("Cycle service level", cycles ? pct(1 - out / cycles) : "—") +
      stat("Cycles without stockouts", fmt(cycles - out) + " of " + fmt(cycles)) +
      note(
        `The policy left ${pct(short / demand)} of units unfilled. A single missing unit can still count as a failed cycle, so the two percentages answer different questions.`,
      )
    : note("No demand in this selection.");
  table(
    "policy",
    "Replenishment policies",
    [
      ["SKU", "item_id"],
      ["Demand", "units_demanded"],
      ["Order qty", "order_qty"],
      ["Safety stock", "safety_stock"],
      ["Reorder point", "reorder_point", (v) => fmt(v, 1)],
      ["Short units", "units_short", (v) => fmt(v, 1)],
      ["Unfilled %", "fill_rate", fill],
      ["Days out", "days_stocked_out"],
      ["Cycles", "cycles"],
      ["Cycles out", "cycles_with_stockout"],
      ["Avg. stock", "avg_on_hand", (v) => fmt(v, 1)],
    ],
    a,
    {
      col: 5,
      desc: true,
      info: "Choose a SKU to open its profile. Quantities are in units.",
      select: (r) => {
        $("#sku").value = r.item_id;
        draw();
        $("#profile").scrollIntoView();
      },
    },
  );
}
segment("measure", names, 0, (i) => {
  metric = i;
  draw();
});
$("#sku").oninput = draw;
$("#buffer").onchange = draw;
draw();
