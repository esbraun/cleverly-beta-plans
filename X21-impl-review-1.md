# X21 implementation review 1 (stage 1)

Reviewed: branch `claude/project-thread-alognj`, commits `1e3c04c2`, `8a4ef9cb`, `ce38d1e4` on base
`01d85381`, and the merge `fbcb6d32`. Plan: `X21-plan.md` rev 3.8. Scope: the stage-1 items of the
progress log (estimator, status, method wiring, refusals, KINDS, witnesses W1-W8 and W10-W19,
mutations M1-M21). Out of scope: R fixtures (W9), the registered study, docs pages, support rows.

Reviewer runs used a scratch worktree (`/tmp/claude-0/x21/review1-scratch/wt`), detached, with
`PYTHONPATH=<wt>/src:<wt>` and the repo venv (`cleverly.__file__` checked to be under the
worktree). Every mutated file was restored and its sha256 checked.

## Verdict

**Fix then ready.** The estimator matches the plan's formulas on every path I checked. One public
path returns an interval on an estimated mechanism (B1). One mutation witness is blind on the law
it runs on (M1). The fast suite has not been run on the final tree (M2).

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 2 |
| minor | 4 |
| nit | 2 |

## Findings

### B1 (blocker). `AdaptiveIPTW.retarget` returns a Wald interval on an estimated mechanism

`_closed_form_only` (`src/cleverly/estimators/iptw.py:876-884`) reads `self.estimands`, the
constructor's list, and `_retarget_detailed` stamps every estimate with
`self._inference_status(data)` (`iptw.py:1318`), which never sees the `estimands` it is building.
An estimator constructed for the complete-data `["ey_obs"]` closed form therefore stamps
`influence_curve` on any target that the public `retarget` asks it for.

Probe (`/tmp/claude-0/x21/review1-scratch/probe_retarget.py`, estimated logistic `g`, complete data):

```
fit status influence_curve                       # estimands=["ey_obs"], correct
est.retarget(r.data, r.nuisance, estimands=["ey1", "ate"]):
ey1: 2.0079 (se 0.1144, 95% CI [1.7838, 2.2321], p=5.3e-69) [experimental]
ate: 1.1398 (se 0.1315, 95% CI [0.88208, 1.3976], p=4.41e-18) [experimental]
```

The mechanism is estimated, so plan 2.5 and 1.1 (H2 rule) require `estimated_mechanism_plugin`.
`TMLE.retarget` is public (`tmle.py:4185`) and the sensitivity layer calls it
(`sensitivity/_derived.py:36`). The reverse case (an `ey1` fit retargeted to `ey_obs`) withholds,
which is conservative and correct.

Fix: decide the status from the names being reported. Give `_retarget_detailed` a helper such as
`self._status_for(data, requested)` that applies the closed-form rule to `requested` (complete data
and `set(requested) == {"ey_obs"}`), and keep `_inference_status(data)` for the fit-level callers.
This also meets plan 2.5 nit 7 ("the hook reads the resolved key kinds"), which the code replaced
with the unresolved constructor list. Add W18 case (k): an `["ey_obs"]` estimator retargeted to
`["ey1", "ate"]` withholds, with `std_error`, `ci` and `pvalue` raising. Add a mutation that
restores the `self.estimands` read and confirm (k) kills it.

### M1 (major). W4 (b) cannot see M6: on the saturated law the one-step value equals the targeted value

Plan 3.3 W4 (b): the test computes `psi_os` from its own `Qr~` at the initial `g~`, and "the value
at `g*` differs by more than 1e-4 (asserted)". The implemented test asserts the opposite
(`tests/unit/test_adaptive_iptw_exact.py:333-335`): with a saturated `Qr`, the one-step value at
the initial nuisances equals the targeted value to 1e-9. So the M6 mutant (one-step at `g*`)
gives `psi_t - P_n D(g*) = psi_t` (the score is solved), which equals the test-side `expected`.

Reviewer mutation (narrow M6: the one-step branch of `_owner_values` reads the final `g*` and
`Qr*`, `iptw.py:763`, while `untargeted` stays at the initial nuisances):

```
pytest test_adaptive_iptw_{exact,composite,regimes,api}.py -n 2
FAILED test_adaptive_iptw_exact.py::TestW1bFiniteSampleUnderAGLM::...  assert 8.49e-13 > 1e-06
FAILED test_adaptive_iptw_api.py::TestMethodRoundTrip::test_form_reaches_the_engine_...  assert 3.28e-10 > 1e-09
2 failed, 105 passed
```

Both kills compare two shipped values (one-step against targeted). Neither compares with a
test-side value, so under the rev 3.8 rule (3.3) M6 has no gate witness. The C3 log credits M6 to
"W4 initial nuisances (3)". That kill came from `record.untargeted` (`exact.py:332`), because the
logged mutant also moved the untargeted value through `_ht_terms(item, "one_step")`. The one-step
form is a shipped `form=` value, so its value needs its own independent witness.

Fix: run W4 (b) on the W1b sample (`TestW1bFiniteSampleUnderAGLM._draw`, known `g1`, `LogitGLM`).
Compute `Qr~ = design_logit_regression(g1, Y, A == 1, 1)` and `psi_os = mean(I Y/g1) - mean(Qr~
(I - g1)/g1)` in numpy. Assert `record.one_step["1"][0]` and the `form="one_step"` estimate equal
it to 1e-7. Assert that the test-side value at the converged `g*` of `s.fixed_point(...,
regress=design_logit_regression)` differs from it by a named floor. Set the floor at about a tenth
of the measured gap; W1b already asserts that gap is above 1e-6. Re-run the narrow M6 mutant and
record the kill in `X21-progress.md`.

### M2 (major). The fast suite has not run on the final tree

`X21-progress.md` records one fast-suite run on the tree before the commits, with four failures,
then fixes and a run of 391 tests only: "The full suite was not run a second time." The branch
then merged `origin/main` (`fbcb6d32`). CLAUDE.md makes the fast suite the handoff gate, and the
plan's definition of done (1.3) lists it.

Reviewer run at `fbcb6d32`, `-n 2`: the 8 adaptive test files plus
`test_capability_row_predicates`, `test_inference_status_registry`, `test_omitted_variable_refusals`,
`test_estimator_contract` and `test_capability_row_sweep`. Result: `1652 passed, 85 warnings in
123.82s`, exit 0. So the touched modules pass after the merge, but the rest of the suite (about
31,000 tests) has not run on any committed head.

Fix: run `pytest -q -n auto --dist loadgroup` on the final head (after B1 and M1) and record the
counts in the progress log.

### m1 (minor). The range rule's upper side has no witness, and the default-list drop is unplanned and untested

W12 (`exact.py:550-589`) exercises `psi = 0` only. A mutant that drops `psi < 1.0` from
`iptw.py:1378` survives. An upper-side case is easy to build: when every row of one arm has
`Y = 1`, the reduced regression is 1, the solved score gives `P_n[I/g*] = 1`, and so `psi = 1`.
The reviewer probe (`probe_range3.py`) gave `ey0 = 1.0000000000015` that way, and `or` raised the
DataError text. The same probe's untargeted value reached 1.41, so "psi_1 > 1 is not constructible"
is too strong. Say "not found at convergence".

`iptw.py:1391-1398` also drops a failing target with a `DataWarning` when `estimands` is `None` or
`"all"`. Plan 2.3 step 6 says the fit raises whenever `rr`, `or` or `paf` is requested, and `"all"`
requests them. No test covers the drop.

Fix: add the all-events-arm case to W12 for `or` and `paf`. Either record the drop as a plan
deviation and test it (warning text, names removed, remaining estimates kept), or raise as the plan
says.

### m2 (minor). R4 names F5, whose text covers only C-TMLE and DR-TMLE

`iptw.py:199-205` gives R4 `IMPLEMENTATION_GAP` with `roadmap="F5"`. The code matches the shipped
controlled-direct-effect blocker of DRTMLE and CTMLE (`study.py:4119-4126`), as plan 2.6 asks. But
F5's heading and kept-claims table (`docs/roadmap.md:2304-2330`) name C-TMLE and DR-TMLE only, so
the refusal points at an item that does not hold the claim.

Fix: add an AdaptiveIPTW controlled-direct-effect row to the F5 table (and widen its heading), or
move R4 to X81 part (d).

### m3 (minor). X55 part (d) renders outside its table

`docs/roadmap.md:1290`: the new row follows a blank line after the X55 table and has 3 cells for a
4-column header, so Markdown renders it as a paragraph of pipes.

Fix: remove the blank line and add the `conditions` cell.

### m4 (minor). `intermediate_learner=` passes through silently

Plan 2.1 maps `intermediate_learner` to R4. `settings_refusal` (`iptw.py:379-419`) does not read it,
and R4 fires only on `data.has_intermediate` (`iptw.py:931`). A non-default
`intermediate_learner` with no intermediate fits and is ignored.

Fix: refuse a non-default `intermediate_learner` with R4 in `settings_refusal`, and add it to the
R4 test.

### n1 (nit). X36 heading text

Plan 2.5 names the heading "Projected variance for AdaptiveIPTW with a declared parametric
mechanism". `docs/roadmap.md:879` uses "Intervals for AdaptiveIPTW with an estimated mechanism".
The registry regex passes either way. Align at E2.

### n2 (nit). A complete-data `ey_obs`-only fit fits the treatment learner

Implementer decision 7. The fit is unused: no key reads it and the status ignores it. A treatment
learner that fails or warns then disturbs a fit that needs no mechanism. Pass `fit_treatment=False`
when `_closed_form_only` holds, or leave it and say so in the docstring.

## Checks with no finding

| check | result |
| --- | --- |
| 1. estimator formulas | No finding. HT mean `P_n[w I T/g*]/P_n[w]` (`_owner_values`, `iptw.py:741-775`); `Qr` on the key's mechanism among `I = 1` rows through `_reduced_column`, refitted after every step (`iptw.py:1160-1205`); `H = Qr/g` per stratum block; per-key `solve_bounded_mechanism`, so the clip binds at every step; curve `w (x - d - psi)/mean(w)` with the minus sign; one-step `psi_naive - P_n[w D_g]/P_n[w]` at the initial nuisances. Composite: `composite_view` sets the code to NaN where `Delta_A Delta = 0` (`composite.py:211-221`), and the mechanism is `composite_state`'s product at the call's bounds. S9: `I = values[i, A_i, r]`, `g_d = sum_a g_a values[:, a, r]`. S10: `I = Delta`, `pi` at the realized arm, bound `(nuisance_bound, nextafter(1, 0))`. S11: one key per regime and arm with target `g*(a | W) Y`, regression task, curves summed per owner. Weights enter the solver, the `Qr` fit and the curve; clusters through `make_estimate(cluster=)`; strata through `_stratified_column` and one tilt per stratum. The reviewer's M5 run (no refit) failed W1b, W6 (b) x2 and W17 (b) x2 against test-side values, as the log says. A stratified probe (`probe_strata.py`) matched each stratum's `psi` to its subset fit; the stratum SE differs from the subset fit by `sqrt((n_s - 1) n / (n_s (n - 1)))`, the shipped full-`n` convention of `embed_stratum_curve`, which TMLE shares |
| 2. inference | No finding apart from B1. `_has_known_keys` is complete data with `data.known_treatment`; composite, S10 and `treatment_covariates=` fits are estimated; `precedent_status` puts `estimated_mechanism_plugin` (withheld) over `estimated_weight_plugin` and `few_cluster_plugin`; registry order is generated_design, estimated_mechanism, estimated_weight. W18 checks that `std_error`, `ci` and `pvalue` raise with the record's reason, `INFERENCE_GAP` and `X36`, and that the plug-in fields stay finite |
| 3. refusals | No finding apart from m4. `_check_iptw` runs first in `_preflight_fit_configuration`, and the constructor runs the same `settings_refusal`. Every `TMLE.__init__` keyword is either applied, in `_OUTCOME_KEYWORDS` (R13), or named in a rule (R2b, R3, R8, R9, R10, R16); `fit()` keywords reach R1 (`treatment_kind`), R4, R17, R20 or apply. The spy tests assert zero fits |
| 4. tests | Findings M1 and m1. The test-side loop (`tests/unit/_adaptive_iptw_support.py`) imports nothing from the package. W15's joint key is pinned to the scalar key bit for bit, which W15 (b) pins to the test-side value, so M16's kill is transitive and valid |
| 5. shipped estimators | No finding. `fit_nuisances` only re-indents the outcome block under `if fit_outcome:` and hoists four assignments that read no fitted value; `TMLE._missing_data_route` returns `missing_data_route(self, data)` unchanged; `_reduced_column` gains `constant_folds=None`, passed through; `_message` builds the same sentence (`1{A = a}` from a plain string instead of an f-string brace escape); `describe(outcome_fit=True)`, the summary header (`len(title) == 38`) and `summary_lines(fitted_method=None)` are unchanged. The implementer's `replay_committed ... compare --rtol 0` read `equal`. The one shipped text change is `IPW_POINT_REFUSAL` for `method="ipw"` on a point functional (Q30) |

## Decision verdicts

| decision | verdict |
| --- | --- |
| W12 uses a `psi_0 = 0` variant | Accept, with the m1 fix: add the `psi = 1` case, and soften the claim to "not found at convergence" |
| per-key solver pin with 1e-15 abs instead of bit equality | Accept. The test (`exact.py:684-696`) keeps `propensity` bit-identical and the strided-layout `epsilon` bit-identical, and pins the contiguous `epsilon` at `rel=1e-14`. Correct the progress note, which says 1e-15 abs |
| W18 (g) asserts the data-layer refusal | Accept. Known `g` with `treatment_covariates=` cannot reach the estimator, so no status can be stamped |
| support rows deferred | Accept for stage 1. Plan 1.3's support-row item stays open until the study registers. Every estimate is `experimental` meanwhile, and `test_adaptive_iptw_support.py` tests the key plumbing and the experimental table |
| R4 uses `IMPLEMENTATION_GAP` owned by F5 | Accept the code, which matches the shipped DRTMLE/CTMLE blocker, with the m2 roadmap fix |
| the remainder identity uses `Q_0 - Qr*`, not `Qr_{0,g*}` | Accept. The two are equal: `(g_0 - g*)/g*` is a function of `(g_0, g*)`, and conditioning on `A = 1` within a level set of `g_0` does not tilt the law of `W`. The identity counts against no mutation either way (3.3 rule) |
| complete-data `ey_obs` alone still fits the treatment learner once | Accept as n2 |
| minimal `docs/roadmap.md` headings (X81, X36, parts in X55, X61, X67) | Accept, with the m3 table fix and n1 |
