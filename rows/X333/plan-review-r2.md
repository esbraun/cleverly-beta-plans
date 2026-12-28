**Verdict: amend then implement**

Plan rev 2, reviewed 2026-12-28 at cleverly-tmle `0c2e4d0b`. Blockers 0, majors 2, minors 4, nits 1.

Reviewed: `git diff b6ed4108 18286f19 -- rows/X333/`. `18286f19` is the merge of rev 2 (`49448820`) into `main`, and had to be fetched first. The working tree matches it for this row.

The refusal, its placement, the unit-diagonal rule and the naming rule are sound. Both majors are one false sentence in section 1: "every fit it lets through returns the numbers it returns today", with only a point estimate lost. No redesign is needed. The numbers come from throwaway scripts run on an export of `0c2e4d0b`, since deleted.

## Are the first review's findings closed?

| finding | result |
| --- | --- |
| 1 | mostly closed. The contract change is stated and justified, and a rerun agrees that the refused point fits had no interval on either scale. The bootstrap is missed, finding 1 below |
| 2 | closed for the wrong number. The rule chosen is too strict, finding 2 below |
| 3 | closed for `effect_modification=`. No finding on that rule |
| 4, 6, 9, 10, 12 | closed |
| 5 | closed, except the witness in finding 5 below |
| 7 | the refusal is right, but the "today" column is wrong, finding 4 below |
| 8 | the two rows were added. The bootstrap row is missing, finding 1 below |
| 11 | closed. Moving the release notes to the PR body is fine |

## Findings

### 1. Major: the check changes the bootstrap interval of fits it admits

A bootstrap replicate calls `_repeat_draws` (`tmle.py:11700`), and `_run_draws` (`bootstrap.py:898`) drops any replicate that raises. So a fit whose own folds all pass can lose replicates that complete today, and its percentile interval moves. The route table has no bootstrap row.

`effect_modification=`, difference scale, fold targeting, `n=300`, 5 folds, `n_bootstrap=40`, the check emulated with the plan's unit-diagonal rule. `V` is coded 37.2/41.9. The interval is for the change from the common to the rare value:

| seed, rare rows | failed today | failed with the check | 95% interval today | with the check |
| --- | ---: | ---: | --- | --- |
| 0, 12 | 0/40 | 8/40 | -0.965, 0.068 | -0.857, 0.092 |
| 1, 12 | 0/40 | 13/40 | -0.651, 0.463 | -0.461, 0.475 |
| 2, 15 | 0/40 | 6/40 | -0.373, 0.721 | -0.375, 0.733 |

At 0/1 the same replicates fail today, so the check gives the same failure count at both codings. It is therefore consistent with the row's reason. But the interval then conditions on resamples in which every fold holds the rare level, and the plan says no interval changes. The same applies to a jackknife or replicate-weight refit of an admitted fit: one refused refit can cost the fit its refitted variance.

**Remediation.** Keep the check in refits, because a replicate must follow the fit's rule. Then:

- limit the claim in section 1 to point estimates and influence-curve intervals of admitted fits, and state the refit effect;
- add the bootstrap row to section 2, and say in the PR body and the docs that such replicates are now dropped and counted;
- test an admitted fit with `n_bootstrap` at 0/1 and 37.2/41.9: `n_failed` must be equal and above 0;
- the main session should decide whether this makes the row statistical. My reading is no: it extends the shipped rule that a singular replicate is dropped (`conditional-effects.md`, the bootstrap paragraph). The reason should be written down, since the plan rests "no section 2a" on the false sentence.

### 2. Major: the unscaled rule on positive-weight `msm=` rows refuses sound default fits

Section 3 applies the unscaled 1e-10 rule to the positive-weight rows alone. That Gram can fall below the line when the all-row Gram passes, only because of the units of `V`. This is finding 3 of the first review on another route. It is worse here: it reaches **pooled** targeting, the default, and those fits report an interval.

With 300 rows, 60 of weight 0 and `V` scaled so that the all-row value is 1.03e-10, 6 of 40 seeds fell below 1e-10 on the positive-weight rows. Two were fitted, raw and with `V` standardized:

| seed | sd of `V` | all rows | positive-weight rows | `msm[a]` (SE) raw | standardized |
| --- | ---: | ---: | ---: | --- | --- |
| 4 | 37,254 | 1.03e-10 | 9.61e-11 | 0.1132 (0.067) | 0.1134 (0.067) |
| 15 | 37,613 | 1.03e-10 | 9.93e-11 | 0.1057 (0.0666) | 0.1058 (0.0666) |

Here the weight-0 rows were chosen at random, so the band is narrow. It should widen when weight 0 marks a domain whose `V` is larger than elsewhere; that was not run.

The rule also misses in the other direction. A fold can pass on its positive-weight rows and still be refused by `MSMSet.subset`, which reads all its rows, after the learners and with the old text.

**Remediation.** Leave the shipped all-row unscaled checks as they are. For the new positive-weight checks (whole sample, stratum, fold) use the unit-diagonal rule. For an `msm=` fold, refuse when **either** the unscaled all-row Gram fails, which is exactly what `subset` refuses, **or** the unit-diagonal positive-weight Gram fails. Test an income-scale `msm=` with some zero weights under pooled targeting that must still fit.

### 3. Minor: the zero-weight refusal reuses a text that misleads there

For the whole sample and each stratum the plan keeps the shipped text: collinear "across the arms", "check that a modifier is not constant". When only weight-0 rows carry the term, the modifier does vary in the user's data, and nothing in the text points at the weights. That is the kind of message this row exists to remove. **Remediation:** when the all-row Gram passes and the positive-weight one fails, say that the terms are collinear over the rows of positive weight, and assert those words. Keep the shipped text for an all-row fault.

### 4. Minor: a fold with no positive-weight row does not always complete today

Section 2 says "completes" on either axis. Reproduced on two seeds each, under fold targeting:

| route | today |
| --- | --- |
| `effect_modification=`, difference | completes, with no interval |
| `msm=`, identity | completes, with no interval |
| `effect_modification=`, log ratio | `DataError`, "both arms predict zero everywhere", which is false |
| `msm=`, logit | `ValueError: array must not contain infs or NaNs` |

**Remediation:** correct the row. Refusing all four is right. Test all four, since a control that expects completion fails on the last two.

### 5. Minor: the scale test needs its witness

"An income-scale modifier that passes on the whole sample still fits" passes under the unscaled rule too, unless a fold lies below 1e-10. **Remediation:** assert in the test that at least one fold's unscaled value is below 1e-10 and the whole-sample value is above it.

### 6. Minor: `row.md` still says "never a wrong number"

The triage log entry of 2026-12-27 reads that way, and the entry of 2026-12-28 contradicts it without saying so. The priority is still S3 although the row now fixes arbitrary coefficients. The first review asked for a higher severity or a separate row, and the Remediation table marks that finding adopted without answering this part. **Remediation:** raise the priority, or record why S3 stands.

### 7. Nit: two constant terms with no intercept

If two terms are each constant and nonzero in a fold, and the design has no whole-sample constant column, the second wording is used. It is true but does not name the cause. Accept it, or name the terms when two or more are constant.

## Checked, no finding

- **Unit-diagonal rule for `effect_modification=`.** It catches a term that is constant in the fold at every coding tried, and a zero column through the zero diagonal. It admitted every fold of an income (sd 9.95e4), a year, a mean-300 sd-1 variable, a lognormal, and quadratic and cubic age (lowest 1.1e-06). A rare level of tiny weight can fail it at some codings, but the shipped whole-sample check already refused each of those cases.
- **Naming rule.** Each named term is a true cause: a zero column is always singular, and a constant one is always collinear with a whole-sample constant column. A term such as `a:V` with `V` constant and nonzero is not named, while `V` is, which is right. Finding the constant by value covers a renamed intercept. A basis that only spans the constant takes the second wording, which is true.
- **Whole-sample order for `effect_modification=`.** `EffectModificationSet.evaluate` builds the design and runs the shipped check first, so a whole-sample fault is not blamed on a fold.
- **Placement.** Last in `_repeat_draws` is before any learner on the fit, shared-nuisance, `planned_fits` and bootstrap routes. The C-TMLE override calls the parent method.
- **Still only refuses.** For the point fit, yes: no estimator, fold draw or variance formula changes. For refit-based intervals, no: finding 1.

## Remediation (rev 3)

Rev 3 changes the direction: the headline is reported and the fold's own values are left out, so the row
is statistical. The coordinator chose this on the thread's recommendation. Eric has not approved it.

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted another way. Replicates compute no fold report, so a singular fold drops none at any coding | R4 |
| 2 | adopted. Unit-diagonal rule on every new check | 2a.3, 3 |
| 3 | adopted. Own text for weight 0 | R3 |
| 4 | adopted. A fold without weight keeps its initial fit | 2a.2 |
| 5 | adopted | 4 |
| 6 | adopted. `row.md` corrected | row.md |
| 7 | accepted as is; the second wording is true | 3 |
