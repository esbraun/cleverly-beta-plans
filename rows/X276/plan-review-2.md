# X276 plan review 2

**Verdict: amend then implement.** Plan rev 2, read at plans commit `077fea61`. Code read at
cleverly-tmle `8777b639`.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 1 |
| nit | 0 |

"Patched" means the hooks of plan section 4, monkeypatched from its text, with the helper and the new
refusal included.

## The six findings of review 1

| finding | status | evidence |
| --- | --- | --- |
| 1, constant node on the empty declared fit | resolved | Patched, on the review 1 case (n = 1,000, no event at visit 1): empty equals native on all three targets. Arm 1: 0.45204846, SE 0.02869480, `influence_curve`, `variance_source` `boundary_node`. The corrected fit keeps `constant_node_plugin` and no interval |
| 2, class-name readers | **not resolved correctly** | the fix for `path_method` is right. The fix for `_longitudinal_axes` opens finding 1 below |
| 3, vocabulary step | resolved | the entry is dropped, and the fallback text and two test modules are named |
| 4, docs list | resolved | both `longitudinal-tmle.md` passages are in section 8 |
| 5, false refusal text | resolved in part | the condition is true and the corrected guard keeps its text. The alternative is not always true, finding 2 below |
| 6, `rmst()` in T1 | resolved | assertion added |

## New findings

1. **major. The method helper gives an empty fit a refutation verdict that no study measured.**
   `_longitudinal_axes` (`_interpretation.py:578`) feeds `fit_configuration`, whose method axis does not
   name the survival model. The placebo row of cell `L1` has `methods={"LTMLE"}` with two nodes, five
   folds and a survival outcome (`_longitudinal_rows`, near line 1433). That cell ran `LTMLE` at the
   default `survival_model="iterated_mean"` with a treatment at each of two nodes
   (`tests/studies/refuter_calibration_longitudinal.py:512`, columns `A1` and `A2`). An empty guard runs
   the hazard algorithm on a held baseline treatment.
   - Own run, `refute(tests=("placebo",), n_replicates=20)` on a two-visit panel, n = 2,000, five folds,
     `GLM()` learners. On main the empty fit gives rung `L0`, `passed=None`, "another method
     (SurvivalDRTMLE)". With the helper it gives rung `L2`, `passed=True`.
   - Native hazard `LTMLE` already gives `L2`, `passed=True` on main. That fault exists today, and the
     helper extends it. `path_method` avoids it: its docstring says "a row of one form never covers
     another".
   - Two sentences of the plan become false: section 2, "No label is granted beyond measured evidence",
     and section 7, which says refutation does not change. Section 7 also gives a wrong reason:
     `refute` does not read `result.drift` (only the simulated-confounding replay refusal and the
     restricted means do).
   - The other rows hold. The E-value row (`:2420`) measured in-sample hazard `LTMLE` on a
     point-treatment survival law, and the path rows measured hazard fits. The band row `LJ1` needs a
     continuous treatment, which the class refuses.

   Remediation: use the helper in `path_method` only, and leave line 578 with the class name. The empty
   fit then misses the E-value row, which is the safe side; say so in section 2. Change T8 to expect
   `SurvivalDRTMLE` from `fit_configuration(...).method`, and assert that the two-visit placebo of an
   empty fit has `passed is None`. Report the native fault as a separate row. If the E-value row is
   wanted here, first add the survival model to the method axis or the scope, so that `L1` covers
   iterated-mean fits only. That changes native verdicts and is a larger scope.

2. **minor. The alternative of `EMPTY_GUARD_VARIANCE_REFUSAL` is not always a working call.** It says
   `LTMLE(survival_model='hazard')` "takes both settings". Own run of the constructors:
   - `cluster_variance="jackknife"`: accepted;
   - `replicate_variance="refit"` at the default ten folds: `CapabilityError`
     (`CROSS_FIT_REFIT_REFUSAL`); with `n_folds=1` it is accepted;
   - both settings together: `CapabilityError`, two variances for one interval.

   Remediation: "Fit LTMLE(survival_model='hazard'), which takes cluster_variance='jackknife', or
   replicate_variance='refit' with n_folds=1." Both settings together can keep the base refusal, if the
   new record applies only when exactly one is set.

## Checks of what the fixes touched

- **Status and label at a constant node: no finding.** The empty declared fit has one draw, a binary
  event, the default variance, static arms and no later covariates, so it is inside the stated reach.
  The rule gives a supplemented estimate the label its fit already has, which is `G51.declared`.
- **`_settings_refusal`, state: no finding.** The base `__init__` assigns its settings and then calls
  `_validate_settings` (`estimator.py:6940`), so both attributes are set. `"bogus"` still raises the base
  `ValueError`.
- **Reason code: no finding.** `API_REDIRECTION` needs an alternative and no roadmap id, and another
  class takes the settings.
- **Text and order: no finding.** Placed after the present checks, the record hides no refusal of
  `_settings_refusal`. The corrected guard keeps its text for both settings. The table test reads
  module-level `*_REFUSAL` records in module order, so the page row must sit where the record sits.
- **Existing tests, patched:** `test_survival_drtmle.py`, `test_scope_survival_drtmle.py`,
  `test_band_defaults.py`, `test_boundary_node_variance.py`, `test_refusal_codes.py`: 203 passed, 1
  failed. The failure is `test_boundary_node_variance.py:583`, which the plan names. The new record was
  not in the `drift` module in this run, so the table test did not check its row.
- **Contradictions elsewhere in the plan:** only the two sentences in finding 1.

## Remediation (plan rev 3)

| finding | decision | section changed |
| --- | --- | --- |
| 1 | adopted: the mapping is in `path_method` only; the native fault is row X320 | 4, 5 (T8), 7 |
| 2 | adopted | 4 |
