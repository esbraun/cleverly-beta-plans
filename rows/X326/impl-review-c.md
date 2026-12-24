**Verdict: merge after fixes.** The merged code is right. The fixes are two tests and one doc passage. No code change is needed.

Counts: 0 blocker, 2 major, 1 minor, 1 nit. Reviewed merge `9d043d53` and commits `0cc259da`, `d8aa1cd8` of cleverly-tmle, head `d8aa1cd8`.

# X326 Part A: review of the merge with X325

## Verified, no finding

- **One operator.** The own, bias and end errors all go through `_bound_std_error` with the same draw, folds, masses and `estimate.centring`, and take the same leverage factor.
  On `ey1` and `ey0` with one draw, equal or unequal folds, fold-evaluated or stacked, the implied correlation equals that of the two curves to 1e-12. The own error equals `std_error`.
- **Zero strength, level .975.** The limits equal `ci` to within 2e-16 on fold-evaluated `ey1` and `ey0`: one draw or three, independent or clustered (weighted too), and with a stopping rule on one draw.
  The same holds for the known regime beside a learned rule and for its standalone fit, fold-evaluated or stacked. Three fold-evaluated draws with a stopping rule refuse limits, as X325 intends.
- **Clusters.** A clustered binary mean has `interval_scale == "identity"`. It never reaches the moved-mean rule and keeps its cluster t at the end.
- **Stopping margin.** A fold-evaluated draw reads `residual_margin`, any other the largest absolute curve mean over draws. Both branches receive it.
  In the moved-mean branch it stays outside the root: removing it moves the limit by the same amount at strength 0 and at .2.
  Three stacked draws with a stopping rule are wider than `ci` at zero strength (up to 1.4e-3 on `ey1`). That is the earlier rule for repeats, and the docstring says so.
- **Nothing lost.** The merge's diff against its X326 parent equals X325's own diff in every file but the three resolved ones. In those I read both sides, and each change is present.
  The merge also drops `@cache` from `truth` in the diagnostic. Its output is the same.
- **Reading.** I replayed all 3,680 draws of the rarest law. Every number of its 20 rows equals `reading.csv`. The page's table matches the file for all four laws, apart from C4.
  The `supported` column of that law fell from .970 to .003 and 0. This is right: the package now labels such fits `experimental` for too few events per column.
- **Learned-rule passage.** It names the defect, and matches B1 of the second review.
- **Mutation control.** The rewritten edit in `test_rule_widened_interval.py` matches one place and still fails its test, for the `ate` only (see C1).
- Tests: 169 passed over the moved-mean, fold-limit, reading and `TestWidenedConsumers` tests. Ruff check and format pass on the paths I ran. I did not run the fast suite, mypy or the docs build.

## Findings

### C1, major. No test sees the stopping margin of a binary mean

`src/cleverly/sensitivity/omitted_variable.py:4027`. With `margin=0.0` there, all 169 tests pass. It also passes when only fold-evaluated fits, or only repeats, lose the margin.
The code is right, but this loss would make shipped limits too narrow. On the existing witnesses the `ci` match fails by .0018 to .0019 (`ruled()` in `test_rule_widened_interval.py`) and by .0033 (unequal folds).

- The control at `tests/unit/test_rule_widened_interval.py:1172` edits the other branch, and `assert_limits_widened` reads `ate` alone. Before the merge the control edited the margin that both branches shared.
- `tests/unit/test_moved_mean_limits.py:411` claims a witness with a margin, but checks only `rule_widened`. The residual of its `ruled` fit is 2e-16.

Smallest fix: assert that the zero-strength limits equal `ci` for `ey1` on `ruled()` and on `_fit("ey1", design="unequal", stopping=True)` of `test_omitted_variable_fold_limits.py`, each with a check that `residual_margin > 1e-3`. Add a control that edits the margin of the moved-mean call. Make the witness test at line 411 read the residual, or drop "and a margin" from its name.

### C2, major. No test reads the bias and end errors of a fold-evaluated binary mean

`src/cleverly/sensitivity/omitted_variable.py:4003-4008`. This is what the merge commit claims: one variance rule for all three errors. Three mutations each pass all 169 tests:

- the bias error from the centred rule;
- the end error from the centred rule;
- the end error times 1.05 on fold-evaluated fits.

The zero-strength tests catch only the estimate's own error. `test_known_regime_follows_its_own_headline` compares two fits that share the code, and `test_signed_fold_limits` has no binary mean. The centred rule changes these errors by only .2% on the unequal-fold witness, but the 5% error passes too.

Smallest fix: add one test at positive strength on `_fit("ey1", design="unequal")` that records the arguments of `moved_mean_half_width`, on both sides. Compare each error with `sqrt(multiplier) * norm(curve) / n` for the own, bias and combined curves, to 1e-12. Three repeats can use the same check with the median rule.

### C3, minor. The merged passage says more than the code does

`docs/technical-reference/validation-methods.md:2201-2213`. Two statements are too wide:

- "The end of the bound of a binary mean ... So its limit joins the mean's own logit-scale limit": this holds for an unclustered mean only. A clustered one has no logit-scale limit and reads its cluster t at the end. `inference.md` says that every clustered estimate keeps its own interval, but its list at line 178 has the same gap.
- "One draw ... supplies $D$ to `interval_reference`": the moved-mean branch passes no curve. It reads the reference of the estimate's own curve. The docstring of `_limit` has the same sentence.

Smallest fix: write "an unclustered binary mean" in both pages and in the table row at line 1510, and add "except for an unclustered binary mean, which reads the estimate's own reference" to the $D$ sentence and the docstring.

### C4, nit. One table entry is rounded twice

`docs/technical-reference/inference.md:215` and `LOWEST` in `tests/unit/test_x326_moved_mean_limits_reading.py`. The old rule's lowest coverage on the rarest law is 3,314 of 3,680, which is .90054. The file stores .9005, and the page gives .900. To three digits it is .901.

Smallest fix: write .901 in both places and have the test round from the count, or leave it.

## Remediation

| finding | fix |
| --- | --- |
| C1 | `test_the_limits_keep_the_margin_of_a_stopping_rule`, on an in-sample and a fold-evaluated `ey1` with a residual above .001, with a control that drops the margin |
| C2 | `test_a_fold_evaluated_mean_takes_one_variance_rule_for_every_error` checks all three errors on both ends to 1e-12 |
| C3 | Both pages and the `_limit` docstring name the unclustered mean and its own reference |
| C4 | The page says .901, and the test rounds once, from the count |

## Repeat check

**Verdict: merge after one lint fix.** C2, C3 and C4 are fixed. C1 is fixed on one draw and open for repeats. Counts: 0 blocker, 1 major, 1 minor. Reviewed `3c39d45f`.

I ran each mutation in a copy, with 132 tests of the moved-mean and reading files passing before it:

| mutation | result |
| --- | --- |
| C1: `margin=0.0` in the moved-mean call | both cases of the margin test fail |
| C1: the same on fold-evaluated fits only | the fold-evaluated case fails |
| C1: the same on other fits only | the in-sample case fails |
| C1: the same on repeats only | **all pass** (R2) |
| C2: centred bias error, centred end error, or end error times 1.05 on fold-evaluated fits | the three-error test fails for each |

Every edited sentence is true of the code. The .901, and the .942 to .941 change in the test's middle columns, are the counts rounded once.

### R1, major. The library file fails the lint gate

`src/cleverly/sensitivity/omitted_variable.py:3938`. The edited docstring line has 115 characters, and `ruff check` reports E501. The formatter does not catch it. Smallest fix: rewrap the line.

### R2, minor. No test sees the margin when only repeats lose it

`tests/unit/test_moved_mean_limits.py:416`. C1 named this mutation, but its smallest fix did not cover it, and both new cases have one draw. It also passes the fold-limit and rule-widened files (232 tests with this one).
The shipped code is right. The loss would be real: on three stacked draws with `targeting="one_step"` and `stopping="scaled_var"`, dropping the margin narrows each `ey1` limit by .0035 to .006 (n of 200, 500 and 900, strength .4).

Smallest fix: fit `_fit(-0.5, cross_fit=True, n_folds=3, repeats=3, n=500, targeting="one_step", stopping="scaled_var")` and record the `margin` passed to `moved_mean_half_width`. Check that it equals the largest absolute curve mean over `_bound_draws` (.00524) and exceeds .001. Do not compare with `ci`, because repeats are wider than it at zero strength.

Both findings of the repeat check are fixed: the line is rewrapped, and `test_repeated_splits_keep_the_largest_margin` holds the margin over repeats.
