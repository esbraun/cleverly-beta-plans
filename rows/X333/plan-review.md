**Verdict: amend then implement**

Plan rev 1, reviewed 2026-12-28 at cleverly-tmle `0c2e4d0b`. Blockers 1, majors 4, minors 6, nits 1.

The placement idea, the route inventory and the two weight rules are sound. The premise that the check refuses only fits that already fail is false. Implementation should wait for a rev 2 that settles findings 1 to 5. No redesign is needed if the refusal is kept.

The numbers below come from throwaway scripts, since deleted. Common design: 300 rows, a two-valued modifier `V` with 6 rows at the rare value, `n_folds=5`, `Linear(["V"])`. Each finding states what to rerun.

## Claims checked

| claim | result |
| --- | --- |
| `effect_modification.py:769`, `:633`; `influence.py:6892`; `tmle.py:10056`, `:11128`, `:4657`; `blip.py:1546`; `longitudinal/msm.py:59-66`, `:645-646`; `bootstrap.py:905` | correct |
| `_failures.py` records both error types | correct. The file is `src/cleverly/validation/_failures.py` |
| `learners/crossfit.py:137` supports the "fewer folds" remedy | **wrong**, finding 4 |
| fold targeting ends in `LinAlgError` for both scales | true for a 0/1 modifier only, finding 1 |
| `msm=` with a term carried only by weight-0 rows ends in `LinAlgError` | true for a 0/1 modifier only, finding 2 |
| `msm=` under fold targeting is refused by `MSMSet.subset` after the learners | correct (reproduced) |
| the `effect_modification=` twin with zero weights is already refused | correct (reproduced) |
| LTMLE and `BlipProjection` untouched | correct. Neither solves a projection per fold |
| CTMLE, DRTMLE | correct. Both refuse fold targeting, and both refuse `msm=`, so row 4 does not reach them. `AdaptiveIPTW` refuses `msm=` too |
| route table complete | no missing per-fold route. A controlled direct effect enters through `_prepare_shared`, and `planned_fits` and refits also call `_repeat_draws`. Delete-one-cluster and replicate-weight refits belong in the table, finding 8 |
| two-phase and case-control designs | refuse `msm=`, `effect_modification=` and fold targeting (`two_phase.py:1050-1073`). No finding |
| row-constant continuous-dose design | every fold has the whole-sample Gram, so no new refusal. No finding |
| collapsed single-fold draw | skipped, matching `_solve` and `_solve_projection`. No finding |
| memory on a continuous dose | one `(n, p)` node at a time, as `MSMSet.precheck` does. No finding |

## Findings

### 1. Blocker: the check refuses fits that run today and report a correct headline

Section 1 says every refused fit already fails, except a near-singular Gram whose "fold coefficients are rounding noise". Two facts contradict the conclusion drawn from that.

- **It is the ordinary case, not an exception.** An exact `LinAlgError` needs a column that cancels exactly, such as a 0/1 modifier. With the same 6 rare rows coded 0.3/0.7 or 37.2/41.9, the difference-scale fit completed in 8 of 8 seeds at each coding. The log-ratio fit completed in 7 of 8 at each.
- **The headline is not noise.** Under fold targeting the reported estimate is the projection of the stitched targeted fit over all rows (`tmle.py`, `estimates.update(fold_evaluated if self.cv_evaluation else pooled)`). The per-fold solves of the difference feed only `cv_targeting`. Seed 0, difference scale, unpenalized learners:

| coding of `V` | headline effect at the common value | headline change to the rare value | same change in the singular fold |
| --- | ---: | ---: | ---: |
| 0.3 / 0.7 | 0.087520 | 0.294614 | 0.066 |
| 37.2 / 41.9 | 0.087520 | 0.294614 | 0.022 |
| -1.1 / 2.3 | 0.087520 | 0.294614 | -0.022 |

Seeds 1 and 3 behave the same way. The headline does not depend on the coding; only the singular fold's diagnostic does. On the log ratio the headline agrees to about 1e-4 across codings when the fit completes.

What limits the loss: these fits already report no interval. On the difference scale at 37.2/41.9, `.std_error` raised `CapabilityError` in all 10 seeds with 6 rare rows and 5 folds. With 30 rare rows and 15 folds it did so in the 9 of 10 seeds that had a singular fold, and the one seed without a singular fold kept its interval. Only point estimates are lost.

So the plan removes a working, identified point estimate from users with a rare numeric level. That may still be right: today the outcome depends on how the modifier is coded, `cv_targeting.fold_estimates` publishes noise, and `msm=` already refuses. But it is a contract change, and the plan uses the false premise to skip section 2a and the independent challenge.

**Remediation.** Choose one and write it down:

- (a) Keep the refusal. Replace the "already fails" claim with the facts above, justify the refusal by coding invariance and the published fold values, say that only point estimates without an interval are lost, and list the newly refused fits in the PR body and the release notes. Correct `scope.md`, which records only the 0/1 coding. This is the smaller change and what the row asked for.
- (b) Withhold the singular folds' diagnostics and keep the headline, for `msm=` too. This is statistical, so it needs section 2a and a challenge.

I recommend (a), with (b) recorded as the alternative. The main session should confirm that dropping these fits is acceptable.

### 2. Major: the zero-weight `msm=` route returns wrong numbers today

Row 4 says it ends in a bare `LinAlgError`. With `V` constant on every positive-weight row, pooled targeting and a coding other than 0/1, the fit completes and reports arbitrary coefficients. The data and learners were the same, and only the coding changed:

| link | coding | `msm[V]` | `msm[a:V]` |
| --- | --- | ---: | ---: |
| identity | 0.3 / 0.7 | 0.5205 | 1.292 |
| identity | 37.2 / 41.9 | -0.159 | 0.1639 |
| identity | -1.1 / 2.3 | -0.3428 | 0.2305 |
| logit | 0.3 / 0.7 | 3.114 | -2.748 |

These coefficients are not identified, unlike the headline in finding 1. The planned whole-sample check fixes this, but the row is filed as S3 with "no estimate is wrong".

**Remediation.** Correct row 4, raise the severity or open a separate row, state it in the release notes, and add a test with a non-0/1 coding for both links.

### 3. Major: the unscaled 1e-10 rule refuses well-solved folds of a badly scaled basis

The reciprocal condition number depends on units. With a mean-zero modifier of standard deviation 9.95e4 (an income, say), the whole-sample value is 1.01e-10, so the fit is admitted. At least one fold fell below 1e-10 in 3 of 3 seeds (lowest 7.06e-11, 7.38e-11 and 8.95e-11). Those fits complete today with sound fold coefficients: solving a 60-row Gram at 9.0e-11 matched the standardized solve to a relative error of 2e-14. The plan's "rounding noise" is false here. The message would also be false, because nothing is collinear in the fold, and merging a level does not apply.

`msm=` already refuses these folds, so this is a new refusal for `effect_modification=` only.

**Remediation.** For the `effect_modification=` fold check, compute the reciprocal condition number after scaling the Gram to unit diagonal, treating a zero diagonal as singular. A truly constant column still fails it. Keep the unscaled rule for `msm=`, so it matches `MSMSet.subset`. Test an income-scale modifier that must still fit.

### 4. Major: "fewer folds" contradicts the policy the plan cites

`_POST_DRAW_REMEDY` says that "trying fold counts or seeds until one fits would choose the partition by the values it must not read". It rejects fold counts as well as seeds, so the plan is not "in line with" it. The 1-cluster refusal can offer a count because `J // 2` folds always pass. No count is guaranteed here. The remedy also does not apply to a supplied `split_plan`.

**Remediation.** Drop "request fewer folds" and lead with pooled targeting. Then offer merging the level, or dropping the term. If the owner wants fold count kept because `scope.md` lists it, say why a covariate-driven choice is acceptable and remove the citation.

### 5. Major: the tests would not catch findings 1 to 3

- Every planned case uses a 0/1 feature, the one coding that raises `LinAlgError`. An implementation that only caught `LinAlgError` and reworded it would pass the difference-scale cases if it also ran early.
- The mutation control expects `LinAlgError` with the preflight removed. That is wrong for `msm=`, whose fold case then ends in the old `DataError`. Split it by route.
- No test asserts that a fit near the threshold still runs.

**Remediation.** Parametrize over codings 0/1, 1/0 and 37.2/41.9. For the last, the mutation control is that the fit completes. Add the scale test of finding 3 and the zero-weight test of finding 2. Add a CDE (`intermediate=`) fit and `planned_fits`, which must refuse the same way.

### 6. Minor: a constant term is not always the cause

"Its 60 rows hold one value of ['V'], so the terms are collinear" holds only if the constant is zero or a constant lies in the span of the other terms. A custom `msm=` design with no intercept can have a harmless constant column while two other terms coincide. **Remediation:** name a constant term only when it is zero in the fold or the design has a column constant over the whole sample. Detect the intercept by value, as `intercept_columns` does, not by name. Compute ranges only where `h > 0`, since a term may vary only at nodes with zero projection weight.

### 7. Minor: a fold with no positive-weight row

The Gram is then empty, and the text would read "its 0 positive-weight rows hold one value". Today both `msm=` and `effect_modification=` complete on such a fold with finite headline estimates. **Remediation:** give this case its own sentence, test it, and count it among the newly refused fits of finding 1.

### 8. Minor: refit routes missing from the table

Replicate-weight refits (`_replicate_refit`) set weights to 0 on the full rows, so they newly meet the whole-sample `msm=` check. Delete-one-cluster refits meet the check on their own rows. Both record the error instead of raising. By finding 2, a replicate that returned arbitrary coefficients will now be recorded as failed, which is right. **Remediation:** add both rows.

### 9. Minor: place the check last in `_repeat_draws`

Right after the cluster check, it runs before `_refuse_arm_without_respondent`. The code puts that refusal ahead of the fold preflights because their remedies do not help such data, and the same holds here. **Remediation:** call it after `_refuse_constant_binary_outcome`. It is still before any learner, and the user's design function runs only once the cheaper refusals pass. Evaluate the design once for all draws.

### 10. Minor: the message does not name the repeat

With `repeats=2`, "validation fold 2" is ambiguous. **Remediation:** add the repeat when there is more than one draw, and assert it in the `repeats=2` test.

### 11. Minor: docs list

Name `msm-projections.md` (the `targeting_scheme="fold"` row, line 359) instead of "the working-model page". Add the `targeting_scheme` parameter text in `tmle.py` and `methods.py`, `docs/user-guide/methods-learners.md:1230`, and the release notes for findings 1 and 2.

### 12. Nit: "solves the projection inside every validation fold"

For the difference and `msm=`, the fold solve produces the fold report, not the targeting step. "Reports the projection inside every validation fold" is true on every route.

## Remediation (rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, option (a). The contract change is stated and justified; `scope.md` corrected | 1 |
| 2 | adopted. Recorded as a wrong number; fixed by the same check | 2, 3, 4 |
| 3 | adopted. Unit diagonal for `effect_modification=`, unscaled for `msm=` | 3 |
| 4 | adopted. "Fewer folds" dropped | 3 |
| 5 | adopted | 4 |
| 6 | adopted | 3 |
| 7 | adopted, refused with its own sentence | 2, 3, 4 |
| 8 | adopted | 2 |
| 9 | adopted | 3 |
| 10 | adopted | 3, 4 |
| 11 | adopted, except release notes: they are written per release, so the PR body carries it | 6 |
| 12 | adopted | 3 |
