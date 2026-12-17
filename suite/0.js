const cases = [
  [
    "#102A43",
    "#2457A7",
    "Walmart M5 · CA_3",
    "64.9%",
    "Forecast error · WAPE",
    "LightGBM cut error by 12.8 percentage points. Watch for overordering as bias rose to +2.6%.",
    ["Lag 28", "Model"],
    [77.7, 64.9],
    "%",
  ],
  [
    "#123D32",
    "#087F68",
    "Walmart M5 · Class A",
    "3.0%",
    "Unfilled demand",
    "All 558 items cleared the unit target, yet one in five replenishment cycles had a stockout.",
    ["Cap", "Actual"],
    [5, 3],
    "%",
  ],
  [
    "#591C31",
    "#A63450",
    "DataCo · Order lines",
    "100%",
    "First Class late rate",
    "Every First Class line missed the promise. Standard Class accounted for the most late lines.",
    ["First", "Std."],
    [100, 39.8],
    "%",
  ],
  [
    "#46341C",
    "#A47524",
    "USAID SCMS · Shipments",
    "$7.26",
    "Median freight / kg",
    "A few extreme rates pulled the mean to $38.93/kg. Review the premium on Orgenics air shipments.",
    ["Mean", "Median"],
    [38.93, 7.26],
    "$",
  ],
  [
    "#302653",
    "#6750A4",
    "Olist · Brazil",
    "16.4 days",
    "Median at 1,000+ km",
    "Transit explains most of the longer wait on distant orders. Seller handling stays near two days.",
    ["Near", "Far"],
    [4.9, 16.4],
    "d",
  ],
];
root.className = "home";
root.innerHTML =
  `<section class="intro"><div class="eyebrow">Guilherme Alves &nbsp; / &nbsp; Business Analytics &nbsp; · &nbsp; UMass Amherst</div>
<h1>Supply Chain Analytics Portfolio</h1>
<p class="decision">Five operating decisions, from what to stock at a Walmart store to where Brazilian customers wait the longest.</p></section>
<div class="flex"><span class="tag">Interactive dashboards &nbsp; / &nbsp; 01 – 05</span><a href="${repo}">View research &amp; code ↗</a></div>` +
  cases
    .map(([ink, brand, source, value, label, text, keys, vals, unit], idx) => {
      const i = idx + 1;
      const mini = vals
        .map(
          (v, j) =>
            `<g transform="translate(0,${j * 24})"><text y="13">${keys[j]}</text><rect x="42" y="5" width="${(74 * v) / Math.max(...vals)}" height="9" fill="${j ? brand : "#9aabbb"}"/><text x="154" y="13" text-anchor="end">${unit === "$" ? usd(v) : v + unit}</text></g>`,
        )
        .join("");
      return `<article class="entry" style="--ink:${ink};--brand:${brand}"><span class="number">0${i}</span>
   <div><h2><a href="${page(i)}">${titles[i]}</a></h2><small>${source}</small><br><a href="${report(i)}"><small>Executive brief ↗</small></a></div>
   <p>${text}</p><div class="kval"><div class="big">${value}</div><small>${label}</small></div>
   <svg role="img" aria-label="${keys.join(" vs ")} · ${vals.join(" vs ")} ${unit}" class="mini" viewBox="0 0 156 45">${mini}</svg>
   <a class="go" aria-label="Open ${titles[i]}" href="${page(i)}">→</a></article>`;
    })
    .join("");
