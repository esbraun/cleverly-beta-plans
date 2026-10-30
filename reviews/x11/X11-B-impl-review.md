# X11 PR B implementation review: mean over splits (i)

Reviewed: `git -C /home/user/x11-pr-b diff e060878..0d54676` (commit 0d54676 on PR A), against
`X11-plan.md` section 2.2 (and sections 1, 5 to 7), `reviews/x11/X11-plan-review.md` and
`reviews/x11/X11-source-reads.md`. Reviewer: Opus, 2026-10-30.

## Verdict

APPROVE WITH CHANGES.

The estimator and its variance are correct and match section 2.2 exactly. The point is the mean
of the split estimates, the curve is the mean of the stored split curves
$\phi_{r,i} = (n/(V n_v)) D_{r,i}$, and the variance is $n^{-2}\sum_i \bar\phi_i^2$, which is the
shipped cross-validated variance at $R = 1$. I confirmed the identity on rows at equal and unequal
folds, with known weights, and with fold targeting. The refusal of `repeats > 1` with `id=` sits
where the plan puts it, and its remedy runs. The witnesses catch the three mutations I ran.

Two user-facing surfaces still describe a mean fit as a median fit (finding 1), and one of their
remedies does not run for this target. That must be fixed before the PR opens. The rest are
minor.

## What I ran

- Targeted tests: `test_learned_rule_split_mean.py`, `test_learned_rule_refusals.py`,
  `test_capability_row_predicates.py`, `test_simulated_confounding_learned_rule.py`
  (483 passed). `test_documentation_api.py`, `test_documentation_links.py`,
  `test_documentation_prose.py`, `test_serialization.py`, `test_repeated_crossfit.py` and the
  other learned-rule unit files (3,911 passed). The two files the implementer did not run,
  `test_simulated_confounding.py` and `test_capability_row_sweep.py`: see the end of this file.
- Mutations, each reverted (the worktree is clean):
  - M1, median instead of mean in `TMLE._combine_repeats`: 4 tests fail (the bit-for-bit point,
    the variance, the Jensen test, W-i2).
  - M2, `np.sum` instead of `np.mean` for $\bar\phi$ (drops the $1/R$): 3 tests fail.
  - M3, the average of the split variances instead of `variance(phibar)`: 3 tests fail.
- Probes (scratch scripts, not committed): W-i1 identity at n = 403 (unequal folds), with known
  weights $w = 1 + 1.5\cdot 1\{W1 > 0\}$, and with `targeting_scheme="fold"`, all at R = 3. Point
  bit for bit, variance to 1e-12, and each split's variance equals $n^{-2}\sum_i\phi_{r,i}^2$ in
  every case. The whole-sample (`pooled`) report at R = 1 uses the centred
  `influence_variance`, so the R > 1 pooled rule reduces to it.
- `result.save()` / `cleverly.load()` and `serialize.dumps()` / `loads()` of an R = 3 fit: the
  `LearnedRuleRecord` with its three `LearnedRuleSplit`s round-trips equal.
- The R = 3 summary prints the support column `experimental` and note [1] "No validation study
  covers this kind of fit", because the support key adds `repeated` to the splitting and row T24
  declares `("fold_evaluated",)` only.

## Findings

### 1. MAJOR: covariance(), contrast(), ratio() and CrossFitPlan.describe() call a mean fit a median fit

Location: `src/cleverly/estimators/base.py` (the `refuse_after_repeats` calls in `covariance`,
`contrast`, `ratio`), `src/cleverly/exceptions.py:repeats_refusal`,
`src/cleverly/learners/crossfit.py:CrossFitPlan.describe`.

Problem: on a learned-rule fit with `repeats=3` the three methods raise "covariance() is not
defined for median-combined repeats. The marginal variance includes between-draw displacement
...", and "contrast() is not defined for median-combined repeats. A coordinatewise median does not
preserve algebraic identities ...". Neither statement is true of this fit: it is a mean, its
variance has no displacement term, and the mean preserves linear identities. The contrast and
ratio remedy offers "Request the contrast as an estimand before fitting", which no learned-rule
fit can do (a contrast beside the learned rule is refused under X11 (c)). `result.config.crossfit
.describe()` prints "declared: 5-fold vfold, median over 3 draws". The plan says the median is
refused for this target because it estimates no parameter; text that says the fit took one
contradicts the contract. CLAUDE.md asks a refusal to explain what is actually missing, and a
remedy to run as written.

Evidence: probe on `support.fit(repeats=3)`. At R = 1, `covariance()` returns `[[0.00111823]]`
and `contrast(fn, [name])` and `ratio(name, name)` run.

Fix: the linearization of the mean fit is the mean curve, the same object that already supplies
its reported variance, so the well-posed operations need no new theory. Either (preferred) let
these three methods run on a fit whose combination is the mean (skip `refuse_after_repeats` when
`result.config.parameter_axis == "learned_rule"`, and read `estimate_covariance` on the stored
mean curve, as at R = 1), with a unit test that `contrast` of a smooth function at R = 3 equals
the delta method on $\bar\phi$; or refuse with accurate text ("the mean over splits ..."), a
named roadmap part, and the remedy "fit one split" only. For `describe()`, give `CrossFitPlan` the
aggregation (or have the caller pass it) so a learned-rule plan reads "mean over 3 splits". Add a
test that no user-facing string of an R > 1 learned-rule fit contains "median" except the
truncation-curve refusal, which is about the sweep's own median.

### 2. MINOR: the first-split properties on LearnedRuleRecord are compatibility aliases

Location: `src/cleverly/interventions/learned.py`, `LearnedRuleRecord.n_folds`, `fold_sizes`,
`fold_estimates`, `treated_shares`, `blip_quantiles`, `fold_weights`; the paragraph "The record
also reads the fold fields of the first split ..." in `point-treatment-tmle.md`.

Problem: the old field names survive as properties that read `splits[0]`, so existing callers
keep working unchanged. That is the pattern CLAUDE.md's compatibility rule names ("Remove or
rename the old thing, and update its callers"). The `CVTargeting` precedent does not carry over
cleanly: there the first-draw fold fields are the fields themselves, while here a record whose
`describe()` reads every split also answers `record.treated_shares` with a quarter of the
information at R = 4 and no signal. The doc's justification ("because fold 3 of one split is not
fold 3 of another") explains why folds cannot be pooled across splits, not why split 1 is exposed
under the record's name.

Evidence: callers are `tests/unit/test_learned_rule_persistence.py`,
`test_learned_rule_targeting.py`, `test_learned_rule_fold_locality.py`,
`tutorial_semantics/treatment_rules.py`, and `sensitivity/_simulated_confounding_learned.py:80`
(which runs only at R = 1, since R > 1 is refused first).

Fix: delete the six properties, keep `n_splits`, `rule`, `target`, `quantile_levels` and
`describe()`, and update the callers to `record.splits[0]` (or iterate over `record.splits`).
Drop the doc paragraph's first sentence. If the implementer keeps them, the docstring and doc
should at least say they read the first split only and that callers of an R > 1 fit read
`splits`; but removal is the rule.

### 3. MINOR: weights and fold targeting at R > 1 run untested

Location: `TMLE._combine_repeats`; `tests/unit/test_learned_rule_split_mean.py`.

Problem: weights and fold targeting (PR A) compose with `repeats > 1` and run. That is the right
call: the linearity argument of section 2.2 needs only that each split is asymptotically linear
with the stored curve $\phi_r$, and PR A gives that for both. Refusing them would refuse a
well-posed composition with no missing theory. Both carry the experimental label through the
support key (`repeated` in the splitting, `fixed` weighting, `fold_targeted_evaluated` scheme),
which is the correct label until a study covers them. But no test pins the identity on either
path, and no test pins the label, so a future change to the weighted or fold-targeted stored
curve (for example a curve that is not scaled by $n/(V n_v)$, or a weighted variance not equal to
$n^{-2}\sum\phi^2$) would break the R > 1 variance silently.

Evidence: my probe confirms the W-i1 identity holds on both paths today.

Fix: parametrize `test_the_point_is_the_mean_of_single_split_fits_bit_for_bit` and
`test_the_variance_is_the_second_moment_of_the_mean_curve` over rows, known weights and
`targeting_scheme="fold"` (R = 3 at n = 400 costs a few seconds). Add one assertion that an
R > 1 fit's support label is `experimental` with T24 as it stands. When PR B's study registers its
row, keep its key at unweighted pooled targeting, so the weighted and fold-targeted R > 1 fits stay
experimental. Say in the "mean over splits" section that weights and fold targeting compose, with
the label.

### 4. MINOR: the witness draw has equal folds, so the $n/(V n_v)$ factor is not exercised

Location: `test_learned_rule_split_mean.py`, `_repeated()` on `law_frame(400, 0)` with V = 5.

Problem: at n = 400 every fold has 80 rows, so $n/(V n_v) = 1$ and the stored curve equals $D$.
A mean over unscaled curves would pass W-i1. Across splits the fold sizes of a row differ at
unequal folds, so this is where the mean of curves can go wrong.

Evidence: I ran the W-i1 identity at n = 403; it holds, but no committed test covers it.

Fix: add one W-i1 case at n = 403 (or reuse `support.planted()` at n = 203), and assert that the
fold sizes differ in at least one split, so the witness is nonzero.

### 5. NIT: W-i2's in-test "mutation" is tautological

Location: `test_the_mean_and_the_median_differ_on_the_witness_draw`.

Problem: the second half computes `median_estimates` over the single fits and compares it with the
reported value. It is the first assertion again, not a mutation of the code under test. The real
mutation sensitivity comes from the bit-for-bit point test, which fails under M1.

Fix: drop the second half or rename it, and say in the module docstring that M1 is caught by
W-i1.

### 6. NIT: the Jensen test asserts more than Jensen

Location: `test_the_variance_is_at_most_the_mean_split_variance`.

Problem: `reported.variance < min(split_variances)` is a property of this draw, not of Jensen's
inequality, which bounds by the mean only. It is fine as a declared draw property, but the
docstring calls the whole test Jensen.

Fix: say "and on this draw, below every split variance" in the docstring.

### 7. NIT: mean_over_splits raises a bare ValueError with no remedy

Location: `interventions/learned.py:mean_over_splits`.

Problem: if one split omits the estimate (the `_average_over_folds` warning path, a validation
fold with no row in the rule's arm) or reports a different status, the fit stops with "the splits
of a learned-rule fit report different estimates" and no remedy. The median path warns and drops.
At the learned-rule target there is only one name, so the right answer is a refusal, but it should
name the fix (fewer folds, `repeats=1`, or more rows).

Fix: raise `DataError` (or `CapabilityError`) with a remedy, or leave it and document it as an
internal guard. Low priority.

### 8. NIT: the summary note is vague for the data-scientist reader

Location: `_summary/vocabulary.py`, `repeated_splits_mean`.

Problem: "the row estimates the mean of the 3 split values, and its std. error reads the splits
together" leaves "split values" and "reads the splits together" undefined.

Fix: for example, "Each row is the mean over 3 random splits into folds. Each split learns its own
rules, so each split has its own target, and the row estimates their mean. Its std. error comes
from the averaged influence curve of the splits."

## Checked and fine

- Estimator and variance: `mean_over_splits` and `_second_moment_over_n_squared` match section
  2.2; at R = 1 `_combine_repeats` returns the single report unchanged
  (`test_one_split_is_bit_for_bit_the_ordinary_fit`). The pooled report uses the centred
  `influence_variance` of the mean curve, which reduces to the shipped pooled rule at R = 1.
  Clusters are refused before the combination, so the row-level rules are the right ones.
- The bootstrap replicate path's `_combine_repeats` call is unreachable for a learned-rule fit
  (`n_bootstrap` is refused) and harmless.
- Refusal order: the (i2) row comes after the data rows and the fold-policy rows and before F27,
  and the tests pin both neighbours. The remedy runs on the engine and on the method. The row
  needs the data, so the data-less constructor call skips it; that is correct because the
  constructor cannot see `id=`.
- The surface refusals (`freeze_learned_rule`, `simulated_confounding`, the four rule-holding
  `refute` tests, the support report, `truncation_curve`) carry `DIFFERENT_ESTIMAND` with a
  runnable remedy, and `placebo` runs at R > 1. The omitted-variable bound already refuses every
  learned-rule fit under X11 (n).
- Serialization of `LearnedRuleRecord` and `LearnedRuleSplit` round-trips through both paths, and
  no migration code was added.
- Docs: the "mean over splits" section, the refusal table, the cv-tmle.md exception, the roadmap
  (i2) row and the hard-stop row agree with the code. `python -m tests.prose` and
  `test_documentation_prose.py` pass.

## The two files the implementer did not run

`test_simulated_confounding.py` and `test_capability_row_sweep.py` together did not finish inside
a 19-minute run with 8 workers; the 45% that ran had no failure. The subset selected by
`-k "learned or rule_table or order or repeat"` (41 tests, including the fit-wide rule-order test
that this PR edits) passed in 13.7 minutes. The implementer should still run both files whole,
split across invocations if needed, and `nox -s docs`, before handoff.
