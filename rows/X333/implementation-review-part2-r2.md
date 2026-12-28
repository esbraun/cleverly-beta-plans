# X333 implementation review, second part, repeat of the fixes

**Verdict: merge after fixing M1; check that fix alone.** 0 blockers, 1 major, 1 minor, 0 nits.
Read `git diff bcfee24b..3c454333`, the remediation table and `pr-body-2.md`.

## Findings

### M1 (major). The flag marks folds that are ill-scaled but identified, and their update is then left unsolved

`TMLE._solve` and `solve_with_projection` set `singular` from a Gram matrix with a cut of 1e-10 on its eigenvalues, which is
1e-5 on the relative size of the columns' difference. R2 (`unidentified_update`) admits a direction down to 1e-10 on singular
values. A fold between the two has a unique, nonzero solution in the direction that `_solve_step` now removes. At `bcfee24b` these folds
converged to a relative score near 1e-14. At `3c454333` they stop at 5e-10 to 1e-7, the fold reads `converged=False` and
the fit raises a `ConvergenceWarning`.

| fold 0, everywhere else ordinary | fits unconverged, before and after | move from the solved value, in standard errors |
| --- | --- | --- |
| two modifiers that differ by 1e-5 or 3e-6, 12 seeds | 0 and 12 of 12, on each of four axes | difference 0.023, log ratio 0.026, `msm=` identity **0.16**, log 0.15 |
| one modifier with spread 1e-4 (the sample's is 1), shifted by 5, 20 or 80 | 0 and all | up to 0.002 |
| the same with spread 1e-3, shifted by 80 | 0 and all | up to 0.0014 |

The first row's coefficients already withhold their intervals (`few_deciding_units_plugin`). In the second and third rows the
interval ships. The estimate there also depends on the coding again: at spread 1e-4 the fit solves at shift 0
and not at 5. This contradicts "leave out the direction those rows do not see" in the `Submodel` docstring and the docs. Such data
are rare, but the defect is new in this commit and R2 calls these folds identified.

**Fix, tried on a copy.** Set the flag by R2's own rule: the smallest singular value of the fitted rows, columns scaled to unit
length, at most 1e-10 of the largest (or fewer rows than columns). On the log ratio, use the same rule beside `len(kept) < n_terms`.
Lower `_SINGULAR_RCOND` to 1e-14, since a truly dependent direction sits near 1e-16. With this, every case in the first row gives the
same values as `bcfee24b` to the last bit, no fold of any case in the table is unconverged, and the B1 scan (8 seeds, and 4
with the varying propensity) stays at or below 3.4e-10.

The log-ratio *projection* of such a fold keeps the 1e-10 Gram cut through `independent_columns`, and this fix leaves it. It moved
the estimate by 1.7e-4 standard errors across shifts at `bcfee24b`. Using the same singular-value rule there would remove that too; I did not try it.

**Test to add.** A fold with two modifiers that differ by 1e-5: every fold converges, on the four axes.

### m1 (minor). The new test cannot fail for the logistic difference scale

With the truncated solve switched off, 5 of its 8 cells fail, and `logistic-difference`, the cell with the largest move in B1 (1.08), passes. My
trial also had an effect of `U * A` in the outcome. Add that term, or pick seeds for which this cell fails.

## Checks asked for

1. **Propagation.** `restrict` keeps the flag, and `stitch` clears it. `fitting_form` may return a form without it, but both solvers read the
   scoring submodel, so a dose keeps it. Codings agree with every fold converged for `scaled_var`, `sample_size`, best iterate
   and the linear fluctuation (at most 3.0e-10), and for a dose `msm=` with and without `target_weights=True` and under `scaled_var` (at most
   7.9e-9). `target_weights=True` on a discrete projection is refused already. One-step and bounded walks do not read the
   flag, as the docs say. The unflagged callers (hazard, mechanism, mediation, two-phase) take the old path. No finding.
2. **B1 table**, 12 seeds, six codings, slopes and standard errors: constant propensity at most 3.4e-10, varying with `W` at most
   2.8e-10, no fold and no fold projection unconverged, no warning but the omission. **B1 is closed.**
3. **The rule against R2.** Truly dependent folds are flagged as they should be. Nonsingular folds are byte-identical in 144 fits (3 seeds,
   four axes, codings 0/1, 37.2/41.9 and 0/10,000; iterative, one-step, linear, `scaled_var`): estimates, variances, curves and fold
   values. Ill-scaled but identified folds are not: M1.
4. **`_cv_detail`.** No warning is lost. A name is missing from a draw's fold-evaluated report when `_average_over_folds` dropped it, which warns
   with the cause, or when the draw's own report lacks it, and then the median of the headline still warns. Under `cv_evaluation=True` the
   headline is that report and goes through `_combine_repeats` unfiltered. No finding.
5. **Docs.** The conditions (learners, one split, no separated cells, repeats, one-step and bounded steps) are stated and right, and the
   subsection is in its place. After M1 the sentence on Newton steps is true as written.

Earlier findings: M1, m1, m2, m4 and n1 of the first review are closed. Keeping every column now fails two cells of the new test. Leaving m3 to its
own row and n2 as it is are both acceptable.

Gates: `test_projection_fold_rank.py` and `test_sweep_coverage.py` 102 passed; `docs_impact` PASS; ruff check and format pass. Not run here:
mypy, `nox -s docs`, the static tier.

## Check of the M1 fix

**Merge.** 0 blockers, 0 majors, 1 minor (optional). Read `git diff 3c454333..2bc39fcd` alone.

- **M1 closed.** Every case of the M1 table (two modifiers 1e-5 or 3e-6 apart, 12 seeds; one modifier of small spread at four shifts; four axes)
  converges without a warning, and all estimates and variances have the same bits as at `bcfee24b`.
- **B1 still closed.** Six codings, four axes: at most 2.5e-10 standard errors (7 seeds, constant propensity) and 1.8e-10 (4 seeds, varying with
  `W`). No fold is unconverged.
- **m1 closed.** With the truncated solve off, 7 of the 8 cells of the coding test fail, `logistic-difference` among them (`linear-difference` passes).
  With every column kept in the log-ratio projection, both log-ratio cells fail. With the old cuts restored, all 4 cells of the new test fail.
- **Minor, optional.** The cut of 1e-14 leaves little room above rounding. In Hessians I built with dependent columns (up to 2,000,000 rows) the zero
  eigenvalue was mostly below 3.3e-15 of the largest, and 7.3e-15 once, at 100,000 rows; none passed the cut. `_SINGULAR_RCOND = 1e-12` is safer, and
  costs little: the flag is set only when a direction is below 1e-20 on this scale. I did not run the tests with it.
- `test_projection_fold_rank.py`: 96 passed; `ruff check` passes. Not run: mypy, docs, the static tier.

The optional minor is adopted at `562143a6157d`: the cut is 1e-12, and the module tests and the scan of the coding pass (at most 3e-10 standard errors).
