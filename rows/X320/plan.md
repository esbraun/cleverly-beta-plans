# X320 Match longitudinal verdicts to the survival model and treatment design their study measured
Rev 1, 2026-12-23

Code anchors are cleverly-tmle `ac229ecbc` (main). `INT` is `src/cleverly/validation/_interpretation.py`.

## 0. Sources read

- [scope.md](scope.md), and `rows/X276/plan-review-2.md`, finding 1.
- The two studies whose rows are borrowed: `tests/studies/refuter_calibration_longitudinal.py` (cells
  L1, S1, I1, B1, B2, B3, SN1; columns at 473-487, estimators at 490-560) and
  `tests/studies/evalue_limit_coverage.py` (cell E4), which fits `canonical_point_survival_hazard.fit`.
  Their pages in `docs/technical-reference/method-evidence/`.
- X264 (`rows/X264/plan.md` rev 2; library branch `audit/x264` @ 75fbf84b9e6) and the open X276 PR #1281.
- No paper is invoked. The row corrects which fits a recorded result is allowed to speak for.

**Confirmed on main** with [probes/probe.py](probes/probe.py) and [probes/edge.py](probes/edge.py). Each
line below reads rung `L2`, and each placebo reads `passed=True`:

| fit | borrows | what the cell ran |
| --- | --- | --- |
| hazard `LTMLE`, treatment held from baseline, 2 visits, placebo | L1 | iterated-mean, 2 decisions |
| iterated-mean `LTMLE`, treatment held, 2 visits, placebo | L1 | 2 decisions |
| hazard `LTMLE`, one-step targeting, 2 decisions, placebo | L1 | iterated-mean |
| iterated-mean `LTMLE`, 2 decisions, contrast at t = 1, placebo | L1 | contrast at t = 2 |
| weighted iterated-mean `LTMLE`, 2 decisions, placebo | L1 | unweighted |
| `SDR` and `SequentialIPW`, end of study, treatment held, placebo | S1, B2 | 2 decisions |
| iterated-mean `LTMLE`, held, 5 visits, E-value limit | E4 | hazard |
| hazard `LTMLE`, one-step targeting, E-value limit | E4 | iterative targeting |
| hazard `LTMLE`, E-value limit at t = 1 | E4 | t = 5 |

The measured controls also read `L2`: iterated-mean with 2 decisions at t = 2, and hazard with
iterative targeting at t = 5.

**Cause.** `_longitudinal_axes` (INT:557-598) records the method as the class name and `nodes` as
`data.n_times`, the number of visits. It does not record the survival model, the targeting, the number of
treatment decisions, the time the estimand reads, or the weights (`weighted` stays at its default
`False` on a weighted fit, which is false).

## 1. Scope

Ships: five facts recorded on every longitudinal fit, and the 13 rows of the longitudinal refuter study,
the E4 row and the four `LTMLE` path rows restricted to the values their cells ran. A fit outside keeps
its numbers, reads `L0`, has `passed=None`, and names the unmet condition through the existing text.

Out of scope, each with its reason:

- **`_band_rows` and `test_refuter_calibration_band_registry.py`: owned by X264, not edited here.** LJ1
  cannot be borrowed through these facts. Its outcome is end-of-study, so there is no survival model and
  the contrast always reads the last node. A held dose with a covariate band is refused by `refute`
  before any refit (probe `edge.py dose`: "the held node 'A1' declares a support whose bound is a
  function"). A held dose with a constant support takes the `markov` draw, which LJ1 does not cover.
  T7 pins this.
- **Weights on point-treatment and band rows: [X322](../X322/scope.md).**
- No study reruns and no estimate, standard error, interval or support label changes.

No new refusal: nothing is refused that ran before.

## 2. Theory

The placebo null is exact for each fit above. What a cell measured is different: the size and power of
the `t` rule across refits that share one sample, which depends on the refitted procedure. The iterated-mean
and hazard forms fit different regressions, and one held decision has one treatment model where two
decisions have two. So a measured rate for one does not transfer by an argument the library has. The same
holds for E4: its evidence is the coverage of one interval, from one algorithm, at one time.
No claim is made that the borrowed verdicts were wrong; their rates are unmeasured.

The row ships no interval, so the linear-remainder check does not apply. No nuisance learner is read: the
new facts are the estimator's own algorithm and the data's design (nuisance standard, point 2).

## 3. Code

1. **`FitConfiguration` (INT:181-300).** Add after `nodes`, each defaulting to `None`:
   - `decisions: int | None`, the number of treatment decisions (`data.n_decisions`,
     `longitudinal/data.py:2384`), 1 when one baseline treatment is held;
   - `horizon: int | None`, the node whose outcome the estimand reads, from
     `result.parameter_index[estimand][2]`; `None` when the estimand is not in the index;
   - `survival_model: str | None`, `result.config.survival_model` on a survival or competing-risk
     outcome, and `None` otherwise, where the setting has no effect.

   Put the fields beside `nodes`, not at the end: X264 appends `ratio_route` there.
2. **`targeting` and `weighted`, which exist.** `_longitudinal_axes` sets `weighted=bool(data.is_weighted)`
   and `targeting=result.config.targeting` when `survival_model == "hazard"`, else `None`. The iterated mean
   has one targeting (`one_step` is refused there) and the other classes record a value they do not use.
   Update the field docstrings.
3. **`_longitudinal_configuration` (INT:541)** sets `horizon`, since it knows the estimand.
4. **`path_calibration_configuration` (INT:836).** The path readings read the fitted hazards and have no
   estimand, so `horizon` stays `None`, and the function sets `targeting=None`. Before that, confirm in
   `survival/_path_calibration.py` that the reading takes the initial and not the targeted hazards. If it takes the
   targeted ones, keep the recorded targeting and restrict the rows to what the study ran.
   Keep `path_method` and the earlier check in `survival/diagnostics.py:1405`, whose reason is more specific.
5. **`CalibrationScope` (INT:948).** Add `decisions`, `horizons` and `survival_models`, frozen in
   `__post_init__`. Add them after "node count" in `mismatches`, in the same place in `plain_mismatches`, and
   in `describe` and `plain_scope`, so the "nearest fits studied" text shows what the fit is compared to.

   | axis | `mismatches` | `plain_mismatches` |
   | --- | --- | --- |
   | `decisions` | `treatment decision count 1` | `1 treatment decision` (plural for others) |
   | `horizons` | `horizon 1` | `an estimate at another time (time point 1)` |
   | `survival_models` | `survival model 'hazard'` | `another survival model (hazard)` |

   In plain text, `iterated_mean` prints as "iterated mean". A `None` value prints as "no treatment decisions",
   "an estimate with no single time" and "no survival model".
6. **Rows.**

   | rows | decisions | horizons | survival_models | targeting_schemes | weighted |
   | --- | --- | --- | --- | --- | --- |
   | L1 | {2} | {2} | {"iterated_mean"} | {None} | {False} |
   | S1, I1, B1, B2, B3, SN1 (both instruments) | {2} | {2} | {None} | {None} | {False} |
   | E4 | {1} | {5} | {"hazard"} | {"iterative"} | {False} |
   | four `LTMLE` path rows | {1} | {None} | {"hazard"} | {None} | {False}, already set |

   Read each value from the study's declaration, not from this table, and let T3 check the two agree.
   Say "two treatment decisions" in the sentence of `_longitudinal_rows` (now "two treatment nodes"), and
   add "iterated-mean" to L1's.
7. **`check_scope_containment` (INT:3427).** For a row whose `nodes` names a number, the five axes join the
   categorical product, so each must be restricted and jointly recorded by a passing cell. Rows of the band study
   are exempt, with the reason of section 1 in the comment. Insert this before the `placebo` branch;
   X264 inserts after it.

## 4. Tests

New module `tests/unit/test_longitudinal_verdict_scope.py` (library tier), unless noted. Fits use GLM, small `n` at
or above each row's floor, and one shared fixture per fit.

- **T1, the borrowers.** Each fit in the section 0 table gives `rung == "L0"`, `passed is None`, `bool(report)`
  raises `TypeError`, a finite statistic and p-value, and text that names its own unmet condition. For the E-value
  fits, `limit_descriptive` is true, `limit` is unchanged, and the condition is named.
- **T2, the controls.** The two measured fits keep `L2`; the placebo keeps a Boolean `passed`, and the E4
  limit is not descriptive. The six end-of-study rows keep `L2` on their study fits (extend the existing
  `_ipw_placebo` test; the others through `fit_configuration` and `resolve` on one study draw each).
- **T3, containment.** In the three registry tests (`..._longitudinal_registry`, `test_longitudinal_calibration_registry`,
  `test_sensitivity_limit_coverage_registry`) fill the new facts, which `cells.csv` predates, from the
  study's declaration, and pin them with `fit_configuration` on one fresh study fit per cell. Never fill
  them from the row under test.
- **T4, mutation controls.** For each of the five axes on L1 and on E4: dropping the restriction, and widening it
  by one unmeasured value, each make `check_scope_containment` report that axis.
- **T5, one axis at a time.** From the measured configuration of L1 and E4, changing only one of the five values
  loses the licence and `mismatches` names that axis alone.
- **T6, plain text.** `test_check_summaries.py`: three new `AXIS_WORDS` entries and cases that reach them.
- **T7, the band exemption.** `refute` refuses a placebo on a held dose with a covariate band. The band
  study's rows are the only ones the containment exemption skips.
- **T8, records.** Weighted and unweighted longitudinal fits record `weighted` correctly; a repeated-outcome fit
  and an MSM coefficient record a horizon or `None` without raising.

Also run `test_longitudinal_refutation`, `test_evalue_part_g`, `test_refutation_gate`, `test_check_summaries`,
`test_plotting_evalue`, the band registry tests unchanged, and the summary fixtures and tutorial tests that print a
longitudinal placebo or an E-value.

## 5. Studies

No run, no CPU-hours. Every named study is *unaffected*: no fit, draw, statistic, threshold or verdict of a cell
changes, and each row still covers its own cells (T2, T3). `asdict` in the study modules would add columns to a
future `cells.csv`; committed artifacts are not rewritten. Check that no design test compares the column list.

Measuring the hazard and held-treatment placebos would let them read a verdict again. That is a new feature,
not part of this fix; the row's close proposes it to the coordinator.

## 6. Plots and assessment

No new result class, method, engine, option, estimand or support key, so no `KINDS` or plot matrix entry. The
placebo and negative-control tests and the E-value limit change eligibility as in section 3. Every other
refutation, sensitivity and validation operation resolves rows whose scope is not edited: point rows leave the
new axes unset. `plotting` marks a descriptive E-value limit already (`test_plotting_evalue.py`).

## 7. Docs

- `validation-methods.md`: the axis list ("A `CalibrationScope` has these axes"), the longitudinal placebo and
  negative-control table lines, and the `time_to_event` line of the E-value table with its paragraph.
- `method-evidence/refuter-calibration-longitudinal.md`: the limitations line "Two nodes, two arms and GLM nuisances
  only", which also says wrongly that another learner prints no verdict; say two decisions, the time and the iterated mean.
- `method-evidence/evalue-limit-coverage.md`: the `time_to_event` line of "Result": iterative targeting, one
  held baseline treatment, t = 5, unweighted.
- Search the user guide and notebooks for text that promises a verdict on these fits. Then run
  `tests.docs_impact` and `nox -s docs`. The roadmap has no X320 entry.

## 8. Order, and coordination with X264 and X276

1. Branch from current main. If X264 or #1281 has merged, it is already in the base.
2. Commit failing T1, then sections 3.1 to 3.4, then 3.5 to 3.7, then docs.
3. X264 edits other lines of the same file: the end of both dataclasses, `_band_rows`, `resolve` and the
   containment check after the placebo branch. Before the PR, do a throwaway merge with `audit/x264` and run
   both rows' targeted tests on it. Whichever row merges second merges main and repeats that run.
   Do not push to `audit/x264`.
4. Implementation review, docs review, PR, merge on a green head.

## 9. Open questions

None that block. Two choices a reviewer may contest, with the reason for each:

- *Horizon, targeting and weights are included* although the scope names only the survival model and the nodes. They
  are the same omission in the same function and the same rows, and leaving them would keep unmeasured verdicts.
- *Separate axes, not a longer method name* such as `LTMLE:iterated_mean`. The unmet condition then prints by
  itself, and rows of the other classes get the decision and time checks too.
