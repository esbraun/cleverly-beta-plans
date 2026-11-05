# P1 PR-b progress log (EP learner)

Worktree `/home/user/cleverly-tmle-prb`, local branch `p1-prb` from PR-a's `00a9c839`. Not pushed.

## Built

- `logistic_newton(..., offset=)` (default none: shipped path unchanged).
- `src/cleverly/estimators/ep.py`: `debias` (pooled offset-logistic, Method 1, weight
  `Delta w / (g Pi)`, features `(1{A=t} - 1{A=r}) phi` or `(1{A in pair} phi, 1{A=t} phi)`),
  `final_stage` (LS / weighted logistic / declared learner), `one_step_risk`, `EPCurve`
  (`b - a` factor, clip to `+-(b - a)` for `model=None` difference only), `EPEstimator`
  (nuisances from the shipped point TMLE with a Constant-basis effect modification; size fixed,
  schedule, or CV by Algorithm 4 with inner refits of `INNER_FOLDS = 5` on `data.subset(train)`,
  held-out risk from the outer pseudo-outcomes), `SieveRecord`, `DebiasingScores`, `ep_status`.
- `EPMethod(TMLEMethod)` with `sieve`, `final_learner`; refuses non-default `Inference` (R1),
  `cross_fit=False`, `repeats > 1`, `cv_evaluation`, non-default targeting scheme, and every
  `Targeting` field but `g_bounds`, `q_bounds`, `nuisance_bound`, `submodel_alpha`.
- Study layer: `ep` available for a `ConditionalContrast` (not for `model=Sieve(cv)`), routes to
  `_estimate_effect_curve`; refusals for two bases, `final_learner` with `model=` (invalid
  declaration) and on the log ratio (implementation gap, P1). R2/R4 alternatives name `ep`.
  `estimate` overloads type `"ep"` / `EPMethod` as returning `EffectCurveResult`.
- `EffectCurveResult`: `fitted_method`, `sieve`, `clipped_share`; `predict(interval=True)` on an
  EP curve raises R1. EP summary branch; `score_equations()` returns `DebiasingScores`.

## Decisions to review

1. EPMethod subclasses TMLEMethod (reuses ModelSpec/CrossFitting/Targeting normalisation).
2. Nuisances are read off a TMLE projection fit with a `Constant()` basis (its targeted
   coefficient is never reported); the EP reads `outcome.shrunk(alpha)` (initial, untargeted),
   `propensity.bounded(g_bounds)`, `bounded_missingness`.
3. The status label is computed by `ep_status` in `ep.py`, not by new `EFFECT_CURVE_ROWS` in
   `_support_rows.py` (plan 3.6): every row is experimental in this PR, so the support-row table
   would carry no supported entry. Move it when `ep-cate` runs.
4. Plan 4.3 "EP fixed k equals the weighted-form projection TMLE to 1e-10" is not possible: the
   engine refuses `target_weights=True` with more than one clever-covariate column per row.
   Replaced by: (a) the EP coefficients solve both parts of the projection's efficient
   estimating equation to 1e-10 on a learned law; (b) EP = projection TMLE to 1e-10 at the oracle
   with a wrong outcome regression; (c) closeness (0.02) on the learned law. The 2.6 supported
   row cites this test: the coordinator should accept the replacement or ask for weighted-form
   targeting with several columns.
5. Gates use one-sided 99% Student bounds (plan says "99% upper bound").
6. ep-cate primary phase is the projection TMLE at obs_4k (fresh seed): the harness's primary
   rows need intervals, which an EP curve does not have. The EP fixed-size cell is a property
   `bias` family on its own draws, R = 2,400, with the paired EP-minus-TMLE diagnostic.
7. The hte3 comparator is a `COMPARATOR` declaration in `tests/studies/ep_cate.py` plus an
   untested R runner, not `StudyRecord.pending_reference`: the registry's pending reference pairs
   the primary rows (here the projection TMLE), and the option-fixture registry's test asserts
   every fixture is present.
8. Laws follow hte3's code (rev 2.2 minor 3): noise SD 1 truncated at +-4 for every law (the
   plan's d = 3 text said variance 4 truncated at +-8, which was the App B.2 reading).

## Checks

- `tests/unit/test_ep_exact.py` (41), `tests/unit/test_ep_contract.py` (38),
  `tests/unit/test_conditional_contrast.py` + `test_capability_row_predicates.py` (417) pass.
- ruff check/format clean; `mypy` (configured files) clean.
- `python -m tests.prose`: no new gated finding; `--update` leaves the ledger unchanged.

## Pilot

See the final report; summary in `tests/studies/ep_cate_pilot.csv`.

### Numbers (stream `ise_ratio_pilot`, 20 reps d=3, 8 reps d=20, 200 fixed)

EP mean log(ISE/oracle ISE) at 4k (SD): d3_simple_moderate 0.062 (0.090), d3_simple_limited
-0.002 (0.100), d3_complex_moderate 0.038 (0.082), d3_complex_limited 0.058 (0.165),
d20_simple 0.061 (0.089), d20_complex 0.047 (0.079). Thm 5 and growth gates: pass prob 1.0.
Nuisance product slopes -0.59 to -0.91. ep_fixed: EP-TMLE shift ~1e-4 SD; pass prob 1.0.

**Rescue gate is unattainable under the hte3 code law (noise SD 1):** EP misspecified-mu mean
log ratio at 4k is 1.456 (SD 0.37, moderate) and 1.448 (SD 0.43, limited) against the declared
margin log 3 = 1.099; pass probability ~0 at any R. T-learner control ~4.1-4.3 (fails, as it should).
The margin came from a probe of App B.2 (noise variance 4).

Scratch probe under App B.2 noise (SD 2, truncated +-8; stream `noise_variant_pilot`, 6 reps):
EP mis at 4k 0.770 (SD 0.128, moderate), 0.921 (SD 0.421, limited); T-learner 3.25 / 2.86.
At R=600 the rescue would pass with probability ~1.0 (0.97 at R=100 for limited). Only 6 reps.

Cost of declared run: ~94 CPU-h (~23.5 h on 4 vCPU).

### Later checks

- Added EP fixtures (curve_ep, curve_ep_clipped, DebiasingScores) and EPMethod in
  docs/api/object-index.rst (commit 81d4dcea). test_documentation_api, test_summary_coverage,
  test_summary_contract: 3218 passed.
- sphinx-build -W from the main venv with PYTHONPATH=src: 319 warnings, all unresolved
  intersphinx targets (numpy/python/sklearn glossary; offline box). None in EP or changed pages.
  `nox -s docs` itself was not run (it reinstalls into a fresh venv, which needs network).

## Round 2 (coordinator rulings)

### Decisions recorded (questions 2-7 of the first report; coordinator: "your choices are fine")

- Q2 Plan 4.3 equality: replaced, because the engine refuses target_weights with more than one
  column per row. The replacement is the projection estimating equation (both parts < 1e-10),
  exact equality at the oracle, and TMLE closeness on a learned law (atol 0.02).
  `tests/unit/test_ep_contract.py`.
- Q3 Primary phase: an EP curve has no SE, so the harness's primary rows are the projection
  TMLE of obs_4k on each study's own seed. `ep_cate.primary_phase(owner)` is shared by ep-cate,
  ep-crr and ep-assessment, and each reuses PR-a's accepted obs_4k design.
- Q4 Comparator: declared as a `Comparator` beside the StudyRecord, not as
  `pending_reference`. The registry pairs a pending reference with the primary rows and needs
  every fixture to be present. R runners are untested: `hte3_ep_runner.R` and
  `hte3_crr_runner.R`.
- Q5 Status: EP fits read experimental via `ep_status`, with no EFFECT_CURVE_ROWS entry.
- Q6 Gates: one-sided 99% Student bounds (two-sided 99% for ep-assessment's calibration
  interval, per the plan text).
- Q7 Laws: the d=3 laws follow hte3's code (noise SD 1, truncation +-4, positivity=TRUE is
  limited overlap, simple CATE 1+W1 under moderate overlap). The d=20 truncation shrinks the
  correlation to about 0.19. The CRR law is hte3's generate_data_RR.R.

### Ruling 1: rescue at App B.2 noise

- New laws d3_complex_{moderate,limited}_noise2: SD 2, truncation +-8, misspecified learner
  only, at 1k and 4k.
- The code-law misspecified fit runs at 4k only, as an ungated diagnostic.
- Pilot stream `rescue_noise_pilot`, 40 replicates per cell, about 0.7 CPU-h.

| cell | EP mis mean (SD) | T mis mean (SD) |
| --- | --- | --- |
| moderate 1k | 0.756 (0.468) | 2.215 |
| moderate 4k | 0.709 (0.374) | 3.174 (0.371) |
| limited 1k | 0.759 (0.440) | 2.165 |
| limited 4k | 0.639 (0.371) | 2.833 (0.334) |

- At R=300: rescue 1.0, rescue_growth >0.9999, control 1.0. Every law is powered at the
  smallest candidate R.

### Ruling 4: cost

- d3_complex code laws: R 600 -> 300.
- The ungated 2k groups: 300 -> 100.
- The rescue laws add about 5.5 CPU-h.
- ep-cate total: 88.8 CPU-h (22 h on 4 vCPU). This is conservative: the complex 1k/2k pilot
  seconds still include a misspecified fit that the run no longer does.

### Ruling 2: ep-crr and ep-assessment

The plan lists both for PR-b (section 5, table at line 333), so both are declared.

ep-crr:
- Pilot stream `crr_ise_ratio_pilot`, 24 replicates per cell, about 3 CPU-h.
- At 4k, EP is between -0.08 and -0.02 on every law.
- The intercept-learner EP is -0.085 (SD 0.10) and its T-learner is 1.02 (SD 0.54); the plan's
  probe read 1.05 (0.45).
- All gates pass with probability >0.999 at R=300.
- No non-PD Hessian in 240 checks. At the Jeffreys rate 0.0021, P(within 1%) = 0.996; at the
  95% upper rate 0.008 it is 0.78.
- Cost 33.8 CPU-h. CV_SECONDS=150 is a guess (unmeasured).

ep-assessment pilot (stream assessment_pilot, 10/law, about 2.1 CPU-h):
- Strong law: slope 0.987 (SD 0.005), stretched slope 0.658, relative_sd 0.009, sign 10/10.
- Weak law: relative_sd 0.088 (SD 0.027), sign 9/10.
- Pass probabilities: calibration, control, stable and sign 1.0; unstable 0.0. This blocks the
  run: BLOCKED is set, the driver refuses, and the owner decides.
- Cost 33.2 CPU-h.

### Commits (round 2)

- f6ac4954 Gate the ep-cate rescue at App B.2's noise
- eed0954b Declare the ep-crr study
- 4030ce36 Declare the ep-assessment study, blocked on its stability claim
- ff5e0c23 Document the three EP studies and the noise dependence of the rescue

Plan amendment rev 2.4 is appended to P1-plan.md.

### Round 3: stability ruling (option a)

- ep-assessment stability cells are diagnostic: `warns` and `relative_sd` at both laws.
- BLOCKED is removed, and the driver runs.
- The docstrings, the user guide and the technical reference describe the reading as split
  sensitivity on the same data, not sampling noise, and point to `heterogeneity_test` and the
  projection intervals.
- The plan amendment (rev 2.4, section 5.4) is updated.

### Round 4: implementation and design reviews

Implementation review:
- **M1.** Tests for frequency weights against replicated rows, with a mutation that drops the
  weight.
- **M2.** The CV risks are recomputed by hand to 1e-12, on both scales.
- **M3.** `check()` refuses a size above `max_size` before any learner runs (NeverFit test).
- **M4 and m-items.** The theory reason for experimental status. Fit warnings reach the curve
  and its summary. The weight-stripping spy. Wording fixes, and H2 = -a.
- **M5.** The notebook `docs/examples/conditional-effects.ipynb` and its semantic callback, plus
  the README line.
  - The slow test and the mechanical reader report pass (1,324 words).
  - The persona and accuracy reviews are left to the coordinator. The answer key and claim
    ledger are in P1-notebook-key-b.md.
- **Surviving mutations.** All 5 surviving source mutations are now caught.

Design review: see plan amendment rev 2.5. Pilot numbers:
- `crr_growth_pilot`, `d3_simple_limited`, 100 replicates per end: EP -0.139 (SD 0.285) at 1k
  and -0.080 (0.151) at 4k. About 2.2 CPU-h.
- Offset pilot at scale 1, 31 replicates: underpowered control (T 0.476, SD 0.447, at 4k).
- Offset pilot at scale 2, 31 replicates per end:
  - at 4k: EP 0.246, T 1.346, unit-weight mutation 1.717;
  - at 1k: EP 0.162, T 0.232, mutation 0.833.

  The offset growth row is reported, not gated (assurance 0.78 at R = 600). Mutation detected
  with probability above 0.999. B1 total is about 1 CPU-h.
- Hessian: 0 non-PD Hessians in 24,000 checks. Family probability above 0.9999, also at the
  upper rate.

Family-wise:

| study | pass | no suspect |
| --- | --- | --- |
| ep-cate | 0.926 | 0.967 |
| ep-crr | 0.930 | 0.953 |
| ep-assessment | about 1 | |

Cost:

| study | CPU-h |
| --- | --- |
| ep-cate | 89.0 |
| ep-crr | 36.9 |
| ep-assessment | 33.2 |
