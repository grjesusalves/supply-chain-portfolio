"""Draws the summary charts for project 02 from the processed CSVs.

Nothing here reruns the policy search. The script only reads the tables that
01-analyze_inventory.py and 02-construct_policy.py already wrote to
03-data/02-processed, so every bar and dot is a number you can look up there.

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
BLUE, GREY, ORANGE = "#1f6feb", "#9aa5b1", "#c47b2b"


def tidy(ax):
    ax.spines[["top", "right"]].set_visible(False)


def items_vs_units(summary: pd.DataFrame) -> None:
    # Share of items next to share of units for each ABC class.
    s = summary[summary["abc_class"].isin(["A", "B", "C"])].set_index("abc_class")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.38
    xs = range(3)
    a = ax.bar([x - width / 2 for x in xs], s["item_share"] * 100, width, color=GREY, label="Share of items")
    b = ax.bar([x + width / 2 for x in xs], s["unit_share"] * 100, width, color=BLUE, label="Share of units")
    for bar in list(a) + list(b):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f"{bar.get_height():.0f}%", ha="center", fontsize=9)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"Class {c}\n({int(n)} items)" for c, n in zip(s.index, s["n_items"])])
    ax.set_ylabel("Percent")
    ax.set_ylim(0, 95)
    ax.set_title("Class A is 558 items, about 39% of the list, holding 80% of units")
    ax.legend(frameon=False)
    tidy(ax)
    fig.tight_layout()
    fig.savefig(VIS / "05-items_vs_units_by_class.png", dpi=120)
    plt.close(fig)


def bias_by_class(err: pd.DataFrame) -> None:
    # Total forecast minus actual, as a share of actual units, by class.
    e = err[err["scope"].isin(["A", "B", "C", "overall"])].set_index("scope").loc[["A", "B", "C", "overall"]]
    vals = e["bias_share_of_units"] * 100
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = [ORANGE if v < 0 else BLUE for v in vals]
    bars = ax.bar(["Class A", "Class B", "Class C", "All items"], vals, color=colors)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, v + (3 if v >= 0 else -8), f"{v:+.1f}%", ha="center", fontsize=9)
    ax.axhline(0, color="#444", lw=1)
    ax.set_ylabel("Forecast minus actual, % of actual units")
    ax.set_title("The forecast runs low on class A and high everywhere else")
    tidy(ax)
    fig.tight_layout()
    fig.savefig(VIS / "06-bias_by_class.png", dpi=120)
    plt.close(fig)


def unfilled_share(policy: pd.DataFrame) -> None:
    # The fill_rate column holds the UNFILLED share of units, so 0.03 means 3% short.
    vals = policy["fill_rate"] * 100
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(vals, bins=[x * 0.25 for x in range(0, 22)], color=BLUE, edgecolor="white")
    ax.axvline(5, color=ORANGE, lw=2, ls="--")
    ax.text(5.05, ax.get_ylim()[1] * 0.9, "5% cap", color=ORANGE)
    ax.set_xlabel("Share of each item's units left unfilled in the 28-day replay (%)")
    ax.set_ylabel("Class A items")
    ax.set_title("All 558 class A items finish under the 5% cap")
    tidy(ax)
    fig.tight_layout()
    fig.savefig(VIS / "07-unfilled_share_by_item.png", dpi=120)
    plt.close(fig)


def safety_stock_vs_error(policy: pd.DataFrame, errors: pd.DataFrame) -> None:
    # Safety stock against the item's 28-day forecast miss and against its volume.
    df = policy.merge(errors[["item_id", "bias"]], on="item_id", how="left")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    axes[0].scatter(df["units_demanded"], df["safety_stock"], s=10, color=GREY)
    axes[0].set_xlabel("Units sold in the holdout")
    axes[0].set_ylabel("Safety stock (units)")
    axes[0].set_title("Against sales volume")
    axes[1].scatter(df["bias"], df["safety_stock"], s=10, color=BLUE)
    axes[1].axvline(0, color="#444", lw=1)
    axes[1].set_xlabel("Forecast minus actual over 28 days (units)")
    axes[1].set_title("Against the forecast miss")
    for ax in axes:
        tidy(ax)
    fig.suptitle("Safety stock follows how far the forecast fell short, not how much the item sells")
    fig.tight_layout()
    fig.savefig(VIS / "08-safety_stock_vs_forecast_miss.png", dpi=120)
    plt.close(fig)


def main() -> None:
    summary = pd.read_csv(PROC / "02-abc_class_summary.csv")
    err = pd.read_csv(PROC / "04-forecast_error_summary.csv")
    policy = pd.read_csv(PROC / "06-policy.csv")
    errors = pd.read_csv(PROC / "03-forecast_errors.csv")
    items_vs_units(summary)
    bias_by_class(err)
    unfilled_share(policy)
    safety_stock_vs_error(policy, errors)
    print("Wrote charts 05 to 08 to", VIS)


if __name__ == "__main__":
    main()
