"""Draws the weekly and band summary charts for project 05 from the processed CSVs.

The Analyze script already draws the distance, band and state charts; this
script draws the weekly views and the band on-time view that sit beside the
reports, and it neither rereads the raw files nor recomputes a median. It
reads only 09-weekly_scorecard.csv and 03-distance_band_summary.csv from
03-data/02-processed, so every point is a number that can be looked up there.

Run it from anywhere: python3 04-src/05-make_charts.py

Outputs in 02-visualizations/:
    06-weekly_orders.png
    07-weekly_days_and_on_time.png
    08-band_on_time_vs_median_days.png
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
BAND_NAMES = {"0-50": "0 to 50 km", "50-200": "50 to 200 km", "200-500": "200 to 500 km",
              "500-1000": "500 to 1,000 km", "1000+": "1,000+ km"}


def tidy(ax):
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(VIS / name, dpi=120)
    plt.close(fig)


def weekly() -> pd.DataFrame:
    t = pd.read_csv(PROC / "09-weekly_scorecard.csv", parse_dates=["week_start"])
    # Reindex to every Monday so a week with no purchase is a gap, not a zero.
    full = pd.date_range(t["week_start"].min(), t["week_start"].max(), freq="7D")
    return t.set_index("week_start").reindex(full)


def weekly_orders() -> None:
    t = weekly()
    fig, ax = plt.subplots(figsize=(9.6, 3.8))
    ax.plot(t.index, t["orders_purchased"], color=BLUE, lw=1.6)
    ax.set_ylabel("Orders purchased")
    ax.set_title("Weekly orders purchased; Mondays with no purchase are gaps")
    tidy(ax)
    save(fig, "06-weekly_orders.png")


def weekly_days_and_on_time() -> None:
    # Weeks with fewer than 100 delivered orders are left blank, because a
    # median of a handful of orders is noise rather than a week's service.
    t = weekly()
    thin = t["delivered_orders"].fillna(0) < 100
    t.loc[thin, ["median_purchase_to_door_days", "median_transit_days", "on_time_rate"]] = float("nan")
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9.6, 5.6), sharex=True)
    a1.plot(t.index, t["median_purchase_to_door_days"], color=BLUE, lw=1.6, label="Purchase to door")
    a1.plot(t.index, t["median_transit_days"], color=GREY, lw=1.6, label="Transit")
    a1.set_ylabel("Median days")
    a1.legend(frameon=False, loc="upper left")
    a2.plot(t.index, t["on_time_rate"] * 100, color=ORANGE, lw=1.6)
    a2.set_ylabel("On time, %")
    a1.set_title("Weekly median days and on-time rate; weeks under 100 delivered orders left blank")
    tidy(a1)
    tidy(a2)
    save(fig, "07-weekly_days_and_on_time.png")


def band_on_time_vs_days() -> None:
    t = pd.read_csv(PROC / "03-distance_band_summary.csv")
    names = [BAND_NAMES.get(b, b) for b in t["band"]]
    fig, ax1 = plt.subplots(figsize=(9.2, 4.4))
    ax1.bar(names, t["median_purchase_to_door"], color=BLUE)
    for i, v in enumerate(t["median_purchase_to_door"]):
        ax1.text(i, v + 0.3, f"{v:.1f} days", ha="center", fontsize=8)
    ax1.set_ylabel("Median purchase-to-door days")
    ax2 = ax1.twinx()
    ax2.plot(names, t["on_time_rate"] * 100, color=ORANGE, marker="o")
    for i, v in enumerate(t["on_time_rate"] * 100):
        ax2.text(i, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8, color=ORANGE)
    ax2.set_ylim(80, 100)
    ax2.set_ylabel("On time, %")
    ax1.set_title("The wait more than triples across the bands; the on-time rate slips only a few points")
    tidy(ax1)
    save(fig, "08-band_on_time_vs_median_days.png")


if __name__ == "__main__":
    VIS.mkdir(parents=True, exist_ok=True)
    weekly_orders()
    weekly_days_and_on_time()
    band_on_time_vs_days()
    print("wrote 3 charts to", VIS)
