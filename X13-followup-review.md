# Review of PR #274 (X13 post-run follow-up)

Reviewer: opus (high effort), 2026-10-08. Scope: `agent/beta-x13-followup` at `60b61dc0`
against `origin/main` `572501b8` (merge base equals `origin/main`). The worktree
`cleverly-tmle-beta-x13` used its own `.venv`, and `cleverly.__file__` was under that
worktree. Nothing in the repository was edited, committed or pushed. Every probe ran single
process or at `-n 2`/`n_jobs=2`.

Probes in this folder:

| file | what it does | log |
| --- | --- | --- |
| `_x13fr_review_probe.py`, `_x13fr_review_probe2.py` | downstream consumers on the event-free test law: `to_frame`, `curve`, save/load, ratio, rmst/rmtl, `CausalStudy`, `incidence_total`, bootstrap, cross-fit, few clusters, `assess()`, an end-of-study all-zero arm | `_x13fr_review_probe.log`, `_x13fr_review_probe2.log` |
| `_x13fr_main_probe.py` | the same `CausalStudy` calls on `origin/main` sources (`git archive` into `_x13fr_main/`) | inline in this review |
| `_x13fr_mutation_probe.py` | six monkeypatch mutations against the constant-node witness | `_x13fr_mutation_probe.log` |
| `_x13fr_fold_mutation.py` | an over-flagging mutation against the fold-level e2e witness | inline in this review |
| `_x13fr_diag_spot.py` | re-fits three committed rows of the three-arm diagnostic and rebuilds `reading.csv` | inline in this review |
| `_x13fr_zero_se.py` | zero standard errors in every committed `replicates.csv.gz` and `property-replicates.csv.gz` | inline in this review |
| `_x13f_prop_scan.py` (the PR's own scan, rerun) | constant nodes in the 46,400 property draws of studies A, B and C | `_x13fr_prop_scan_rerun.log` |

## Verdict

**Merge after remediation.** Findings 1 to 3 block the merge. Finding 1 is a regression:
`CausalStudy.estimate` now raises `CapabilityError` on the exact case this PR targets, where
`origin/main` returns a result. The propagation core is correct where the PR wired it: the
contrast, ratio, rmst/rmtl, band, `summary`, `curve`, `to_frame`, save/load and precedence. The
"no study moves" claim holds, and I reproduced every part of its evidence. The defects come from
one root cause. The PR changed the rule "one fit has one status" and did not sweep the consumers
that branch on the fit-level status (finding 3). No study regenerates under any remediation
below.

| # | severity | title |
| --- | --- | --- |
| 1 | blocker | `CausalStudy.estimate` with a longitudinal or `TimeToEvent` design raises when a narrowed family holds a constant-node parameter |
| 2 | major | `incidence_total()` publishes `std_err` 0 for sums that read constant-node incidences |
| 3 | major | `docs/architecture-invariants.md` is not updated, and four of its statements are now false; stale "one status per fit" docstrings remain |
| 4 | minor | `assess()` does not mention constant-node parameters |
| 5 | minor | No witness has the flagged arm as the reference; dropping `base` from `_parameter_status` survives |
| 6 | minor | The fold-level witness asserts only non-emptiness; over-flagging every fold survives |
| 7 | minor | Doc trigger is wrong ("at or after a grid node with no event"), and two rows say a band "takes" the status |
| 8 | minor | Finding 4 of the post-run review is only partly remediated |
| 9 | nit | `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD` text is truncated |
| 10 | nit | `curve()` drops the plug-in spread of a flagged row; `to_frame()` keeps it |
| 11 | nit | The warning lists every flagged name and hard-codes status text |
| 12 | info | CI |
| 13 | info | Items checked and found correct |

---

## 1. Blocker: `CausalStudy.estimate` raises on a constant-node parameter

**Where.** `src/cleverly/study.py:1568-1597` (`_narrow_bands`), called from
`_estimate_longitudinal` at `study.py:3363`. `RegimeMean` and `RegimeContrast` both narrow the
engine's estimates by prefix (`study.py:3349-3357`).

**Evidence.** `LTMLE._bands` now builds the engine band over the unflagged parameters only
(`estimator.py:3360-3366`), so `raw.simultaneous` is not `None`. The study layer then
recomputes the band over the narrowed family, which still holds the flagged parameters.
`simultaneous_bands` refuses each non-inferential estimate (`multiplier.py:467-468`), so the
whole `estimate()` call raises. On the event-free test law of `tests/unit/test_event_free_node.py`
(n = 600, `TimeToEvent(... grid=[1, 2, 3, 4])`, `cross_fit=False`, explicit learners):

```
CausalStudy TimeToEvent RegimeContrast
RAISED CapabilityError simultaneous_bands() is not defined here. A longitudinal parameter reports no confidence interval, ...
CausalStudy TimeToEvent RegimeMean
RAISED CapabilityError simultaneous_bands() is not defined here. ...
```

On `origin/main` the same two calls return results (`_x13fr_main_probe.py`). For example, the
`RegimeMean` band holds `risk_regimen[control @ t=1]  (0.0, 0.0)`. So the PR turns a reporting
gap into a hard failure on the beginner-facing study path. The post-run review called this path
common: "the default `TimeToEvent` grid makes such rows common". No test fits `CausalStudy` on a
law with an event-free node, so the suite and CI cannot see it.

**Remediation.** In `_narrow_bands`, drop the estimates that do not supply inference before
recomputing, and return `None` below two, as `LTMLE._bands` does. Also handle the case where
`len(retained) == len(result.estimates)` but the engine band was built over a subset. That branch
is already correct, because it returns the engine band unchanged. Add an e2e test in
`tests/e2e/test_point_survival.py` that fits `CausalStudy` with `TimeToEvent` on an event-free law
for both `RegimeMean` and `RegimeContrast`. It must assert that the call returns, the flagged
statuses and the band keys. A mutation that removes the filter must make it raise.

## 2. Major: `incidence_total()` reports a standard error of zero

**Where.** `src/cleverly/longitudinal/estimator.py:1586-1650`.

**Evidence.** The method sums the cause incidences and their curves. It names its spread column
from the fit-level status (`spread_name("std_err", self.inference_status)`, line 1623), which is
`"influence_curve"` on a mixed fit. It never asks whether a summed incidence is flagged. On a
competing-risk version of the test law, where arm 0 has no event of either cause at nodes 1 and 2,
eight `cif_regimen`/`ate_regimen` parameters take `constant_node_plugin`. `incidence_total()`
still prints:

```
   regimen  time     total   std_err  excess
4  control   1.0  0.000000  0.000000     0.0
5  control   2.0  0.000000  0.000000     0.0
```

That is the zero standard error under an inferential name that post-run finding 2 set out to
remove, on a sibling surface. The total is a linear functional of flagged parameters, so the
rule the PR applies to `rmst()` and `rmtl()` applies here too.

**Remediation.** Take each row's status from
`inference_status(self.estimates, names)`. Write NaN under `std_err` for a flagged row and add
an `inference` column, as `curve()` does, or use the diagnostic column name for that row. Add a
row to the witness test, and a mutation that drops the per-row status.

## 3. Major: the architecture invariants are now false and were not updated

**Where.** `docs/architecture-invariants.md:117-153`, which the PR does not touch.
Also `src/cleverly/longitudinal/estimator.py:970-979` (the `inference_status` docstring: "One
status per fit ... refuses a mix"), `estimator.py:1966-1967` ("One fit's estimates carry one
status ... so the table is never half refused") and `src/cleverly/assessment.py:4023-4024` ("one
fit's estimates carry one inference status").

**Evidence.** The file states these rules, and each one now fails:

| stated rule | now |
| --- | --- |
| "The longitudinal estimator decides its status in `_inference_status(data, folds)` ... it reads nothing fitted" | `_parameter_status` reads `constant_nodes(fit)`, a fitted quantity |
| "One fit has one status" | a fit holds `influence_curve` and `constant_node_plugin` side by side |
| "`smooth_contrast` and `median_estimates` ... Each raises `ValueError` on a mix" | a mix with a parameter status no longer raises |
| "A reader of `std_error`, `ci`, or `pvalue` must branch on `supplies_inference`, or on the `inference_status` of the result" | branching on `result.inference_status` is no longer safe. Findings 1, 2 and 4 are readers that do so |

The section also says "*Reconsider when* ... an estimator's status depends on a fitted
quantity". This PR meets that condition. CLAUDE.md routes cross-module constraints to this file.
The `_inference_status.py` module docstring also says "A consumer reads the table and never
branches on a status name". Yet `_warn_constant_nodes` and `constant_node_parameters` compare
with `"constant_node_plugin"` by name (`estimator.py:2457-2493`).

**Remediation.** Rewrite the section. Name the parameter-status layer (`PARAMETER_STATUSES`),
where it is stamped (`_estimates`, both in the fit and in `_refit_bound`), what it reads, and how
`inference_status` and `reported_status` combine it. State the reader rule per estimate:
`estimate.supplies_inference`, never the fit-level status alone. Then sweep every reader of
`.inference_status` on a `LongitudinalResult`, at `assessment.py:2962` and
`estimator.py:1623, 1784, 1968`, and correct the three stale docstrings and comments.

## 4. Minor: `assess()` is silent about constant-node parameters

**Where.** `src/cleverly/assessment.py:2959-2964`.

**Evidence.** The nuisance-model note reads `_result.inference_status`. On a mixed fit that is
`"influence_curve"`, so the record's `assessment_note` ("the reported curve is a constant-node
diagnostic ...") is reached only when every estimate is flagged. `result.assess()` on the witness
law prints "21 longitudinal nuisance loss value(s) are available; 7 role omission(s) are
recorded" and nothing about the four flagged parameters.

**Remediation.** When any estimate carries a parameter status, add the record's note with the
count of flagged parameters. Add a test.

## 5. Minor: no witness for a flagged reference arm

**Where.** `tests/unit/test_event_free_node.py:165-227`; `estimator.py:2437`
(`_parameter_status(inference, fit, base)`).

**Evidence.** In the witness, the flagged arm `control` is never the reference, so every
flagged contrast reaches the status through `fit` and not through `base`. Results of
`_x13fr_mutation_probe.py`:

| mutation | witness |
| --- | --- |
| M1 no parameter status | fails |
| **M2 contrast reads only its own arm (drops `base`)** | **passes; the mutation survives** |
| M3 contrast reads only `base` | fails |
| M4 no warning | fails |
| M5 derived estimates do not inherit | fails |
| M6 band not filtered | fails |

Under M2, a contrast against a flagged reference arm would report an interval that carries only
the other arm's variance. That is the anticonservative case of post-run finding 2. CLAUDE.md asks
for a witness where a component can vanish.

**Remediation.** Add a case with `reference="control"`, and assert that
`ate_regimen[treated vs control @ t=1]` and the same contrast at `t=2` take the status.

## 6. Minor: the fold-level witness accepts over-reporting

**Where.** `tests/e2e/test_ltmle.py:1754-1782`.

**Evidence.** The unmutated reads are `[('death', 1, (2,)), ('death', 1, (2,)), ('death', 2, (2,))]`.
`_x13fr_fold_mutation.py` replaces `StitchedInitial` so that every node of every fit records
folds `(1, 2)`. The test still passes, with 6 reads. The witness checks that the record exists
but not that it is right. The mutation control removes `constant_target` altogether, which also
removes the sample-wide reading. It shows that the record depends on the reading, and no more.
The duplicate tuples also show that `(cause, time, folds)` drops the regimen and horizon that
tell the rows apart.

**Remediation.** Pin the exact set, keyed by `(regimen, cause, horizon, time, folds)`, or
recount it independently from the fold assignment and the cause indicators.

## 7. Minor: two documentation errors

**Where.** `docs/technical-reference/inference.md:93` (new status row) and `docs/roadmap.md:191`
(F31 table row).

**Evidence.**

- inference.md says "such as a horizon **at or after** a grid node with no event among the
  regimen's followers". That is false for "after". A node reads a constant only when its own event
  indicator is constant and the regression carried from the next node is constant too. So the run
  of constant nodes always ends at the horizon. The probe confirms it: `risk_regimen[control @ t=3]`
  and `@ t=4` follow the event-free nodes 1 and 2, and they keep `influence_curve`. A correct
  example is "a horizon at a grid node with no event among the regimen's followers at risk".
- Both rows say every "contrast, restricted mean **and band** that reads it" takes the status. A
  band does not take a status; the fit leaves the parameter out of it. The status reason in
  `_inference_status.py` states this correctly.

**Remediation.** Reword both rows. Run `python -m tests.prose`, then `--update`.

## 8. Minor: post-run finding 4 is only partly remediated

**Where.** `docs/roadmap.md:347`; `docs/technical-reference/method-evidence/point-treatment-survival.md:178-185`;
`tests/studies/canonical_point_survival.py:60`.

**Evidence.** The closure is reworded correctly. The review also asked for the study A fresh-draw
replication (1,000 draws: SE ratio 1.0216, coverage 0.957; pooled with the run, an empirical ratio
of about 0.976, z about -1.7). It asked for that replication to be committed as a diagnostic and
cited from the page and the owner row, as `mtp-point-calibration` does. That is not in the PR,
and the PR body does not say it was declined. The A module docstring, which is the pre-run
declaration, still says the owner "closes when a re-declared cell passes". The roadmap row now
says more than that. The optional sizing rule in `method-benchmarking.md` is not added.

**Remediation.** Either commit the study A replication as
`tests/diagnostics/x13_weighted_calibration/` and cite it, or record in the PR body why it is
deferred. Leave the declaration docstring as it is, because it is the pre-run record. The roadmap
row is the owner's closure. Adding the sizing rule to `method-benchmarking.md` (pass probability
of at least 0.90 under exact calibration) remains optional.

## 9. Nit: the fold-level omission text is truncated

`src/cleverly/validation/longitudinal.py:80-82`:
`"a training fold held one 0 or 1 target, its regression is that"`. The string is a persisted
omission code. It splices two clauses with a comma and ends at "that". The sibling reads "...
regression is that value". Fix it now, while no saved artifact holds it.

## 10. Nit: `curve()` and `to_frame()` treat a flagged row differently

`estimator.py:1842-1845` writes NaN for a flagged row's spread in `curve()`. `to_frame()` keeps
the same numbers under `plugin_std_err` and `plugin_interval_*`, and a fully diagnostic fit's
`curve()` keeps them under the diagnostic names. So `curve()` discards a diagnostic that every
other surface publishes. Consider the plug-in columns in `curve()` for a mixed fit.

## 11. Nit: the warning

`_warn_constant_nodes` (`estimator.py:2457-2474`) names every flagged parameter. On a default
day-level `TimeToEvent` grid that can be thousands of names. Give a count and the first few
names, and point to `constant_node_parameters()`. The message also writes the status
explanation itself rather than reading it from `NON_INFERENTIAL` (see finding 3).

## 12. Info: CI

Run 37739719971 on head `60b61dc0`: every job passed. That covers `lint`, `typecheck`, `docs`,
`package`, both `minimal-install` jobs and `tests (3.11)`, `(3.12)` and `(3.13)`. The full fast suite
is green on every Python, and `gh pr view` reports MERGEABLE. A green suite does not clear
finding 1, because no test fits `CausalStudy` on a law with an event-free node.

## 13. Info: checked and found correct

- **Propagation core.** `contrast()`, `ratio()` (survival view), `rmst()`, `rmtl()` and
  `with_derived_bootstrap` inherit the status, and the bootstrap line prints the constant-node
  note. The band excludes flagged parameters. `summary()` stars the plug-in spread and prints
  "not reported" for 8 cells. `to_frame()` holds the union of columns, with the status on every
  row and `p_value` NaN for flagged rows. `curve()` in both views is correct. A frame of an
  ordinary fit is unchanged, because neither new branch runs.
- **Precedence.** `constant_node_plugin` sits last in `NON_INFERENTIAL`, and the registry test
  pins it. A 12-cluster fit on the test law gives `few_cluster_plugin` everywhere, so the fit status
  wins. `inference_status` still refuses two different fit statuses. `reported_status` falls back
  to the parameter status only when every estimate holds one.
- **Replay.** `_refit_bound` stamps through the same `_estimates`, so `_fitted_replay_matches`
  holds.
- **Serialization.** `save()` and `cleverly.load()` keep the four statuses, and `summary()` after
  the load prints the same 8 "not reported" cells. The serializer is pickle-based and holds no
  allow-list of statuses.
- **MSM.** `msm=` refuses a constant cell in the shared backward pass (`msm.py:662-684`), so
  `_msm_estimates` never meets one.
- **Trigger.** `constant_nodes` reads the same target and mask as the nuisance omission. Under
  cross-fitting a sample-wide constant of the stitched untargeted target matches the pooled
  fluctuation's skip. An all-zero arm on an end-of-study binary fit is flagged in sample (`ey_regimen[always]`
  and its contrast). That flag is right, because the final node's curve term is zero while the
  true mean can be positive. A constant inside one training fold gives only
  `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD`, with no status (the e2e cross-fitted rare-cause fit).
- **No study moves.**
  - The constant reading entered at `98cf2535`. Of the manifests changed since then, only studies
    A, B and C ran on descendants of that commit. The `lmtp_shift`, `longitudinal_mtp` and
    `policy_point_mtp` runs (`c094fffd`, `491e20ed`, `7fb6aa17`, `603ccf69`) do not contain it.
  - Before `98cf2535`, `preflight_terminal_outcomes` and `_check_outcome_varies` refused a
    constant classification target for every regimen, cause, horizon and outer training fold
    (the diff of `98cf2535`). So no earlier binomial run could hold a constant node.
  - My rescan of all 122 committed replicate artifacts found 0 zero standard errors among
    5,547,220 values. That covers a constant end-of-study regression target, which would give a
    zero curve.
  - The PR's primary scans of A, B and C have logs with 0 flagged parameters. My rerun of the
    property scan reads 27,200 + 16,000 + 3,200 = 46,400 payloads, 0 with a constant node and 0
    unchecked. Its detector flags the event-free law arm by arm (positive control), and the
    pooled check suits study C, whose policies regress over every unit at risk.
  - No study harness reads nuisance omissions, so the fold-level record moves nothing.
  - Gap: the PR quotes the property-scan result but no log of it was kept. My rerun log is
    `_x13fr_prop_scan_rerun.log`.
- **Three-arm diagnostic.** Its seeds and designs equal the original `_x13_b_probe.py`.
  `rows.csv.gz` has 240 rows (60/60/60/40/20). Re-fits of design 0 replicate 0, design 1
  replicate 0 and design 2 replicate 7 equal the committed `estimate` and `std_error` bit for bit
  on Windows. `reading.csv` rebuilds from the rows at its printed precision. The test reads only
  committed rows with `float_precision="round_trip"`, and its digit-wise rounding is correct for
  all four quoted values. `run.py` is not a `test_*.py` file, so pytest does not collect it, and
  the layout matches `mtp_point_halve_excursion`. All files are LF, and `rows.csv.gz` is binary.
- **Study B page.** The fold-local argument is replaced by the code citation, and the remaining
  inference ("a mis-scaled curve would keep it at every size") is sound.
- **Learner docstring (finding 5).** It states the structural argument, and the earlier review
  verified both of its premises.
- **Roadmap.** F31 sits in "Future investigations" with a table row and a section. Its format
  matches F28. No `F29` reference remains anywhere in `docs/`, `src/` or `tests/`. The table puts
  F31 before F28, but the sections put it after. The table and section orders already differ
  elsewhere (F6/F17), so this needs no action.
- **Tests run.** The targeted tests (`test_event_free_node`, `test_inference_status_registry`,
  `test_point_survival_crossfit_method_study`, `test_ltmle.py::TestCompetingRisks`,
  `test_point_survival`, `test_time_to_event_input`, `test_cross_fitted_longitudinal_msm`) gave
  151 passed at `-n 2`. The documentation prose, API and links tests, the red-cell ledger and the
  estimator contract gave 2180 passed at `-n 2`. The prose ledger is fresh.
