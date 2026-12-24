# X317 fix: implementation review of the all-zero mean

**Verdict: approve after two small corrections. The premise is right and the new declarations are sound.**

Reviewed: `git diff 2239d9229...388c1fc58`, against finding 1 of `independent-review.md`.
Counts: 0 blocker, 0 major, 2 minor, 1 nit.

## Findings

### 1. Minor: no gated check scored the Student t interval of this mean on the clustered row, and nothing says so

`src/cleverly/_support_rows.py:7545` (`G42.clustered`) and the PR body ("with a passing gated interval check in every
setup").

The gated check of `ey_reference` on that row is `interval_calibration/s2c_ey0__correctly_specified` (coverage 0.945).
In `snmm-clustered-thin` the same mean is `level_n`. It is a diagnostic in every cell and never read a t in the
three cells the row cites: `share_t_reference` is 0 in `spread0`, `spread1` and `packed`, where the least count of
deciding clusters is 150. It read a t only in `dense40`, `few` and, on 0.03% of fits, `weighted`, all outside the
row. The other two regimen targets of the row each have a gated t cell (`spread1` `level_a` and `contrast`).

Failing input: 250 clusters of 8, `A1 = 0` on 14 scattered rows, plans `[0, 0]` and `[1, 1]`, `id=`, five folds.
`ey_regimen[never]` reads a t at 13.4 degrees of freedom and now reads `supported`, citing the study.

It is minor. `ey_reference`, the same number, already read `supported` there; the row licenses the t by kind,
through gated thin cells of other estimates and the same rule for the degrees of freedom; and `TargetInterval` has
one value, `"wald"`, for both references. Withholding the label on the level alone would restore the two labels.

Smallest fix: say in the PR body, and in one sentence of the row's `extra`, that the studies gated the normal-reference
interval of the reference mean, and that its t rests on the gated thin cells of other estimates.

### 2. Minor: the clustered test never reaches the case the PR body says it pins

`tests/unit/test_structural_deciding_clusters.py:834-860`. The body says the file "pins the shared label on the
clustered row, with a t reference and withheld". In all three fits of the two tests, `ey_regimen[never]` and
`ey_reference` have `reference_df=None` and status `influence_curve`. The t and the withheld status belong to
`always` and the contrast. The clustered row is also the only one of the seven where no test pins the exact identity
(estimate, curve, degrees of freedom). It is the row where the degrees of freedom of the two names come from separate
records (`_reference_design`), so a slip there would give the two names different intervals with no failing test.

The behavior is right: on the input of finding 1, and on one with a withheld interval, the two names agree in curve, degrees of freedom and support.

Smallest fix: call `_assert_zero_plan_is_the_reference` on a clustered fit whose rare arm is `A1 = 0`, and assert that
`reference_df` is not `None`. Otherwise narrow the sentence in the body.

### 3. Nit: the general limit of the rows still states the old rule

`src/cleverly/_support_rows.py:7365`: "A G42 match covers the blips and reference mean. Regimen means and differences
each need their own study check." The all-zero mean is the exception this change makes. Add "other than the mean under
the all-zero plan, which is the reference mean".

## Verified, no finding

- **Identity.** A categorical or binary node codes the first sorted level as the zero vector (`arm_indicators`,
  drop-first) and a dose as itself. `_level_curve` then adds exact zeros to the value, curve, own term and gradient.
  Estimate, standard error, curve, status, degrees of freedom and support were equal, in each split too, on: string
  levels with features, three string levels, a binary node coded -1 and 0 (the zero plan is raw -1, and raw 0 is
  code 1), signed-zero doses with features, 11 two-fold splits with features, another plan as `reference=`, and a
  clustered fit with a t and one with a withheld interval. The weighted, three-node and median cases are pinned by the changed tests.
- **Evidence.** Every `*_ey0__correctly_specified` cell of the seven rows, with the repeated and five-fold cells, is
  positive and passed, with coverage 0.945 to 0.953. Every primary passed (checked by the inventory).
- **Other labels.** A derived contrast of two supported means, the band and `check_model` still read `experimental`.
- **`01` against `00` stays undeclared.** No study scored it. With a baseline feature it is a loaded sum of
  coefficients (0.3425 against an intercept of 0.3420 in one fit), and the row's key does not separate fits by feature.
- **Inventory.** The mapping reads the study setups, not the production rows, and asserts that the reference plan is
  all zero. Dropping the zero dose level from production fails it (`G42.dose`, one target missing). Adding `01`
  against `00` fails it the other way (`G42.two_nodes`, one target extra). A coding whose zero level is not the zero
  vector fails the identity tests.
- **Shared tests.** The mixed-label witnesses moved to the `01` difference in the single, repeated, frozen-copy,
  summary, reason-text and disabled-check tests. None was lost. The two removed `WIDER_THAN_WIDTH` entries are right:
  the fixture has no experimental row, so no support column, and all `snmm` cases of the summary contract pass.
- **Docs.** The two target tables equal the declarations. The changed sentences of the structural page, the two user
  guides and the notebook are true. No page still says that both means are unmeasured.
- **Rules.** No compatibility code and no change to an artifact or a study. `tests.docs_impact` passes with the body's
  waiver, which is true.

## Checks run

- `test_measured_target_inventory.py -k "structural or G42"`: 16 passed.
- `test_structural_support.py`, `test_structural_deciding_clusters.py`, `test_support_reason_text.py`,
  `test_record_summaries.py`: 223 passed.
- `test_summary_contract.py -k snmm`: 24 passed. Ruff check and format: clean.
- Not run: the full suite, the documentation build, the notebook and its semantic test.

## Remediation

| finding | fix |
| --- | --- |
| 1 | the row's limits, the reference page and the PR body say what the t of the reference mean rests on |
| 2 | a clustered test pins the identity with a t reference and with the interval withheld |
| 3 | the general limit names the all-zero exception |

All in 75181ce8de0e on `claude/project-thread-v4r7hq`. No blocker or major, so no repeat review.
