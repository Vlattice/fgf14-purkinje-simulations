# Methodology

This document describes the modeling decisions, parameter choices, and
known limitations of the reduced Purkinje pacemaker model.

## Model formulation

The model uses the two-variable Izhikevich (2003) formulation:

```
dv/dt = 0.04·v² + 5·v + 140 − u + I_pace + I_ext
du/dt = a·(b·v − u)

If v ≥ v_peak: v ← c, u ← u + d
```

where:
- `v` is membrane potential (mV)
- `u` is a recovery variable representing slow ionic currents
- `I_pace` is the intrinsic pacemaker drive
- `I_ext` is external current (for stimulus protocols)
- `a, b, c, d` are Izhikevich parameters, with `a` and `I_pace`
  modulated by FGF14

## Parameter choices

| Parameter | Value | Justification |
|-----------|-------|---------------|
| `a_baseline` | 0.02 | Standard Izhikevich tonic-spiking value |
| `b` | 0.2 | Standard Izhikevich tonic-spiking value |
| `c` | -65 mV | Reset potential, near typical Purkinje rest |
| `d` | 8 | Post-spike recovery jump, tuned for ~40 Hz baseline |
| `I_pace_max` | 22 | Tuned for wild-type firing rate ~40-50 Hz |
| `I_pace_floor` | 0.3 | Residual depolarizing drive when FGF14=0 |
| `a_floor_fraction` | 0.1 | Floor for recovery rate at FGF14=0 |

The `I_pace_max` value was selected so that wild-type firing rate
matches the lower end of the Purkinje physiological range (Khaliq-Raman
2003 report 50-80 Hz; our model gives ~42 Hz). The floor values were
chosen so that FGF14 = 0 produces quiescence rather than depolarization
block, matching the Shakkottai 2009 phenotype.

## Mapping FGF14 to model parameters

```
a_effective(fgf14) = a_baseline · (a_floor_fraction + (1-a_floor_fraction)·fgf14)
I_pace(fgf14)      = I_pace_floor + (I_pace_max - I_pace_floor)·fgf14
```

This is a linear mapping. A nonlinear mapping (e.g., Hill function)
would be biophysically more realistic if a specific dose-response
relationship between FGF14 expression and channel function were
empirically established, but the linear mapping is sufficient to
demonstrate the qualitative effect.

## Discrete vs graded loss

The central comparison protocol generates two populations of N neurons:

- **Discrete (genetic) loss**: FGF14 ~ N(mean=0.5, sd=0.02), clipped
  to [0, 1]. This models a SCA27B-like genetic haploinsufficiency
  with small biological variation around the haploinsufficient level.

- **Graded (epigenetic) loss**: FGF14 ~ N(mean=0.5, sd=0.25), clipped
  to [0, 1]. This models stochastic epigenetic silencing with
  variable severity across the population.

The two populations have the same mean FGF14 level by construction.
Differences in firing rate statistics therefore arise from the
distribution of FGF14 levels, not from a difference in mean loss.

## Validated qualitative behaviors

The model reproduces:

1. **Spontaneous tonic firing** in the physiological range at
   wild-type FGF14.
2. **Smooth dose-response** between FGF14 functional level and firing
   rate.
3. **Sharp transition to quiescence** at low FGF14 (threshold ~0.15
   in this parameterization), qualitatively consistent with Shakkottai
   et al. (2009) finding that >80% of Fgf14-/- Purkinje neurons are
   quiescent.
4. **Population-level distinction** between discrete and graded loss
   patterns at the same mean FGF14.

## Limitations explicitly acknowledged

### Phenomenological, not biophysical
The Izhikevich model does not include explicit Hodgkin-Huxley-type
channel kinetics. FGF14 modulation is captured through two phenomenological
parameters rather than through the multi-state Markov model of Nav1.6
that Khaliq-Raman (2003) used.

### Single-compartment
Purkinje neurons have extensive dendrites with active conduction.
Single-compartment models miss dendritic contributions to firing
patterns, complex spike generation, and integration of climbing
fiber input.

### No synaptic input
The model simulates intrinsic pacemaking only. Real Purkinje firing
in vivo is shaped by mossy fiber/parallel fiber excitation and
basket/stellate cell inhibition.

### Parameter sensitivity not exhaustively explored
The quiescence threshold (~FGF14 = 0.15) and the dose-response shape
depend on the specific parameter choices. A systematic sensitivity
analysis (Sobol indices, parameter sweeps across plausible ranges)
would strengthen claims about robustness.

### Quantitative match to experiment not pursued
The model is designed for qualitative demonstration. Quantitative
matching to Shakkottai 2009 firing rate distributions, Bosch 2015
evoked firing data, or Pellerin 2023 patient-derived measurements is
deferred to the full Khaliq-Raman implementation.

## Suggested next computational steps

1. **Port Khaliq-Raman 2003 to Python via NEURON Python bindings**,
   keeping the FGF14 modulation parameterization developed here but
   applying it to the full multi-compartmental, Markov-state model.

2. **Match published electrophysiology**: tune the model to reproduce
   Shakkottai 2009 firing rate distributions at FGF14 = 0 (knockout)
   and FGF14 = 0.5 (heterozygous). Use this validated model to
   simulate the graded epigenetic scenario.

3. **Add inhomogeneous broadening of biological parameters** in
   addition to FGF14 variability, to estimate the contribution of
   FGF14 variance to total firing rate variance in a realistic
   population.

4. **Climbing fiber input**: simulate complex spikes and how FGF14
   loss affects pause/burst patterns and motor learning correlates.

5. **In vivo validation pipeline**: develop the analysis pipeline that
   would be applied to MEA or unit recording data to test the
   discrete-vs-graded prediction empirically. This bridges
   computational prediction to experimental design.
