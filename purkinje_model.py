"""
Reduced Purkinje pacemaker model with FGF14 modulation.

This is a phenomenological reduced model in the spirit of Izhikevich (2003),
parameterized to capture the qualitative behavior of cerebellar Purkinje
neurons under FGF14 perturbation. It is NOT a quantitative replacement for
the full Khaliq-Raman 2003 model, which is the reference computational
model for Purkinje pacemaking in NEURON.

The model captures three key features established in the experimental
literature:

1. Spontaneous tonic firing at physiological rates (~40-60 Hz baseline)
2. Dependence of firing rate on FGF14 functional level
3. Transition to quiescence at low FGF14 levels (consistent with
   Shakkottai et al. 2009 finding that >80% of Fgf14-/- Purkinje
   neurons are quiescent)

FGF14 enters the model through two coupled parameters:

- Intrinsic pacemaker drive (I_pace): FGF14 supports the resurgent Na
  current that drives autonomous depolarization between spikes.
- Recovery time constant (a): FGF14 modulates the recovery kinetics
  by influencing Nav1.6 inactivation.

These two effects together produce a sharp, near-threshold transition
from active pacemaking to quiescence as FGF14 decreases — consistent
with the bimodal phenotype observed in Fgf14-/- mice.

References
----------
- Izhikevich EM (2003). Simple model of spiking neurons.
  IEEE Trans Neural Netw 14:1569-1572.
- Khaliq, Gouwens, Raman (2003). The contribution of resurgent sodium
  current to high-frequency firing in Purkinje neurons.
  J Neurosci 23:4899-4912.
- Shakkottai et al. (2009). FGF14 regulates the intrinsic excitability
  of cerebellar Purkinje neurons. Neurobiol Dis 33:81-88.
- Bosch et al. (2015). Intracellular FGF14 (iFGF14) is required for
  spontaneous and evoked firing in cerebellar Purkinje neurons.
  J Neurosci 35:6752-6769.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass
class PurkinjeParameters:
    """Parameters for the reduced Purkinje pacemaker model."""

    # FGF14 functional level: 0.0 = complete loss, 1.0 = wild-type
    fgf14: float = 1.0

    # Izhikevich base parameters (tuned for Purkinje-like tonic firing)
    a_baseline: float = 0.02   # recovery rate (scales with FGF14)
    b: float = 0.2             # sensitivity of u to v
    c: float = -65.0           # post-spike reset voltage (mV)
    d: float = 8.0             # post-spike u increment

    # FGF14 modulation strength
    # I_pace: intrinsic pacemaker current scales with FGF14
    # Tuned so that fgf14=1.0 produces ~40-55 Hz firing (Purkinje physiology)
    I_pace_max: float = 22.0   # maximum pacemaker drive at fgf14=1.0
    I_pace_floor: float = 0.3  # residual drive at fgf14=0.0 (other sources)

    # a modulation: recovery rate scales with FGF14
    # at fgf14=0, recovery is slowed (Nav1.6 inactivation accumulates)
    a_floor_fraction: float = 0.1   # a_min = a_baseline * a_floor_fraction

    # Spike detection threshold (Izhikevich convention)
    v_peak: float = 30.0

    def effective_a(self) -> float:
        """Recovery rate scaled by FGF14."""
        return self.a_baseline * (
            self.a_floor_fraction + (1 - self.a_floor_fraction) * self.fgf14
        )

    def effective_I_pace(self) -> float:
        """Intrinsic pacemaker drive scaled by FGF14."""
        return self.I_pace_floor + (self.I_pace_max - self.I_pace_floor) * self.fgf14


@dataclass
class SimulationResult:
    """Container for simulation outputs."""

    t: np.ndarray = field(default_factory=lambda: np.array([]))
    v: np.ndarray = field(default_factory=lambda: np.array([]))
    u: np.ndarray = field(default_factory=lambda: np.array([]))
    spike_times: np.ndarray = field(default_factory=lambda: np.array([]))
    parameters: Optional[PurkinjeParameters] = None

    # Transient discarded from the spike count, in ms. Must match the
    # transient_ms passed to simulate(), or firing rates will be biased.
    transient_ms: float = 0.0

    @property
    def firing_rate_hz(self) -> float:
        """Mean firing rate in Hz over the analysed window.

        spike_times excludes the initial transient, so the denominator
        must exclude it too. Dividing by the full window length (the
        previous behaviour) underestimated every rate by
        transient_ms / duration.
        """
        if len(self.t) < 2 or len(self.spike_times) < 1:
            return 0.0
        window_ms = (self.t[-1] - self.t[0]) - self.transient_ms
        if window_ms <= 0:
            return 0.0
        return len(self.spike_times) / (window_ms / 1000.0)

    def is_quiescent(self, min_spikes: int = 2) -> bool:
        """True if the cell fired fewer than min_spikes spikes.

        A plain method, not a property: a property getter receives only
        self, so min_spikes was silently stuck at its default.
        """
        return len(self.spike_times) < min_spikes


def simulate(
    params: PurkinjeParameters,
    duration_ms: float = 1000.0,
    dt: float = 0.05,
    I_external: float = 0.0,
    transient_ms: float = 100.0,
) -> SimulationResult:
    """
    Simulate the Purkinje pacemaker for the given duration.

    Parameters
    ----------
    params : PurkinjeParameters
        Model parameters including FGF14 level.
    duration_ms : float
        Total simulation duration in ms.
    dt : float
        Integration time step in ms (forward Euler).
    I_external : float
        Constant external current (e.g., for IV protocols).
    transient_ms : float
        Initial period to discard for firing rate calculation
        (to avoid initial transient artifacts).

    Returns
    -------
    SimulationResult
        Time series and detected spike times.
    """
    n_steps = int(duration_ms / dt)
    t = np.arange(n_steps) * dt
    v = np.zeros(n_steps)
    u = np.zeros(n_steps)

    # Initial conditions
    v[0] = -70.0
    u[0] = params.b * v[0]

    spike_times = []

    a = params.effective_a()
    I_pace = params.effective_I_pace()
    b = params.b
    c = params.c
    d = params.d
    v_peak = params.v_peak

    for i in range(n_steps - 1):
        # Spike detection and reset (Izhikevich convention)
        if v[i] >= v_peak:
            v[i] = v_peak  # cap at peak for display
            spike_times.append(t[i])
            v[i + 1] = c
            u[i + 1] = u[i] + d
            continue

        # Continuous dynamics
        dv = 0.04 * v[i] ** 2 + 5.0 * v[i] + 140.0 - u[i] + I_pace + I_external
        du = a * (b * v[i] - u[i])
        v[i + 1] = v[i] + dv * dt
        u[i + 1] = u[i] + du * dt

    # Filter out spikes in the initial transient
    spike_times_arr = np.array(spike_times)
    spike_times_filtered = spike_times_arr[spike_times_arr >= transient_ms]

    return SimulationResult(
        t=t,
        v=v,
        u=u,
        spike_times=spike_times_filtered,
        parameters=params,
        transient_ms=transient_ms,
    )


def fgf14_sweep(
    fgf14_values: np.ndarray,
    duration_ms: float = 2000.0,
    dt: float = 0.05,
    transient_ms: float = 200.0,
) -> dict:
    """
    Sweep FGF14 functional level and measure firing rate.

    Parameters
    ----------
    fgf14_values : np.ndarray
        Array of FGF14 levels to test (typically 0.0 to 1.0).
    duration_ms, dt, transient_ms : float
        Simulation parameters.

    Returns
    -------
    dict
        Dictionary with 'fgf14', 'firing_rates_hz', 'is_quiescent' arrays.
    """
    firing_rates = np.zeros_like(fgf14_values)
    quiescent = np.zeros_like(fgf14_values, dtype=bool)

    for i, fgf14 in enumerate(fgf14_values):
        params = PurkinjeParameters(fgf14=fgf14)
        result = simulate(
            params,
            duration_ms=duration_ms,
            dt=dt,
            transient_ms=transient_ms,
        )
        firing_rates[i] = result.firing_rate_hz
        quiescent[i] = result.is_quiescent()

    return {
        "fgf14": fgf14_values,
        "firing_rates_hz": firing_rates,
        "is_quiescent": quiescent,
    }
