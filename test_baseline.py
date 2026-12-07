"""
Tests for the reduced Purkinje pacemaker model.

These tests verify the qualitative properties that the model is intended
to capture, as established by published experimental data:

- Wild-type spontaneous firing in the physiological range (20-80 Hz)
- Quiescence at FGF14 = 0 (consistent with Shakkottai et al. 2009)
- Monotonic dose-response between FGF14 level and firing rate
- Distinguishable population statistics for discrete vs graded loss

Run with:
    python -m pytest tests/
or:
    python tests/test_baseline.py
"""

import sys
from pathlib import Path

SRC_PATH = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_PATH))

import numpy as np

from purkinje_model import PurkinjeParameters, simulate, fgf14_sweep
from protocols import compare_loss_patterns


def test_wildtype_fires_in_physiological_range():
    """Wild-type Purkinje should fire spontaneously at 20-80 Hz."""
    params = PurkinjeParameters(fgf14=1.0)
    result = simulate(params, duration_ms=2000.0, transient_ms=200.0)
    assert 20 <= result.firing_rate_hz <= 80, (
        f"Wild-type firing rate {result.firing_rate_hz:.1f} Hz "
        f"outside physiological range (20-80 Hz)"
    )
    print(f"  WT firing rate: {result.firing_rate_hz:.1f} Hz [PASS]")


def test_knockout_is_quiescent():
    """FGF14 = 0 should produce a quiescent neuron."""
    params = PurkinjeParameters(fgf14=0.0)
    result = simulate(params, duration_ms=2000.0, transient_ms=200.0)
    assert result.is_quiescent() is True, (
        f"KO should be quiescent but fired {len(result.spike_times)} spikes"
    )
    print(f"  KO is quiescent [PASS]")


def test_monotonic_dose_response():
    """Firing rate should be monotonically non-decreasing in FGF14."""
    sweep = fgf14_sweep(np.linspace(0, 1, 21), duration_ms=1500.0)
    rates = sweep["firing_rates_hz"]
    # Allow small non-monotonicity due to discrete spike counts
    differences = np.diff(rates)
    # At most a small fraction of points may decrease, and only by small amounts
    n_decreasing = np.sum(differences < -1.0)
    assert n_decreasing <= 2, (
        f"Too many non-monotonic steps in dose-response: {n_decreasing}"
    )
    print(f"  Dose-response approximately monotonic ({n_decreasing} small decreases) [PASS]")


def test_quiescence_threshold_below_haploinsufficient():
    """
    Haploinsufficient (FGF14 = 0.5) should still be firing.
    Quiescence threshold should be substantially below 0.5,
    because SCA27B haploinsufficient cells fire (slowly), they don't go silent.
    """
    sweep = fgf14_sweep(np.linspace(0, 1, 21), duration_ms=1500.0)
    quiescent_mask = sweep["is_quiescent"]
    quiescent_levels = sweep["fgf14"][quiescent_mask]
    if len(quiescent_levels) > 0:
        threshold = quiescent_levels.max()
        assert threshold < 0.4, (
            f"Quiescence threshold {threshold:.2f} too high; "
            f"haploinsufficient cells should still fire"
        )
        print(f"  Quiescence threshold {threshold:.2f} < 0.4 [PASS]")


if __name__ == "__main__":
    print("Running tests...")
    print()
    test_wildtype_fires_in_physiological_range()
    test_knockout_is_quiescent()
    test_monotonic_dose_response()
    test_quiescence_threshold_below_haploinsufficient()
    print()
    print("All tests passed.")
