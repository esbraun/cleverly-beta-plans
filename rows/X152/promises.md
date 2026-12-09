# X152 promise inventory (C1)

Pinned cleverly-tmle `main` 7f92b9e2. Sources: the technical reference
[point-treatment TMLE](https://github.com/esbraun/cleverly-tmle/blob/7f92b9e2/docs/technical-reference/point-treatment-tmle.md)
sections "Population interventions", "Missing outcomes and controlled direct effects" (with its
stacked CV-TMLE subsection), "PAR and PAF with missing outcomes" and "Known treatment mechanism";
[scope and refusals, missing-outcome natural-course contracts](https://github.com/esbraun/cleverly-tmle/blob/7f92b9e2/docs/technical-reference/scope-and-refusals.md#missing-outcome-natural-course-contracts);
the user guide (`estimands.md` controlled direct effects, `data-design.md` roles); the docstrings
of the 7 symbols and 4 modules of the `## X152` section of the symbol map
(`BackdoorMeanContrast`, `ControlledDirectEffect`, `ExplicitAdjustmentProvider`,
`NaturalCourseMean`, `PopulationAttributableFraction`, `PopulationAttributableRisk`, `TrialATE`;
`data/known_mechanism.py`, `estimators/direct_effect.py`, `targets/population_intervention.py`,
`utils/bounds.py`); the support rows the probes matched (`T02`, `T25`, `T26`, `T31`, `T55`) and
the implementation-matrix lines "Known treatment mechanism", "Natural-course mean, PAR, and
PAF", "Missing outcomes and controlled direct effects"; the tutorials `population-impact` and
`randomized-pilot`.

Probe ids are files in [probes/](probes/); "test" names an existing cleverly-tmle test that
pins the promise and was not re-derived; "X154" marks a promise that row's audit checked.

## Population interventions and missing outcomes

| id | promise | source | check |
| --- | --- | --- | --- |
| P1 | complete-outcome `NaturalCourseMean` is the empirical mean of `Y` | docstring; TR | p02 exact (`mean(Y)` to 0) |
| P2 | it "estimates no nuisance" | docstring | p07, R0 cell: 20 learner fits on the cross-fitted path: X152-F1 |
| P3 | PAR = E(Y) - E(Y^{a0}), PAF = 1 - E(Y^{a0})/E(Y), with the targeted arm mean | TR | p02 exact, complete and missing |
| P4 | missing-outcome natural course: logistic fluctuation among respondents with covariate 1/pi, averaged over every row; IC as stated; variance the raw second moment | TR | p02 exact (psi to 2e-15; SE = centered rule, in sample) |
| P5 | missing-outcome arm means: residual over g*pi | TR | p02 exact |
| P6 | PAR and PAF with missing outcomes: two fluctuations, one stack; each coordinate equals the shipped scalar fit | TR; test `test_attributable_mar_stack.py` | p02 exact |
| P7 | stacked fit: one pooled fluctuation over out-of-fold predictions | TR | p05 (runs, `supported` on T26); with oracle nuisances equals the in-sample fit (p02 design) |
| P8 | response support: at least two respondents and nonrespondents, one per complement; `DataError` naming the in-sample estimator | TR table | p08 ("one nonrespondent" rows) |
| P9 | PAF is undefined at zero risk and raises at `psi_obs <= 0` | TR | p08: raw scikit-learn error first: X152-F3 |
| P10 | PAF needs a binary outcome; PAR with a continuous outcome needs fixed `q_bounds` in sample | TR tables | p08 |
| P11 | stacked continuous outcome, weights, clusters, repeats, bootstrap, linear/one-step/weighted targeting run as experimental | scope-and-refusals | p05, p08, p12 |
| P12 | `DRTMLE`, `CTMLE` (other than per-arm `oat`), fold targeting, fold evaluation, one fold, stratified folds refuse before any learner | scope-and-refusals | p12 (tripwire learners) |
| P13 | the data, not the declaration, picks the branch: an all-ones indicator takes the complete branch | docstring | p08 |
| P14 | missing outcome without an indicator refuses, naming the role | data-design | p08 |
| P15 | `intermediate=` with the natural course refuses | scope-and-refusals | p08 |
| P16 | three or more arms admitted | TR | p08 (3 arms, `ey_obs` and `par` stacked) |

## Controlled direct effects

| id | promise | source | check |
| --- | --- | --- | --- |
| P17 | `ControlledDirectEffect(intermediate=z)` is the arm contrast with Z fixed at z; clever covariate composes g, q_z (and pi) | TR; docstring | p02 exact at z = 0, 1 |
| P18 | z names a level of the intermediate | docstring | p08, p09: a non-0/1 coding holds the wrong level, `supported` with missing outcomes: X152-F2 (blocker; fixed in cleverly-tmle #1089) |
| P19 | contrast takes ATE, ATT, ATC, RR, OR, ConditionalContrast; a string refuses with `DataError` | docstring | p05, p08 |
| P20 | binary intermediate only; multi-valued and constant refuse | docstring; validate | p08 |
| P21 | a design with `intermediate=` must request the CDE | study | p08 |

## Known treatment mechanism

| id | promise | source | check |
| --- | --- | --- | --- |
| P22 | the fit divides by the declared g0 and fits no treatment learner | TR | p01: tripwire never fires on 29 compositions (cross-fitted and in sample, every target, missing outcomes, CDE, known-score ATT, bootstrap, repeats, fold targeting, weights) |
| P23 | perturbing the treatment learner does not move the estimate | plan T1 | p01 (a constant learner: identical psi and SE) |
| P24 | with g = g0 the estimate is the hand TMLE for any outcome regression | TR | p02 exact with a wrong Q |
| P25 | the declaration forms: column dict; every arm named; arrays only through `TMLE.fit` | TR table | p03 |
| P26 | refusals: CTMLE, continuous treatment, missing treatment (`treatment_delta=` with a real missing value), `screen_treatment`, `treatment_adjustment`, second declaration, known-score without a declaration or without att/atc, weights without `mechanism_law` | TR refusal table | p03, p04 |
| P27 | a declared value outside the truncation bounds refuses with the documented text; an explicit containing pair runs | TR "Bounds" | p03 |
| P28 | readers: placebo, subset, random common cause carried; simulated confounding, truncation curve, omitted-variable bound run; `benchmark` refused | TR "Readers" | p03 |
| P29 | the result records `treatment_mechanism = "known"` in config, summary header and `to_frame()`; save/load keeps it | TR | p01, p03 |
| P30 | labels: in sample with a Donsker learner `supported` (T31), with an adaptive learner experimental; known-score ATT in sample `supported` (T55) | support rows | p05, p06 |

## Bounds, provider, TrialATE

| id | promise | source | check |
| --- | --- | --- | --- |
| P31 | `g_bounds="auto"` is 5/(sqrt(n) log n) for the mean family at the effective n, 0.025 for ATT/ATC; reported | `utils/bounds.py` docstrings | p10 exact; X150 P12 |
| P32 | invalid bounds refuse with `MethodConfigurationError` naming the argument | bounds | p10 |
| P33 | `shrink_probabilities` maps into [1 - alpha, alpha] | bounds | p10 |
| P34 | `ExplicitAdjustmentProvider` is the default provider; passing it explicitly changes nothing and is recorded | docstring | p10 |
| P35 | `TrialATE` needs a trial design; population is required and validated | docstring | p10; estimand truth X154 (A1) |

## Scale (C6)

| id | promise | source | check |
| --- | --- | --- | --- |
| P36 | plan section 4 thresholds on the missing-outcome, known-mechanism and CDE routes | audit plan | R0 cells (`probes/scale/records/R0-table.md`); R1 cells by runner |
