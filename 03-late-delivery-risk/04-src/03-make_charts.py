"""Draws the summary charts for project 03 from the processed CSVs.

The script neither refits a model nor rereads the raw file. It reads only the
tables that 01-analyze_late_delivery.py and 02-construct_late_delivery.py
already wrote to 03-data/02-processed, so every bar and dot is a number that
can be looked up there. It also writes 40-mode_scorecard.csv, a restatement of
three of those tables in the shape the dashboard and chart 09 read.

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
BLUE, GREY, ORANGE, GREEN = "#1f6feb", "#9aa5b1", "#c47b2b", "#0f6b4c"
MODES = ["First Class", "Second Class", "Same Day", "Standard Class"]


def tidy(ax):
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(VIS / name, dpi=120)
    plt.close(fig)


def mode_by_market() -> None:
    # Late rate for each shipping mode inside each market, so the mode gap and
    # the much smaller market gap sit on one axis.
    t = pd.read_csv(PROC / "11-late_rate_by_mode_and_market.csv")
    markets = sorted(t["Market"].unique())
    colors = ["#1f4e79", "#4f81bd", "#9dc3e6", GREY, ORANGE]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    width = 0.16
    for i, m in enumerate(markets):
        s = t[t["Market"] == m].set_index("Shipping Mode").reindex(MODES)
        xs = [x + (i - 2) * width for x in range(len(MODES))]
        ax.bar(xs, s["late_rate"] * 100, width, color=colors[i], label=m)
    ax.set_xticks(range(len(MODES)))
    ax.set_xticklabels(MODES)
    ax.set_ylabel("Late rate, % of non-canceled lines")
    ax.set_ylim(0, 110)
    ax.set_title("Inside each mode the five markets barely separate")
    ax.legend(frameon=False, ncol=5, fontsize=8, loc="upper right")
    tidy(ax)
    save(fig, "03-late_rate_by_mode_and_market.png")


def region_vs_mix() -> None:
    # Each region's actual late rate against the rate its own mode mix implies.
    t = pd.read_csv(PROC / "13-region_rate_vs_mode_mix.csv")
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.scatter(t["rate_implied_by_mode_mix"] * 100, t["late_rate"] * 100, s=t["lines"] / 120, color=BLUE, alpha=0.7)
    lo, hi = 50, 62
    ax.plot([lo, hi], [lo, hi], color=GREY, lw=1, ls="--", label="Actual equals the mix")
    for name in ["Canada", "Central Africa", "Central America", "Western Europe"]:
        r = t[t["Order Region"].str.strip() == name].iloc[0]
        ax.annotate(name, (r["rate_implied_by_mode_mix"] * 100, r["late_rate"] * 100), xytext=(6, 4), textcoords="offset points", fontsize=8)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("Late rate implied by the region's mode mix, %")
    ax.set_ylabel("Actual late rate, %")
    ax.set_title("Most regions sit on the rate their mode mix implies\n(dot size is lines)")
    ax.legend(frameon=False, loc="upper left")
    tidy(ax)
    save(fig, "07-region_rate_vs_mode_mix.png")


def auc_inside_modes() -> None:
    # Test ROC AUC computed inside each mode where the flag still varies.
    t = pd.read_csv(PROC / "32-construct_metrics_by_mode.csv")
    t = t[t["shipping_mode"].isin(["Second Class", "Same Day", "Standard Class"])]
    names = {"shipping_mode_baseline": "Mode baseline", "logistic_regression": "Logistic regression", "random_forest": "Random forest"}
    t = t[t["model"].isin(names)]
    modes = ["Second Class", "Same Day", "Standard Class"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    width = 0.26
    for i, (key, label) in enumerate(names.items()):
        s = t[t["model"] == key].set_index("shipping_mode").reindex(modes)
        xs = [x + (i - 1) * width for x in range(3)]
        bars = ax.bar(xs, s["roc_auc"], width, color=[GREY, BLUE, ORANGE][i], label=label)
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.005, f"{b.get_height():.3f}", ha="center", fontsize=7)
    ax.axhline(0.5, color="#444", lw=1)
    ax.set_xticks(range(3))
    ax.set_xticklabels(modes)
    ax.set_ylim(0.4, 0.55)
    ax.set_ylabel("Test ROC AUC inside the mode")
    ax.set_title("Inside the modes that vary, neither model ranks late lines")
    ax.legend(frameon=False, fontsize=8)
    tidy(ax)
    save(fig, "04-auc_inside_each_mode.png")


def importance_by_field() -> None:
    # Forest impurity importance summed back to the original field.
    t = pd.read_csv(PROC / "29-construct_importances_grouped.csv").sort_values("importance")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(t["source_column"], t["importance"] * 100, color=[ORANGE if s == "Shipping Mode" else BLUE for s in t["source_column"]])
    for b in bars:
        ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=8)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Share of the forest's impurity importance, %")
    ax.set_title("The forest is the shipping mode")
    tidy(ax)
    save(fig, "05-forest_importance_by_field.png")


def category_rate_vs_lines() -> None:
    # Category late rate against its line count, on a log scale for lines.
    t = pd.read_csv(PROC / "09-late_rate_by_category.csv")
    overall = pd.read_csv(PROC / "40-mode_scorecard.csv").iloc[0]["late_rate"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(t["lines"], t["late_rate"] * 100, color=BLUE, alpha=0.75)
    ax.axhline(overall * 100, color=GREY, ls="--", lw=1, label=f"All non-canceled lines, {overall * 100:.1f}%")
    for name in ["Golf Bags & Carts", "Men's Golf Clubs", "Cleats", "Fan Shop"]:
        r = t[t["Category Name"].str.strip() == name]
        if len(r):
            r = r.iloc[0]
            ax.annotate(name, (r["lines"], r["late_rate"] * 100), xytext=(6, 4), textcoords="offset points", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("Non-canceled lines in the category (log scale)")
    ax.set_ylabel("Late rate, %")
    ax.set_title("The extreme category rates sit on the smallest categories")
    ax.legend(frameon=False)
    tidy(ax)
    save(fig, "08-category_rate_vs_lines.png")


def write_mode_scorecard() -> None:
    """Write 40-mode_scorecard.csv, the table the dashboard and chart 09 read.

    It restates numbers already in 04-kpi_overall.csv (the non-canceled row),
    06-late_rate_by_shipping_mode.csv and 15-scheduled_days_by_shipping_mode.csv:
    one row for all non-canceled lines, then one row per shipping mode, with
    the median real days and the scheduled days beside the late rate.
    """
    k = pd.read_csv(PROC / "04-kpi_overall.csv")
    k = k[k["population"] == "kpi_non_canceled_lines"].iloc[0]
    m = pd.read_csv(PROC / "06-late_rate_by_shipping_mode.csv")
    s = pd.read_csv(PROC / "15-scheduled_days_by_shipping_mode.csv")
    sched = dict(zip(s["Shipping Mode"], s["Days for shipment (scheduled)"]))
    rows = [{
        "shipping_mode": "All non-canceled", "lines": k["lines"], "late_lines": k["late_lines"],
        "on_time_lines": k["on_time_lines"], "late_rate": k["late_rate"], "median_slip": k["median_slip"],
        "median_real_days": k["median_lead"], "scheduled_days": None,
    }]
    for _, r in m.iterrows():
        rows.append({
            "shipping_mode": r["Shipping Mode"], "lines": r["lines"], "late_lines": r["late_lines"],
            "on_time_lines": r["on_time_lines"], "late_rate": r["late_rate"], "median_slip": r["median_slip"],
            "median_real_days": r["median_lead"], "scheduled_days": sched[r["Shipping Mode"]],
        })
    out = pd.DataFrame(rows)
    for col in ["lines", "late_lines", "on_time_lines", "median_slip", "median_real_days", "scheduled_days"]:
        out[col] = out[col].astype("Int64")
    out.to_csv(PROC / "40-mode_scorecard.csv", index=False)


def main() -> None:
    write_mode_scorecard()
    mode_by_market()
    region_vs_mix()
    auc_inside_modes()
    importance_by_field()
    category_rate_vs_lines()
    print("Wrote charts 03, 04, 05, 07 and 08 to", VIS)


if __name__ == "__main__":
    main()
