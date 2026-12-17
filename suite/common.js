const $ = (s) => document.querySelector(s),
  all = (s) => Array.from(document.querySelectorAll(s));
const D = JSON.parse($("#dataset").textContent),
  root = $("main");
const repo = "https://github.com/grjesusalves/supply-chain-portfolio";
const page = (i) => {
  const prefix = project ? "../" : "./";
  if (project && !location.pathname.endsWith("/") && !location.pathname.endsWith("/index.html"))
    return "https://grjesusalves.github.io/supply-chain-portfolio/" + (i ? paths[i - 1] + "/" : "");
  return i ? prefix + paths[i - 1] + "/index.html" : prefix + "index.html";
};
const docs = (i) => repo + "/tree/main/" + paths[i - 1];
const report = (i) => repo + "/blob/main/" + paths[i - 1] + "/01-reports/05-executive-summary.md";
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const fmt = (v, n = 0) =>
  v == null ? "—" : Number(v).toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n });
const pct = (v) => (v == null ? "—" : fmt(v * 100, 1) + "%"),
  usd = (v) => "$" + fmt(v, 2);
const sign = (x, n = 0) => (x > 0 ? "+" : "") + fmt(x, n),
  sum = (a, k) => a.reduce((n, r) => n + (r[k] || 0), 0);
const rank = (a, k) => a.slice().sort((x, y) => y[k] - x[k]);
const shortDate = (d) =>
  new Date(d + "T12:00:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
$("header").innerHTML =
  `<div class="nav"><a class="logo" href="${page(0)}"><svg width="29" height="29" viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M1 19l7-4v15H1zm10-7 7-4v22h-7zm10-7 7-4v29h-7z"/></svg>Supply Chain Analytics Portfolio</a>
<nav aria-label="Dashboard navigation">${["Overview", "Demand", "Inventory", "Delivery", "Freight", "Network"].map((l, i) => `<a href="${page(i)}" ${i === project ? 'aria-current="page"' : ""}>${l}</a>`).join("")}</nav>
<a class="source" href="${project ? docs(project) : repo}">GitHub ↗</a></div>`;
$("footer").innerHTML =
  `<span>Guilherme Alves &nbsp; / &nbsp; UMass Amherst · Business Analytics</span><a href="${repo}">Portfolio repository ↗</a>`;
function start(source, title, action, body, steps, method) {
  root.innerHTML = `<div class="flex"><div class="brand"><span class="eyebrow">0${project} &nbsp; / &nbsp; ${titles[project]}</span><span class="meta">${source}</span></div>
    <div class="tools"><button id="reset">↻ &nbsp; Reset all</button><button id="print">Print summary</button><a class="btn" href="${report(project)}">Executive brief ↗</a></div></div>
    <h1>${title}</h1><p class="decision"><strong>Priority &nbsp;·&nbsp;</strong> ${action}</p>
    <div id="filters" class="actions"></div><p class="printonly" id="scope"></p><div id="kpis"></div>${body}
    <div class="brief">${steps.map(([h, t], i) => `<div><b>0${i + 1} &nbsp; ${h}</b><p>${t}</p></div>`).join("")}</div>
    <div id="explore"></div><details class="panel"><summary>Methodology &amp; source data</summary><p>${method}</p><p><a href="${docs(project)}/03-data/02-processed">Processed tables ↗</a> &nbsp; · &nbsp; <a href="${docs(project)}/04-src">Analysis code ↗</a> &nbsp; · &nbsp; <a href="${docs(project)}/01-reports">Research reports ↗</a></p></details>
    <div class="flex no-print"><a href="${page(0)}">← Suite overview</a><a href="${page((project % 5) + 1)}">Next &nbsp; / &nbsp; ${titles[(project % 5) + 1]} →</a></div>`;
  $("#reset").onclick = () => {
    window.scrollTo(0, 0);
    location.reload();
  };
  window.addEventListener("beforeprint", () => {
    $("#scope").textContent =
      "Selection · " +
      all(
        "#filters input,#filters select,#filters [aria-pressed=true],#measure [aria-pressed=true],#lens [aria-pressed=true],#view [aria-pressed=true],#weekly #dates select",
      )
        .map((n) => (n.selectedOptions ? n.selectedOptions[0].textContent : n.value || n.textContent))
        .filter(Boolean)
        .join(" / ");
  });
  $("#print").onclick = () => window.print();
}
function kpis(items) {
  $("#kpis").innerHTML =
    `<div class="kpis" style="--n:${items.length}">${items.map(([name, value, detail, id]) => `<button class="metric" data-to="${id}"><span>${name}</span><b>${value}</b><small>${detail}</small></button>`).join("")}</div>`;
  all("[data-to]").forEach(
    (b) =>
      (b.onclick = () => {
        const target = $("#" + b.dataset.to);
        target.tabIndex = -1;
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: "start" });
      }),
  );
}
const note = (t) => `<p class="note">${t}</p>`;
const stat = (k, v) => `<div class="stat"><span>${k}</span><b>${v}</b></div>`;
function segment(id, options, selected, fn) {
  const host = $("#" + id);
  host.className = "segment";
  host.innerHTML = options.map((l, i) => `<button aria-pressed="${i === selected}">${l}</button>`).join("");
  Array.from(host.children).forEach(
    (b, i) =>
      (b.onclick = () => {
        for (const e of host.children) e.setAttribute("aria-pressed", e === b);
        fn(i);
      }),
  );
}
function bars(id, rows, select, max = Math.max(...rows.map((r) => r[1]))) {
  const host = $("#" + id);
  host.innerHTML = rows
    .map(
      ([label, value, display, sub, active]) =>
        `<button class="bar" aria-pressed="${!!active}" title="${esc(label + " · " + display + " · " + (sub || ""))}"><span>${esc(label)}<small>${esc(sub || "")}</small></span><span class="track"><i style="width:${max ? (100 * value) / max : 0}%"></i></span><b>${display}</b></button>`,
    )
    .join("");
  Array.from(host.children).forEach(
    (b, i) =>
      (b.onclick = () => {
        for (const e of host.children) e.setAttribute("aria-pressed", e === b);
        select(i);
      }),
  );
}
function download(id, rows) {
  const cell = (x) => '"' + String(x ?? "").replaceAll('"', '""') + '"';
  const url = URL.createObjectURL(
    new Blob(["\ufeff", rows.map((r) => r.map(cell).join(",")).join("\r\n")], {
      type: "text/csv;charset=utf-8",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = paths[project - 1] + "-" + id + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
}
// Each column has a label, underlying field and optional display formatter.
function table(id, title, cols, rows, opts = {}) {
  const host = $("#" + id);
  host.className = "panel data-panel";
  host.innerHTML = `<div class="flex"><h2>${title}</h2><div class="tools"><input type="search" aria-label="Search ${title}" placeholder="Search table"><button class="csv">Export CSV ↓</button></div></div><p class="sub">${opts.info || ""}</p>
   <div class="tablebox"><table aria-label="${title}"><thead><tr>${cols.map((c) => `<th><button>${c[0]}</button></th>`).join("")}</tr></thead><tbody></tbody></table></div><div class="flex"><small aria-live="polite"></small><div class="tools"><button class="prev">Previous</button><button class="next">Next</button></div></div>`;
  const q = (s) => host.querySelector(s);
  let col = opts.col ?? 0,
    dir = opts.desc ? -1 : 1,
    offset = 0,
    view = [];
  function draw() {
    const term = q("input").value.trim().toLowerCase();
    const key = cols[col][1];
    view = rows
      .filter(
        (r) =>
          !term ||
          cols.some((c) =>
            String(r[c[1]] ?? "")
              .toLowerCase()
              .includes(term),
          ),
      )
      .sort((a, b) => dir * (typeof a[key] === "string" ? a[key].localeCompare(b[key]) : a[key] - b[key]));
    const chunk = view.slice(offset, offset + 25);
    q("tbody").innerHTML = chunk
      .map(
        (r) =>
          "<tr>" +
          cols
            .map(([l, k, f], i) => {
              const val = r[k] == null ? "—" : esc(f ? f(r[k]) : typeof r[k] === "number" ? fmt(r[k]) : r[k]);
              return "<td>" + (!i && opts.select ? `<button>${val}</button>` : val) + "</td>";
            })
            .join("") +
          "</tr>",
      )
      .join("");
    host.querySelectorAll("tbody button").forEach((b, i) => (b.onclick = () => opts.select(chunk[i])));
    host.querySelectorAll("th").forEach((th, i) => {
      th.setAttribute("aria-sort", col !== i ? "none" : dir === 1 ? "ascending" : "descending");
      th.firstChild.textContent = cols[i][0] + (col !== i ? " ↕" : dir === 1 ? " ↑" : " ↓");
    });
    q("small").textContent = view.length
      ? `${offset + 1}–${offset + chunk.length} of ${fmt(view.length)} rows`
      : "No matching rows";
    q(".csv").disabled = !view.length;
    q(".next").disabled = offset + 25 >= view.length;
    q(".prev").disabled = !offset;
    q(".tablebox").scrollTop = 0;
  }
  host.querySelectorAll("th button").forEach(
    (b, i) =>
      (b.onclick = () => {
        dir = i === col ? -dir : i ? -1 : 1;
        col = i;
        offset = 0;
        draw();
      }),
  );
  q("input").oninput = () => {
    offset = 0;
    draw();
  };
  q(".next").onclick = () => {
    offset += 25;
    draw();
  };
  q(".prev").onclick = () => {
    offset -= 25;
    draw();
  };
  q(".csv").onclick = () =>
    download(id, [
      cols.map((c) => c[0]),
      ...view.map((r) =>
        cols.map((c) =>
          r[c[1]] == null ? "" : c[2] === pct || c[1] === "fill_rate" ? r[c[1]] * 100 : r[c[1]],
        ),
      ),
    ]);
  draw();
}
function dateRange(id, dates, callback) {
  const host = $("#" + id);
  host.innerHTML = ["From", "To"]
    .map(
      (l, i) =>
        `<label>${l} <select aria-label="${l} date">${dates.map((d, j) => `<option value="${j}" ${j === (i ? dates.length - 1 : 0) ? "selected" : ""}>${d}</option>`).join("")}</select></label>`,
    )
    .join("");
  const [a, b] = host.querySelectorAll("select");
  function set(x, y) {
    a.value = x;
    b.value = y;
    callback(+x, +y);
  }
  a.onchange = () => set(+a.value, Math.max(+a.value, +b.value));
  b.onchange = () => set(Math.min(+a.value, +b.value), +b.value);
  return set;
}
// A focusable SVG supports pointer, touch and keyboard exploration. Missing weeks break the path.
function plot(id, rows, series, unit, inspect, initial = 0, ref = null) {
  const host = $("#" + id);
  if (host.observer) host.observer.disconnect();
  let pos = initial;
  const visible = new Set(series.map((s) => s[0]));
  host.innerHTML = '<div class="legend"></div><div class="lineplot"></div>';
  const legend = host.firstChild,
    box = host.lastChild;
  function paint() {
    const w = Math.max(250, Math.floor(box.clientWidth)),
      h = 235,
      L = 51,
      R = w - 14,
      T = 17,
      B = h - 30;
    const x = (i) => (rows.length === 1 ? (L + R) / 2 : L + (i * (R - L)) / (rows.length - 1));
    const vals = series.flatMap(([k]) =>
      visible.has(k) ? rows.map((r) => r[k]).filter((v) => v != null) : [],
    );
    const lo = Math.min(0, ...vals),
      hi = Math.max(1, ...vals, ref || 0),
      step = (hi - lo) / 4;
    const y = (v) => B - ((B - T) * (v - lo)) / (hi - lo);
    let svg = `<svg viewBox="0 0 ${w} ${h}" tabindex="0" role="slider" aria-label="Inspect dates with arrow keys" aria-valuemin="1" aria-valuemax="${rows.length}">`;
    for (let i = 0; i < 5; i++) {
      const v = lo + step * i;
      svg += `<path d="M${L} ${y(v)}H${R}" stroke="#dce3eb"/><text x="${L - 7}" y="${y(v) + 4}" text-anchor="end">${fmt(v, hi < 10 ? 1 : 0)}${unit}</text>`;
    }
    if (lo < 0) svg += `<path d="M${L} ${y(0)}H${R}" stroke="#526174"/>`;
    if (ref !== null) svg += `<path d="M${L} ${y(ref)}H${R}" stroke="#996211" stroke-dasharray="4 4"/>`;
    const tick = Math.ceil(rows.length / Math.max(2, Math.floor((R - L) / 78)));
    rows.forEach((r, i) => {
      if (i % tick === 0)
        svg += `<text x="${Math.min(w - 31, x(i))}" y="${h - 7}" text-anchor="middle">${rows.length > 45 ? new Date(r.d + "T12:00:00").toLocaleDateString("en-US", { month: "short", year: "2-digit" }) : shortDate(r.d)}</text>`;
    });
    for (const [k, label, color, dash] of series) {
      if (!visible.has(k)) continue;
      const path = rows
        .map((r, i) => (r[k] == null ? "" : `${!i || rows[i - 1][k] == null ? "M" : "L"}${x(i)} ${y(r[k])}`))
        .join("");
      svg += `<path d="${path}" stroke="${color}" stroke-width="2.4" stroke-linejoin="round" fill="none" stroke-dasharray="${dash || "none"}"/>`;
      rows.forEach((r, i) => {
        if (r[k] != null && (rows.length < 35 || rows[i - 1]?.[k] == null || rows[i + 1]?.[k] == null))
          svg += `<circle cx="${x(i)}" cy="${y(r[k])}" r="2.7" fill="${color}"/>`;
      });
    }
    box.innerHTML = svg + "<g></g></svg>";
    const node = box.firstChild;
    function focus(i) {
      pos = Math.max(0, Math.min(i, rows.length - 1));
      const r = rows[pos];
      node.setAttribute("aria-valuenow", pos + 1);
      node.setAttribute("aria-valuetext", r.d);
      node.lastChild.innerHTML =
        `<path d="M${x(pos)} ${T}V${B}" stroke="#7e8a9b" stroke-dasharray="3 3"/>` +
        series
          .map(([k, l, c]) =>
            !visible.has(k) || r[k] == null
              ? ""
              : `<circle cx="${x(pos)}" cy="${y(r[k])}" r="5" stroke="white" stroke-width="2" fill="${c}"/>`,
          )
          .join("");
      inspect(r);
    }
    node.onpointermove = node.onpointerdown = (e) =>
      focus(Math.round(((e.clientX - node.getBoundingClientRect().left - L) / (R - L)) * (rows.length - 1)));
    node.onkeydown = (e) => {
      if (["ArrowRight", "ArrowLeft"].includes(e.key)) {
        e.preventDefault();
        focus(pos + (e.key === "ArrowRight" ? 1 : -1));
      }
    };
    focus(pos);
  }
  legend.innerHTML = series
    .map(
      ([k, l, c, d]) =>
        `<button aria-pressed="true"><i style="border-color:${c};border-top-style:${d ? "dashed" : "solid"}"></i>${l}</button>`,
    )
    .join("");
  Array.from(legend.children).forEach((b, i) => {
    b.disabled = series.length === 1;
    b.onclick = () => {
      const k = series[i][0];
      if (visible.has(k)) {
        if (visible.size === 1) return;
        visible.delete(k);
      } else visible.add(k);
      b.setAttribute("aria-pressed", visible.has(k));
      paint();
    };
  });
  host.observer = new ResizeObserver(paint);
  host.observer.observe(box);
  paint();
}
