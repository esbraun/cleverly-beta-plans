# X239 implementation review 1

**Verdict: needs another review.** The rule, the declarations and the numbers are right. Two majors need a small fix
each, and the re-review can read those two alone.

Counts: 0 blockers, 2 majors, 4 minors, 1 nit. Reviewed `735c4ef9...a709846e` in cleverly-tmle, 2026-12-22.

## Verified, no finding

- **Numbers unchanged.** `735c4ef9` and `a709846e` give bit-identical estimates, standard errors, intervals and curves
  on both laws, all four settings and both references at n = 4,000 (seed 5), plus a DR-TMLE with a missing outcome only.
  The labels that moved are the ordinary fit's unscored functionals and the guarded `low vs mid` trio. Nothing else moved.
- **Rule and declarations.** Reversal, `None` visits, the point-row condition, the band exemption, the withheld interval and the
  reason order match plan section 3. The inventory compares the declarations with the committed artifacts.
- **Labels kept (9c).** On two arms, `ate` stays supported under both references for labels 0/1, 5/9, 0.5/1.5, False/True,
  "no"/"yes", "A1"/"B12", and labels with quotes, brackets, a backslash and " vs ". On three arms, codes (2, 0) stay supported
  for integer-valued, half-integer and punctuated labels. Numeric labels were passed as float columns. `ey1` stays the mean
  of code 1 when the reference is 1.
- **Routes that hold (9b).** `ratio()`, `contrast()` (identity function included), E-value on a normal fit, band, bootstrap
  and its derived summary, save and load, `to_frame()`, summary, `CausalStudy`, `truncation_curve()`. A fit with strata
  matches no row. PAR and PAF are refused with a missing treatment. The two routes that fail are M1 and m1.
- **Callers (9a).** Every point caller of `support_for` passes the right name. The longitudinal callers may ignore it.
- **Mutations, in a scratch copy.** These fail a test, as they should: the sparse note not reaching `row_record`, the quoted-label
  protection removed, the bootstrap caller without a name. Two others survive (M2).
- **Edited assertions (9d).** Each edit follows from the change, and none loosens a check. The T53 point reading is stricter.
- **Tests run.** `test_point_measured_targets` 58 passed, at the commit and in the working tree; the inventory, T53 witness and `test_measured_targets` 422 passed;
  11 support, key, docs-map and disposition modules 1,116 passed. Ruff is clean on the changed source and test files.
  Not run: mypy, the docs build, the fast suite.
- **Plots and assessment (section 6).** No plot or assessment code changed, and the forest plot's note keeps quoted labels.

## Major

### M1. `smooth_contrast` and `ratio_contrast` still read supported for an unmeasured pair
`src/cleverly/inference/results.py:912` and `:1720`.

- **Fails on:** a guarded three-arm fit at `reference="high"`, n = 4,000.
  `smooth_contrast(result.estimates, lambda x: x[0] - x[1], ["ey[low]", "ey[mid]"], n=4000)` and
  `ratio_contrast(result.estimates, "ey[low]", "ey[mid]", n=4000, name="q")` both return `supported`, row `D10.three_arm`.
  `result.contrast()` of the same function, and `result.ratio()` of the same pair, are experimental.
- **Why it matters:** no cell scored `low vs mid`, which is the over-claim this row closes. The check lives only in the
  result methods. `docs/technical-reference/inference.md:955` and `mediation.md:391` document the two functions as callable.
- **Same pattern:** by reading, a longitudinal row that declares targets has the same gap, since its check is also in the
  methods (`longitudinal/estimator.py:2852`, `:3034`). I did not run that case. The other direct callers (survival, blip,
  structural, ATMLE, mediation) reach no declaring point row.
- **Smallest fix:** when the caller does not say that it checks the target itself, return an experimental record if any input's
  row declares targets (`declares_targets`). `contrast()` needs a way to say so without `own_target=True`, which would also
  drop the check of its inputs. Test both functions on the guarded fit.

### M2. The replicate, refit and jackknife callers are untested, and a test says otherwise
`tests/unit/test_point_measured_targets.py:485-504`; callers at `src/cleverly/estimators/tmle.py:4969`, `:5697`, `:5785`, `:8934`.

- **Fails on:** two mutations that all 58 tests pass. (a) Drop `estimand=name` from all four `tmle.py` callbacks. (b) Pass the
  constant `"att"` as the name at all four places in `inference/replicate.py`.
- **Why it matters:** plan section 3.3 threads the name so that the next row to declare is read correctly. A regression
  would turn every measured estimate of such a row experimental, with no failing test. No declaring row has replicate weights
  or a jackknife today, so no current label is wrong.
- **The test:** `test_a_replicate_and_a_jackknife_restamp_name_the_estimate` calls only `with_jackknife`, with its own callback.
  It touches no replicate code and no `tmle.py` caller.
- **Smallest fix:** patch a supported replicate-weight row and a jackknife row to a single target, as `TestOtherReports` does.
  Assert the labels of a linearized fit, a refit, a jackknife with a failed refit, and a `retarget`. Rerun both mutations.

## Minor

- **m1. An E-value on the fixed-baseline branch reads only the ATE's label.** `src/cleverly/sensitivity/evalue.py:1258` divides by
  the reference-arm mean but keeps `estimate.support`. With `replace(result, estimator=None)` on the ordinary two-arm fit,
  `evalue(result, "ate")` reads supported while `ey0` is experimental. I reached it only by removing the estimator by hand.
  Fix: combine the baseline's support too.
- **m2. Two doc sentences cover more rows than declare targets.** `point-treatment-tmle.md:325-327` says "each support row of a missing
  treatment" lists its functionals. `C06.missing_treatment`, three `AI.*missing_treatment*` rows, `T49.in_sample.missing_*` and
  `T50.in_sample.missing_treatment` do not. `reading-output.md:341-345` has the same reach, and leaves out a DR-TMLE with only
  a missing outcome, which does declare. Fix: name the arm functionals of in-sample `TMLE` and `DRTMLE` fits.
- **m3. The user guide's rule for ratios is stale for these fits.** `reading-output.md:349-352` says that a derived estimate needs every
  input supported, and makes the measured-ratio exception for "risks over time" only. On a guarded fit,
  `ratio("ey[low]", "ey[mid]")` is experimental with both inputs supported. Fix: extend the exception to these fits.
- **m4. Two planned tests are missing.** Plan test 4 (numbers equal main's) has no test, and no test fits `D10.outcome`; the inventory
  checks only its declaration. I checked both by hand and they hold. Fix: add a `D10.outcome` fit to `DESIGNS`, and record
  the identity check in the PR body.

## Nit

- **n1.** `option-outcome-by-arm.md:182` now runs past the page's line width.

## Docs impact

`tests.docs_impact` against `735c4ef9` lists seven pages that the diff does not edit.

| page | reading |
| --- | --- |
| `technical-reference/inference.md` | line 955 names `smooth_contrast`; update it with M1 |
| `technical-reference/index.md` | plan section 7 updates it after the study |
| `technical-reference/replicate-weights.md` | I found no sentence made false (searched for support statements) |
| `user-guide/longitudinal.md`, `longitudinal-plans.md`, `longitudinal-estimators.md` | same; the code change only ignores a new argument |
| `user-guide/results-assessment.md` | same |

The last five need a waiver line in the PR body.

## Remediation (2026-12-22)

| finding | fix |
| --- | --- |
| M1 | `own_target` of `smooth_contrast` and `ratio_contrast` is `None` by default: no caller checks the target, so a declaring row gives an experimental result (`unchecked_derived`). `contrast()` of both result classes passes `False`, because it checks next. Tests: `TestDirectCalls` |
| M2 | `test_a_restamp_after_the_fit_names_its_estimate` runs real fits on six routes: linearized, no degree of freedom, retarget, refit, failed refit, jackknife. Both mutations now fail it (6 and 5 cases) |
| m1 | `evalue` combines the baseline mean's label; tested |
| m2, m3, n1 | the passages name the fits they cover; `inference.md` states the rule for direct calls |
| m4 | a `D10.outcome` fit is tested; the identity check is recorded in the PR body |
