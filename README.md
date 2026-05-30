# FGF14-Purkinje Simulations

Open computational model of cerebellar Purkinje pacemaking under FGF14
modulation, supporting the **acquired molecular phenocopy** hypothesis
for SCA27B-negative late-onset cerebellar ataxia.

This repository accompanies the hypothesis paper at
[`atypical-ataxia-workup`](https://github.com/Vlattice/atypical-ataxia-workup)
(see `HYPOTHESES/EBV-FGF14-silencing.md`).

## What this is and what this is not

**What it is.** A reduced Purkinje pacemaker model (Izhikevich-style,
parameterized for Purkinje-like tonic firing) with explicit FGF14
modulation, used to:

1. Demonstrate that graded loss of FGF14 reduces Purkinje firing rate
   smoothly, with a transition to quiescence at low FGF14.
2. Compare population-level signatures of **discrete (genetic)** versus
   **graded (epigenetic)** FGF14 loss, generating a falsifiable
   prediction.
3. Provide a scaffolding for further computational work (parameter
   sweeps, additional protocols, replacement with the full Khaliq-Raman
   2003 model).

**What it is not.** A quantitative replacement for the Khaliq-Raman
2003 model. The Khaliq-Raman model is the reference Purkinje
computational model and is implemented in NEURON (ModelDB entry 48332).
The simplified model here captures qualitative behavior with two state
variables; for quantitative comparison with electrophysiology data the
full Khaliq-Raman model should be used.

The simplified model is **honest about its scope**: it shows the
qualitative effect predicted by the hypothesis, and provides the
parameterization of FGF14 modulation that can be carried over to the
full model.

## Key result

At the same population-mean FGF14 loss, discrete (genetic
haploinsufficiency) and graded (epigenetic silencing) produce
distinguishable population-level firing statistics:

- **Discrete loss** (mean FGF14 = 0.5, SD ≈ 0.02): tight firing rate
  distribution (SD ≈ 0.9 Hz), 0% quiescent cells.
- **Graded loss** (mean FGF14 = 0.5, SD ≈ 0.25): broad firing rate
  distribution (SD ≈ 10 Hz), ~7-9% quiescent cells.

The ratio of standard deviations (~12x) is the central testable
prediction of the acquired phenocopy hypothesis at the cellular level.
At the population level, this is in principle measurable by
multi-electrode array (MEA) recordings of cerebellar slices or in
vivo unit recordings.

See `figures/figure_02_discrete_vs_graded.png`.

## Quick start

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
python tests/test_baseline.py

# Generate figures
python scripts/figure_01_baseline.py
python scripts/figure_02_discrete_vs_graded.py
```

Figures appear in `figures/`.

## Structure

```
.
├── README.md
├── requirements.txt
├── src/
│   ├── purkinje_model.py   ← reduced model with FGF14 modulation
│   ├── protocols.py        ← discrete vs graded loss simulation
│   └── analysis.py         ← spike statistics
├── scripts/
│   ├── figure_01_baseline.py            ← dose-response curve
│   └── figure_02_discrete_vs_graded.py  ← central prediction
├── tests/
│   └── test_baseline.py
├── figures/                ← generated outputs
└── docs/
    └── methodology.md      ← modeling assumptions and limitations
```

## Model description

The model is a two-variable reduction in the Izhikevich (2003)
formulation, with parameters tuned to produce tonic spontaneous firing
in the range characteristic of cerebellar Purkinje neurons (30-50 Hz at
wild-type FGF14).

FGF14 enters the model through two coupled parameters:

1. **Intrinsic pacemaker drive** (`I_pace`): scales with FGF14,
   reflecting the contribution of FGF14-supported Nav1.6 to the
   resurgent sodium current that drives autonomous depolarization
   between spikes.

2. **Recovery rate** (`a`): scales with FGF14, reflecting the influence
   of FGF14 on Nav1.6 inactivation kinetics.

The combined effect produces a sharp transition from active pacemaking
to quiescence at low FGF14 (~0.15 in this parameterization),
qualitatively consistent with the observation that >80% of Fgf14-/-
Purkinje neurons in Shakkottai et al. (2009) were quiescent.

For full details see `docs/methodology.md`.

## Limitations and future work

- The model is phenomenological. Quantitative comparison with
  Shakkottai et al. (2009) firing rate distributions, Bosch et al.
  (2015) evoked firing, and Pellerin et al. (2023) clinical
  electrophysiology requires the full Khaliq-Raman 2003 model.
- The mapping between FGF14 functional level and biophysical parameters
  is empirical; a mechanistic linkage through resurgent Na current
  kinetics would require the multi-state Markov model of Nav1.6 used
  by Khaliq-Raman.
- Population heterogeneity is modeled as parametric variance in FGF14
  level; biological heterogeneity also arises from differences in
  channel densities, dendritic complexity, and synaptic input.
- The "graded vs discrete" prediction is currently a cellular-level
  prediction. Translating it to clinical biomarkers (e.g., MEA
  signatures in cerebellar slices, fMRI cerebellar activation patterns,
  CSF biomarkers) is a separate research program.

Contributions, replication attempts, and extensions are welcome.

## Citation

If this code is useful in your work, please cite the Zenodo DOI 10.5281/zenodo.20431333 (all versions) or: 
https://zenodo.org/records/20434132.

## License

MIT License (code). Content within docstrings and documentation:
CC-BY 4.0.

## References

- Izhikevich EM (2003). Simple model of spiking neurons. *IEEE Trans
  Neural Netw* 14:1569-1572.
- Khaliq ZM, Gouwens NW, Raman IM (2003). The contribution of resurgent
  sodium current to high-frequency firing in Purkinje neurons.
  *J Neurosci* 23:4899-4912. PMID: 12832512. ModelDB entry 48332.
- Shakkottai VG, Xiao M, Xu L, Wong M, Nerbonne JM, Ornitz DM,
  Yamada KA (2009). FGF14 regulates the intrinsic excitability of
  cerebellar Purkinje neurons. *Neurobiol Dis* 33:81-88.
  PMID: 18930825.
- Bosch MK, Carrasquillo Y, Ransdell JL, Kanakamedala A, Ornitz DM,
  Nerbonne JM (2015). Intracellular FGF14 (iFGF14) is required for
  spontaneous and evoked firing in cerebellar Purkinje neurons.
  *J Neurosci* 35:6752-6769. PMID: 25926453.
- Pellerin D et al. (2023). Deep intronic FGF14 GAA repeat expansion in
  late-onset cerebellar ataxia. *NEJM* 388:128-141.
- Bjornevik K et al. (2022). Longitudinal analysis reveals high
  prevalence of Epstein-Barr virus associated with multiple sclerosis.
  *Science* 375:296-301. PMID: 35025605.
