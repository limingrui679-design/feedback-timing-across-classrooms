"""Redraw the public results figure; optional dependency: matplotlib."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def primary_rows(file):
    with (RESULTS / file).open(newline="") as f:
        return [row for row in csv.DictReader(f) if row["population"] == "all"]


def render():
    scores = primary_rows("metrics.csv")
    names = (
        "Zero difference",
        "Course mean",
        "Enrollment mean",
        "Format mean",
        "Tuned format",
    )
    site_rows = sorted(
        primary_rows("site-comparison.csv"), key=lambda r: float(r["delta_mae"])
    )
    fig, axes = plt.subplots(
        1, 2, figsize=(10.8, 4.8), gridspec_kw={"width_ratios": [1, 1.34]}
    )
    left, right = axes
    for y, row in enumerate(scores):
        val = float(row["mae"])
        left.scatter(val, y, color="#155f65" if y == 0 else "#4e6375", s=45, zorder=4)
        left.text(val + 0.0011, y, f"{val:.4f}", va="center", fontsize=9)
    left.set_yticks(range(len(scores)), names)
    left.set_xlim(0.155, 0.188)
    left.set_xticks([0.16, 0.17, 0.18])
    left.set_ylim(4.6, -0.6)
    left.set_xlabel("Mean absolute error (standardized units)")
    left.set_title("Predicting 38 held-out courses", loc="left", fontweight="bold")
    left.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    for i, r in enumerate(site_rows):
        delta = float(r["delta_mae"])
        color = (
            "#17766c" if delta < -1e-10 else "#ae6037" if delta > 1e-10 else "#4e6375"
        )
        right.plot([0, delta], [i, i], color=color, lw=2)
        right.scatter(delta, i, color=color, s=18, zorder=3)
    right.axvline(0, color="#4e6375", lw=0.8)
    right.set_yticks(range(len(site_rows)), [r["site"] for r in site_rows], fontsize=8)
    right.set_ylim(len(site_rows) - 0.4, -0.6)
    right.set_ylabel("Held-out campus")
    right.set_xlabel("Change in error (tuned format minus zero)")
    right.set_title(
        "Where did using other campuses help?", loc="left", fontweight="bold"
    )
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="x", alpha=0.18)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
    fig.tight_layout(pad=1.5)
    fig.savefig(RESULTS / "classroom-forecasts.png", dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    render()
