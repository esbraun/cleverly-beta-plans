# X337: check of the independent review of the change

Checked: cleverly-tmle `36006ebb...6d0e6ed6` against the nine findings of the independent review. The checker did not write the change. "Base" is `36006ebb`. "Now" is `6d0e6ed6`.

**No blocker among the nine findings.** Each points at something real. In five of the six "blockers" the base gives the same result or a worse one. In the sixth (finding 2) the effect is new, but it is at most .01 standard errors (SE).

**One major defect that the review did not find.** The new likelihood check also refuses good steps in survival C-TMLE. In 40 small samples, 2 fits that converged at the base no longer converge, and the run takes 290 s instead of 86 s. One constant repairs it. This should go in before the merge.

**The change does what it promises.** On a cost outcome with bounds 0 to 1,000,000, the arm means go from 28 to 36 SE off to at most .11 SE off. An ordinary dense fit is identical to the last bit.

| # | finding | verdict | reviewer | here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | clustered contrast is not protected | confirmed, on a constructed law only. The base has the same error in SEs and 11 times the error in size | blocker | **minor** (text) | partly: the plan says that clusters do not enter | before the merge, two sentences |
| 2 | the backward hazard pass reads held-out events | confirmed and new. It moves an estimate by at most .01 SE | blocker | **minor** (text) | partly: plan 2.3 accepts it for the pooled floor | before the merge, a docstring |
| 3 | a rule with no event among its followers reports convergence | not a defect as stated: no such fit converged. An interval near zero is shown, as at the base | blocker | **minor**, not of this change | yes for the point fit, no for the hazard walk | can wait |
| 4 | the root check misses separation of nearly equal rows | confirmed, only below a relative distance of about 1e-6 | blocker | **minor** | no | before the merge, five lines |
| 5 | an unsearched bounded step has no loss limit | confirmed, bit for bit the same at the base. No default reaches it. The docs promise too much | blocker | **minor** (text) | no | before the merge, one sentence |
| 6 | the 1e-12 guard can move a mean | confirmed, from a range of about 1e10 times the mean. The base is far worse there | blocker | **minor** (text) | yes: the plan check found the same limit | before the merge, one sentence |
| 7 | survival selection keeps cells held from the full data | confirmed, unchanged from the base and documented | major | **minor** | yes, in the docstring | can wait |
| 8 | the continuation test is too weak | confirmed for the point routes. One route was never reached. Wrong for the hazard walks | major | **minor** (tests) | no | before the merge |
| 9 | the reported share moved can be wrong | confirmed. It is a diagnostic only | minor | **minor** | no | before the merge |
| new | the likelihood check refuses good steps | a regression in survival C-TMLE | not raised | **major** | no | **before the merge** |

## How it was checked

- Every input ran through the public estimators at the base and now, unless the text says otherwise.
- The fixes were tried in a scratch copy. No registered study and no full suite was run.
- Sizes: 14 to 60 draws for hazards, 80 to 300 for point fits.

## New: the likelihood check refuses good steps

The hazard walk refuses a step whose loss is above the loss of its start by more than 1e-11 of its size. In survival C-TMLE a later candidate starts at a fit that is already targeted. The next root can then lie slightly above the start. The walk refuses the step and uses the maximum-likelihood fallback, which hardly moves.

Law: three covariates, two visits, n = 400, about 1% events per visit, logistic hazard, 40 draws.

| | converged | time |
| --- | ---: | ---: |
| base | 40 of 40 | 86 s |
| now | 38 of 40 | 290 s |
| with the fix | 40 of 40 | 96 s |

- Draw 2: base 0.0025072 (SE .0186), converged. Now 0.0024850, `max_iter_reached`, 24 s instead of 1.4 s.
- Draw 12: base 0.0027688 (SE .0176), converged. Now 0.0027095, `max_iter_reached`, 23 s.
- The estimates move by at most .004 SE. The lost convergence and the time are the harm.
- Hazard `LTMLE` with the same kind of learner showed no change in 80 draws.

**Why a small slack is enough.** Most refused steps were between 1e-10 and 1e-4 above the limit, relative to the loss. One was at .023. The runaway that the check exists for was at 11.

**Fix.** Set `_LOSS_SLACK` to 1e-3. The one-step and separable walks read the same constant. All 60 C-TMLE draws tried (40 at n = 400 and 20 at n = 1,500) then equal the base to 1e-6 SE. In 47 draws with unpruned trees the results equal those of the present code, and the largest risk is .154.

**Test.** `test_it_lets_a_later_link_reach_a_root_just_above_its_start`, on draws 2 and 12. It fails now.

**Study.** This constant is part of the frozen rule, so it must be settled before the study is declared.

## 1: clusters

The witness reproduces. Converged in all rows.

| | floor | ATE (truth 0) | SE | error in SE |
| --- | --- | ---: | ---: | ---: |
| base | .0005 | .0022222 | 4.5e-5 | 49 |
| now | 4.6e-5 | .0002043 | 4.2e-6 | 49 |
| a number, 1 - 1e-9 | 1e-9 | 4.4e-9 | 3.6e-7 | .01 |

The interval is wrong in both versions, and the error is 11 times smaller now. The law needs residuals that cancel almost exactly within each cluster and arm. Shared cluster effects do the opposite.

**Natural clustered laws show nothing.** 150 clusters of 20, fitted logistic propensity of the wrong form, true outcome model:

| law | draws | base, bias in SE (ATE; arms) | now | floor 1e-9 |
| --- | ---: | --- | --- | --- |
| cost, cluster covariate | 80 | .47; -1.19, -.47 | -.13; -.13, -.16 | the same as now |
| cost, person covariate | 80 | 1.07; -1.69, -.63 | .08; .01, .08 | the same as now |
| rare event | 49 | -.58; .53, -.28 | -.57; .53, -.27 | -.59; .60, -.20 |

**A floor from cluster sums** repairs the witness (ATE 2.9e-8). It changed nothing in two memorizing laws (1-nearest-neighbour, 200 and 1,500 clusters): the same floor and the same SD. So it would cost little stability there. But it needs the cluster codes on every route, for a law that nobody will meet.

**Fix.** The outcome-floor section says that the rule reads rows and not clusters, and does not cover residuals that cancel within clusters.

## 2: held-out events in the backward hazard pass

Two visits, a covariate after baseline, two folds. Only held-out events at visit two were changed (ten times as many).

| n = 20,000, unpruned tree | floor at visit two | training pseudo-outcome, mean change |
| --- | --- | --- |
| base | .0005, fixed | 0 |
| now | .000176 to .000285 | 5e-5, on a mean of .0019 |
| training rows only | 1e-12 | 0 |

- The leak is new. It is one number per node, and no learner fits on a held-out row.
- Its effect on the reported risk and ATE, against a floor from training rows only: at most .01 SE in 16 draws.
- At n = 3,000 the cap binds and nothing leaks.
- The cells held at zero read all rows at the base too.

**Training rows only is the worse repair.** On its own training rows a tree has no residual, so the floor drops to 1e-12. That also moves fits that equal the base today, and the plan keeps registered evidence on the ground that such fits do not move.

**Fix.** The docstring of `fold_hazards` claims that the pass reads no held-out row. It and the longitudinal page now state the two exceptions. This is the argument of plan section 2.3.

## 3: a rule whose followers have no event

Rule A = W, hazard walk, one visit. All fits read `experimental`, and all are unconverged (`max_iter_reached`) at the base and now.

| input | base: rule, interval | now |
| --- | --- | --- |
| the review's input, rule alone, either algorithm | .0005, .000485 to .000516 | the same, floor .0005 |
| the same with "never treat" beside it | .0005, the same interval | 1e-12, 9.7e-13 to 1.03e-12 |
| n = 4,000, 20% events off the rule, tree or logistic | .0005, .000485 to .000516 | the same |
| n = 40,000, 1% events off the rule, tree, iterative | .0005, .000496 to .000504 | .0000988, .0000981 to .0000995 |

- The review assumes that the arms of non-followers set the floor. The code counts only rows that a reported regimen follows. The rule alone therefore keeps the floor at .0005.
- With a second regimen the floor can reach 1e-12. The other regimen then stops at its ceiling, so the shared solve does not converge.
- The user sees a tight interval around the floor, a convergence warning and the experimental label. That is wrong and as old as the hazard walk. The point fit withholds the interval in this case since the first implementation review.

**Fix, in its own row.** Give a regimen without an event among its followers the withheld status that a constant arm has. Not in the patch.

## 4: nearly equal design rows

- The two-row example reproduces. The check is right down to a distance of 3e-6 and wrong from 1e-6 down. The reflected version behaves the same.
- **Working models do not get there.** A working model with a calendar year on its raw scale is refused as collinear, at a distance of about 5e-4. A centred modifier that separates the outcomes is caught, and its intervals are withheld.
- **Two stochastic policies can get there.** Their probabilities differed by 1e-7, with no event in one arm. Now: `converged=True`, risk .0886145. With the fix: `separation_suspected`, the same estimate. The interval is withheld in both, because the arm is constant.
- The base has no such check at all.

**Fix.** Run the search in an orthonormal basis of the columns. On 300 random nearly collinear problems with overlap it gave no false alarm. The linear-program comparison still passes.

**Test.** `test_rows_that_nearly_coincide_still_separate`. It fails now from 1e-6 down.

## 5: a bounded step without a search

- The example reproduces: risk .8808 where the data say .51, interval .841 to .912, not converged. The base gives the same digits.
- After 2 or 20 rounds the walk is back at .5. With `iterate="best"` and 20 rounds it reports .5.
- It takes `step_bound=1` and `step_search=False` together. The defaults are no bound, and a search when a bound is set. The searched step ends at .51 after one round.

**Fix.** The longitudinal page promises the check for both algorithms. It now names this exception. A check in the code would change an option that exists to copy the fixed step of `tmle3`.

## 6: the 1e-12 guard

| upper bound, true means .1 and 10 | base ATE (truth 9.9) | now |
| --- | --- | --- |
| 1e6 | 0 (SE 16), not converged | 9.9, SE .0016 |
| 1e11 | 0 (SE 1.6e6), not converged | 9.9, SE .0016 |
| 1e12 | 0 (SE 1.6e7), not converged | 9.0, 8.97 to 9.03 |
| 1e13 | 0, not converged | 0, -.31 to .31 |

- An ordinary cost law with means 42 and 63 (n = 4,000) is right up to 1e9 and moves by .03 SE at 1e11. At 1e12 the targeting step no longer moves, because its tolerance is met at the start: the untreated mean shifts by 1.1 SE. At 1e14 both arms are wrong.
- The fit says "converged" and gives no convergence warning. It does read `experimental`: the score check reports a score far above its threshold.
- Nobody declares such a range for a mean of this size.

**Fix.** The docs said that the clip vanishes faster than the SE. They now name the 1e-12 limit.

## 7: held cells in survival selection

- Confirmed in the code. The base did the same, and also built the whole start from all rows. The change removed most of that dependence.
- The docstring of `selection_loss` says that a held cell is held from the full data.
- With the masks taken from the training rows, one of 14 small-sample fits changed: the estimate by .003 SE and the SE by 3%.
- A cell without a training event would then sit at exactly zero, and a held-out event there would be scored at the 1e-12 clip.

**Fix.** None now. If the row is opened, rebuild the branch in the test after the permutation, as the review says.

## 8: mutations

| mutation | tests now | tests with the patch |
| --- | --- | --- |
| later DR-TMLE solves with another pair | fails | fails |
| later DR-TMLE solves with other counts | **passes** | fails |
| missing-outcome rounds with another pair | **passes** | fails |
| later C-TMLE link with another pair | **passes** | fails |
| later C-TMLE link with another share moved | **passes** | fails |
| hazard walk that keeps the old clip and records the new pair | fails (2 tests) | fails (4 tests) |

The case named "drtmle, missing" never reached the missing-outcome rounds, because it did not declare a trial. The code is right on every route tried.

**Fix.** Each continued call must equal the first call of its own chain in the pair, the counts and the share. A trial with missing outcomes is added. A new test reads the clipped hazards themselves.

## 9: the share moved

Confirmed for longitudinal working models and separable effects. The value goes to `share_floored` alone. No estimate, interval or label reads it.

**Fix.** `combined_floor` takes the scored predictions of a shared solve and counts against the common pair. Test: `test_a_shared_interval_reports_the_share_it_moves_itself`. It fails now. The stacked start in `joint.py` drops the share, so it stays as it is.

## Own look at the change

| law, fitted learners | draws | base: bias in SE, ATE and arms | now | converged, base and now |
| --- | ---: | --- | --- | --- |
| cost, mean near 45 and 68, bounds 0 to 1,000,000, n = 2,000 | 300 | -.92; 35.8, 27.9 | .11; -.11, .03 | 0, 1.00 |
| dense binary, n = 1,000 | 200 | -.12; .12, -.06 | identical | 1.00, 1.00 |
| rare binary, about 7 and 11 events per arm, n = 20,000 | 200 | -.08; .11, .00 | .11; -.10, .06 | .42, .99 |
| rare binary, about 30 and 50 events per arm, n = 20,000 | 60 | .00; .08, .09 | .01; .08, .10 | 1.00, 1.00 |

- **The rarest law has two visible changes.** The SD of the untreated mean rises from .00025 to .00032, because the base cannot report a risk under .0005 when the truth is .00066. And 1% of the fits read `supported`, against 48% at the base, because the new label asks for ten events. Coverage is .94 to .97 now. The plan promises nothing below ten events, so both are intended. The SD does not change with 30 events.
- Coverage on the cost law is .96 to .98 now. It was 0 for both arms.
- Outcome and bounds times 7.3: estimate and SE scale to rounding.
- Reflected outcome: the estimate and SE mirror to 1e-10, and the floor and ceiling swap.
- Doubling the declared range moves the estimate by less than 1e-5 SE.
- A saved and reloaded result has the same estimates, intervals and floor.

## The patch and its tests

The patch holds the slack, the root check, the share moved, the three texts and the tests. These ran in the scratch copy:

- 48 directly affected test files (hazard walks, survival C-TMLE, separable effects, working models, solvers): 1,867 passed, 82 skipped, 3 failed. The three failures need study files that a lean checkout does not hold. They fail in the same way without the patch.
- The outcome-floor files pass. Each new test fails on `6d0e6ed6`, except the hazard clip test and the trial with missing outcomes, which fail under their mutations.
- The full suite, the documentation build and the documentation check were not run.

**Is a repeat of the review needed? No.** The slack changes estimates, but only back to those of the base in every draw tried, and its test fixes that. The root check adds a refusal in cases that the new test settles. The other changes are texts, tests and one diagnostic.

The tried fix is [fix.patch](evidence-review/fix.patch), against `6d0e6ed6`. The probe scripts are beside it.
