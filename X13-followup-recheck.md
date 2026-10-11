# Recheck of the PR #274 remediation

Reviewer: opus (high effort), 2026-10-08. Scope: `agent/beta-x13-followup` at `a2ef161b`. The
remediation is commit `71266cef` on top of the reviewed head `60b61dc0`. `a2ef161b` merges
`origin/main` `934fe866` (#275), and `git show --remerge-diff` shows no conflict resolution. The
worktree `cleverly-tmle-beta-x13` used its own `.venv`, and `cleverly.__file__` was under that
worktree. Nothing in the repository was edited, committed or pushed. Every run was single
process or `-n 2`.

Probes in this folder:

| file | what it does | log |
| --- | --- | --- |
| `_x13rc_probe.py` | the review's reproducers: `CausalStudy` `RegimeMean`/`RegimeContrast` on the event-free `TimeToEvent` law (both references, and a control-only family), `incidence_total()` on the competing-risk event-free law, in sample and at 12 clusters, plus `curve()`, `assess()` and the warning | `_x13rc_probe.log` |
| `_x13rc_mutation.py` | monkeypatch mutations against the new witnesses | `_x13rc_mutation.log` |

## Verdict summary

| # | prior finding | status |
| --- | --- | --- |
| 1 | `CausalStudy.estimate` raised | **fixed**, reproducer returns |
| 2 | `incidence_total()` SE 0 | **fixed**, reproducer shows NaN and `plugin_std_err` |
| 3 | stale "one status per fit" rule | **partly fixed**: the architecture invariants and the three named docstrings are right. The public contract in `inference.md` and four more docstrings still state the old rule (R1 below) |
| 4 | `assess()` silent | fixed |
| 5 | no flagged-reference witness | fixed, and the M2 mutation now fails |
| 6 | fold witness accepted over-reporting | fixed, and the every-fold mutation now fails |
| 7 | two wording errors | fixed |
| 8 | study A replication missing | fixed (`tests/diagnostics/x13_weighted_calibration/`) |
| 9 | truncated omission text | fixed |
| 10 | `curve()` dropped plug-in spread | fixed |
| 11 | warning listed every name | fixed in code. `longitudinal-tmle.md` still says it "names every such parameter" (R2) |

## 1. Finding 1: the CausalStudy band

`_narrow_bands` (`src/cleverly/study.py:1589-1604`) now filters the retained estimates on
`supplies_inference`. It returns the engine band when that family equals the engine band's key
set, and `None` below two. On the event-free law (`_x13rc_probe.log`):

| call | flagged | band keys | flagged in band |
| --- | --- | --- | --- |
| `RegimeContrast`, reference `control` | `ate[treated vs control @ t=1,2]` | t=3, t=4 | none |
| `RegimeContrast`, reference `treated` | `ate[control vs treated @ t=1,2]` | t=3, t=4 | none |
| `RegimeMean`, both arms | `risk[control @ t=1,2]` | the other 6 | none |
| `RegimeMean`, control only | `risk[control @ t=1,2]` | t=3, t=4 | none |

Each `summary()` prints 4 "not reported" cells. The new equality test (`set(family) ==
set(bands.bands)`) replaces `len(retained) == len(result.estimates)`. On a point-treatment fit
`TMLE.fit` builds the band over every estimate, so the two tests agree there.

## 2. Finding 2: `incidence_total()`

Each total now takes `inference_status(self.estimates, names)`. On the competing-risk law,
`control @ t=1` and `t=2` read `constant_node_plugin`, `std_err` NaN and `plugin_std_err` 0.0.
The other six rows keep `influence_curve`, a positive `std_err` and NaN plug-in. At 12 clusters
the fit status `few_cluster_plugin` wins and the table has one `plugin_std_err` column, as before.

## 3. Status-reader audit

I grepped `src/` for `.inference_status`, `reported_status(`, `inference_status(`,
`supplies_inference`, `.inference`, and every `inference=` constructor. Every consumer below was
read. The PR's audit table is correct in every row I checked.

| surface | reads | verdict |
| --- | --- | --- |
| `LongitudinalResult.summary`, `curve`, `to_frame`, `incidence_total` | fit status for columns, then each estimate | correct |
| `contrast`, `ratio`, `rmst`, `rmtl`, `linear_functional`, `ratio_contrast` | `inference_status` over inputs | correct, inherits |
| `covariance()` | curves only | no status claim, documented as plug-in on a diagnostic fit |
| `LTMLE._bands`, `study._narrow_bands` | each estimate | correct |
| `assessment._nuisance_item` | fit status, then each estimate | correct |
| `assessment` tipping capability | `precedent_status` over every estimate | conservative. Longitudinal tipping is refused first anyway ("no longitudinal missingness-tilt adapter") |
| `sensitivity/evalue.py:426`, `omitted_variable.py`, `missingness.py:377,586` | the chosen estimate's `.inference` | per estimate. Longitudinal sensitivity is refused anyway |
| `validation/simulation.py` | each record's `.inference` | per estimate |
| `validation/nuisance.py:942`, `validation/score.py:737`, `variable_importance.py:109`, `estimators/base.py` | `TMLEResult.inference_status` | point-treatment only; no parameter status reaches them |
| `median_estimates` (`influence.py:1194`) | its own set comparison | raises on any mix; `LTMLE` never calls it |
| `msm=` | refuses a constant cell before `_msm_estimates` | unaffected |
| serialization | pickles estimates | unaffected |
| plotting | none in the package | n/a |

No consumer still reads only the fit-level status where a parameter status can reach it.

## 4. Architecture invariants

`docs/architecture-invariants.md:117-177` is accurate on these points. It names
`PARAMETER_STATUSES`, the stamp in `_estimates` (fit and `_refit_bound`), and the one fitted
input `constant_nodes(fit)`. It gives the level and contrast rule, the band and
`incidence_total()` rows, and the `reported_status` fallback. It also states the per-estimate
reader rule and the new "Reconsider when" conditions. I checked each against
`results.py:103-159`, `estimator.py:2449,2471,2477-2489`, `estimator.py:3655-3680` and
`sequential.py:1655-1681`.

One inaccuracy: the table row "`smooth_contrast` and `median_estimates` | the status of their
inputs, through `inference_status` ..." is wrong for `median_estimates`. It does not call
`inference_status`, and it raises `ValueError` on any mix of statuses (`influence.py:1194-1200`).
No parameter status reaches it today, because `LTMLE` has no repeats.

## R1 (blocking, documentation only). The public contract still states the old rule

The invariants file sends the reader to
[Inference status](technical-reference/inference.md#inference-status) for "the public
contract". That page was not swept:

| location | text | now |
| --- | --- | --- |
| `docs/technical-reference/inference.md:104-106` | "A fit has one status. ... It reads no fitted quantity." | a fit holds a fit status and parameter statuses, and `constant_node_plugin` reads `constant_nodes(fit)` |
| `inference.md:159-160` | "Two selections that mix the statuses raise `ValueError`. No fit produces either input, because the estimator stamps one status on every estimate it reports." | `LTMLE` produces a mixed input. A `contrast()` of an inferential and a flagged estimate does not raise; it takes `constant_node_plugin` |
| `inference.md:164` (table row) | `contrast()` / `smooth_contrast` raise on "estimates that declare different statuses" | only on two different fit statuses |

Four docstrings in `src/cleverly/longitudinal/estimator.py` also still state the old rule:

| line | text |
| --- | --- |
| 821-822 | `estimates`: "Each declares the fit's one inference status" |
| 1612-1615 | `incidence_total()`: describes only the fit-level column rename, not the per-row `inference` and `plugin_std_err` columns |
| 1766-1772 | `curve()`: "`inference` ... on a fit whose status supplies no inference only"; the mixed-fit plug-in columns are not listed |
| 2325 | `_inference_status`: "The one inference status of every estimate a longitudinal fit reports" |

The `reported_status` "Raises" entry (`results.py:150-152`, "When the estimates declare
different statuses") is also loose: a fit status beside a parameter status does not raise.

This is the residue of prior finding 3. The code is correct, and the fix is one documentation
commit. It moves no study. Run `python -m tests.prose`, then `--update`, after the
`inference.md` edit.

## R2 (minor). `longitudinal-tmle.md` "A node with no event" lags the remediation

The section's output table was not touched by `71266cef`:

- "the fit | one `DataWarning` that names every such parameter". It now names the first 10, a
  count, and `constant_node_parameters()`.
- "`curve()` and `to_frame()` | the status ... and no interval". `curve()` now also carries the
  plug-in columns on a mixed fit.
- No row for `incidence_total()`, the `assess()` note, or the `CausalStudy` band.

Fix it in the same commit as R1.

## 5. New tests and mutation controls

Spot-checks, all by monkeypatch (`_x13rc_mutation.log`):

| witness | mutation | result |
| --- | --- | --- |
| `test_the_study_path_reports_constant_node_parameters[mean]`, `[contrast]` | `_narrow_bands` body with the `supplies_inference` filter removed | fails, `CapabilityError` |
| same | the pre-remediation `_narrow_bands` | fails, `CapabilityError` |
| `test_a_total_of_constant_node_incidences_reports_no_standard_error` | per-row status replaced by `influence_curve` | fails |
| `test_a_flagged_reference_arm_flags_every_contrast_against_it` | M2, `_parameter_status` drops `base` | fails (M2 survived the prior review) |
| `TestCompetingRisks::test_a_rare_cause_fits_at_one_fold_and_at_two` | the reviewer's every-fold `StitchedInitial` | fails (survived the prior review) |

Every baseline passes. The PR's own mutation tests are sound. `test_the_narrowed_band_without_the_filter_raises`
replaces the whole function, not just the filter, but my source-equivalent mutation gives the
same failure. The fold witness now pins `(regimen, cause, horizon, time, folds)` against an
independent recount, as the review asked.

Targeted run at `-n 2`: `test_event_free_node`, `e2e/test_point_survival`,
`e2e/test_ltmle.py::TestCompetingRisks`, `test_inference_status_registry`, both point-survival
method-study tests, `test_study_protocol`, `e2e/test_multi_arm`, `e2e/test_causal_workflow`:
**158 passed**. The new diagnostic files and the edited sources are LF at `a2ef161b`.

## 6. CI

`gh pr checks 274`, run 37757320488 on `a2ef161b`: `docs`, `lint`, `typecheck`, `package` and
both `minimal-install` jobs pass. `tests (3.11)`, `(3.12)` and `(3.13)` were still
**in progress** at the time of writing. The PR reports MERGEABLE.

## Verdict

**Do not merge yet.** The code remediation is complete and correct. Findings 1 and 2 are fixed,
and both reproducers now return. The status-reader audit finds no remaining consumer that reads
only the fit status. Every mutation I tried is caught. Two items remain:

1. R1: correct the public contract in `inference.md` (lines 104-106, 159-160 and the `contrast()`
   row) and the four stale docstrings. Also fix the `median_estimates` row in the invariants.
   This is the unfinished part of prior finding 3. It is documentation only and moves no study.
2. The three `tests` CI jobs must finish green.

After one documentation commit for R1 and R2 and a green CI, merge without another full review.
