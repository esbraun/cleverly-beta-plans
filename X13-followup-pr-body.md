## What this changes

This pull request remediates the post-run review of PR #270. Read
`docs/technical-reference/longitudinal-tmle.md`, section "A node with no event", first.

| finding | change | where |
| --- | --- | --- |
| 2: an event-free node reported SE 0, the interval [0, 0] and a nan p-value, and a contrast against it carried the other arm's variance only | a parameter whose recursion reads a node regression as a constant 0 or 1 takes the new parameter status `constant_node_plugin`. It reports no interval or p-value. `summary()` stars its plug-in spread and prints "not reported". `curve()` and `to_frame()` show the status and no interval. The fit warns once. The band leaves it out. A contrast, `rmst()` or `rmtl()` that reads it takes the status. The other parameters keep the fit's status. Roadmap F31 owns an interval at such a node | `_inference_status.py`, `inference/results.py`, `longitudinal/estimator.py`, `longitudinal/sequential.py` |
| 3: study B's page argued that the n-trend rules out a fold-local update, and the probe was not in the repository | the page now cites the code (one pooled fluctuation for each node). `tests/diagnostics/x13_crossfit_three_arm/` reproduces the quoted reading on the probe's seeds, and a test rebuilds it from the committed rows | method-evidence page, `tests/diagnostics/` |
| 4: the `X13-finite-sample` closure read close to "add replications until it passes" | the owner closes only on a cell re-declared with its size and replication count chosen before its run by a stated sizing rule | `docs/roadmap.md` |
| 5: the learner fix needed its structural argument | the `QuasiBinomialGLM` docstring states it: no committed run reached the raising branch, and no study puts the learner in a `SuperLearner` library or a bootstrap refit | `tests/studies/fractional_glm.py` |
| 6: in-fold constant reads left no record, and the e2e test asserted nothing about them | `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD` records each such node with its folds. The e2e rare-cause test asserts it, and a mutation control removes the reading | `validation/longitudinal.py`, `tests/e2e/test_ltmle.py` |

Finding 1, the pinned root set, was fixed by #271.

## Evidence

- Witness: `test_a_constant_node_parameter_reports_no_interval` checks the status of the four
  flagged parameters, the refused `ci`, the band, `rmst()`, a derived contrast, `summary()` and
  `curve()`. Mutation: `test_removing_the_stamp_reports_a_zero_width_interval` removes the status
  and sees the interval [0, 0] return.
- Fold-level witness and mutation: `test_a_rare_cause_fits_at_one_fold_and_at_two` and
  `test_removing_the_in_fold_reading_leaves_no_omission`.
- No registered study moves, so none regenerates:
  - no committed `replicates.csv.gz` or `property-replicates.csv.gz` of any study has a zero
    standard error;
  - a scan of every primary replication of the three X13 studies found no constant-node parameter;
  - a data-level scan of all 46,400 property draws of those studies found no node without an event
    in an arm's risk set. Its positive control flags the event-free test law;
  - before X13, the code refused a constant classification node, and a bounded fluctuation cannot
    carry a pseudo-outcome of exactly 0 or 1, so no older study could reach the status.
- The three-arm diagnostic reproduces 1.0003, 1.082, 1.055 and 1.0085.
- `pytest -n 2` over the longitudinal, status, inference, point-survival, time-to-event and e2e
  survival modules: 1964 passed. One mutation test that builds the fold outputs by hand needed the
  new tuple field, and it passes. Evidence, ledger, prose, documentation and contract tests:
  passed. `ruff`, `mypy`, `nox -s docs` and the prose ledger are clean. Line endings are LF.

## Remediation of the review of this pull request

| # | finding | fix | witness |
| --- | --- | --- | --- |
| 1 | `CausalStudy.estimate` raised when a narrowed family held a constant-node parameter | `_narrow_bands` builds the band over the retained estimates that supply inference, as `LTMLE._bands` does, and none below two | `tests/e2e/test_point_survival.py`: `RegimeMean` and `RegimeContrast` on an event-free `TimeToEvent` law return, with the flagged statuses and the band keys. The mutation that removes the filter raises |
| 2 | `incidence_total()` published `std_err` 0 | each total takes `inference_status` over the incidences it sums. A flagged total has NaN under `std_err`, its spread under `plugin_std_err`, and an `inference` column | `test_a_total_of_constant_node_incidences_reports_no_standard_error`, and its mutation (no per-row status) restores the zero |
| 3 | the architecture invariants and three docstrings said one fit has one status | `docs/architecture-invariants.md` names the parameter-status layer, where it is stamped, the one fitted quantity it reads, how `inference_status` and `reported_status` combine it, and the per-estimate reader rule. The "Reconsider when" clause names F31 and a second parameter status. The `inference_status` docstring, the `summary()` comment and the tipping comment in `assessment.py` are corrected. `CONSTANT_NODE_STATUS` names the status once, and the warning reads its reason from `NON_INFERENTIAL` | the registry and status tests |
| 4 | `assess()` was silent on a mixed fit | the nuisance item adds the record's note with the count of flagged parameters | `test_the_assessment_names_the_constant_node_parameters` |
| 5 | no witness had the flagged arm as the reference | `reference="control"` case | `test_a_flagged_reference_arm_flags_every_contrast_against_it`, and the mutation that drops `base` leaves the contrast inferential |
| 6 | the fold-level witness accepted over-reporting | the e2e test pins the exact reads, keyed by regimen, cause, horizon, node and folds, against a recount from the fold assignment and the cause indicators | the reviewer's every-fold mutation now fails |
| 7 | two wording errors | the status row says "at a grid node with no event among the regimen's followers at risk", and the band leaves the parameter out | prose check |
| 8 | the study A fresh-draw replication was missing | `tests/diagnostics/x13_weighted_calibration/` refits the cell on the review's 1,000 seeds: SE ratio 1.022, empirical efficiency 0.979, reported efficiency 1.000, coverage 0.957. The page and the owner row cite it. The pre-run declaration docstring is left as it is | `test_the_weighted_diagnostic_reproduces_the_quoted_reading` |
| 9 | the in-fold omission text was truncated | "a training fold holds the same 0 or 1 target, its regression is that value" | |
| 10 | `curve()` dropped the plug-in spread of a flagged row | on a mixed fit `curve()` adds the plug-in columns, with the same numbers as `to_frame()` | the witness compares them |
| 11 | the warning listed every name | the first 10 names, a count of the rest, and a pointer to `constant_node_parameters()` | `test_the_warning_caps_the_names_it_lists` |

After the remediation, `pytest -n 2` over the longitudinal, status, inference, study, assessment, capability, serialization, contract, documentation, method-evidence and ledger modules and the two e2e survival files gave 8768 passed and 270 skipped. `ruff`, `mypy`, `nox -s docs` and the prose ledger are clean, and every file is LF.

The optional sizing rule in `method-benchmarking.md` is not added. The owner row states the rule
for its own closure, and a general rule belongs with the method-benchmarking owner.

## Remediation of the re-check

| item | fix |
| --- | --- |
| R1 | `inference.md` states one fit status plus parameter statuses, and its mixing table says a contrast, `ratio()`, `rmst()` or `rmtl()` of an inferential and a flagged estimate takes `constant_node_plugin`, while two fit statuses raise. The estimator docstrings (`estimates`, `incidence_total()`, `curve()`, `_inference_status`) and the `reported_status` Raises entry match. `architecture-invariants.md` now says `median_estimates` raises on any mix |
| R2 | the "A node with no event" table lists the capped warning, the plug-in columns of `curve()` and `to_frame()`, `incidence_total()`, the `assess()` note and the `CausalStudy` band |

## Audit of every status reader and estimate combiner

| surface | reads | per-parameter status |
| --- | --- | --- |
| `LongitudinalResult.inference_status` | `reported_status` | the fit status; documented as such |
| `summary()` | the fit status for the columns, then each estimate | flagged rows starred, "not reported" |
| `curve()` | the fit status, then each estimate | `inference` and plug-in columns on a mixed fit |
| `to_frame()` | each estimate's `to_dict()` | union of columns, status on every row |
| `incidence_total()` | `inference_status` over each sum | fixed here (finding 2) |
| `contrast()`, `ratio()`, `rmst()`, `rmtl()` | `inference_status` over the inputs | inherits the status |
| `covariance()` | the curves only | a plug-in covariance, as on any diagnostic fit; no status claim |
| `LTMLE._bands` | each estimate | flagged parameters left out |
| `CausalStudy` `_narrow_bands` | each retained estimate | fixed here (finding 1) |
| `CausalStudy` `_narrow_bootstrap` | per-parameter draws | unaffected |
| bootstrap columns and `bootstrap_line` | each estimate's status | diagnostic names on flagged rows |
| `assess()` nuisance item | the fit status, then each estimate | fixed here (finding 4) |
| `tipping_gamma(use_ci=True)` capability | `precedent_status` over every estimate | a flagged parameter makes the row unavailable |
| `truncation_curve()` | point estimates only | unaffected |
| `msm=` | refuses a constant cell before `_msm_estimates` | unaffected |
| serialization (`save`, `load`, `dumps`) | pickles the estimates | statuses kept |
| `validation/nuisance.py`, `validation/score.py`, `variable_importance`, `estimators/base.py` | `TMLEResult.inference_status` | point-treatment only; no parameter status reaches them |
| `simulation.py`, `refute.py` | each record's status | per estimate already |
| plotting | none in the package | not applicable |

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (not run locally, the machine is shared; CI runs it)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (no study regenerated; the diagnostic files are LF)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
