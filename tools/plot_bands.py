"""Draw the README comparison from the same held-out course data as the explorer."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
PAPER, INK = "#f8f6f0", "#242643"
BAND, DOT, MISS = "#b8bae4", "#424385", "#b7471c"


def main():
    data = json.loads((ROOT / "docs/bands.json").read_text())
    fig, panels = plt.subplots(1, 2, figsize=(12, 6.3), sharey=True)
    fig.patch.set_facecolor(PAPER)
    fig.subplots_adjust(left=0.085, right=0.96, top=0.77, bottom=0.16, wspace=0.24)
    fig.text(
        0.05,
        0.93,
        "How much of a campus fits inside the forecast?",
        fontfamily="DejaVu Serif",
        fontsize=24,
        color=INK,
        va="top",
    )
    fig.text(
        0.05,
        0.85,
        "ManyClasses 1  /  38 courses  /  15 held-out campuses  /  75% nominal target",
        fontsize=10,
        color=DOT,
    )
    for ax, method, title in zip(
        panels, ("course", "campus"), ("Individual course", "Campus maximum")
    ):
        ax.set_facecolor(PAPER)
        rows = [
            r for r in data["points"] if r["target"] == 75 and r["method"] == method
        ]
        stats = next(
            s for s in data["scores"] if s["target"] == 75 and s["method"] == method
        )
        for site in range(1, 16):
            local = [r for r in rows if r["site"] == site]
            ax.hlines(site, -0.8, 0.8, color="#e4e2d9", lw=0.6, zorder=0)
            ax.hlines(
                site, local[0]["lower"], local[0]["upper"], color=BAND, lw=5, zorder=1
            )
            for r in local:
                ax.scatter(
                    r["observed"],
                    site,
                    marker="o" if r["covered"] else "D",
                    color=DOT if r["covered"] else MISS,
                    edgecolors=PAPER,
                    linewidths=0.5,
                    s=19,
                    zorder=3,
                )
        ax.axvline(0, color="#9492a1", lw=0.65, zorder=0)
        ax.set(
            xlim=(-0.8, 0.8),
            ylim=(15.6, 0.4),
            yticks=range(1, 16),
            xticks=[-0.8, -0.4, 0, 0.4, 0.8],
        )
        ax.set_title(
            f"{title}   ·   {stats['covered_campuses']}/15 campuses",
            loc="left",
            fontsize=12,
            fontweight="bold",
            color=INK,
            pad=12,
        )
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=8, colors=INK, pad=4)
    panels[0].set_ylabel("Campus", color=INK)
    fig.text(
        0.51,
        0.092,
        "Immediate minus delayed score in standardised units",
        ha="center",
        fontsize=10,
        color=INK,
    )
    handles = [
        Line2D([], [], lw=4, color=BAND, label="Forecast band"),
        Line2D([], [], lw=0, marker="o", color=DOT, label="Covered course"),
        Line2D([], [], lw=0, marker="D", color=MISS, label="Outside band"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.savefig(ROOT / "results/campus-bands.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
