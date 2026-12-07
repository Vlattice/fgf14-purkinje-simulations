"""
Simulation protocols for comparing acquired (graded) vs. genetic (discrete)
FGF14 loss patterns.

The central testable prediction of the acquired molecular phenocopy hypothesis
is that epigenetic silencing of FGF14 should produce a *graded* loss across
a population of neurons or across time, whereas the SCA27B GAA expansion
produces a *discrete* haploinsufficiency (approximately 50% functional
FGF14 across all neurons).

These two patterns yield distinguishable predictions at the population level
even if individual Purkinje firing rates overlap.
"""

import numpy as np
from typing import Tuple

from purkinje_model import PurkinjeParameters, simulate, SimulationResult


def population_genetic_haploinsufficiency(
    n_neurons: int = 500,
    fgf14_level: float = 0.5,
    fgf14_noise: float = 0.02,
    duration_ms: float = 2000.0,
    seed: int = 42,
) -> dict:
    """
    Simulate a population of Purkinje neurons with discrete (genetic)
    FGF14 haploinsufficiency.

    All neurons have FGF14 functional level near a single central value
    (50% by default, modeling heterozygous loss-of-function), with small
    biological noise across the population.

    Parameters
    ----------
    n_neurons : int
        Population size.
    fgf14_level : float
        Central FGF14 functional level (0.5 for haploinsufficient).
    fgf14_noise : float
        Standard deviation of FGF14 level across the population
        (small, reflecting biological variability).
    duration_ms : float
        Simulation duration per neuron.
    seed : int
        Random seed.

    Returns
    -------
    dict
        Per-neuron FGF14 levels and firing rates.
    """
    rng = np.random.default_rng(seed)
    fgf14_levels = np.clip(
        rng.normal(loc=fgf14_level, scale=fgf14_noise, size=n_neurons),
        0.0, 1.0,
    )

    firing_rates = np.zeros(n_neurons)
    quiescent = np.zeros(n_neurons, dtype=bool)

    for i, f in enumerate(fgf14_levels):
        params = PurkinjeParameters(fgf14=f)
        result = simulate(params, duration_ms=duration_ms, transient_ms=200.0)
        firing_rates[i] = result.firing_rate_hz
        quiescent[i] = result.is_quiescent()

    return {
        "fgf14_levels": fgf14_levels,
        "firing_rates_hz": firing_rates,
        "is_quiescent": quiescent,
        "label": "Genetic (discrete) loss",
        "central_fgf14": fgf14_level,
    }


def population_epigenetic_graded(
    n_neurons: int = 500,
    fgf14_mean: float = 0.5,
    fgf14_spread: float = 0.25,
    duration_ms: float = 2000.0,
    seed: int = 42,
) -> dict:
    """
    Simulate a population of Purkinje neurons with graded (epigenetic)
    FGF14 silencing.

    FGF14 functional levels are broadly distributed across the population,
    reflecting variable degrees of promoter methylation across neurons.
    The same population mean is used as in the genetic case to make
    the comparison fair: same average loss of function, but distributed
    differently.

    Parameters
    ----------
    n_neurons : int
        Population size.
    fgf14_mean : float
        Mean FGF14 level (matches genetic case for fair comparison).
    fgf14_spread : float
        Standard deviation of FGF14 levels (large, reflecting graded
        epigenetic silencing).
    duration_ms : float
        Simulation duration per neuron.
    seed : int
        Random seed.

    Returns
    -------
    dict
        Per-neuron FGF14 levels and firing rates.
    """
    rng = np.random.default_rng(seed)
    fgf14_levels = np.clip(
        rng.normal(loc=fgf14_mean, scale=fgf14_spread, size=n_neurons),
        0.0, 1.0,
    )

    firing_rates = np.zeros(n_neurons)
    quiescent = np.zeros(n_neurons, dtype=bool)

    for i, f in enumerate(fgf14_levels):
        params = PurkinjeParameters(fgf14=f)
        result = simulate(params, duration_ms=duration_ms, transient_ms=200.0)
        firing_rates[i] = result.firing_rate_hz
        quiescent[i] = result.is_quiescent()

    return {
        "fgf14_levels": fgf14_levels,
        "firing_rates_hz": firing_rates,
        "is_quiescent": quiescent,
        "label": "Epigenetic (graded) loss",
        "central_fgf14": fgf14_mean,
    }


def compare_loss_patterns(
    fgf14_mean: float = 0.5,
    n_neurons: int = 500,
    duration_ms: float = 2000.0,
) -> Tuple[dict, dict]:
    """
    Run paired simulations comparing discrete (genetic) and graded
    (epigenetic) loss patterns at the same population-mean FGF14 level.

    This is the central test of the acquired phenocopy hypothesis:
    same average FGF14 loss, distributed differently across the
    population, produces distinguishable population-level firing
    statistics.

    Returns
    -------
    (genetic_result, epigenetic_result) : tuple of dict
        Outputs from each protocol.
    """
    genetic = population_genetic_haploinsufficiency(
        n_neurons=n_neurons,
        fgf14_level=fgf14_mean,
        duration_ms=duration_ms,
    )
    epigenetic = population_epigenetic_graded(
        n_neurons=n_neurons,
        fgf14_mean=fgf14_mean,
        duration_ms=duration_ms,
    )
    return genetic, epigenetic
