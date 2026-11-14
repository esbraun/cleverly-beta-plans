# Fix-13 plan review (rev 1)

**Verdict: amend then implement.**

Counts: blocker 1, major 5, minor 7, nit 1.

Reviewed against cleverly-tmle `709e2207`. The code was read with `git show 709e2207:<path>`, and every
probe ran on a scratch export of that commit (`git archive 709e2207 src`, run with
`PYTHONPATH=<export>/src`). The checkout cannot serve as the base: while this review ran it held
uncommitted edits to seven of the plan's files plus a new `tests/unit/test_plotting_result_matrix.py`,
and `origin/claude/project-thread-oeq4qj` already carries commit `2b989cb1 Draw or refuse every result
family in every plot (Fix-13)` (8 files, +545/-18). **Process note (not counted):** implementation
started before this review. That branch has to be brought in line with the amended plan and then go
to implementation review. Some findings below also apply to that branch. For example, `balance` on a
`DoseResponseResult` still raised `AttributeError` on the working tree.

Scratch evidence is kept in `/tmp/claude-0/fix13-review/`: `probe2.py` and `probe2-709e2207.txt` (more
families), `probe3*` (SNMM), `probe4*` (longitudinal median), `probe6*` (every plot on every
capability-sweep kind), `probe_timed*` (fixture cost), and `probe5.py`, `probe7.py`, `probe8.py`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `repeats` reads `draw.psi[label]`, `_diagnostics.py:986-990` | true; the lines are 996-998 (nit, F14) |
| `LongitudinalRepeat.estimates` holds every estimate per draw (`longitudinal/estimator.py:1650`) | true |
| A longitudinal fit reports the median of its draws, so a "median of repeats" label on the line is honest | true: `estimator.py:5774-5779` (`median_estimates`). probe4: reported equals `np.median(draws)` for all 12 names on LTMLE `repeats=2` and `repeats=3, isotonic=True`. `config.parameter_axis` is absent, so `repeats()` labels it "median" |
| `influence` reads `result.data.cluster` (`_diagnostics.py:1558`), and `None` is right for continuous survival | true. `study.py:1617` refuses clusters for `grid="continuous"`. The estimate path draws (probe7: `P.influence(e)` returned "Concentration of the uncertainty"; IC length 500, `supplies_inference=True`) |
| `weights` crashes at `_weights.py:235` | true; the line is 233 |
| `balance` crashes inside `covariate_balance`; the adaptive refusal goes through `refuse_augmented_trial` | true (`sensitivity/balance.py:429-443`). The adaptive code is `API_REDIRECTION`, not `IMPLEMENTATION_GAP` (`_trial_family.py:69-77`) |
| `learners` TypeError at `_diagnostics.py:855-858` "rejects the fit's own `nuisance_models()` report" | true for longitudinal and adaptive. **False for continuous survival**, which has no `diagnostics` at all, so the result itself is rejected (F5) |
| `overlap` reason at `_overlap.py:214-225` is false for TimeToEvent, continuous survival and adaptive fits | true. It is also false for `DoseResponseResult` and `EffectCurveResult` (F2) |
| `calibration` reason at `_diagnostics.py:256-260` falsely says "continuous outcome" | true (255-259). The plan's cause, "the Cox hazard library reports none", is wrong: the result has no nuisance report, and `_probability_models` treats the result itself as one model (F5) |
| `curve` TypeError on continuous survival | true (`_curves.py:486`) |
| Module docstring: two tables, a bad closing rule, five plots outside | true (`plotting/__init__.py:15-34`) |
| `LongitudinalNuisanceRow.model` is a `NuisanceModelReport` (`validation/longitudinal.py:532`) | true |
| Adaptive and continuous-survival fits have no repeated splits | true: `AdaptiveTMLEMethod` refuses `repeats` above 1 (`methods.py:2093-2094`), and the continuous-time fit does not read `repeats` (`survival/data.py:258-262`) |
| No estimate, interval, band or status moves; no study | true. Only plotting and a refusal at the entry of `covariate_balance` change. `covariate_balance` has no caller other than `plotting/_weights.py:528-530` (grep of `src/`), so no combined report or capability row changes |
| No in-flight branch touches `plotting/` or `balance.py` | true. Among the 6 remote branches, only this row's own branch differs from `709e2207` on those paths |
| Fixture fit time under 30 s | true but tight: 18.0 s for the 7 fits (F11) |

## Findings

### F1. blocker: the matrix accepts any ValueError or TypeError, so it passes on built-in crashes

Evidence. Plan §4: a cell passes when it "returns a `Figure` or raises `CapabilityError`, `ValueError`
or `TypeError`", and pins only "draws" or "the refusal's roadmap id". A ValueError or TypeError
refusal has no roadmap id, so nothing is pinned for it. A defect of this row's own class that surfaces
as `TypeError: 'NoneType' object is not subscriptable`, or as a numpy `ValueError`, would pass as a
refusal. The false-reason defects are already plain TypeErrors that the generic check accepts:
`learners` "takes ... a fitted result; got LongitudinalNuisanceDiagnostics", and `curve` on
continuous survival. Only two "truth" assertions cover reasons. The matrix also has no
deliberate-mutation control showing that it flags a crash.

Remediation.
- Pin each cell to one of: `draws`; `(CapabilityError, RefusalReason, roadmap)`; or
  `(ValueError | TypeError, message prefix written in cleverly)`. A raise whose message is not the
  pinned prefix fails, naming the cell.
- Add a mutation control: monkeypatch one plot so it reads an absent attribute (for example,
  restore the unguarded `result.repeats[...]` read in `weights`). Assert that the matrix's cell
  checker reports that cell. Also check that a monkeypatched built-in `TypeError` fails the
  pinned-prefix check.

### F2. major: crash cells and false reasons on result families the plan does not cover

Evidence. probe2 and probe3 against `709e2207` (`probe2-709e2207.txt`, `probe3-709e2207.txt`):

| result | plot | at 709e2207 | covered by the plan? |
| --- | --- | --- | --- |
| `DoseResponseResult` | `influence` | `AttributeError: ... no attribute 'data'` | fixed only incidentally by the `getattr`; untested |
| `DoseResponseResult` | `balance` | `AttributeError: ... no attribute 'nuisance'` | no: the entry refusal covers "the two families" only |
| `DoseResponseResult` | `overlap` | CapabilityError "has one treatment probability per time point" (false: one continuous dose) | no: the per-family list omits it |
| `EffectCurveResult` | `balance` | `AttributeError: ... 'nuisance'` | no |
| `EffectCurveResult` | `bootstrap` | `AttributeError: ... no attribute 'draws'` | no |
| `EffectCurveResult` | `overlap` | the same false "per time point" reason | no |
| `StructuralNestedMeanResult` | `balance` | `AttributeError: ... 'nuisance'` | no |
| `DoseResponseResult`, `EffectCurveResult`, `StructuralNestedMeanResult` | `weights`, `repeats` | `AttributeError: ... 'repeats'` | yes, if the refusals key on type or attribute absence (§3 says so for `repeats`; `weights` is "not a `LongitudinalResult`") |

Point CTMLE, bootstrap, IPSI and MTP point fits, and the longitudinal IPSI, SDR (`repeats=2`), g-comp
and bootstrap fits raised nothing beyond the planned cells (probe2). Neither did the 58 capability-sweep
kinds (probe6). The SDR `repeats=2` fit shows the same `LongitudinalRepeat.psi` crash, which the planned
reader fixes.

Remediation.
- Make the `covariate_balance` entry refusal general: refuse any result that is not a point-treatment
  `TMLEResult` with `nuisance`, with a family-specific reason where one is known.
- Give `overlap` a true reason for a continuous dose (`DoseResponseResult`: no per-arm propensity, as
  `positivity_report` says for MTP) and for `EffectCurveResult` (draw the parent fit's overlap). Keep a
  generic fallback that claims no "per time point".
- Make `bootstrap` refuse an object without `draws` or a summary.
- Add `DoseResponseResult`, `EffectCurveResult` and `StructuralNestedMeanResult` fixtures to the
  matrix. Each fits in 0.1 s or less (probe2, probe3).

### F3. major: the result-family list can go stale silently

Evidence. Plan §4 guards only `plotting.__all__` with a meta-test. "A new ... result family is added to
the two lists" depends on someone remembering. The defects F2 found are exactly that case. The repo
already keeps a per-process cached registry of fit kinds, `tests/unit/_capability_sweep_support.py:KINDS`
(58 kinds), and every plot on every kind runs in 17 s at `709e2207` (probe6, last line "total 17s").

Remediation. Add a meta-test that lists the public result classes and fails when one is neither a
matrix fixture nor a declared exclusion with a reason. At `709e2207` those classes are `TMLEResult`,
`TMLEResultSet`, `LongitudinalResult`, `ContinuousSurvivalResult`, `AdaptiveTMLEResult`,
`DoseResponseResult`, `EffectCurveResult`, `StructuralNestedMeanResult` and `VariableImportanceResult`.
Find them with a grep of `^class .*Result` under `src/cleverly`, or from the `CausalResult` protocol.
Optionally, drive the matrix from `KINDS` plus this row's supplements (repeated draws, survival,
adaptive, dose, effect curve, SNMM), so a kind added for a new estimator is plotted automatically.
That is what the standing new-estimator check the project owner asked for needs.

### F4. major: the `weights` refusal on a continuous-survival fit states a false reason

Evidence. Plan: "...; a {type} has no sequential weights", with `INVALID_DECLARATION`. The
continuous-time TMLE carries time-varying inverse weights `1 / (pi(a | L) S_c(u_m^- | a, L))`
(`survival/_targeting.py:50-51`, `weight : (2, n, M)`). So "at which time point do the weights grow too
large" is well posed for that family. It is a drawing that does not exist yet, not an invalid
declaration.

Remediation. For `ContinuousSurvivalResult`, refuse with `IMPLEMENTATION_GAP`, roadmap `X100`: "the
treatment-and-censoring weights of a continuous-time fit are not drawn yet". Keep
`INVALID_DECLARATION` for point-treatment families (point TMLE, adaptive, dose, effect curve). For
SNMM, state what is true: g-estimation divides by no cumulative weight.

### F5. major: continuous survival keeps no nuisance report, so the planned `learners` and `calibration` reasons are wrong for it

Evidence. probe7: `hasattr(res, "diagnostics")` is False. The public attributes are `arms, backend,
causes, estimates, horizons, initial_estimates, n, n_folds, record, ...`, and
`res.diagnostics.nuisance_models()` raises `AttributeError`. `learners` therefore rejects the result
itself (the original probe printed "got ContinuousSurviva..."), not a report. The plan's learners
refusal, "naming the report type it got ... per-hazard learner choices are not drawn yet", X100,
promises a drawing that X100 cannot deliver without changing the survival result. The calibration
cause ("the Cox hazard library reports none") is also misdiagnosed. `_probability_models` falls
through to `models = [source]` (`_diagnostics.py:249`).

Remediation. For `ContinuousSurvivalResult`, say what is true in both plots: "a continuous-time
survival fit keeps no nuisance-model report to draw". Either name the item that would add the report,
or use `INVALID_DECLARATION` with no roadmap. Correct the plan's §1 description. Keep the "detect by
type" design, and add a branch for results with no `diagnostics`.

### F6. major: X100 must exist and list every capability its refusals name

Evidence. `tests/unit/test_refusal_codes.py:519-536` requires a heading `^#{2,4} X100\. ` in
`docs/roadmap.md` for each literal `roadmap="X100"`. `tests/unit/test_roadmap_layout.py:32`
(`test_every_main_item_has_one_row_and_one_contract`) requires an index-table row too. The plan names
the section only. The plan's refusals cite X100 for balance on longitudinal and continuous-survival
fits, learners and calibration per node, the adaptive overlap, and (after F4) continuous-survival
weights. The TRACKER's X100 row lists only `curve`, `overlap` and `learners`. `Refusal.message()` adds
"X100 in docs/roadmap.md tracks this." (`_refusal.py:111-115`), so a refusal that X100 does not track
states a false claim.

Remediation. In this PR, add the `### X100. Plots for survival, adaptive and longitudinal fits` section
and its row in the "Plots" table (`docs/roadmap.md:163-167`), with an acceptance line. Write one bullet
per refused capability that cites X100. Update the TRACKER X100 row to match.

### F7. minor: the TimeToEvent overlap branch needs a stated discriminator

Evidence. On a TimeToEvent fit, `result.data.treatment.shape` is `(600, 4)`, `treatment_names` is
`('A',)` and `treatment_held` is `True` (probe8). A branch on "treatment nodes > 1" that reads the
treatment array's width would give the false "per time point" reason again. The plan's truth test
would catch that, but only after the fact.

Remediation. Name `LongitudinalData.treatment_held` (or `len(treatment_names)`) as the discriminator.
Add a fallback reason for a single-node longitudinal fit that is not a survival fit.

### F8. minor: the `repeats`-on-LTMLE honesty test cannot tell median from mean, and the axis label is unchecked

Evidence. With `repeats=2`, the median equals the mean (probe4: reported 0.441024 against draws
0.399307 and 0.482741), so the "median of repeats" claim has no witness. On a survival LTMLE the
x-label reads `Mean Y2` for a risk at t=1. `data.outcome_name` is `Y2`, and the label goes through
`_axis_label` (`_forest.py:127-144`). `forest` shares the same label (probe5: `['Difference in mean
Y2', 'Mean Y2']`), so the defect predates this row, but this row draws `repeats` on survival fits for
the first time.

Remediation. Use `repeats=3` for the honesty check. Assert that the reported value equals the median
of the draws and differs from their mean, and that the key says "median". Either assert a correct
x-label, or file the shared survival-label defect as a TRACKER item rather than leave it unrecorded.

### F9. minor: the refusals' alternatives are incomplete or wrong

Evidence. The point-fit `weights` alternative "read overlap() for its weights" is wrong for a
continuous dose: `overlap` raises `DataError` on the MTP fit (probe2). The learners and calibration
refusals on longitudinal and adaptive fits have a working call, `result.diagnostics.nuisance_models()`
or `summary(detail="full")`, but §3 lists alternatives only for `curve` and point `weights`.

Remediation. Give an alternative only where it works: `overlap()` for a binary or categorical point
treatment, and `diagnostics.support()` for a continuous dose. Name `diagnostics.nuisance_models()` on
the longitudinal and adaptive learners and calibration refusals.

### F10. minor: the influence test on continuous survival has no control

Evidence. "compare with the point-TMLE path on the same helper" names no assertion that can fail.

Remediation. Call `influence(result, name=<non-first estimate>)` and assert that the plotted shares
equal `_concentration(result.estimates[name].influence_curve)`. The mutation is reading the first
estimate regardless of `name`.

### F11. minor: fixture cost and xdist grouping

Evidence. probe_timed (the plan's probe with a lap per fit, on `709e2207`):

```text
fit point_tmle_rep 0.2s
fit ltmle_rep 0.2s
fit tte_ltmle 0.2s
fit tte_ctmle 2.4s
fit tte_drtmle 12.0s
fit cont_surv 1.9s
fit adaptive 1.1s
```

The DR-TMLE survival fit is 12.0 of the 18.0 s, and its row in the matrix is identical to the
TimeToEvent LTMLE row (original probe). "mark the module `loadgroup` if needed" does not keep
module fixtures to one fit per run. The plotting modules use `pytestmark =
pytest.mark.xdist_group(...)` (`tests/unit/test_plotting_curves.py:66`).

Remediation. Set `xdist_group("plotting_result_matrix")`. Drop the DR-TMLE survival fixture or shrink
it (n=300, one horizon). See open question 2.

### F12. minor: doc and docstring list

Evidence and remediation.
- `docs/roadmap.md` X92: the text says "Four requests stay open" (`roadmap.md:1936`). After the move
  it must say three. The X92 table title stays accurate.
- §6's "Release notes / changelog entry per pull-requests.md": no per-PR notes convention exists.
  Notes are drafted at release time (`docs/development/releases.md`, "Review a release" step 1;
  `pull-requests.md:93-94`). Drop the item.
- `python -m tests.prose` is required, not "if any doc changes": `docs/roadmap.md` changes, and it is
  in scope (CLAUDE.md "Documentation writing"). Refresh `tests/prose-report.md`.
- Docstrings to update: `repeats` `Parameters` (`result : TMLEResult` should become `TMLEResult or
  LongitudinalResult`) and its `Raises` (the new CapabilityError); the `Raises` of `weights`, `learners`
  and `curve`; `covariate_balance` `Raises` (`sensitivity/balance.py`, a public function).
- `docs/api/plotting.md` states no list of accepted results per plot (read in full), so no change is
  needed. No test asserts the changed messages except
  `tests/unit/test_plotting_diagnostics.py:641` (`match="one cross-fitting repeat"`, still true) and
  `tests/unit/test_plotting_core.py:788-792` (`match="point-treatment"`). Keep that word in the new
  overlap reason, or update the test.

### F13. minor: the balance refusal's code differs from the adaptive precedent the plan cites

Evidence. The plan says it refuses "as the adaptive fit already does", which uses `API_REDIRECTION`
toward the fit's own diagnostics (`_trial_family.py:69-77`), while the plan picks `IMPLEMENTATION_GAP`
X100. Both are defensible, but only `IMPLEMENTATION_GAP` names a roadmap item
(`test_refusal_codes.py:540-571`).

Remediation. Keep `IMPLEMENTATION_GAP` X100 only if X100 lists longitudinal balance (F6). Otherwise
use `API_REDIRECTION` and drop the roadmap id.

### F14. nit: line citations

`_diagnostics.py:986-990` is 996-998, and `_weights.py:235` is 233.

## Open questions

1. **Should `learners()` draw a longitudinal fit now?** Agree: no. Keep it in X100. But give the
   refusal the working alternative `result.diagnostics.nuisance_models()` (F9). For continuous
   survival the premise does not hold, because there is no report (F5).
2. **Fixture cost.** Measured 18.0 s for the 7 fits (F11 table). The plan's lever is the wrong one:
   the survival CTMLE takes 2.4 s and the survival DR-TMLE 12.0 s. Drop or shrink the DR-TMLE fixture
   instead of trimming CTMLE covariates. The fixtures F2 adds cost 0.1 s or less each. Plotting the
   whole `KINDS` registry costs 17 s in total (probe6).
