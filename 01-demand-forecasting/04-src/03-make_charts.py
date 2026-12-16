"""Draws the summary charts for project 01 from the processed CSVs.

This script doesn't touch the raw M5 files and doesn't refit anything. It
only reads the scores that 02-construct_forecast.py already wrote to
03-data/02-processed, so every bar on these charts is a number you can find
in 19-ca3_foods_metrics.csv or 12-ca_zero_share.csv.

Run it from anywhere: python 04-src/03-make_charts.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
PROC = PROJECT / "03-data" / "02-processed"
VIS = PROJECT / "02-visualizations"

NAMES = {"baseline_lag28": "Lag-28 baseline", "lightgbm": "LightGBM"}
COLORS = {"baseline_lag28": "#9aa5b1", "lightgbm": "#1f6feb"}


def headline_scores(metrics: pd.DataFrame) -> None:
    # WAPE, MAPE and bias side by side for the two methods, in percent.
    overall = metrics[metrics["slice"] == "overall"].set_index("model")
    labels = ["WAPE", "MAPE (days with sales)", "Bias"]
    cols = ["wape", "mape", "bias"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.38
    for i, model in enumerate(["baseline_lag28", "lightgbm"]):
        vals = [overall.loc[model, c] * 100 for c in cols]
        xs = [x + (i - 0.5) * width for x in range(len(cols))]
        bars = ax.bar(xs, vals, width, label=NAMES[model], color=COLORS[model])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.1f}%", ha="center", fontsize=9)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Percent")
    ax.set_title("CA_3 food holdout (Apr 25 to May 22, 2016): lower WAPE and MAPE are better")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(VIS / "08-headline_scores.png", dpi=120)
    plt.close(fig)


def wape_by_weekday(metrics: pd.DataFrame) -> None:
    # One pair of bars per weekday, so you can see LightGBM wins every day.
    order = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    wd = metrics[metrics["slice"] == "weekday"].pivot(index="weekday", columns="model", values="wape").loc[order]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.38
    for i, model in enumerate(["baseline_lag28", "lightgbm"]):
        xs = [x + (i - 0.5) * width for x in range(len(order))]
        ax.bar(xs, wd[model] * 100, width, label=NAMES[model], color=COLORS[model])
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([d[:3] for d in order])
    ax.set_ylabel("WAPE (%)")
    ax.set_title("WAPE by weekday on the holdout: LightGBM is lower on all seven days")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(VIS / "09-wape_by_weekday.png", dpi=120)
    plt.close(fig)


def zero_share(zero: pd.DataFrame) -> None:
    # Share of item-store-days with zero sales, by category and by store.
    rows = zero[zero["slice_type"].isin(["category", "store"])].copy()
    rows["label"] = rows["slice"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#1f6feb" if t == "category" else "#9aa5b1" for t in rows["slice_type"]]
    bars = ax.bar(rows["label"], rows["zero_share"] * 100, color=colors)
    for b, v in zip(bars, rows["zero_share"] * 100):
        ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.0f}%", ha="center", fontsize=9)
    ax.axhline(zero.loc[zero["slice_type"] == "all", "zero_share"].iloc[0] * 100, color="#444", lw=1, ls=":")
    ax.set_ylabel("Share of item-days with zero sales (%)")
    ax.set_ylim(0, 100)
    ax.set_title("About two thirds of California item-days sell nothing (dotted line = all CA)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(VIS / "10-zero_share_by_category_and_store.png", dpi=120)
    plt.close(fig)


def main() -> None:
    metrics = pd.read_csv(PROC / "19-ca3_foods_metrics.csv")
    zero = pd.read_csv(PROC / "12-ca_zero_share.csv")
    headline_scores(metrics)
    wape_by_weekday(metrics)
    zero_share(zero)
    print("Wrote 08, 09 and 10 to", VIS)


if __name__ == "__main__":
    main()
