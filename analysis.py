"""
Analysis utilities for spike trains from the Purkinje pacemaker simulations.
"""

import numpy as np
from typing import Optional


def interspike_intervals(spike_times: np.ndarray) -> np.ndarray:
    """Return interspike intervals (ms)."""
    if len(spike_times) < 2:
        return np.array([])
    return np.diff(spike_times)


def cv_isi(spike_times: np.ndarray) -> float:
    """
    Coefficient of variation of interspike intervals.

    A regular pacemaker has low CV (< 0.1). A more irregular cell
    has CV closer to 1.0 (Poisson-like). Useful for distinguishing
    healthy tonic firing from disrupted firing.
    """
    isi = interspike_intervals(spike_times)
    if len(isi) < 2:
        return np.nan
    return isi.std() / isi.mean() if isi.mean() > 0 else np.nan


def first_spike_latency(
    spike_times: np.ndarray,
    onset_time: float = 0.0,
) -> float:
    """
    Latency to first spike after a given onset time (ms).
    Returns np.inf if no spike occurred after onset.
    """
    spikes_after = spike_times[spike_times >= onset_time]
    if len(spikes_after) == 0:
        return np.inf
    return spikes_after[0] - onset_time


def population_summary(
    fgf14_levels: np.ndarray,
    firing_rates: np.ndarray,
    is_quiescent: np.ndarray,
) -> dict:
    """
    Compute summary statistics for a population simulation.

    Returns dict with mean firing rate, SD, quiescent fraction,
    25th/50th/75th percentiles of firing rate.
    """
    return {
        "n_neurons": len(firing_rates),
        "mean_fgf14": float(np.mean(fgf14_levels)),
        "sd_fgf14": float(np.std(fgf14_levels)),
        "mean_firing_rate_hz": float(np.mean(firing_rates)),
        "sd_firing_rate_hz": float(np.std(firing_rates)),
        "median_firing_rate_hz": float(np.median(firing_rates)),
        "q25_firing_rate_hz": float(np.percentile(firing_rates, 25)),
        "q75_firing_rate_hz": float(np.percentile(firing_rates, 75)),
        "fraction_quiescent": float(np.mean(is_quiescent)),
    }
