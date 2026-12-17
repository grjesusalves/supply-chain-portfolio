"""Draws the summary charts for project 04 from the processed CSVs.

The Analyze and Construct scripts already draw the charts that explain the
freight-text gate and the regression; this script draws the summary views a
reader needs beside the reports, and it neither refits a model nor rereads the
raw file. It reads only the tables that 01-analyze_freight.py and
03-execute_freight.py wrote to 03-data/02-processed, so every bar is a number
that can be looked up there.

Run it from anywhere: python3 04-src/04-make_charts.py

Outputs in 02-visualizations/:
    05-median_vs_mean_by_mode.png
    06-air_vendor_medians.png
    08-what_if_upper_bound.png
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
PROC = PROJECT / "03-data" / "02-processed"
VIS = PROJECT / "02-visualizations"
BLUE, GREY, ORANGE = "#1f6feb", "#9aa5b1", "#c47b2b"
NAMED_MODES = ["Air", "Air Charter", "Truck", "Ocean"]
VENDOR_MIN_WEIGHED = 50


def tidy(ax):
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(VIS / name, dpi=120)
    plt.close(fig)


def median_vs_mean_by_mode() -> None:
    # The median is the typical weighed shipment; the mean is the tail. Both
    # sit on one axis so that the gap between them is the message.
    t = pd.read_csv(PROC / "28-kpi_by_mode.csv").set_index("shipment_mode").loc[NAMED_MODES]
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    x = range(len(NAMED_MODES))
    ax.bar([i - 0.2 for i in x], t["median_freight_per_kg"], 0.4, color=BLUE, label="Median")
    ax.bar([i + 0.2 for i in x], t["mean_freight_per_kg"], 0.4, color=GREY, label="Mean")
    for i, (md, mn) in enumerate(zip(t["median_freight_per_kg"], t["mean_freight_per_kg"])):
        ax.text(i - 0.2, md + 2, f"${md:.2f}", ha="center", fontsize=8)
        ax.text(i + 0.2, mn + 2, f"${mn:.2f}", ha="center", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{m}\nn={int(n):,}" for m, n in zip(NAMED_MODES, t["weighed_n"])])
    ax.set_ylabel("Freight per kg (USD), weighed shipments")
    ax.set_title("The median is the typical shipment; the mean is the tail")
    ax.legend(frameon=False)
    tidy(ax)
    save(fig, "05-median_vs_mean_by_mode.png")


def air_vendor_medians() -> None:
    # Air vendors with at least 50 weighed air shipments, Orgenics highlighted.
    t = pd.read_csv(PROC / "33-kpi_by_vendor_within_top_mode.csv")
    t = t[t["weighed_n"] >= VENDOR_MIN_WEIGHED].sort_values("median_freight_per_kg")
    colors = [ORANGE if v.startswith("Orgenics") else BLUE for v in t["vendor"]]
    labels = [v if len(v) <= 34 else v[:32] + "..." for v in t["vendor"]]
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.barh(labels, t["median_freight_per_kg"], color=colors)
    for i, (md, n) in enumerate(zip(t["median_freight_per_kg"], t["weighed_n"])):
        ax.text(md + 0.2, i, f"${md:.2f}  n={int(n):,}", va="center", fontsize=8)
    ax.set_xlim(0, t["median_freight_per_kg"].max() * 1.3)
    ax.set_xlabel("Median freight per kg on air (USD)")
    ax.set_title(f"Air vendors with at least {VENDOR_MIN_WEIGHED} weighed air shipments")
    tidy(ax)
    save(fig, "06-air_vendor_medians.png")


def what_if_upper_bound() -> None:
    # The scenario in three bars: what the heavy air notes actually cost, the
    # full gap to the heavy-truck median, and a quarter of that gap.
    s = pd.read_csv(PROC / "56-execute_scenario_result.csv").set_index("metric")["value"]
    actual = float(s["entering_total_freight_usd"])
    gap = float(s["dollar_difference_usd"])
    share = float(s["share_25_of_gap_usd"])
    n = int(float(s["entering_n"]))
    labels = [f"Actual freight,\n{n:,} heavy air notes", "Gap to heavy-truck\nmedian (upper bound)", "25% of the gap"]
    vals = [actual / 1e6, gap / 1e6, share / 1e6]
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.bar(labels, vals, color=[GREY, ORANGE, ORANGE])
    for i, v in enumerate(vals):
        ax.text(i, v + 0.4, f"${v:.1f} million" if i < 2 else f"${v:.2f} million", ha="center", fontsize=9)
    ax.set_ylabel("USD, millions (2006 to 2015)")
    ax.set_title("A what-if upper bound, not a booked saving")
    tidy(ax)
    save(fig, "08-what_if_upper_bound.png")


if __name__ == "__main__":
    VIS.mkdir(parents=True, exist_ok=True)
    median_vs_mean_by_mode()
    air_vendor_medians()
    what_if_upper_bound()
    print("wrote 3 charts to", VIS)
