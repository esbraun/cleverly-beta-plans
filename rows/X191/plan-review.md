**Verdict: amend then implement.** X191 holds one blocker. Each other finding has a local fix.

Plans commit read: `44245750` (rev 1). Code read and probed at cleverly-tmle `4b1b2f40`, in a detached worktree.

Counts: 1 blocker, 6 major, 6 minor, 1 nit.

## Verified plan claims

Paths are under `src/cleverly/`; `refute.py` is `validation/refute.py`.

| plan claim | result |
| --- | --- |
| X191: `refute.py:5365`, `:5374`, `:7478-7484`, `:1599` | True. The audit law prints +3 beside "the adjustment set determines the control" in sample |
| X191: a cross-fitted `2W + 3A` reaches the guard | **False**, F2 |
| X191: at a nonzero estimate the control differs by the same amount on every row | **False**, F1 |
| X195: `evalue.py:706-715` lists `sorted(parameter_index)`, only differences on a contrast-only fit | True, reproduced |
| X195: `:134` and `:148` print invented names | True |
| X195: "the continuous-time branch (`:636`)" | `:636` is in `_select_time_to_event`; the branch is `_select_continuous`, `:646` (F14) |
| X195: a continuous fit always reports both arms' risks | True: `survival/result.py:1253`; `test_continuous_survival.py:765-776` asserts it under `RegimeContrast` |
| X195: `UNAVAILABLE` suits a fit with no pair | True. `assessment.py:180-185` defines `DEFERRED` as runnable after a choice, and `:7712` asks for `estimand` only when deferred. Both statuses block `ValidationReport.passed`, so that verdict does not move |
| X265: `refute.py:4990` contradicts `BAND_SENTENCE` | True. The other direct use (`:7094`) needs an all-categorical panel, so no banded fit reaches it |
| X283: `noise_nodes` adds a baseline column and one per node; `_noise_record` is not told | True (`refute.py:6010`, `:5103`) |
| X283: the unknown state needs no migration code | True. The dataclass has no slots, so the class default answers for an older pickle |
| X291: `refute()` collects refit warnings | True (`refute.py:6664-6726`), but one per category, not per issue |
| X291: the cost warning is raised before the checks | True of `warn_if_long` only, F6 |
| X304: `_summaries.py:1097`, `:1130`, `:1317`; `_interpretation.py:1143`; `plotting/_sensitivity.py:369` | True |

## Findings

**F1. Blocker (X191). Both of the planned sentences can be false or unsupported.**
A rounding-scale standard error says that the *estimated influence curve* is about zero. It does
not say that the contrast is constant over rows, that the control has no sampling variation, or
what determines the control.

- *Away from the null, false on a projection coefficient.* `_no_effect_null` (`refute.py:1840-1843`)
  admits `effect_modification`. With `ConditionalContrast(Modifiers(["W"]), model=Linear(["W"]))`
  and control `A * W`, `cate_projection[W]` = +1 with SE 1.2e-16, so the guard fires. The fitted
  control differs between the arms by `W`, which varies by row. The plan would print "the same
  amount on every row".
- *Away from the null, false for a control that W determines.* The guard bounds the SE, and the
  plan reuses that bound for the estimate. An approximate learner breaks it: on the test module's
  law, control `W2 * W3` with degree-2 features and `Ridge(alpha=4e-4)` gives SE/sd = 8.9e-9 (guard
  fires) and |estimate|/sd = 1.4e-8 (not "at the null"). The plan would print "the adjustment set
  alone does not determine it" about a function of W.
- *At the null.* The intercept coefficient of the same `A * W` control is -1.4e-15 with SE 7e-17, so
  a treatment-linked control takes the at-null text. The text must not imply that W determines it.
- *"Fitted control".* An adaptive IPTW fit weights the observed control and has no fitted control
  (`refute.py:1566`). A clustered SE can also cancel within clusters.

Remediation: state only what is known. Common lead: "the control fit's standard error is at
rounding scale ({se}), so the z is noise and is withheld." At the null: "The estimate is at its
no-effect value up to rounding. A control that the adjustment set determines gives this result
whatever the confounding, so this result is not evidence against bias." Away from the null: "The
estimate is not at its no-effect value, so this is not the zero contrast of a control that the
adjustment set determines. One cause is a control computed from the treatment. Check how the
control was built." Use the away text only where the estimate is well clear of rounding, for
example above 1e-6 of the scale, and a neutral text between the two bounds. Add the
`cate_projection[W]` and Ridge cases as tests.

**F2. Major (X191). The planned cross-fitted `2W + 3A` test cannot pass.**
On `_law()` of `test_negative_control_degenerate.py`, `cross_fit=True` gives estimate +3, SE
1.28e-5, SE/sd 4.7e-6 against the 1e-8 guard, and z = 8.03 (capped). The audit law, cross-fitted,
also gives z = 8.03. The logistic fluctuation leaves a small residual. `W1 * W2` cross-fitted
(SE/sd 1.1e-5) does not reach the guard either.
Remediation: assert the withheld z only in sample. For the cross-fitted fit assert the finite z,
the rejection, and the absence of both false claims. Do not widen `_ROUNDING_SE`: that changes a
verdict. Say in the docs that the guard covers fits exact to rounding.

**F3. Major (X195). A fit of one static regimen would get the F34 refusal, which is false for it.**
The branches are "no two risks", then "two risks but no static pair: the existing F34 refusal".
`RegimeMean({"treated": 1}, horizons=(2, 4))` reports two risks of one static regimen (probed;
today `DEFERRED`). It has two risks and no pair, so it reaches F34 with "regimens [] are not static
arms". One regimen with two causes does the same.
Remediation: branch on distinct regimens that share a cause and a horizon. Fewer than two gives the
"request `RegimeMean` for both arms" refusal. F34 only when such a pair exists and a member is not
static. Test one regimen at two horizons.

**F4. Major (X265). The banded sentence is not true of every banded placebo.**

- "Each dose keeps its row's band": on a vector and on a longitudinal node the band is read on the
  *placebo* history (`_band_placebo.py:14-19`, `_draw_vector`, `_mapped`), so it moves with the
  earlier placebo doses. A clustered fit uses the intersection of its rows' bands.
- "It still depends on the covariates through the band": a bound may read only an earlier treatment
  or component. Then the band carries no covariate dependence.
- "Only its position in the band is drawn": a vector's unbanded components, a panel's unbanded
  nodes and a declared atom move as values, and a zero-width band keeps its own dose.
- "When the dose has no effect given the covariates": a longitudinal null conditions on the history.

Remediation: word it by family. Point: "each placebo dose is placed in the receiving row's declared
band, so it can depend on whatever the band reads". Panel: "in the band read on that row's placebo
history". Vector: "components with a band ...; the others move as recorded". Name the history on a
panel. Add tests for a two-component vector with one band, and for a panel with one banded and one
unbanded node. The planned tests cover neither.

**F5. Major (X291). Masking every number hides distinct issues.**
Two uncapped policies, `Shift(0.5)` and `Shift(1.0)`, on the audit law raise two messages on the
original fit: `policy '+0.5' has cap=None ...` and `policy '+1' has cap=None ...`. A mask over
numbers makes them one. The same holds for `horizon {tau}` (`longitudinal/drift.py:1144`,
`hazard.py:3677`), component and column names such as `A1` and `A2`, folds and arms. The criterion
is "surface each distinct issue", and the plan's test of two issues in one category would miss this
unless they differ only in an identifier.
Remediation: do not mask digits inside quotes, inside a word, or after an identifying noun
(horizon, node, fold, arm, component, bin, `t=`). Where masking still merges messages, print the
number of distinct messages. Test the two-policy case and a horizon pair.

**F6. Major (X291). The block would mute a time warning that must come first.**
`_learner_families.py:229-239` warns "the history test may take about N minutes before it stops"
from inside the history check. Under `muted()` it would appear after the test ends, and as a refit
warning, though no refit raised it. `test_density_projection.py:544-561` calls `run_history`
directly, so it would still pass.
Remediation: raise this warning before the block, or keep it out of the mute with an explicit
unmuted path and `record=False`. Test through `learner_assessment` that it is shown before the
history work starts.

**F7. Major (X291). Parallel fits still print once per task.**
`_MUTED` is a context variable and `map_parallel` does not carry it to a worker. Probe: a task that
warns, run under `collected(), recording(), muted()`. With `n_jobs=1` nothing is shown. With
`n_jobs=2` each of the 3 tasks prints, on processes and on threads, and the parent also collects
each one. A warning raised in a fold task, such as `super_learner.py:412`, then prints for every
draw and again in the summary.
Remediation: carry the mute flag into the task in `map_parallel`, as `carry_mark` does for the cost
check. This also mends `refute()`. Test `n_jobs=2` with captured stderr. If it is left out, name the
limit in the plan and the docs.

**F8. Minor (X195). An offered pair can still fail.**
`LongitudinalResult.ratio` refuses an SDR pair when the level of any one repeat is not positive
(`longitudinal/estimator.py:2969-2981`), while the median level can be positive with inference. The
plan filters on `supplies_inference` only. Read from the code, not reproduced. The empty-risk case
is safe: a risk of 0 takes `out_of_range_plugin`, which the filter drops (probed).
Remediation: let the helper try the ratio's own refusal for each pair and drop a pair that refuses.

**F9. Minor (X291). The failure path names a report that does not exist.**
When a check raises, no `LearnerAssessment` is returned, so "points to `refit_warnings`" is false
there. `refute()` has the same text. Under a warnings-as-errors filter, the summary raised in a
`finally` replaces the check's own exception and discards completed checks.
Remediation: drop the pointer on the failure path and test it. Under an error filter, keep the
check's exception as the one raised.

**F10. Minor (X304). The singleton note has no data source.**
"Names it too when gamma is the only mismatch": `resolve` returns `evidence=None` and only prose for
an unlicensed value (`_interpretation.py:3090-3107`), and the bounds keep no fit configuration. A
mixed grid can read the limit from a licensed row's `evidence.scope.strength_max`.
Remediation: say how the limit reaches the summary, for example a field that `_limit_readings` sets
when `strength` is the only mismatch. Do not parse the sentence.

**F11. Minor (X304). Two sibling surfaces still print 1.500001 as 1.5.**
`MarginalSensitivityRow.__repr__` (`sensitivity/marginal.py:214`) and `_marginal_item`
(`assessment.py:6053`), both with `:g`.
Remediation: use the formatter with the studied limit in both.

**F12. Minor (X304). A value inside the tolerance.**
The licence allows `strength_max * (1 + 1e-9)`. The value 1.5000000005 is licensed, yet the
formatter would print it above the "largest studied gamma" of 1.5.
Remediation: separate a value from the limit only when the comparison itself calls it above.

**F13. Minor (all rows). Tests and text that the change can touch are not named.**

- `test_evalue_part_g.py:689-711` pins `NUMERATOR in row.reason`, "reads the risk ratio of two
  reported risks", "are not risks this fit reports", and "kind='rr'; an odds ratio has no
  conversion here". Keep the last clause when the example names go.
- `test_continuous_survival_assessment.py:76`, `:193` pin `DEFERRED` and "not the two arms' risks".
- `test_marginal_sensitivity.py:713-714` pins the `gamma 1.500001, 2:` note.
- `test_band_placebo.py:669`, `:745` assert the `BAND_SENTENCE` constant, so they pass whatever it says.
- `docs/examples/exact-event-times.ipynb:899-908` stores the unbanded placebo text and the
  baseline-noise text. Both must stay byte for byte; this fit passes through
  `_continuous_survival_refute.py:464`.
- `docs/technical-reference/validation-methods.md:5217` states the old X191 reading.

Remediation: list them in the plan.

**F14. Nit (X195).** Cite `:646` for the continuous-time branch, not `:636`.

## The nine checks

| check | result |
| --- | --- |
| 1. citations | F14; no other finding |
| 2. X191 | F1, F2 |
| 3. X195 | F3, F8. Status change: no finding |
| 4. X265 | F4. The point permutation and the point i.i.d. draw of one column without atoms or zero-width bands: no finding |
| 5. X283 | no finding |
| 6. X291 | F5, F6, F7, F9. Nested hand-off through the enclosing collector and the recursive curve call (`_learner_assessment.py:2888`, which returns before the loop): no finding |
| 7. X304 | F10, F11, F12. Reversed order and ordinary grids: no finding |
| 8. acceptance coverage | X191 fails on F2. X265 lacks vector and mixed-node cases (F4). X291 lacks an identifier pair (F5) and `n_jobs=2` (F7). X195 lacks the one-regimen fit (F3). X283 and X304: covered |
| 9. numbers and pinned text | No estimate, draw, seed, licence or verdict changes as planned. Pinned text: F13. A fix of F2 by a wider guard would change a verdict |

Not run: the test suites, a banded refit, and an SDR fit with repeats (F8).

## Remediation in rev 2

| finding | decision | section changed |
| --- | --- | --- |
| F1 | adopted: three readings by distance from the null, with the proposed wording and tests | X191 |
| F2 | adopted: the cross-fitted test asserts the finite z; the guard is not widened | X191 |
| F3 | adopted: the branch is on two different regimens at one cause and horizon | X195 |
| F4 | adopted: a mechanism sentence per family, with vector and mixed-node tests | X265 |
| F5 | adopted: identifiers are not masked, and merged messages are counted | X291 |
| F6 | adopted: `muted()` hides only recorded warnings; the time warning is not recorded | X291 |
| F7 | adopted: `map_parallel` carries the mute | X291 |
| F8 | adopted: a pair whose ratio refuses is not offered | X195 |
| F9 | adopted: no pointer on the failure path, and the check's exception wins | X291 |
| F10 | adopted: `studied_gamma` carries the limit | X304 |
| F11 | adopted: both surfaces use the formatter | X304 |
| F12 | adopted: the licence comparison decides what is above | X304 |
| F13 | adopted: the pins are named in their rows | X195, X265, X304, Docs |
| F14 | adopted | X195 |
