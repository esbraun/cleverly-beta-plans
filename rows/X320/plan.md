# X320 Match longitudinal verdicts to the survival model and treatment design their study measured
Rev 4, 2026-12-23

Code anchors are cleverly-tmle `ac229ecbc` (main). `INT` is `src/cleverly/validation/_interpretation.py`.

## 0. Sources read

- [scope.md](scope.md), and `rows/X276/plan-review-2.md`, finding 1.
- The two studies whose rows are borrowed: `tests/studies/refuter_calibration_longitudinal.py` (cells
  L1, S1, I1, B1, B2, B3, SN1; columns at 473-487, estimators at 490-560) and
  `tests/studies/evalue_limit_coverage.py` (cell E4), which fits `canonical_point_survival_hazard.fit`.
  Their pages in `docs/technical-reference/method-evidence/`.
- X264 (rev 2 via `git show 8c03ea7b1def:rows/X264/plan.md`; library branch `audit/x264` @ 75fbf84b9e6) and the open X276 PR #1281.
- No paper is invoked. The row corrects which fits a recorded result is allowed to speak for.

**Confirmed on main** with [probes/probe.py](probes/probe.py) and [probes/edge.py](probes/edge.py); the last eight
lines are measured in [plan-review.md](plan-review.md), findings 1 to 3, and [plan-review-2.md](plan-review-2.md), finding 7. Each
fit below reads rung `L2`, and each placebo reads `passed=True`:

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
| `LTMLE` and `SDR`, and LJ1's fit, with `repeats=3`, placebo | L1, S1, LJ1 | one split |
| `LTMLE`, a dynamic or stochastic regimen against `never`, placebo | L1 | two static regimens |
| `IPSI` at odds 5, placebo | I1 | odds 2 against the natural course |
| Horvitz-Thompson `SequentialIPW`; `ParametricGFormula(n_draws=2)`; blips on `W1`, placebo | B2; B3; SN1 | Hajek; 10 draws; intercept blips |
| weighted `StructuralNestedMean`, placebo | SN1 | unweighted |
| declared censoring probabilities | L1, E4 | estimated censoring |
| hazard `LTMLE`, `hazard_pooling="pooled"`, E-value limit | E4 | a hazard per node |
| `LTMLE(isotonic=True)` or `LTMLE(node_bounds=...)` | L1, E4 | neither |

The measured controls also read `L2`: iterated-mean with 2 decisions at t = 2, and hazard with
iterative targeting at t = 5.

**Cause.** Two builders make the configuration of a longitudinal fit: `_longitudinal_axes` (INT:557-598) and, for
`StructuralNestedMean`, `structural_configuration` (`validation/_structural_refute.py:248-321`). Both record the
method as the class name and `nodes` as `data.n_times`, the number of visits. Neither records the facts in the
table, and both leave `weighted` at its default `False` on a weighted fit, which is wrong. `_longitudinal_axes`
also drops `repeats`, which `structural_configuration` writes. The study's own page already says that another
regimen kind, other blips and another number of draws print no verdict.

## 1. Scope

Ships: the facts of section 3 recorded on every longitudinal fit, and the 13 rows of the longitudinal refuter study,
the E4 row and the four `LTMLE` path rows restricted to the values their cells ran. A fit outside keeps
its numbers, reads `L0`, has `passed=None`, and names the unmet condition through the existing text.

Out of scope, each with its reason:

- **`_band_rows` and `test_refuter_calibration_band_registry.py`: owned by X264, not edited here.** Of the
  new facts, three cannot differ on LJ1: its outcome is end-of-study, so there is no survival model or
  hazard and the contrast always reads the last node. A held dose with a covariate band is refused by
  `refute` before any refit, and a held dose with a constant support takes the `markov` draw, which LJ1 does
  not cover. `repeats` does borrow LJ1, and section 3.2 closes that with no edit to the row. **Weights and other
  regimens can still borrow LJ1. X322 owns both.**
- **Weights on point-treatment and band rows: [X322](../X322/scope.md).**
- `horizons=`, a further static regimen, `iterate`, `max_iter` and `alpha_sig` leave the contrast and its estimating equations
  as they were, so no axis records them. Learners are not an axis by the X129 decision.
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

1. **`FitConfiguration` (INT:181-300).** Add after `nodes`, each defaulting to `None`. Put them there and not
   at the end, where X264 appends `ratio_route`.

   | field | value |
   | --- | --- |
   | `decisions: int` | `data.n_decisions` (`longitudinal/data.py:2384`): 1 when one baseline treatment is held |
   | `horizon: int` | the node whose outcome the estimand reads: `(result.parameter_index or {}).get(estimand)`, third entry; `None` with no entry |
   | `survival_model: str` | `result.config.survival_model` on a survival or competing-risk outcome; `None` otherwise |
   | `regimens: str` | the kinds of the regimens the estimand reads, item 4 |
   | `procedure: str` | the settings of the method that change its refits, item 5 |

2. **Fields that exist, in `_longitudinal_axes`.** `weighted=bool(data.is_weighted)`.
   `targeting=result.config.targeting` when `survival_model == "hazard"`, else `None`: `one_step` is refused on the
   iterated mean, and the other classes record a value they do not use. `cross_fitting` becomes
   `folds=k,repeats=R` when `R > 1`, as the field's docstring says. `_plain_cross_fitting` (INT:3212) splits on the first `=`,
   so teach it the form: "out-of-fold predictions in 5 folds, repeated 3 times". Update the docstrings.
3. **Facts of one estimand, in `_longitudinal_configuration` (INT:541).** `horizon` and `regimens`. Also
   `known_mechanism` becomes true when `result.mechanism.known_censoring_nodes` is not empty. Set that here and not in
   `_longitudinal_axes`, because the path builder has its own rule for each clock. `no_censoring_nodes` is not a
   declaration and does not count. The flag then speaks for two models, so its plain text becomes "a declared treatment or
   censoring model" for `True` and "no declared treatment or censoring model" for `False`. Update the field's docstring.
4. **`regimens`.** One helper, `regimen_kinds(regimens)`, in `INT`. Find the regimens by matching the index label
   against the labels `a` and `f"{a} vs {b}"` of `result.config.regimens`; never split the label, which is the user's text.
   No unique match gives `None`. The kind of one regimen is
   - `static`: a `Regimen`, or the structural `_StaticRegimen`. `_resolve_one` already stores a constant `DynamicRegimen` as a
     `Regimen`;
   - for a `DynamicRegimen`, by its predicates (`regimen.py:343-424`; no other class has them): `dynamic` for `is_rule`,
     `stochastic` for `is_policy` (a known density), `policy` for `is_mtp` (a modified treatment policy), and
     `incremental x<delta>` for `is_tilt` with the same scalar at every decision. Constants may stand beside a rule, a density or a
     policy; two of those together are `mixed`;
   - `mixed` for a tilt that differs by decision, a mapping tilt, and any other class, `LearnedRegimen` included.

   `x1` is the natural course. Print a tilt so that 2 and 2.0 agree and 2.0000001 does not round to them.
   **A contrast's value ignores its direction: sort the two kinds and join them with " and ".** Swapping the reference changes the
   sign of the estimate and of every refit, and the `t` and `z` rules are two-sided, so the p-value is the same. `IPSI` without
   `reference=` reports the reverse of I1's contrast. A held design's config holds one decision, so nothing is counted twice.
5. **`procedure`.** `SequentialIPW`: `config.normalization`. `ParametricGFormula`: `draws=<n>`, from `estimator.n_draws`.
   `StructuralNestedMean`: `intercept blips` when `config.nodes[i].features` is empty at every decision, else `feature blips`.
   A hazard fit: `hazards by node` or `pooled hazards`, from `estimator.hazard_pooling`. `None` elsewhere.
   `_longitudinal_configuration` then appends `isotonic` when `config.isotonic` and `node bounds` when an entry of
   `config.node_bounds` differs from the full range (0, 1), joined by ", ". The path readings must not see these two:
   neither changes an initial hazard (review 3 found them bit-identical, binding bounds and pooled hazards included).
6. **`structural_configuration`.** `decisions=int(data.n_decisions)`, `horizon=int(data.n_times)` (one end-of-study
   outcome), `survival_model=None`, `targeting=None`, `weighted=bool(data.is_weighted)`, `procedure` from item 5, and
   `regimens` from the result's `static_regimens` (the class takes only static ones): `static` or `static and static`,
   and `None` for a blip coefficient. This result has no `parameter_index` and its config no `survival_model`, so do not
   share the expressions of items 1 to 3. An error here is swallowed by `_read_configuration` (`refute.py:4579`).
7. **`path_calibration_configuration` (INT:836).** The path readings take draw 1 of the initial hazards and have no
   estimand. So `horizon`, `regimens` and `targeting` are `None`, and `cross_fitting` stays `folds=k` with
   repeats. `procedure` stays, because pooling changes the initial hazards. Keep the clock rule for declared censoring,
   `path_method`, and the earlier check in `survival/diagnostics.py:1405`, whose reason is more specific.
8. **The E-value needs no edit.** `_limit_reading` (`sensitivity/evalue.py:1373`) reads the numerator alone, and that is enough:
   `_select_survival` (`evalue.py:837`) refuses a pair that is not two static regimens.
9. **`CalibrationScope` (INT:948).** Add `decisions`, `horizons`, `survival_models`, `regimens` and `procedures`,
   frozen in `__post_init__`. Add them after "node count" in `mismatches`, in the same place in `plain_mismatches`, and in
   `describe` and `plain_scope`, so the "nearest fits studied" text shows what the fit is compared to. Add node count, weights and targeting to those two as
   well, which they omit today, and leave out an axis whose only covered value is `None`.

   | axis | `mismatches` | `plain_mismatches` | for `None` |
   | --- | --- | --- | --- |
   | `decisions` | `treatment decision count 1` | `1 treatment decision` (plural for others) | `no treatment decisions` |
   | `horizons` | `horizon 1` | `an estimate at another time (time point 1)` | `an estimate with no single time` |
   | `survival_models` | `survival model 'hazard'` | `another survival model (hazard)` | `no survival model` |
   | `regimens` | `regimen kinds 'dynamic and static'` | `other treatment plans (dynamic and static)` | `treatment plans cleverly cannot name` |
   | `procedures` | `procedure 'pooled hazards'` | `another setting (pooled hazards)` | `no such setting` |

   `iterated_mean` prints as "iterated mean". The existing targeting phrase gets words for `None`: "no hazard targeting".
10. **Rows.** All take `weighted={False}`.

    | rows | decisions | horizons | survival_models | targeting_schemes | regimens | procedures |
    | --- | --- | --- | --- | --- | --- | --- |
    | L1 | {2} | {2} | {"iterated_mean"} | {None} | {"static and static"} | {None} |
    | S1, B1 | {2} | {2} | {None} | {None} | {"static and static"} | {None} |
    | I1 | {2} | {2} | {None} | {None} | {"incremental x1 and incremental x2"} | {None} |
    | B2 | {2} | {2} | {None} | {None} | {"static and static"} | {"hajek"} |
    | B3 | {2} | {2} | {None} | {None} | {"static and static"} | {"draws=10"} |
    | SN1 | {2} | {2} | {None} | {None} | {"static and static"} | {"intercept blips"} |
    | E4 | {1} | {5} | {"hazard"} | {"iterative"} | {"static"} | {"hazards by node"} |
    | four `LTMLE` path rows | {1} | {None} | {"hazard"} | {None} | {None} | {"hazards by node"} |

    Read each value from the study's declaration, not from this table; T3 checks the two agree. The sentence of
    `_longitudinal_rows` says "two treatment decisions" and names the measured setting of L1, I1, B2, B3 and SN1.
11. **`check_scope_containment` (INT:3427).** For a row whose `nodes` names a number, the five new axes,
    `targeting_schemes` and `weighted` join the categorical product, so each must be restricted and jointly recorded by a
    passing cell. Rows of the band study are exempt; the comment names X322. Insert this before the `placebo` branch;
    X264 inserts after it.
12. **The nearest row in `resolve` (INT:3110).** LJ1 leaves the new axes unset, so an unrelated fit can now lie nearer to it
    than to L1. Order candidates first by the mismatches on method, outcome family and treatment kind, then by all of them.
    `fit` can be `None`, so give that a constant first key. Update the comment there and the docstring at
    `test_refutation_gate.py:291`. This changes the explanation only. X264 rewrites the same `min`; keep both keys when merging.

## 4. Tests

New module `tests/unit/test_longitudinal_verdict_scope.py` (library tier), unless noted. Fits use GLM, small `n` at
or above each row's floor, and one shared fixture per fit.

- **T1, the borrowers.** Every fit in the section 0 table gives `rung == "L0"`, `passed is None`, `bool(report)`
  raises `TypeError`, a finite statistic and p-value, and text that names its own unmet condition. For the E-value
  fits, `limit_descriptive` is true, `limit` is unchanged, and the condition is named. Assert that an E-value whose
  denominator alone is not static is refused. Assert the declared-censoring text. Add the text check of a weighted one-step hazard fit with 3 visits and n = 9,000, which must be
  compared with L1 and not with LJ1.
- **T2, the controls, through the shipped calls.** The study fit of each of the seven cells keeps `L2` and a Boolean
  `passed` on its placebo, and the six end-of-study ones on their negative control. E4's limit at t = 5 is not
  descriptive. A path fit with `repeats=2` keeps the resolution of the same fit at `repeats=1`. A constant
  `DynamicRegimen` keeps L1's verdict. I1's fit with no `reference=` keeps its verdict, with the p-value of the reversed contrast. L1's fit with
  `node_bounds` at the full range (0, 1) keeps its verdict. If #1281 has merged, its empty-guard fit keeps its path resolution.
- **T3, containment.** In the three registry tests (`..._longitudinal_registry`, `test_longitudinal_calibration_registry`,
  `test_sensitivity_limit_coverage_registry`) fill the new facts, which `cells.csv` predates, from the
  study's declaration, and pin them with `fit_configuration` on one fresh study fit per cell. Never fill
  them from the row under test.
- **T4, mutation controls.** For each new axis, `targeting_schemes` and `weighted`, on L1, SN1 and one path row: dropping the
  restriction, and widening it by one unmeasured value, each make `check_scope_containment` report it. **E4 needs its own check**: it
  has no power cell and no replicate count, so that function returns the same messages however wide E4 is. In
  `test_sensitivity_limit_coverage_registry.py`, assert that each of E4's axes equals the set its named cell recorded, and
  show that the assertion fails on the dropped and on the widened row.
- **T5, one axis at a time.** From the measured configuration of each edited row, changing only one value
  loses the licence, and `mismatches` names that axis alone.
- **T6, plain text.** `test_check_summaries.py`: `AXIS_WORDS` entries and cases for the five axes, the `None` phrases, the new
  words for `known mechanism`, and a repeated cross-fit.
- **T7, the band exemption.** `refute` refuses a placebo on a held dose with a covariate band. The band
  study's rows are the only ones the containment exemption skips. The test's docstring says that weights and regimens still
  borrow LJ1 until X322.
- **T8, records.** Weighted and unweighted fits of both builders record `weighted` correctly. A repeated-outcome fit, an MSM
  coefficient (`parameter_index` is `None`) and a blip coefficient record without raising. A regimen label that contains
  " vs " is matched, not split.

Also run `test_longitudinal_refutation`, `test_structural_nested_mean`, `test_evalue_part_g`, `test_refutation_gate`,
`test_check_summaries`, `test_plotting_evalue`, the band registry tests unchanged, and the summary fixtures and tutorial tests
that print a longitudinal placebo or an E-value.

## 5. Studies

No run, no CPU-hours. Every named study is *unaffected*: no fit, draw, statistic, threshold or verdict of a cell
changes, and each row still covers its own cells (T2, T3). `asdict` in the study modules would add columns to a
future `cells.csv`; committed artifacts are not rewritten, and no design test compares the column list.

Measuring the hazard and held-treatment placebos would let them read a verdict again. That is a new feature,
not part of this fix; the row's close proposes it to the coordinator.

## 6. Plots and assessment

No new result class, method, engine, option, estimand or support key, so no `KINDS` or plot matrix entry. The
placebo and negative-control tests and the E-value limit change eligibility as in section 3. Every other
refutation, sensitivity and validation operation resolves rows whose scope is not edited: point rows leave the
new axes unset. `plotting` marks a descriptive E-value limit already (`test_plotting_evalue.py`).

## 7. Docs

- `validation-methods.md`: the sentence at line 5394 on the nearest row; the axis list ("A `CalibrationScope` has these axes"), which already omits node count, weights and
  targeting; the longitudinal placebo and negative-control table lines; the scope paragraph of "Structural nested mean
  refutation"; and the `time_to_event` line of the E-value table with its paragraph.
- `method-evidence/refuter-calibration-longitudinal.md`: the Limitations lines on nodes, regimen kinds, blips and draws become
  true, so state the full scope once. The line that says another learner prints no verdict is wrong; correct it. Result says that the
  registry holds 20 rows, and it holds 13.
- `method-evidence/evalue-limit-coverage.md`: the `time_to_event` line of "Result": iterative targeting, one
  held baseline treatment, t = 5, a hazard per node, estimated censoring, no monotone projection
  or node bounds, unweighted.
- Search the user guide and notebooks for text that promises a verdict on these fits. Check the stored outputs of
  `discharge-to-readmission`, `longitudinal-survival` and `separable-effects`. Then run
  `tests.docs_impact` and `nox -s docs`. The roadmap has no X320 entry.

## 8. Order, and coordination with X264 and X276

1. Branch from current main. If X264 or #1281 has merged, it is already in the base.
2. Commit failing T1, then sections 3.1 to 3.8, then 3.9 to 3.12, then docs.
3. X264 edits other lines of the same file: the end of both dataclasses, `_band_rows`, `resolve` and the
   containment check after the placebo branch. Before the PR, do a throwaway merge with `audit/x264` and run
   both rows' targeted tests on it. Whichever row merges second merges main and repeats that run.
   Do not push to `audit/x264`.
4. Implementation review, docs review, PR, merge on a green head.

## 9. Open questions

None that block. Two choices a reviewer may contest, with the reason for each:

- *Time, targeting, weights, repeats, regimen kinds and settings are included* although the scope names only the survival model and
  the nodes. They are the same omission in the same two functions and the same rows, and leaving them would keep unmeasured verdicts.
- *Separate axes, not a longer method name* such as `LTMLE:iterated_mean`. The unmet condition then prints by
  itself, and rows of the other classes get the decision and time checks too.
