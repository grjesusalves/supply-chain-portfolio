"""Prepare and validate the Olist extracts for the shared renderer."""
from __future__ import annotations

import html
import json
import re
import math
import sys
from decimal import Decimal
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
PROC = PROJECT / "03-data" / "02-processed"
DASH = PROJECT / "02-visualizations"
DOCS = PROJECT.parent / "docs" / "05-logistics-dashboard"

REPO_URL = "https://github.com/grjesusalves/supply-chain-portfolio"
PROJECT_URL = REPO_URL + "/tree/main/05-logistics-dashboard"
BLOB_URL = REPO_URL + "/blob/main/05-logistics-dashboard/"

# ---------------------------------------------------------------------------
# Locked figures, as they must read on the page. These are the numbers in the
# Analyze and Execute reports. The page formats its own numbers from the
# extracts and compares the strings, so a rounding drift is also caught.
# ---------------------------------------------------------------------------
EXPECTED = {
    "delivered_orders": "96,470",
    "delivered_items": "110,189",
    "median_p2d": "10.2",
    "median_transit": "7.1",
    "median_handling": "1.8",
    "on_time_n": "89,936",
    "on_time_pct": "93.2%",
    "cross_n": "70,328",
    "cross_pct": "63.8%",
    "freight_total": "R$2,202,835.80",
    "median_freight": "R$16.26",
    "weeks": 101,
    "band_orders": ["11,672", "12,832", "30,258", "25,829", "15,401"],
    "band_p2d": ["4.9", "6.5", "10.0", "12.1", "16.4"],
    "band_transit": ["2.0", "3.4", "7.0", "8.8", "13.2"],
    "band_handling_range": ("1.7", "1.9"),
    "band_ontime": ["95.6%", "95.3%", "93.6%", "92.9%", "89.6%"],
    "band_freight": ["R$9.06", "R$11.92", "R$15.70", "R$17.75", "R$25.38"],
    "sp_people": "41.9%",
    "sp_sellers": "59.7%",
    "no_seller_states": ["AL", "AP", "RR", "TO"],
    "first_delivered_purchase": "15 Sep 2016",
    "last_delivered_purchase": "29 Aug 2018",
}

BAND_CODES = ["0-50", "50-200", "200-500", "500-1000", "1000+"]
# Short labels for chart rows. The CSV label "1,000 km or more" is kept in
# the table; the chart uses "1,000+ km" so the row label fits.
BAND_SHORT = ["0 to 50 km", "50 to 200 km", "200 to 500 km", "500 to 1,000 km", "1,000+ km"]

STATE_NAMES = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia",
    "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás",
    "MA": "Maranhão", "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso",
    "PA": "Pará", "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná",
    "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RO": "Rondônia", "RR": "Roraima",
    "RS": "Rio Grande do Sul", "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo",
    "TO": "Tocantins",
}

def fail(message):
    """Stop before writing anything. Same rule as construct_logistics."""
    print("DISAGREEMENT", message)
    raise SystemExit(1)


def esc(text):
    return html.escape(str(text), quote=True)


def n0(x):
    return f"{int(x):,}"


def d1(x):
    return f"{float(x):.1f}"


def pct1(num, den):
    return f"{100.0 * num / den:.1f}%"


def brl(x):
    return f"R${float(x):,.2f}"


def brl_from_cents(cents):
    whole, frac = divmod(int(cents), 100)
    return f"R${whole:,}.{frac:02d}"


def fmt_date(ts):
    """'26 Feb 2018' without a leading zero on the day."""
    ts = pd.Timestamp(ts)
    return f"{ts.day} {ts.strftime('%b %Y')}"


# ---------------------------------------------------------------------------
# Load and check
# ---------------------------------------------------------------------------
def load():
    # freight_total_brl is read as text so the total is summed in exact
    # cents, not as binary floats.
    weekly = pd.read_csv(
        PROC / "09-weekly_scorecard.csv", dtype={"freight_total_brl": str}
    )
    bands = pd.read_csv(PROC / "10-distance_bands.csv").sort_values("band_order")
    band_summary = pd.read_csv(PROC / "03-distance_band_summary.csv")
    states = pd.read_csv(PROC / "11-state_coverage.csv")
    summary = json.loads((PROC / "08-analyze_summary.json").read_text(encoding="utf-8"))
    return weekly, bands, band_summary, states, summary


def compute(weekly, bands, band_summary, states, summary):
    """Format every page number from the extracts. No metric is re-derived
    from raw data here; sums are of counts that the extracts already hold,
    and medians are read, never averaged across weeks.
    """
    m = {}
    delivered = int(weekly["delivered_orders"].fillna(0).sum())
    items = int(weekly["delivered_items"].fillna(0).sum())
    on_time = int(weekly["on_time_orders"].fillna(0).sum())
    cross = int(weekly["cross_state_items"].fillna(0).sum())
    cents = sum(
        int(Decimal(s) * 100)
        for s in weekly["freight_total_brl"].dropna()
        if str(s).strip() != ""
    )
    med = summary["medians"]
    m["delivered_orders"] = n0(delivered)
    m["delivered_items"] = n0(items)
    m["on_time_n"] = n0(on_time)
    m["on_time_pct"] = pct1(on_time, delivered)
    m["cross_n"] = n0(cross)
    m["cross_pct"] = pct1(cross, items)
    m["freight_total"] = brl_from_cents(cents)
    # Extract-level medians are computed on orders/items by Analyze. The
    # weekly medians are never averaged to stand in for them.
    m["median_p2d"] = d1(med["res_med_p2d"][0]["median_x"])
    m["median_transit"] = d1(med["res_med_transit_nonneg"][0]["median_x"])
    m["median_handling"] = d1(med["res_med_handling_nonneg"][0]["median_x"])
    m["median_freight"] = brl(med["res_med_freight"][0]["median_x"])
    m["weeks"] = len(weekly)

    if list(bands["band"]) != BAND_CODES:
        fail(f"band order {list(bands['band'])}")
    # 03-distance_band_summary.csv is the Analyze table at the SAME grain (one
    # row per band). It is not a join across grains. Check that the columns
    # both files carry agree before taking handling and on-time from it.
    bs = band_summary.set_index("band").loc[BAND_CODES]
    for code, row in zip(BAND_CODES, bands.to_dict("records")):
        s = bs.loc[code]
        if int(s["orders"]) != int(row["orders"]):
            fail(f"band {code} orders differ between band extracts")
        if abs(s["median_purchase_to_door"] - row["median_purchase_to_door_days"]) > 1e-9:
            fail(f"band {code} p2d differs between band extracts")
        if abs(s["median_transit_nonneg"] - row["median_transit_days"]) > 1e-9:
            fail(f"band {code} transit differs between band extracts")
        if abs(float(s["median_freight"]) - float(row["median_freight_brl"])) > 1e-9:
            fail(f"band {code} freight differs between band extracts")
    m["band_orders"] = [n0(x) for x in bands["orders"]]
    m["band_p2d"] = [d1(x) for x in bands["median_purchase_to_door_days"]]
    m["band_transit"] = [d1(x) for x in bands["median_transit_days"]]
    m["band_handling"] = [d1(x) for x in bs["median_handling_nonneg"]]
    m["band_handling_range"] = (min(m["band_handling"]), max(m["band_handling"]))
    m["band_ontime"] = [
        pct1(int(n), int(o)) for n, o in zip(bs["on_time_n"], bs["orders"])
    ]
    m["band_freight"] = [brl(x) for x in bands["median_freight_brl"]]

    st = states.set_index("state")
    m["sp_people"] = f"{100 * st.loc['SP', 'people_share']:.1f}%"
    m["sp_sellers"] = f"{100 * st.loc['SP', 'seller_share']:.1f}%"
    m["no_seller_states"] = sorted(
        states.loc[(states["sellers"] == 0) & (states["customer_people"] > 0), "state"]
    )
    dates = summary["snapshot"]["res_dates"][0]
    m["first_delivered_purchase"] = fmt_date(dates["min_purchase_population"])
    m["last_delivered_purchase"] = fmt_date(dates["max_purchase_population"])

    for key, want in EXPECTED.items():
        got = m[key]
        if isinstance(want, list):
            got = list(got)
        if got != want:
            fail(f"{key}: page would show {got!r}, locked value is {want!r}")
        print(f"CHECK {key}: PASS {got}")
    return m


# ---------------------------------------------------------------------------
def nice_ceiling(value, step):
    return step * math.ceil(value / step)


# ---------------------------------------------------------------------------
# Exhibit 1: weekly trend, three stacked panels on one time axis
# ---------------------------------------------------------------------------
def page_data(weekly, bands, band_summary, states, m):
    """Everything the browser needs, as JSON, one block per extract.

    The three extracts stay separate keys (weeks, bands, states); the script
    never looks one up in another. Display strings are formatted here in
    Python, with the same helpers as the static page, so a tooltip cannot
    round differently from the table next to it. Raw numbers are included
    only where the script must position a mark or sum weekly counts.
    """
    frame = weekly.copy()
    frame["week_start"] = pd.to_datetime(frame["week_start"])
    frame = frame.set_index("week_start").sort_index()
    mondays = pd.date_range(frame.index.min(), frame.index.max(), freq="W-MON")

    def num(v, cast=float):
        return None if pd.isna(v) else cast(v)

    weeks = []
    for d in mondays:
        if d not in frame.index:
            # A Monday with no purchase: a gap, never a zero.
            weeks.append({"d": d.strftime("%Y-%m-%d"), "s": "gap", "lab": {"d": fmt_date(d)}})
            continue
        r = frame.loc[d]
        delivered = num(r["delivered_orders"], int)
        rec = {
            "d": d.strftime("%Y-%m-%d"),
            # nodel: purchases but no delivered order, so days, on-time,
            # freight and cross-state stay blank (None), not zero.
            "s": "ok" if delivered is not None else "nodel",
            "p": int(r["orders_purchased"]),
            "n": delivered,
            "m": num(r["median_purchase_to_door_days"]),
            "r": num(r["on_time_rate"]),
            "o": num(r["on_time_orders"], int),
            "it": num(r["delivered_items"], int),
            "ci": num(r["cross_state_items"], int),
        }
        lab = {"d": fmt_date(d), "p": n0(rec["p"])}
        if delivered is not None:
            lab.update(n=n0(delivered), m=d1(rec["m"]), r=f"{100 * rec['r']:.1f}%", o=n0(rec["o"]))
        rec["lab"] = lab
        weeks.append(rec)

    # Guards on the embedded block: the weekly counts the script will sum
    # must reproduce the locked full-period totals exactly.
    ok = [w for w in weeks if w["s"] == "ok"]
    checks = {
        "json purchase weeks": (sum(w["s"] != "gap" for w in weeks), EXPECTED["weeks"]),
        "json gap Mondays": (sum(w["s"] == "gap" for w in weeks), 11),
        "json weeks without delivery": (sum(w["s"] == "nodel" for w in weeks), 10),
        "json delivered orders": (n0(sum(w["n"] for w in ok)), EXPECTED["delivered_orders"]),
        "json on-time orders": (n0(sum(w["o"] for w in ok)), EXPECTED["on_time_n"]),
        "json delivered items": (n0(sum(w["it"] for w in ok)), EXPECTED["delivered_items"]),
        "json cross-state items": (n0(sum(w["ci"] for w in ok)), EXPECTED["cross_n"]),
        "json on-time rate from weekly sums": (
            pct1(sum(w["o"] for w in ok), sum(w["n"] for w in ok)), EXPECTED["on_time_pct"]),
        "json cross-state share from weekly sums": (
            pct1(sum(w["ci"] for w in ok), sum(w["it"] for w in ok)), EXPECTED["cross_pct"]),
    }
    for label, (got, want) in checks.items():
        if got != want:
            fail(f"{label}: {got} != {want}")
        print(f"CHECK {label}: PASS {got}")

    idx = {w["d"]: i for i, w in enumerate(weeks)}
    busy = [i for i, w in enumerate(weeks) if w["s"] == "ok" and w["n"] >= 100]
    low_idx = min(busy, key=lambda i: weeks[i]["r"])
    peak_idx = max((i for i, w in enumerate(weeks) if w["s"] == "ok"), key=lambda i: weeks[i]["n"])

    def preset(lo, hi):
        sel = [i for i, w in enumerate(weeks) if lo <= w["d"] < hi]
        return [sel[0], sel[-1]]

    band_rows = []
    for i, r in enumerate(bands.to_dict("records")):
        band_rows.append({
            "code": BAND_CODES[i], "label": r["band_label"], "short": BAND_SHORT[i],
            "orders": m["band_orders"][i], "items": n0(r["items"]),
            "hand": m["band_handling"][i], "tran": m["band_transit"][i],
            "door": m["band_p2d"][i], "ot": m["band_ontime"][i], "fr": m["band_freight"][i],
        })

    state_rows = []
    for r in states.to_dict("records"):
        state_rows.append({
            "code": r["state"], "name": STATE_NAMES[r["state"]],
            "people": n0(r["customer_people"]), "sellers": n0(r["sellers"]),
            "ps": r["people_share"], "ss": r["seller_share"],
            "psl": f"{100 * r['people_share']:.1f}%", "ssl": f"{100 * r['seller_share']:.1f}%",
        })

    return {
        "weeks": weeks,
        "ordersHi": int(nice_ceiling(max(w.get("p") or 0 for w in weeks) * 1.05, 500)),
        "lowIdx": low_idx, "peakIdx": peak_idx,
        "presets": {
            "all": [0, len(weeks) - 1],
            "2017": preset("2017-01-01", "2018-01-01"),
            "2018": preset("2018-01-01", "2019-01-01"),
        },
        # Reference lines sit at the displayed full-period figures; the label
        # next to each is the locked string itself.
        "ref": {"p2d": float(m["median_p2d"]), "p2dLab": m["median_p2d"],
                "ot": float(m["on_time_pct"].rstrip("%")), "otLab": m["on_time_pct"]},
        "bands": band_rows,
        "states": state_rows,
    }


def extract():
    weekly, bands, band_summary, states, summary = load()
    m = compute(weekly, bands, band_summary, states, summary)
    return page_data(weekly, bands, band_summary, states, m)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "suite"))
    from build import render
    render(5)
