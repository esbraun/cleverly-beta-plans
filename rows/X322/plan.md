# X322 License a verdict only for the weights, declared targets and targeting settings its study ran
Rev 2, 2026-12-23

Code is cited at cleverly-tmle main `ceddc6a3`. `INT` is `src/cleverly/validation/_interpretation.py`.

## 0. What was rechecked, and sources

[scope.md](scope.md); `rows/X320/plan.md` at plans `17263d3`; X321's plan rev 3 (branch `claude/project-thread-y8kcrg`); the
study modules and the committed `cells.csv` of the rows below. No paper is invoked: the row corrects which fits a
recorded result may speak for. `guide/decisions.md`, the study pages and the row archive record no decision to cover weighted fits.

The finding holds, and it is wider than the scope says. [probes/borrow.py](probes/borrow.py) (`point`, `band`, `ovb`) and
[probes/small.py](probes/small.py) give:

| # | finding | evidence |
| --- | --- | --- |
| 1 | Weighted fits read `L2` on rows whose cells ran none | placebo on T1, T2, C1, D2, PJ1, LJ1; negative control on T1, T2; omitted-variable limits on every measured parameter of O1 to O5. `refute()` itself returns `L2`, `passed=True` for weighted PJ1 and LJ1 |
| 2 | Any modified treatment policy reads LJ1 | +1.0 at each node (cell: +0.25), and +0.25 at node 1 only. Both kinds read `policy and policy` |
| 3 | A measured **name** licenses another policy | PJ1's kind is `ate_policy[up vs natural course]`, and `up` is the user's text. A +1.5 shift named `up` reads `L2`, `passed=True` |
| 4 | The same defect on three omitted-variable rows | O3: another density named `coin`, against a static 0 named `always`. O5: a +2 shift named `+1`. O4: `msm[W2]` of a model that also holds `W1` |
| 5 | Another static plan reads the longitudinal rows | `SDR` of (1, 0) against (0, 0), (1, 1) against (1, 0), and (1, 0) against (0, 1): `L2`, `passed=True`. The cells ran (1, 1) against (0, 0) |
| 6 | O5 names no density ratio method | the same fit with the classifier ratio reads `L2`; the cells used the density route |
| 7 | A point fit records no update rule | O1 with `targeting="one_step"`, `fluctuation="linear"` or `target_weights=True` reads `L2` |
| 8 | The three small points of the scope | section 3.7 |

Findings 5 to 7 come from [plan-review.md](plan-review.md). Its scripts are in [probes/review/](probes/review/); `proto.py` is a working prototype of
the policy text, and `patch.py` one of the axis.

**Rows that leave `weighted` unset**, and what their cells ran:

| rows | cells ran weights? | after |
| --- | --- | --- |
| 8 point rows (T1, T2, C1, D1, D2) | no (`cells.csv`, `weighted`) | `{False}` |
| PJ1, LJ1 | no | `{False}` |
| `ovb_limit` O1 to O5, `evalue_limit` `stratum`, `msm_bound_limit` SH1, SH2 | no | `{False}` |
| 13 tilt rows without `+weighted` | no | `{False}` |
| 4 tilt rows with `+weighted` | yes, `exp(0.5 W1)` | `{True}` |
| 2 continuous-time refuter rows, 4 censored PIT rows | no; the engine takes no `weights=` | `{False}` |
| 6 exact rows (`generated_outcome`, `plasmode`) | exact reference | stay unset (section 2) |

## 1. Scope

Ships: `weighted` on every row that is not exact; a new axis, `targets`, that says what a declared policy, regime, plan or working
model does; the update rule of a point fit on the `procedures` axis; the density ratio method on O5; LJ1 restricted on every longitudinal axis; the containment check made strict; the three small points. A fit
outside keeps its numbers, reads `L0`, has `passed=None` (or a descriptive limit), and names the condition.

Findings 4 to 7 are included, though the scope names only weights, PJ1 and LJ1: they are one defect, a declaration that the
configuration does not record, in the same rows, and a defect is fixed in the row that finds it (`guide/science.md`).

Out of scope: levels, strengths and model width (X321); hazard and held-treatment placebo cells (X324); any number the package
prints; any new refusal. Stratum names such as `rr[V=0]` stay: the level of a modifier is part of the law, and no row checks the law.
Declared propensity bounds stay off the axes, as in X320: a bound that binds changes the inference status, which is an axis.

## 2. Theory

A placebo's null is exact with weights and under any policy. What a cell measured is the size and power of the `t` rule across
refits that share one sample, or the coverage of one interval. Both depend on the spread of the influence
curve, which weights, the density ratio of the policy and the working model all change. No argument in the library carries a rate
across them, so none is claimed. Nothing says that the borrowed verdicts were wrong; their rates are unmeasured.

The exact rows stay as they are. Their bias, standard-error and coverage statements are about i.i.d. draws given
the held design, and the weights are part of that design. `plasmode` refuses weights.

Constant weights fit the unweighted estimator (`CausalData.is_weighted`, `data/causal_data.py:1424`), so they keep the unweighted verdicts.

**How exact is a policy's identity?** The axis holds the size of the shift in the dose's own units, as `incremental x2` and the row
name `+1` do now. A fit on a rescaled dose loses the verdict. That is the conservative error.

No interval ships, so the linear-remainder check does not apply. No nuisance learner is read.

## 3. Code

1. **`FitConfiguration.target: str | None`** (INT:188), after `procedure`. It is `None` when the estimand reads no declared
   policy, regime, plan or working model, such as `ate` or a blip coefficient. `UNNAMED = "unnamed"` stands for one that cleverly cannot describe; no row may hold it.
   One helper, `declared_target(result, estimand)`, sets it in `fit_configuration` and `_longitudinal_configuration`.
   It builds each reported name from the declared labels and compares whole names. It never splits a name, and no match or two matches
   give `UNNAMED`. A contrast joins its two texts in sorted order with " and ", as `regimen_kinds` does.
2. **A modified treatment policy** (`policies=`, or a longitudinal regimen with `is_mtp` nodes):
   - `natural course` when `is_identity_policy` (`interventions/policy.py:1425`).
   - Otherwise evaluate the one deterministic branch (`policy_branches`, `:2247`) on the recorded doses and the policy frame.
     Point rows come from `recorded_dose_rows` (`:3145`); node rows are those uncensored and event-free before the node, with
     `data.policy_frame(time)`.
   - The text is `shift +<d>` when every moved row moves by one `d` (relative tolerance 1e-9, printed with `:.9g`) and no row is
     held. When rows are held, the held rows must be the ones that a cap explains: a moved row has `a + d <= U` and
     a held row has `a + d >= U`, to that tolerance. `U` is the numeric cap of a `Shift` (`shift +1 capped at 3`), else the
     upper end of a declared support with a callable bound (`band-capped shift +0.5`).
   - A regimen takes the text only if every node gives the same one: `band-capped shift +0.25 at every node`. If every
     node is the natural course, the text is `natural course` alone.
   - Everything else is `UNNAMED`: two or more random branches, a tuned or fitted policy, a scale, a policy that moves no
     recorded dose but is not declared an identity, an evaluation that raises.
   - **Tolerance.** `(a + d) - a` is not `d` in floating point, so an exact comparison loses every measured fit. Sizes agree within
     `1e-9 * max(|d|, |a|)`, with `d` the median move. The held-row rule allows `1e-9 * max(1, |U|)`. With these scales PJ1, LJ1 and O5 keep
     one text on 1,000 draws each, and with doses placed on the knee.
3. **A longitudinal regimen without such nodes.** A static plan reads `static (1, 1)`, one arm code per decision, with codes in the order of the
   declared levels, so a user's labels do not matter. The structural static regimen reads the same. A plan of one scalar odds tilt
   reads `incremental x2`, as `regimen_kinds` prints it. A rule, a density, a mix of kinds and a learned regimen read `UNNAMED`.
4. **A point regime** (`interventions=`): from the evaluated table `nuisance.regimes.values`, shape `(n, K, R)`, not from its class.
   A column that is constant over rows reads `density (0.3, 0.7)`, in arm order; a static arm reads `density (0, 1)`. A table that varies
   by row is `UNNAMED`. The learned-rule value reads `None`. A learned-rule contrast reads its comparator: `density (1, 0)`, or
   `natural course`, which is not in that table and is read from `extra["learned_rule"].natural_course`.
5. **A working model** (`msm=`): `linear model, 1 modifier, interactions, identity link, no projection weights` when the design's exact
   type is `_LinearDesign` (`msm.py:665`), read from its fields. `terms` must equal the
   terms that `MSM.linear` builds from the same fields; otherwise a swapped name passes the coefficient of `a` off as `msm[W2]`. Any other model is `UNNAMED`.
6. **`CalibrationScope.targets`** in `__post_init__`, `mismatches` (after "procedure"), `plain_mismatches`, `describe` and `plain_scope`.

   | fit | `mismatches` | `plain_mismatches` |
   | --- | --- | --- |
   | a text | `declared target 'shift +2'` | `another policy, plan or working model (shift +2)` |
   | `UNNAMED` | `declared target 'unnamed'` | `a policy, plan or working model cleverly cannot describe` |
   | `None` | `declared target None` | `no declared policy, plan or working model` |

7. **The small points.**
   - One name per fit. `path_method` (INT:1054) already calls `SurvivalDRTMLE(guard=())` `LTMLE`. `_longitudinal_axes` takes the same
     rule for that one case, so the identical fit keeps E4's limit (the estimate and its SE agree exactly in the probe).
   - `_targeting_settings` (INT:695) then compares with the defaults of the class the fit is named after. An unguarded fit is compared with
     `LTMLE` (`max_iter=20`), not with `SurvivalDRTMLE` (200). A guarded one keeps its own class's defaults,
     so a guarded `max_iter=100` still reads "looser targeting": it is looser than that class's default, and no row covers the class.
   - `regimen_kinds` returns `None` both for an estimate with no plan and for an ambiguous label. The caller gives an
     ambiguous label `"unnamed"`. Plain text: `None` reads "an estimate of no single treatment plan", and `"unnamed"` keeps "treatment
     plans cleverly cannot name".
8. **The update rule of a point fit.** `fit_configuration` sets `procedure` from `result.config.targeting_spec`, joined by ", ", and `None` at the defaults of
   `TargetingSpec`: `one-step targeting`, `linear fluctuation`, `target weights`, `prediction bounds` (`alpha`), and
   `looser targeting` by the rule of `_targeting_settings` (a larger `tol`, a smaller `max_iter`, another `stopping`, or a `step_bound` that did not converge). `iterate` and
   `step_search` stay unrecorded: they reach the same solution. A method with no such spec records `None`. Every measured point cell reads `None` (E3
   ran `max_iter=100`, which is not looser).
9. **Rows.** `weighted` as in section 0. Every point, band-point, omitted-variable, stratum E-value, marginal, tilt, learned-rule and reassignment row takes
   `procedures={None}`. O5 takes `ratio_routes={"density"}`. `targets`:

   | rows | `targets` |
   | --- | --- |
   | PJ1 | {"band-capped shift +0.5 and natural course"} |
   | LJ1 | {"band-capped shift +0.25 at every node and natural course"} |
   | O3 | {"density (0.3, 0.7)", "density (0, 1) and density (0.3, 0.7)"} |
   | O4 | {the text of item 5} |
   | O5 | {"shift +1 capped at 3", "natural course and shift +1 capped at 3"} |
   | S6 | {"density (1, 0)", "natural course"} |
   | L1, S1, B1, B2, B3, SN1 | {"static (0, 0) and static (1, 1)"} |
   | I1 | {"incremental x1 and incremental x2"} |
   | E4 | {"static (0)", "static (1)"}: the log ratio of the reversed pair is the same estimate with its sign changed, so one cell measures both |
   | every other row that is not exact | {None} |

   LJ1 also takes decisions {3}, horizons {3}, survival_models {None}, regimens {"policy and policy"}, procedures {None} and
   targeting_schemes {None}. PJ1 takes the point values, as T1 does. Read each value from the study's fit, not from this table.
   Row sentences and `_BAND_CELLS` text say "unweighted" and name the shift.
10. **`check_scope_containment`** (INT:4220). `weighted`, `targets` and `procedures` join the axes of every row, and `ratio_routes` those of every row with a continuous
   treatment. The `_BAND_STUDY` exemption goes, so
   LJ1 is checked on the seven longitudinal axes too. The function refuses `UNNAMED` in a row.
11. **The rule and the axis must agree on weights.** `sensitivity/missingness.py:744` and `sensitivity/marginal.py:1671` add `weighted` when a
   weights column is *named*. With constant weights that gives the rule `level+weighted` and the axis `False`, which no row
   covers after item 9. Both read `data.is_weighted` instead. A constant-weight fit then takes the unweighted rule, which is the estimator it ran.
12. **`resolve`** keeps its ranking. The comment on it, and `_design_mismatches`' docstring, say that a band row names fewer axes;
    update both.

## 4. Tests

| id | claim | mutation control |
| --- | --- | --- |
| T1 | every fit of findings 1 to 7 reads `L0` with `passed=None` or a descriptive limit, finite numbers, and its own condition in both texts. The band and one point case go through `refute()`, O1 and O5 through `omitted_variable_bounds` | red on main (commit it first) |
| T2 | every measured cell reads on fixed seeds what it reads on main: T1, T2, C1, D1, D2, PJ1, LJ1, the seven longitudinal cells, O1 to O5, E3, E4, SH1, SH2, S1 to S7, each tilt scenario. All are licensed but two, which main withholds already as `sparse_arm_plugin`: O2 at `Z = 1` and E3 `rr[V=2]` | |
| T3 | constant weights of 1 and of 3 keep the unweighted verdict on T1, SH2 and a tilt | restore `weights_name` in item 11 |
| T4 | every row that is not exact names `weighted`, `targets` and `procedures`, and they equal what its cells ran | on the row: drop each, and widen each by an unmeasured value. **On the record, per study: set the recorded value to `True`, or to another text; the check must fail** |
| T5 | from each measured configuration, changing only `weighted`, `target`, `procedure` or (O5) `ratio_route` loses the license and names that axis alone | |
| T6 | the policy text: `Shift`, `Shift` with a cap, the same map as a `ModifiedPolicy`, a banded one, a shift applied to a subgroup, two shift sizes, doses exactly on the knee, a cap at 0, a scale, a randomized policy, a tuned cap, a no-op | a subgroup shift must read `UNNAMED`: drop the held-row check and it reads `band-capped` |
| T7 | regimes: static, constant density, density that varies by row, natural course; models: with and without interactions, a log link, swapped `terms`, a hand-written design; plans: static of one and two decisions, string labels, a tilt, a rule | compare no `terms` |
| T8 | swapping reference and policy on LJ1 keeps the verdict and the p-value; a label holding " vs " is matched whole | |
| T9 | `SurvivalDRTMLE(guard=())` at `max_iter` 200, 100 and 20 licenses E4's limit; at 5 it reads "looser targeting"; a guarded fit never takes the name `LTMLE` | |
| T10 | plain text for a blip coefficient, `ey_reference` and an ambiguous label | |

- **A default must not stand in for a record.** `FitConfiguration.weighted` defaults to `False`, and `target` and `procedure` to `None`, which are the expected values of most
  rows. Today no point, continuous-time or PIT registry test passes `weighted`, so a cell that ran weights would pass. Each registry test's cell builder passes all three
  explicitly: `weighted` from the study's `cells.csv` column where it exists, everything else from a fresh study fit per cell. The record mutations of T4 prove it.
- `check_scope_containment` cannot read a coverage row, which has no power cell. T4 reads those from the `weighted` column of the study's
  `cells.csv`, and for the tilt study, which has none, from `SCENARIOS[...].weighted`. A fresh study fit per cell supplies
  the rest, as X320 did for its axes. Never fill either from the row under test.
- `tests/unit/test_longitudinal_verdict_scope.py`: `test_only_the_band_rows_escape_the_design_axes` becomes the opposite claim. `OTHER` and
  `_licensed_fits` gain LJ1 and `target`. The witness at the end of `test_an_unrelated_fit_is_compared_with_its_own_kind_of_study` (`own > panel`)
  can stop holding, because LJ1 now names as many axes; find a fit for which the count alone still picks the wrong row, or remove the design key from `resolve` if none exists.
- `AXIS_WORDS` in `test_check_summaries.py` gains the new axis. Synthetic rows and cells in `test_refutation_gate`, `test_censored_pit` and
  `test_learner_assessment_reassignment_design` need the new fields; no assertion there is weakened.
- Also run the registry tests of every edited row, `test_refutation_gate`, `test_band_placebo`, `test_omitted_variable_part_g`,
  `test_evalue_part_g`, `test_marginal_sensitivity*`, the missingness tilt tests, and the summary fixtures and tutorials that print a verdict on a weighted fit or a policy.

## 5. Studies

None, and no CPU-hours. No fit, draw, statistic, threshold or cell verdict changes, and each row still covers its cells (T2, T4). `cells.csv` files are
not rewritten. Measuring weighted placebos would be a feature; propose it to the coordinator at the close.

## 6. Plots and assessment

No new result class, method, engine, option, estimand or support key. The placebo, the point negative control, the omitted-variable, E-value and
marginal limits and the tilt intervals change eligibility as above. Their readers already print a descriptive reading. No plot changes its marks.

## 7. Docs

- `validation-methods.md`: the axis list ("A `CalibrationScope` has these axes"), the placebo and negative-control lines of the
  verdict table (point, band), and the omitted-variable, marginal, E-value and tilt scope text.
- The Limitations of the evidence pages: `refuter-calibration-point`, `refuter-calibration-band` (it says that LJ1 "covers any regimen contrast at three
  nodes" and that a policy with another name prints no verdict; both become false), `ovb-limit-coverage` ("The scope names the measured
  parameters"), `evalue-limit-coverage`, `marginal-bound-limit-coverage`, `missingness-tilt`.
- `docs/user-guide/refutation.md`: it says that weighted rows put a longitudinal fit outside its study, and says nothing of a point or band fit.
- `docs/examples/sampling-weights.ipynb`, `msm-projections.ipynb` and `plots.ipynb` use weights, and `sequential-pricing.ipynb` prints a band placebo's reasons:
  check their stored outputs.
- `method-evidence/refuter-calibration-longitudinal.md`: name the two static plans.
- `tests.docs_impact`, then `nox -s docs`. The roadmap has no X322 entry.

## 8. Order, and other rows

1. T1 red; items 1 to 6; items 7 and 8; items 9 to 12; docs. One PR.
2. **X321** edits `_sg_rows`, `_lr_rows`, `_sh_rows` and `_sg_scope`, and turns `VerdictEvidence.study` into `studies`. It has no code on a branch
   yet. The changes combine without conflict of meaning: it adds `levels` and `strength_max`, this row adds `weighted`, `targets`, `procedures` and, on O5, `ratio_routes`. Whichever merges
   second merges main and reruns both rows' targeted tests. This row is smaller and needs no study, so it should merge first.
3. X274 (`_support*.py`) and X318 (structural inference) touch none of these files.

## 9. Open questions

None that block. Choices a reviewer may contest:

- *A separate axis, not a longer `regimens` text.* Point fits have no regimens, and `regimen_kinds` reads no data.
- *Describe what the policy did to the recorded doses, not its declaration.* A `ModifiedPolicy` holds functions, which have no stable
  text (`describe_policy`), and a name is the user's.
