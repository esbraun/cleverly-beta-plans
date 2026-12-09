# X162 promise inventory (C1)

Pinned cleverly-tmle commit: `7f92b9e2` (main, 2026-12-07 21:00Z; main is red on unrelated
tests, and the 401 targeted mediation unit tests pass there). One line per promise, with the probe
(`probes/pNN_*.py`, outputs in `probes/out/`) or coverage item that tests it. Sources:
`docs/user-guide/mediation.md` (UG), `docs/technical-reference/mediation.md` (TR),
`docs/technical-reference/scope-and-refusals.md#mediationtmle-refusals` (SR), the mediation
paragraphs of `docs/user-guide/assessment.md` (UG-A), `plots.md` (UG-P) and `settings.md`,
the docstrings of `MediationTMLE`, `MediationResult`, `MediatedTreatment`, the three estimands and
`mediation_support` (DS), and `MEDIATION_MEASURED` / `MEDIATION_MEASURED_SCALES`. Mediation has no
row in `_support_rows.py`: `mediation_support` reads `MEDIATION_MEASURED`.

The roster's tutorial for this row, `discharge-to-readmission`, contains no mediation fit (it is
point-treatment survival and clustered LTMLE); it is run and its claims checked as roster work in
coverage item TUT.

## Declaration and data

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the UG examples (interventional, natural, incremental) run and print the documented rows | UG | p01 |
| P2 | `MediatedTreatment` refuses `missingness=`, `weights=`, `cluster=`, `strata=` when declared (`CapabilityError`, X5) | SR, DS | p04 |
| P3 | a confounder with more than two values refuses before any learner (F43); a constant one refuses | SR, `mediation_data.py` | p04 |
| P4 | a missing or non-finite mediator or confounder refuses (`DataError`) | SR | p04 (NaN, inf, `pd.NA`) |
| P5 | mediators "of any type", encoded as the covariates are | DS `MediatedTreatment`, `MediationData` | p03 (bool, string, category), p04 (5-level category) |
| P6 | a role given twice refuses; `adjustment` empty only with `randomized=True` | DS | p04 |
| P7 | the treatment is any discrete column; `treated`/`control` name its levels; a missing level or the same level twice refuses | DS, SR | p03 (string, bool, 1/2 codes), p04 |
| P8 | pandas, polars, Arrow-backed pandas and `pyarrow.Table` inputs (data-design.md) | plan C3 | p03 |
| P9 | the frame is not mutated | plan C2 | p01 |

## Estimation

| # | promise | source | check |
| --- | --- | --- | --- |
| P10 | `ide = θ(1,0) − θ(0,0)`, `iie = θ(1,1) − θ(1,0)`, `ite` their sum, exactly; the joint curve is the curve covariance | UG, TR "The estimator" | p01 (0.0 and 7e-16 on the curves) |
| P11 | the ratio scale reports `*_rr` with log-scale intervals containing the point; `ide_rr · iie_rr = ite_rr` | UG | p01 |
| P12 | the natural effects without a confounder report `nde`, `nie`, `nte`; with a confounder `NaturalMediation` refuses | UG, SR | p01 |
| P13 | incremental blocks and `de_ipsi`, `ie_ipsi`, `te_ipsi` = intervention minus natural, `de + ie = te`; differences only | UG, TR | p01, p05 (truth at δ = 0.5, 2) |
| P14 | known-truth recovery on the committed laws (S, S0, null_iie, null_ide, incremental S) | T7, plan C2 smoke | p05: 200 reps each, n = 2,000, no alarm; null paths: `iie` bias −0.0009 (cover 0.940), `ide` bias −0.0007 (cover 0.950) |
| P15 | every tilt solves its score to `Targeting(tol=)` (default 1e-10), or the fit refuses | TR | p01 (largest 2.2e-13), unit tests `test_mediation_targeting.py` |
| P16 | the EIF is the Gateaux derivative; second-order remainder; robustness table | TR "Validation" | 401 targeted unit tests pass at the pinned commit (C2 exact) |
| P17 | ten folds by default, treatment-stratified; one fold draw for all blocks | UG, TR | p03 (swap of treated and control is exact, cross-fitted too) |
| P18 | `g`, `h`, `r` bounded below at `g_bounds`, `"auto"` = 5/(√n log n); incremental: `g` not truncated | DS, TR | p02, code read (`_mediation_targeting.py:262-263, 900-903`) |
| P19 | a continuous outcome needs `q_bounds` and is rescaled; outside the bounds refuses; `q_bounds` with a binary outcome refuses | UG, SR | p04; p03 (affine equivariance exact) |
| P20 | `mediated_*_learner=None` reuses the treatment and intermediate learners | DS | p07 ("None reuses: G Q") |
| P21 | `max_iter` default 20 resolves to 2,000 passes for the incremental loop; static fits refuse a changed `max_iter` | DS, SR | p04 |

## Result surface and paths

| # | promise | source | check |
| --- | --- | --- | --- |
| P22 | study API = direct class; fixed seed repeats bit for bit; `save`/`load` round trip | plan C2, UG-A | p01 |
| P23 | `to_frame()` has the columns of `ParameterEstimate.to_dict` | DS | p01 (X148-F2 fixed on main) |
| P24 | `result.estimate` raises naming the estimates; `psi(name)`, `covariance`, `contrast`, `ratio` | DS | p01 |
| P25 | `ratio(kind="or")` "reads experimental: no study measures it" | DS `MediationResult.ratio` | p02: **reads supported (X162-F1)** |
| P26 | `planned_fits` counts the learner fits before any learner | DS `_planned_fits` | p04 (60/60, 100/100, 10/10, 50/50; default library 100 fits, 1,800 candidates) |
| P27 | `refit(frozen_folds=)` repeats the fit; a new seed changes it | DS | p06 |
| P28 | `validate()` runs support, score equations and nuisance models; does not check the pseudo-regressions | UG-A | p06: score item reads `passed` with detail "0 score row(s) ... nan" (**X162-F6**) |
| P29 | `diagnostics.learners()` runs (calibration, history; `plan_only`) | UG, UG-A | p06 |
| P30 | refute, the sensitivity rows and the truncation curve refuse with their records | SR, UG | p06 (facade refuses; `validation.refute` function path is X172-F3) |
| P31 | plots: `forest`, `overlap`, `calibration` draw; `curve`, `balance`, `weights` refuse | UG-P | p09 (holds: three draw, three refuse with CapabilityError; covariate_balance refuses too) |
| P32 | no global state changes (NumPy RNG, warning filters, figures) | plan C7 | p06 |

## Labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P33 | cross-fitted, two arms: interventional binary and bounded continuous, natural binary (difference), incremental binary read `supported` | UG, TR table, `MEDIATION_MEASURED` | p01, p02 |
| P34 | in-sample, three or more levels, natural/incremental continuous, natural ratio effects, `g_bounds` above `"auto"`, an incremental tilt ratio above 2 read `experimental` with each reason | UG, TR | p02 (all as promised; δ = 0.499 and 2.001 flip) |
| P35 | a derived estimate reads `supported` only where a study measures it (CLAUDE.md, plan C5) | plan C5 | p02: ratio of natural blocks equals `nte_rr` (experimental) but reads supported; odds ratio, proportion mediated, incremental ratio read supported (**X162-F1**) |
| P36 | the label reads no learner: the default Super Learner reads supported | DS `mediation_support` | p06 |

## Scale

| # | promise | source | check |
| --- | --- | --- | --- |
| P37 | "a mediation fit runs serially with no memory guard" (`n_jobs`, `max_memory_bytes` refused) | `methods.py` refusal | p04; scale cells in `scale.md` |
| P38 | R0/R1 thresholds of plan section 4 | plan C6 | `scale.md` |
