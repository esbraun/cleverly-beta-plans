# P1 progress

## 2026-11-05: PR-a (part (a)) implemented on `claude/project-thread-r45xys`, not pushed

Base 20e4d4ae. Commits (local, cleverly-tmle, not pushed): c2543d35 bases; b7a53f19 projection
targets; 647c3783 estimand, curves, assess_score; 081dc798 study declaration; e87244d0 docs.

### What shipped

- `cleverly.bases` (leaf module; AST test pins its imports): `Modifiers` (declared domains,
  levels, `outside="clip"`), `Constant`, `Linear`, `Indicators`, `Cosine`, `BSpline`,
  `Additive`, `Tensor`, `Interactions`, `Sieve`, `UserBasis`; R3 refusal.
- TMLE targets `cate_projection[term]` and `log_crr_projection[term]` on axis
  `effect_modification`, both scales, weights, clusters (G/(G-1)), missing outcomes, multi-arm
  pair; R5 and R7 refusals in `effect_modification.py`.
- `ConditionalContrast` in `study.py`, R2, R4, R6, R11, R13 (i)-(iii), `assess_score`,
  `available_methods` (tmle only; ep refuses).
- `effect_curves.py`: `EffectCurveResult` (predict, interval, band, save/load, summary),
  `HeterogeneityTest`, `ScoreAssessment`; `TMLEResult.coefficients/heterogeneity_test/effect_curve`.
- R9 on the assessment facade; support family P13 (axis) and P14 (log-CRR).
- Study `tests/studies/conditional_projection.py`: laws, quadrature truths, CELLS, driver,
  `--smoke`; NOT in `registered()`, never run at declared R.
- Docs: user guide `conditional-effects.md`, technical reference `conditional-effects.md`,
  API pages, references (new "Conditional effects" section), roadmap, invariants, README.

### Decisions to review

1. Result name `EffectCurveResult` (plan name), module `cleverly.effect_curves`.
2. Engine reuses the MSM `msm=` numerator path: `EffectModificationSet.coefficients_at` returns
   the (n, K, p) numerators; log-ratio alternates fluctuation and projection
   (`solve_with_projection`).
3. `cv_evaluation=True` refused for the projection stems (no fold-evaluated derivation).
4. Cross-fitted missing-outcome projection fits enter the arm-indexed missing-outcome contract
   (`_is_arm_indexed_missing_crossfit` now admits axis `effect_modification`).
5. Bases carry an intercept by default; `heterogeneity_test` drops it.
6. No support rows added: every projection fit reads experimental until the study runs.
7. Study module not in `registered()`: the fast tier reads committed artifacts for every
   registered study, so registration lands with the run.
8. Multi-arm law (plan left it open): propensity softmax(0, 0.3W1-0.2W2, 0.4W1+0.3W3); outcome
   mean shifted by a/2.
9. `assess_score` = one-step estimators from the nuisances of a `TMLE(estimands=("ate",))` fit
   with the same overrides (AIPW pseudo-outcomes), not a second targeting.
10. R9 covers the result facade (`result.sensitivity`, `refute`), not the free functions called
    directly on a projection result.
11. R11 text as plan: "EP estimates a ConditionalContrast."; ep for a ConditionalContrast raises
    `EP_NOT_YET_REFUSAL` (IMPLEMENTATION_GAP, P1). R2 and R4 alternatives still say "fit
    method='ep'" (plan text), which today leads to that refusal.
12. Extra study cell `obs_missing_crr_4k` (log-ratio with missing outcomes).
13. Roadmap: kept a (a) row naming what remains (registered run, support rows, out-of-fold
    curve calibration) instead of deleting it, since the gate (study passes) has not been met.
14. Technical page is `technical-reference/conditional-effects.md` (plan name); the
    method-evidence page and validation-grid row wait for the registered run.
15. Citation year 2024 (v1) everywhere, locators from v2.
16. `ScoreAssessment` gained `summary()` and a one-line repr (the summary-coverage contract
    requires a fixture for every class with `to_frame`); fixtures in
    `tests/unit/summary_fixtures/conditional.py`, one of which (`curve_outside`) stretches the
    in-sample predictions synthetically to fire `curve_outside_range`.
17. `BackdoorMeanContrast.effect_modification` classified DESIGN_FREE (estimand-derived, like
    `msm`); the provenance matcher compares the whole record.

### Validation run

- ruff format/check clean; mypy src clean (191 files).
- Contract modules (capability rows, causal study, assessment contract and cache keys,
  serialization, check/model summaries, refusals x5, summary coverage, support x4,
  documentation api): 1748 passed, 3 failed -> fixed (field classification, summary fixtures),
  then summary contract + coverage + new modules 3102 passed.
- New modules: bases, exact law, conditional contrast, design, registry: 284 passed.
- tests.prose: no new findings, ledger unchanged after --update.
- nox -s docs: only 13 unreachable python-intersphinx warnings remain (sandbox has no network).
- doc links, prose, study provenance, runtime of touched pages: passed.

### Mutation evidence

- Real source mutation: zeroing the plug-in term in `inference/influence.py` failed the three
  difference-scale Gateaux tests; file restored, sha256 verified.
- Monkeypatched mutations of `coefficients_at` (abs of the arm sign, a third arm loaded with
  -phi, arm-only ratio) each fail the exact checks.
- `assess_score`: the rev 1 IC (without the constant's term) fails the Gateaux check; the
  log-ratio constant-block mutation fails; the heterogeneity test with the intercept included
  fails its df check.

### Still open

- Run and register `conditional-projection`; add support rows, method-evidence page,
  validation-grid row.
- Assessment battery rows for the curve family (calibration, risk comparison, stability,
  support); `assessment_family` not set for curves.
- Persona and accuracy reader reviews of the user guide (mechanical report passed, 839 words);
  needs fresh reviewers.
- Plan's user-guide brief (trial subgroup + uplift lead) only partly followed: the page leads
  with one age example.

## Remediation of PR-a (impl review a, design review a)

Coordinator rulings applied: M1 is built in PR-a; B1 refuses a basis without an intercept;
the study is a real declared run; M5 says "experimental"; every axis-keyed map takes the
projection axis; no `ep` alternatives; the citation is "(2024; v2 2026) ... (preprint)".

### Implementation review

- **B1** heterogeneity test: `heterogeneity_test()` refuses (`invalid_declaration`, "the basis
  has no intercept column") when no basis column is constant. Witness: a constant-effect law
  where the intercept-free slope gives z^2 > 10, while the held-intercept statistic is 0.
  An L-disc two-modifier test checks the exact noncentrality times (n-1)/n, df 2, and a nonzero
  off-diagonal.
- **B2** driver: see design review B1-B6 below.
- **M1** curve assessment: new `cleverly/_curve_assessment.py`, reached through
  `curve.diagnostics`. It covers calibration (least squares, or log loss on the log-ratio
  scale, with five bins), risk_comparison (curve, constant, T-learner, DR-learner; the
  DR-learner is omitted on the log scale), stability (seeds and the Cosine/BSpline
  alternative) and modifier_stability. Each one refits out of fold on cluster-grouped folds.
  `assessment.py` declares 10 effect_modification rows and `CURVE_OPERATIONS`; the contract
  test includes the family. `tests/unit/test_curve_assessment.py` holds 7 tests. The
  fold-locality mutation (refit on all rows) fails them.
- **M2** `assess_score` passes `g_bounds` and `missingness_bound` to the pseudo-outcomes.
- **M3** witnesses:
  - the R9 free functions (7 of them) each refuse;
  - an MAR Gateaux check of missing outcomes on both scales, which the pi=1 mutation fails;
  - the clustered heterogeneity test and band critical value checked against a hand
    computation, with two cluster=None mutations that each fail;
  - a weight spy over the ensemble (54 fits, all weighted; two mutations of
    super_learner.py fail);
  - an R13 second-identify test and an R5 log-ratio score test.
  Every mutated file was restored and its sha256 verified.
- **M4** design numbers are computed in `design_numbers()` and asserted in
  `test_conditional_projection_design.py` (see B6).
- **M5** the user guide and README say fits are labelled experimental until the study passes,
  and "supported" became "accepted ... labelled experimental". The curve summary prints the
  status row.
- **m1** projection-axis refusals or entries added in:
  - `omitted_variable.py` (`_refuse_non_arm_axis` and the benchmark noun);
  - `refute.py` (a `projection` request rule);
  - `_simulated_confounding_request.py` (a `projection` fit-wide rule) and
    `_simulated_confounding_common._AXIS_SLOTS`;
  - `tmle._OFF_CONTRACT_AXIS_NAMES`, `EQUATION_GROUPS` and `_GROUP_WORDS`.
  `_AXIS_GROUPS` and `_FEATURE_MECHANISMS` are left alone because the refusal runs before they
  are read. The rule-order tests are updated.
- **m2** `_FITTED_CURVES` is keyed by the study fingerprint, so a second `identify` sees the
  curve (witness test).
- **m3** `assess_score(scale="log_ratio")` runs the R5 refusal before the fit.
- **m4** the dr_condition carries Pi; the citations say preprint.
- **m5** the citation reads "(2024; v2 2026)", and docs/references.md is aligned.
- **m6** `outside="clip"` without a domain raises the R3 record.
- **m7** the curve summary prints the status in words (CURVE_STATUS, curve_experimental note).
- **m8** the R2, R4 and R11 alternatives no longer name `ep`.
- **m9** `ep_fixed_obs_4k` moves to the part (b) `ep-cate` study, recorded in the study
  module's docstring (design S5).
- **m10** the user guide leads with the trial-subgroup and uplift questions.
- Nits:
  - `Additive(*bases)`;
  - ratio labels per basis term;
  - the tech ref says `cluster=`;
  - "`size` cosine terms";
  - the R5 message with `q_bounds=None` says that the lower end was read off the sample.

### Design review

- **B1** `tests/studies/conditional_projection_properties.py` holds the property driver and
  verdicts. The canonical driver is `tests/canonical/conditional_projection/regenerate.py`
  (declared run, red-cell reading in its docstring). `STUDY` is a StudyRecord with margins,
  failure_bound 0.01, publication_policy gated and bias_row_families {bias}. Seeds are
  `stream_seed(STUDY, "property_sample", label, r)`.
- **B2** controls, each computed from its group's own fits:
  - t_learner (slow_4k);
  - ipw (slow_1k, 4k, 16k);
  - iid_se (clustered_4k, a row-variance SE control that must fall below the band);
  - weights_ignored (weighted_sl_2k);
  - no_weight (noweight_dr_4k);
  - missing_ignored (missing_dr_4k).
  no_weight and missing_ignored run on declared-error outcome learners, so the omitted weight
  displaces the estimate (standardized 4.9 to 6.1 and -0.7 to 3.4).
- **B3** the ladder learner `SlowOffset` is the pooled correct-family GLM with the offset
  c n^{-1/3} (N1 is in its docstring).
- **B4** weighted_sl_2k runs the ensemble (spline GLM, HGB and lasso, nnloglik meta-learner,
  5 folds) with the weight 0.25+1.75 expit(6 W3). The weighted truth moves by about 0.48 SD
  from the unweighted one (test).
- **B5** observation is expit(1.7+0.4W1+0.5W3-0.4a), in [0.60, 0.93]. missing_dr_4k uses a
  declared-error outcome so that the Pi term carries weight.
- **B6** R = 4,800 for the GLM cells and 3,600 for the weighted ensemble cell.
  - Calibration: P(pass) per row is 0.99998 at ratio 1 and 0.923 at 0.97; the family-wise rate
    is 0.996 over 42 rows.
  - Heterogeneity: power 0.9326 (lambda 14.27); P(pass) is 1.0 for both the power and type-I
    cells.
  - Every control detects with P of about 1.0.
  - Cost: 49.6 CPU-h, about 3.1 h ideal wall on 16 cores.
- **S1** the slow_1k bias row has P = 0.9998 at the pilot's 0.161 and 0.943 at 0.19. A
  slow_1k-only red whose interval contains 0.161 is declared finite-sample in regenerate.py.
- **S2** the shared fits are declared (`Group.controls`; test). Every stream is keyed by label
  (test). The obs_missing split is recorded here (N3): `obs_missing_4k` (difference) and
  `obs_missing_crr_4k` (log ratio).
- **S3** IPW is read on its own SD: -0.43/-0.44 at 1k, -0.53 at 4k, -0.66 at 16k.
- **S4** the assess group reports only its 3 declared rows.
- **S5** recorded (see m9).
- **S6** Sobol truth checks for observational, weighted, crr (the root of the population
  equation), clustered and assess.
- **N1-N3** done as above. N2: the pass probabilities are computed, not stored.

### Still open after remediation

- The declared run (the runner brief is in the handback). After it: register the study, add
  the clause bindings, the method-evidence page and the support rows.
- Fresh reader reviews of the user guide.

### Remediation commits and gates

Pushed to origin/claude/project-thread-r45xys:

- d7e144f1: refusals, bounds and witnesses
- 92af62af: curve assessment
- 0bc91969: the declared study
- dd697cdb: docs

Gates:

- targeted pytest over the touched modules: 1533 passed. The one failure, summary coverage
  of the new curve-check classes, was fixed: the classes are now built from a two-modifier
  curve, and the coverage and contract tests pass (583).
- ruff and mypy src: clean.
- tests.prose: exit 0.
- nox -s docs: only python:/numpy:/sklearn cross-reference warnings remain (102), because the
  proxy refuses docs.python.org and the other intersphinx hosts. None is structural.

## Re-review of PR-a (P1-rereview-a.md): RB1 to RB3 and should-fix

cleverly-tmle commit `ecc2f862`, pushed to claude/project-thread-r45xys. The plan amendment
is rev 2.3, in section 5.1.

- **RB1.** `iid_se` publishes the `(intercept)` and `W1` rows only. Its ratio is computed per
  term from the pilot: 0.785, 0.772 and 0.972 (W3). The new witness test asserts that a W3 row
  would detect with P < 0.01 and the published rows with P > 0.99. The tech-ref sentence is
  updated.
- **RB2, option (a).** The three `slow_*` groups have `calibration=False`, so the
  calibration family has 33 rows. The ladder claims bias, reports the slope, and publishes
  coverage ungated. The plan's 5.1 amendment records why: deliberately wrong nuisances give a
  conservative variance.
- **RB3.** New `tests/studies/conditional_projection_pilot.py`, on the disjoint stream
  `se_ratio_pilot`. It ran 2,400 fits per GLM group (31 min on 4 cores) and 240 of
  `weighted_sl_2k` (40 min), with thread variables at 1 and no failures. Its summary is
  `tests/studies/conditional_projection_pilot.csv`, declared as a pilot.
  - GLM rows: ratios 0.974 to 1.022. Cochran's Q is 22.8 on 29 df (p = 0.79), tau^2 = 0, and
    the common ratio is 1.002.
  - Ensemble rows: 1.039, 0.986 and 1.027 (bootstrap SE about 0.05). Q has p = 0.71, and the
    common ratio is 1.013.
  - Each ratio's SE cv is 0.007 to 0.06 and its kurtosis 2.8 to 3.7. The declared 0.1 and 3
    are used as floors.
  - Family-wise pass rate:

    | read at | rate |
    | --- | --- |
    | ratio 1 | 0.996 |
    | the common ratios (DerSimonian-Laird shrinkage; tau^2 = 0) | **0.949** |
    | each row's own piloted ratio | 0.242 |

    The row-by-row reading is low mostly because of the three ensemble rows: the intercept
    at 1.039 passes with P = 0.34 at R = 3,600. The design test asserts all three numbers.
  - The rate is below 0.95, so nothing else changed. The options are with the coordinator.
- **Should-fix S1 to S5.**
  - S1: the `weighted_sl_2k` pilot ran (240 fits).
  - S2: the `weights_ignored` claim says "with the spline GLM", in code and tech ref.
  - S3: the plan wording is amended.
  - S4: the module docstring says the missing-outcome calibration rows see a lost 1/Pi
    through the variance.
  - S5: seconds per fit are 0.54 and 0.69 for the missing cells.
  - S6: moot under RB2 (a).
- **Smoke.** The budget-capped property route (the re-review's `smoke.py`, 6 replicates per
  group) ran in 84 s on 4 cores at `ecc2f862`'s tree and wrote every artifact.
- **Gates.**
  - design, provenance, declared-run and link tests: 4035 passed;
  - ruff, and mypy on the touched study files;
  - tests.prose: exit 0.

### weighted_sl_2k pilot extension (coordinator: option 1)

cleverly-tmle commit `00a9c839`, pushed.

- The pilot gained `--start`, which appends replicates on the same `se_ratio_pilot` stream
  after checking that the existing records are exactly replicates 0 to start-1. That rules out
  overlapping seeds.
- 720 more fits ran: replicates 240 to 599 and 600 to 959, 64 and 66 min on 4 cores, with no
  failures. The group now has 960.
- Ensemble ratios: 1.017 (intercept), 1.002 (W1), 1.018 (W3), each with a bootstrap SE of
  about 0.023. Q has p = 0.86, tau^2 = 0, and the common ratio is 1.012.
- Family-wise pass rate:

  | read at | rate |
  | --- | --- |
  | ratio 1 | 0.996 |
  | the pooled common ratios | **0.962** (was 0.949) |
  | each row's own pilot ratio | 0.779 (was 0.242) |

  The pooled rate is at least 0.95, so no further declaration change. The design test asserts
  it, and the tech-ref paragraph is updated.
- Gates: the design, provenance, declared-run and link tests (4035 passed); ruff; tests.prose
  (exit 0).
