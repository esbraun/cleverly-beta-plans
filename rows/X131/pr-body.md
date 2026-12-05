<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr)_

## Add the censored PIT of the continuous-time survival and censoring curves (X131 Part A)

**Claim.** `result.diagnostics.nuisance_models()` on a `ContinuousSurvivalTMLE` fit now reports a
censored probability integral transform (PIT) of the fitted all-cause survival curve and of the
censoring curve, with a null-centred Wald test of the bin masses, and a descriptive time-t table of
predicted against IPCW observed risk. `cleverly.plotting.calibration(result)` draws both; it
refused a continuous-time fit before. The registered study `survival-calibration-continuous`
licenses the test's verdict (`passed=True` or `False`) on ten-fold cross-fitted fits with
$n \ge 2000$, at most 0.0015 covariates per row, one or two causes, and an observed share inside
the measured range. Every other reading prints its p-value with `passed=None`, and an in-sample
fit withholds the test. This is Python property evidence only: no maintained package computes a
censored PIT Wald test, so the study has no comparator.

Read first: `src/cleverly/survival/_pit.py`, then `tests/unit/test_censored_pit.py`, then
`_censored_pit_rows` in `src/cleverly/validation/_interpretation.py` and
`tests/unit/test_survival_calibration_continuous_registry.py`.

**What changed.**

- `ContinuousSurvivalRecord` gains `survival_before_time`, `survival_through_time`,
  `retention_through_time` (each row's curves just before and through its own time capped at the
  grid's end, at its received arm, out of fold on a cross-fitted fit), `risk_at_targets` `(J, n, K)`
  and `grid_end`, filled in the existing initial block pass. No estimate reads them.
- `survival/_pit.py` (new leaf module): the interval contributions (an event over the curve's own
  jump, a censored row from 0 to the curve; roles swapped for the censoring run; a row past the
  grid's end censored there in both runs), the upward bin merge at `MERGE_EVENTS = 10` observed
  occurrences (fixed by the study's pilot), the Wald test with the covariance centred at the null,
  and the IPCW risk table.
- `CensoredPIT`, `RiskCalibration`, `ContinuousSurvivalNuisances.calibration` and
  `.risk_calibration`, and `cleverly.survival.diagnostics.censored_pit(result, bins=10)`. The test
  is withheld on an in-sample fit and with fewer than two merged groups; another bin count prints
  no verdict. `censored_pit` refuses longitudinal and continuous-time longitudinal fits
  (`IMPLEMENTATION_GAP`, X131 Part C) and every other family (`INVALID_DECLARATION`).
- Verdict machinery (`validation/_interpretation.py`): `FitConfiguration.observed_share`,
  `CalibrationScope.observed_share_range` (mismatch, plain mismatch, and size-cell containment),
  `CalibrationCell.observed_shares`, `censored_pit_configuration`, instrument `"censored_pit"`;
  `_share_axis_problems` requires `observed_share_range` on censored-PIT rows and still requires
  `event_share_range` on estimator rows; `describe` and `plain_scope` drop the "no missing or
  censored data" clause for the continuous-time family. `CalibrationScope.replicates` and
  `.variances` admit `None` inside the set, the value a censored PIT reading records.
- `VERDICT_EVIDENCE` gains `censored_pit/survival` and `censored_pit/censoring` (L2). Each names
  F1 to F3 (size) and its two power cells (D1 and D4 for survival, D3 and D6 for censoring); the
  oracle cells O1 to O3, the mutation control M1 and the omitted-interaction readings D2 and D5
  stay out of the rows. Observed-share ranges: 0.1725 to 0.5705 (survival run), 0.236 to 0.6375
  (censoring run). Each sentence states the measured sizes, power and the omitted-interaction
  blind spot. `EXEMPT_STUDIES` gains the study (a verdict on a nuisance curve is no estimate).
- `CensoredPIT.scope_sentence`: a licensed reading carries the covering row's sentence (measured
  size, power, blind spot), as `RefutationTest.scope_sentence` does; the calibration plot's notes
  print it. `CalibrationScope.describe()` now also names the covariate ratio, the causes and the
  event and observed share ranges, so a descriptive reason states the covered range it misses
  (the point-treatment notebook's printed sentence follows).
- `assess()`: the `nuisance_models` row adds both p-values and warns only on a licensed rejection;
  a licensed non-rejection reads "not rejected; see its scope_sentence and caveats" in its detail,
  with no next step.
- `plotting.calibration`: PIT panels (bins against the uniform line, merged groups shaded, p-value
  in the subtitle); `horizon=k` draws the risk table; `regimen=` and a bad `horizon=` refuse with
  `INVALID_DECLARATION`. The `_refuse_unread` refusal is removed and the matrix entries flip to
  `draws`.
- Registration: `tests/studies/evidence/registry.py`, descriptions, the `censored_pit` measured
  cell in `document.py`, the asymmetric-audit entry, the implementation-validation-grid row, the
  method-evidence page `survival-calibration-continuous.md` and its index entry, the fixture
  README.
- Docs: the roadmap X131 section and summary row (Part A shipped, evidence registered), the
  technical reference's "Calibration of the fitted curves" and Assessment row, the
  nuisance-learner pointer, the technical-reference index row, the plotting and exact-times user
  guide sentences, and the exact-event-times tutorial's assessment paragraph (its fit has 1,000
  patients, so it still prints no verdict, and now says why).

**Evidence.**

- Exact-law witnesses in `tests/unit/test_censored_pit.py`: on an enumerated finite law with steps,
  ties, an administrative cut and mass past it, every bin mean equals its width to 1e-12 in both
  runs, and each of mutations (a) to (g) moves a bin mean by more than 1e-3. The record arrays
  equal a direct recomputation from the replayed hazards; a cross-fitted row's arrays stay
  bit-identical when its fold-mates' outcomes and its own status change, while an in-sample row's
  move. Hand-computed Wald, rank deficiency, merge rule, IPCW enumeration with two mutations,
  report, refusal, plot and round-trip tests.
- The registered study `survival-calibration-continuous` (gated, Python property evidence, no
  comparator), ten-fold cross-fitted fits with `CoxHazard("main")` at n = 2,000. Every declared gate
  passes (18 gated readings):

  | cells | reading | result |
  | --- | --- | --- |
  | F1 to F3 (laws C, Cc, Ch; fitted curves, 3,000 fits each) | size, Wilson upper at most 0.075 | survival 0.0073 to 0.0153, censoring 0.0080 to 0.0130 |
  | O1 to O3 (true curves, 3,000 draws each) | size, same gate | survival 0.0483 to 0.0630, censoring 0.0557 to 0.0637 |
  | D1, D4 (NPH, NPHc; 1,000 fits) | survival power, Wilson lower at least 0.75 | 0.884, 0.941 |
  | D3, D6 (CW, CWc; 1,000 fits) | censoring power, same gate | 0.970, 0.934 |
  | M1 (spreading dropped; 500 fits) | mutation, Wilson lower at least 0.90 | 1.0 and 1.0 |
  | D2, D5 (omitted interaction) | survival reading, ungated by Eric's decision | 0.032, 0.010: the declared blind spot |

  No D-cell size reading is a defect suspect (0.006 to 0.020). No property failure. The primary
  sanity row passes (risk difference at t80 of law C: bias -0.00095, coverage 0.947, SE ratio
  0.987).
- `tests/unit/test_survival_calibration_continuous_registry.py` (new, `ONCE` tier): each row's
  scope against the committed gates and per-fit observed shares (containment, red-cell mutation
  controls, wider-scope controls, neighbour fits left descriptive, sentences tied to the gate
  rates), and a refit of declared key F2/0 through the public reading: its p-values and observed
  shares equal the recorded ones and it prints a verdict.

**The rerun.** The first declared run (`703e410d`, recorded at `412be1d2d` on
`claude/x131-declared`) lost 36 of D4's 1,000 fits to the engine's survival-underflow refusal,
above the failure bound of 0.01. The cause was a library defect: the guard read the counterfactual
arm's product-limit survival, which underflowed while the received arm's survival at the units'
own times was 0.019 to 0.038. #986 fixed the engine (backward recurrence for deep pairs, refusal
narrowed to the received arm through the unit's own time). Under a fresh declaration (`fe7a3951`,
`3e63b5b1`) the study was rerun in full at `3e63b5b1`, with the pre-declared reproduction check:
all 73,392 rows outside D4's 36 lost fits are identical to the void run in every `record_*` column
but `record_seconds`, the primary replicates are identical, and only D4's gate rows differ (36
recovered fits, 108 rows; D4 survival power 941/1000). This was the only rerun.
`tests/canonical/provenance-revisions.md` keeps the void run's property-rule entry as history
and says the rerun's manifest replaces it.

**Shared tests edited.** `tests/unit/test_method_evidence.py` classifies the `censored_pit` family
as endpoint-gated and recomputes each row's verdict from its own rejection count against the
study's Wilson gates. `tests/unit/test_censored_pit.py`: the cross-fitted fixture (five folds,
n = 600) now reads the registered rows' "covered ... differs on" sentence instead of the bare
descriptive one. `tests/tiers.py` lists both new study test modules,
`survival_calibration_continuous_design` and `survival_calibration_continuous_registry`, in
`ONCE`. `tests/unit/test_check_summaries.py` names the observed-share axis in `AXIS_WORDS`.
`tests/studies/evidence/interval_audit.py`: the `censored_pit` rows hold a p-value in `estimate`
and a placeholder `std_error`, not an interval, so the screen skips them (`NOT_INTERVALS`) and
the study's row reads 0 candidate groups with the reason stated; it also silences numpy's
overflow warning in the logit interval for an estimate near 0, which changes no reading.

**Property differential.** Registration makes the study a subject of the property differential.
`summarize_properties` counted rejections from the per-fit record's p-values, which no
perturbation moves, so the subject failed `test_the_perturbations_reach_a_threshold` and its rule
(which reads the summary's rejection rate) disagreed under `se_low`. The summary now counts the
replication rows' `rejected`, which the fit sets from the same p-value by the same rule, through
`reading_verdict`, which `gate_verdicts` now also calls. On the committed rows every verdict
equals `properties.csv` and `gates.csv` (a new design test checks this, with a flipped-`rejected`
mutation control). The edit is result-neutral and declared in
`tests/canonical/provenance-revisions.md`; the manifest keeps the hash of the module that ran.
`clause-bindings.csv` binds the power clause by `se_low` and the size clause by `rejection/0.1`.

**What did not move.** No estimate, standard error, support label or other study artifact: the
new record arrays are read by no estimator path, and the registration adds verdict rows only.

**Studies.** `survival-calibration-continuous`: declared run at `3e63b5b1`, recorded at
`41daf54b`. Regeneration: `uv run --extra dev python -m tests.canonical.survival_calibration_continuous.regenerate --output <scratch>` (sharded, two runners). No other registered study evaluates the changed path.

pytest (targeted, no full suite), all passing:
- `test_survival_calibration_continuous_design.py`, `..._registry.py`, `test_censored_pit.py`, `test_study_provenance.py`: 361 passed
- `test_method_evidence.py -k "TestPropertyDifferential or survival-calibration-continuous"`: 64 passed, 15 skipped (the study declares no comparator); `-k survival-calibration-continuous` alone passes at HEAD (58 passed, 15 skipped)
- after the review remediation: every `*_registry.py`, the sensitivity, refutation, plotting-core, censored PIT, check-summaries and continuous-survival tests that read the covered-configuration sentence: 1,344 passed; the interval and asymmetric audit tests for this study and the screen's bookkeeping: 6 passed
- `tests/canonical/property_differential.py -k survival-calibration-continuous`: 74 passed; the binding search binds 2 of 2 clauses
- `test_check_summaries.py`, `test_registry.py`, `test_support_rows.py`, `test_test_tiers.py`, `test_inference_status_registry.py`, `test_refuter_calibration_continuous_survival_registry.py`, `test_docs_impact.py`: 1,070 passed
- documentation (`api`, `links`, `prose`, `examples`, `capability_map`, `settings`, `test_docs_map.py`): 7,297 passed
- `test_documentation_runtime.py` (not slow): 322 passed, including both notebooks' stamp and reader-measure tests; `-k point-treatment-tmle -m slow`: 1 passed (the notebook was re-executed with `scripts/execute_notebook.py`)
- `ruff format --check .`, `ruff check .`, `mypy`: clean; `sphinx-build -W --keep-going` (the `nox -s docs` command): succeeded

Docs-waiver: docs/development/pull-requests.md: tests/tiers.py only lists two new study test modules in ONCE; no CI rule or tier changes
Docs-waiver: docs/development/testing-strategy.md: tests/tiers.py only lists two new study test modules in ONCE, as the existing rule requires
Docs-waiver: docs/user-guide/assessment.md: the page states no continuous-time row's detail; the continuous-time technical reference's Assessment table holds it and is updated
Docs-waiver: docs/user-guide/refutation.md: no refutation reading changes; the dropped censored-data clause is quoted on no page
Docs-waiver: censoring_through: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: no_spreading: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: past_as_event: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: past_before: a mutation option of the private _mutation keyword, for tests and the study only
Docs-waiver: point_event: a mutation option of the private _mutation keyword, for tests and the study only

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36Cjgw2fWw4kBSEtCUVq
