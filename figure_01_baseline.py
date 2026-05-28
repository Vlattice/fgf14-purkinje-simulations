"""
Figure 1: Baseline Purkinje firing and FGF14 dose-response.

Generates a two-panel figure:
- Left: voltage trace at three FGF14 levels (1.0, 0.5, 0.1)
- Right: firing rate as a function of FGF14 level (dose-response)

Run from repository root:
    python scripts/figure_01_baseline.py
"""

import sys
from pathlib import Path

# Allow running from anywhere
SRC_PATH = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_PATH))

import numpy as np
import matplotlib.pyplot as plt

from purkinje_model import PurkinjeParameters, simulate, fgf14_sweep


def main(output_path: str = "figures/figure_01_baseline.png"):
    fig, (ax_traces, ax_dose) = plt.subplots(1, 2, figsize=(11, 4))

    # ---- Left panel: voltage traces ----
    fgf14_levels_traces = [1.0, 0.5, 0.1]
    colors = ["#2E86AB", "#A23B72", "#C73E1D"]
    labels = ["FGF14 = 1.0 (wild-type)", "FGF14 = 0.5 (haploinsufficient)", "FGF14 = 0.1 (severely silenced)"]

    for f, color, label in zip(fgf14_levels_traces, colors, labels):
        params = PurkinjeParameters(fgf14=f)
        result = simulate(params, duration_ms=500.0, transient_ms=0.0)
        # Show only first 500 ms for clarity
        ax_traces.plot(result.t, result.v, color=color, label=label, lw=0.8)

    ax_traces.set_xlabel("Time (ms)")
    ax_traces.set_ylabel("Membrane potential (mV)")
    ax_traces.set_title("A. Purkinje pacemaking under FGF14 modulation")
    ax_traces.legend(loc="upper right", fontsize=8)
    ax_traces.set_xlim(0, 500)
    ax_traces.spines["top"].set_visible(False)
    ax_traces.spines["right"].set_visible(False)

    # ---- Right panel: dose-response ----
    fgf14_values = np.linspace(0, 1, 41)
    sweep = fgf14_sweep(fgf14_values, duration_ms=2000.0, transient_ms=200.0)

    ax_dose.plot(
        sweep["fgf14"],
        sweep["firing_rates_hz"],
        "o-",
        color="#2E86AB",
        markersize=4,
        lw=1.5,
    )

    # Mark quiescence threshold
    quiescent_levels = sweep["fgf14"][sweep["is_quiescent"]]
    if len(quiescent_levels) > 0:
        threshold = quiescent_levels.max()
        ax_dose.axvline(threshold, color="#C73E1D", linestyle="--", lw=1, alpha=0.6)
        ax_dose.text(
            threshold + 0.02,
            ax_dose.get_ylim()[1] * 0.85,
            f"Quiescence\nthreshold\nFGF14 ≈ {threshold:.2f}",
            color="#C73E1D",
            fontsize=8,
        )

    ax_dose.set_xlabel("FGF14 functional level")
    ax_dose.set_ylabel("Firing rate (Hz)")
    ax_dose.set_title("B. Dose-response: firing rate vs FGF14")
    ax_dose.set_xlim(-0.02, 1.02)
    ax_dose.set_ylim(bottom=-1)
    ax_dose.spines["top"].set_visible(False)
    ax_dose.spines["right"].set_visible(False)

    fig.tight_layout()

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_file, dpi=150, bbox_inches="tight")
    print(f"Saved {output_file}")


if __name__ == "__main__":
    main()
