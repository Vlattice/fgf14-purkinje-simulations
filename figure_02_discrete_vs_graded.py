"""
Figure 2: Discrete (genetic) vs graded (epigenetic) FGF14 loss.

This figure shows the central testable prediction of the acquired
molecular phenocopy hypothesis: at the same population-mean FGF14
loss, discrete and graded distributions produce distinguishable
population-level firing statistics.

Generates a three-panel figure:
- Left: FGF14 level distribution across the population
- Center: firing rate distribution
- Right: bar chart of summary statistics

Run from repository root:
    python scripts/figure_02_discrete_vs_graded.py
"""

import sys
from pathlib import Path

SRC_PATH = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_PATH))

import numpy as np
import matplotlib.pyplot as plt

from protocols import compare_loss_patterns
from analysis import population_summary


def main(
    output_path: str = "figures/figure_02_discrete_vs_graded.png",
    fgf14_mean: float = 0.5,
    n_neurons: int = 500,
):
    genetic, epigenetic = compare_loss_patterns(
        fgf14_mean=fgf14_mean,
        n_neurons=n_neurons,
        duration_ms=1500.0,
    )

    summary_g = population_summary(
        genetic["fgf14_levels"],
        genetic["firing_rates_hz"],
        genetic["is_quiescent"],
    )
    summary_e = population_summary(
        epigenetic["fgf14_levels"],
        epigenetic["firing_rates_hz"],
        epigenetic["is_quiescent"],
    )

    color_g = "#2E86AB"  # genetic - blue
    color_e = "#C73E1D"  # epigenetic - red

    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    ax_fgf, ax_rate, ax_summary = axes

    # ---- Panel A: FGF14 level distributions ----
    bins = np.linspace(0, 1, 31)
    ax_fgf.hist(
        genetic["fgf14_levels"],
        bins=bins,
        alpha=0.6,
        color=color_g,
        label=f"Discrete (genetic)\nSD = {summary_g['sd_fgf14']:.2f}",
        edgecolor="white",
        linewidth=0.5,
    )
    ax_fgf.hist(
        epigenetic["fgf14_levels"],
        bins=bins,
        alpha=0.6,
        color=color_e,
        label=f"Graded (epigenetic)\nSD = {summary_e['sd_fgf14']:.2f}",
        edgecolor="white",
        linewidth=0.5,
    )
    ax_fgf.axvline(fgf14_mean, color="black", linestyle="--", lw=1, alpha=0.5)
    ax_fgf.set_xlabel("FGF14 functional level")
    ax_fgf.set_ylabel("Number of neurons")
    ax_fgf.set_title(f"A. FGF14 distribution\n(both populations: mean = {fgf14_mean:.2f})")
    ax_fgf.legend(loc="upper right", fontsize=8)
    ax_fgf.spines["top"].set_visible(False)
    ax_fgf.spines["right"].set_visible(False)

    # ---- Panel B: Firing rate distributions ----
    max_rate = max(
        genetic["firing_rates_hz"].max(),
        epigenetic["firing_rates_hz"].max(),
    )
    rate_bins = np.linspace(0, max_rate * 1.05, 35)
    ax_rate.hist(
        genetic["firing_rates_hz"],
        bins=rate_bins,
        alpha=0.6,
        color=color_g,
        label=(
            f"Discrete\n"
            f"mean = {summary_g['mean_firing_rate_hz']:.1f} Hz\n"
            f"SD = {summary_g['sd_firing_rate_hz']:.1f} Hz\n"
            f"quiescent = {summary_g['fraction_quiescent']:.0%}"
        ),
        edgecolor="white",
        linewidth=0.5,
    )
    ax_rate.hist(
        epigenetic["firing_rates_hz"],
        bins=rate_bins,
        alpha=0.6,
        color=color_e,
        label=(
            f"Graded\n"
            f"mean = {summary_e['mean_firing_rate_hz']:.1f} Hz\n"
            f"SD = {summary_e['sd_firing_rate_hz']:.1f} Hz\n"
            f"quiescent = {summary_e['fraction_quiescent']:.0%}"
        ),
        edgecolor="white",
        linewidth=0.5,
    )
    ax_rate.set_xlabel("Firing rate (Hz)")
    ax_rate.set_ylabel("Number of neurons")
    ax_rate.set_title("B. Population firing rate distribution")
    ax_rate.legend(loc="upper right", fontsize=7)
    ax_rate.spines["top"].set_visible(False)
    ax_rate.spines["right"].set_visible(False)

    # ---- Panel C: Summary comparison ----
    metrics = ["Mean FR\n(Hz)", "SD FR\n(Hz)", "% quiescent"]
    g_vals = [
        summary_g["mean_firing_rate_hz"],
        summary_g["sd_firing_rate_hz"],
        summary_g["fraction_quiescent"] * 100,
    ]
    e_vals = [
        summary_e["mean_firing_rate_hz"],
        summary_e["sd_firing_rate_hz"],
        summary_e["fraction_quiescent"] * 100,
    ]

    x = np.arange(len(metrics))
    width = 0.35
    ax_summary.bar(x - width / 2, g_vals, width, color=color_g, alpha=0.7, label="Discrete")
    ax_summary.bar(x + width / 2, e_vals, width, color=color_e, alpha=0.7, label="Graded")

    for i, (g, e) in enumerate(zip(g_vals, e_vals)):
        ax_summary.text(i - width / 2, g + 0.5, f"{g:.1f}", ha="center", fontsize=8)
        ax_summary.text(i + width / 2, e + 0.5, f"{e:.1f}", ha="center", fontsize=8)

    ax_summary.set_xticks(x)
    ax_summary.set_xticklabels(metrics, fontsize=9)
    ax_summary.set_title("C. Summary statistics")
    ax_summary.legend(loc="upper left", fontsize=9)
    ax_summary.spines["top"].set_visible(False)
    ax_summary.spines["right"].set_visible(False)

    fig.suptitle(
        "Population-level distinction between discrete and graded FGF14 loss",
        fontsize=11,
        y=1.02,
    )
    fig.tight_layout()

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_file, dpi=150, bbox_inches="tight")
    print(f"Saved {output_file}")

    print()
    print("Summary statistics:")
    print(f"  Discrete (genetic):   mean = {summary_g['mean_firing_rate_hz']:.2f} ± {summary_g['sd_firing_rate_hz']:.2f} Hz, quiescent = {summary_g['fraction_quiescent']:.1%}")
    print(f"  Graded  (epigenetic): mean = {summary_e['mean_firing_rate_hz']:.2f} ± {summary_e['sd_firing_rate_hz']:.2f} Hz, quiescent = {summary_e['fraction_quiescent']:.1%}")
    print(f"  SD ratio (graded/discrete): {summary_e['sd_firing_rate_hz'] / max(summary_g['sd_firing_rate_hz'], 0.01):.1f}x")


if __name__ == "__main__":
    main()
