# X313: check of the repeat independent review

Reviewed change: the fixes in cleverly-tmle `13ec54f54`, `726e3575e`, `10f2349c4` and `3bdec25ce`. Review: independent-review-2.md. A session that did not write the change checked its six findings at `069171ee7`.

**No blocker and no major. Nothing must be fixed before the merge.** Finding 1 is a real error in the degrees of freedom, but only for one constructed contrast that always reads `experimental`. The mutation gate of `sparse-arm-support` fired for the right reason. **No study needs to run again.**

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | cancelling mean slopes drop nonzero fold slopes | confirmed for exact cancellation; near-cancelling contrasts are right | blocker | **minor** | no | recommended now, not required |
| 2 | the count-floor mutation can fire for the wrong reason | partly confirmed: the rule is loose, the recorded gate is right | blocker | nit | no | with 1 |
| 3 | undefined fold slopes have no handling | not a defect: the fit drops or refuses each case first | major | none | yes, the study module says it for a fold without events | no change |
| 4 | an unread and an undefined gradient are not told apart | partly confirmed: only a gradient that the user supplies reaches it, and no interval is shown | major | nit | in part: `10f2349c4` fixed the NaN case | with 1 |
| 5 | the losing-draw label is not tested through contrasts and saving | the label survives; the test gap is real | major | nit, tests | no | with 1 |
| 6 | the page overstates the concentration condition | confirmed | minor | nit, text | in part: the first check corrected the same point in the roadmap | with 1 |

**Must be fixed before the merge: none.** One small patch covers 1, 2, 4, 5 and 6, with tests. I recommend taking it now, because 1 is the only code change that matters and it is short.

**No further outside repeat is needed.** The reasons are at the end.

---

Method: fits through the public API on private seeds, and the package's own dense test calculation. The parent of the fixes is `b9ba55720` (the parent of `726e3575e`). `13ec54f54` changes text only. No registered study and no full suite was run.

## 1. Cancelling fold slopes

**Confirmed. Minor.** `_shared_clustered` drops an arm when its mean slope cancels to 1e-8 of its parts, also when its fold slopes do not cancel.

**How a user reaches it.** Only with `paf + k * ey0`, where `k` equals the mean of `1 / E_v[Y]` over the folds to about eight digits. The report does not print that number. I had to read it from the internal record. The obvious choice, `k = 1 / ey_obs`, differs from it, so nothing is dropped.

**One fit.** 24 clusters of 20 rows, 4 folds, fold slopes 0.76 to 1.29 times the mean. The contrast is `paf + k (1 + d) ey0`.

| d | estimate | SE | df | interval | arms read |
| --- | ---: | ---: | ---: | --- | ---: |
| 1e-2 | 0.99538 | 0.11333 | 19.7404 | 0.75878 to 1.23199 | 1 |
| 1e-6 | 0.98605 | 0.11209 | 19.7211 | 0.75203 to 1.22007 | 1 |
| 1e-7 | 0.98605 | 0.11209 | 19.7211 | 0.75203 to 1.22007 | 1 |
| 3e-9 | 0.98605 | 0.11209 | **19.8302** | 0.75212 to 1.21998 | **0** |
| 0 | 0.98605 | 0.11209 | **19.8302** | 0.75212 to 1.21998 | **0** |

Every row has status `unmeasured_estimand_plugin` and label `experimental`.

**Size.** 40 seeds on each law. "Exact" is the constructed contrast. The ratios are shipped over the tried fix, which agrees with the dense calculation on the test fit.

| law | SE ratio | df ratio, median (range) | width ratio, median (range) |
| --- | ---: | --- | --- |
| 24 clusters of 20 | 1.000 | 1.000 (0.996 to 1.139) | 1.000 (0.991 to 1.000) |
| 12 clusters of 30, rare outcome | 1.000 | 1.004 (0.996 to 1.356) | 0.999 (0.945 to 1.001) |
| 12 clusters of 30, common outcome | 1.000 | 1.000 (0.986 to 1.022) | 1.000 (0.996 to 1.002) |
| 16 clusters, treatment by cluster | 1.000 | 1.000 | 1.000 |

- The worst fit has df 8.81 against 6.50, and a width of 2.173 against 2.300. The width is over 2% short in 3 of 160 fits.
- The SE does not move. An arm with a mean slope of zero takes a factor of 1, so only the df reads it.
- A third input can add an arm with its own factor. With `ey1` added the ranges are the same.

**Near-cancelling contrasts are right.** At `d` of 1e-7, 1e-3 and 0.1 the shipped multiplier and df equal the dense calculation to 1e-6, with two inputs and with three.

**Natural contrasts are not affected.**

- `paf - par` and `paf - par / ey_obs`: shipped and fixed agree on all 160 fits. The parent, with one pooled slope, gave widths of 0.76 to 1.05 times the right one, so the fixes improve these contrasts.
- A difference of fractions between strata: a fold-evaluated fit with strata refuses `paf`. The stacked fit has one slope in every fold, and each stratum has its own arm. `paf[s=0] - paf[s=1]` reads two arms and is unchanged.

**Why not a blocker.** The label is always `experimental`, the contrast has no natural meaning, and the error is a few percent of the width at most in these fits.

**Smallest fix, tried.** Merge all inputs of an arm at once. Drop the arm only if its slope cancels in every fold. If only the mean cancels, store the totals over a tiny nonzero mean slope. No new field is needed, because the code reads only the product. Fitted estimates do not pass through this code.

**Test.** The dense calculation also skipped such an arm, as the review says. It now keeps it. Ten cases (five offsets, two or three inputs) compare the contrast with it, and three of them fail on the reviewed code.

## 2. The count-floor mutation

**Partly confirmed. Nit.** The reviewer's input is possible: `fires` asks only for one mismatch in either direction. It did not happen.

**The committed record.** In `summary.json` the mismatches equal the number of fits that the count floor alone labels, for all four estimands:

| | ATE | EY1 | EY0 | ATT |
| --- | ---: | ---: | ---: | ---: |
| mismatches of the mutant | 369 | 181 | 200 | 691 |
| fits labelled by the count floor alone | 369 | 181 | 200 | 691 |

The shipped label has 0 mismatches in 274,400 readings, so each mismatch is a difference between the mutant and the shipped label.

**Direction.** The raw rows are on another branch and I did not fetch them. Instead I ran the study's own fit function on 3,319 private seeds of `ct_equal100`:

| shipped label, mutant label | ATE | EY1 | EY0 | ATT |
| --- | ---: | ---: | ---: | ---: |
| label, no label | 105 | 60 | 45 | 166 |
| no label, label | 0 | 0 | 0 | 0 |
| label, label (row count under its floor) | 0 | 0 | 0 | 1 |
| mutant not read | 0 | 0 | 0 | 0 |

Every lost label is one that the count floor alone gives. No fit disagrees with the row-floor rule. A unit test already pins one real refit from label to no label.

**So the gate passed for the right reason.** Only its rule is loose.

**Smallest fix, tried.** The control fires only when the mismatches, the lost labels and the count-floor labels are the same number on each estimand. The recorded values do not change, so the summary and its hashes stand.

**Test.** An added label, or one label kept, must stop the gate. Both cases fail on the old rule. A second test reads the committed record.

## 3. Undefined fold slopes

**Not a defect.** No public clustered fit that I tried reaches the division.

| input | what the user sees |
| --- | --- |
| a fold with no event | `paf` is left out, with a warning that names it and suggests fewer folds; the other estimates are reported |
| events in one fold only | the same |
| repeated splits, one draw with such a fold | `paf` is left out of the report; no crash in 12 seeds |
| a fold of weight 0, or with fewer than 2 clusters | `CapabilityError`: at least 2 clusters in every fold |
| an empty fold in a split plan | `DataError`: the fold holds no rows (the split object refuses it, also for a last empty fold) |
| a stratum missing from a fold | refused: `paf` with strata needs `cv_evaluation=False` |
| missing outcomes, or a continuous outcome | refused |

`_paf` raises at a fold risk of zero or less, before any correction is computed. The parents behave the same way. The study module already records it ("`paf` at a fold with no event ... is a lost draw").

**Fix.** None.

## 4. Undefined gradients

**Partly confirmed. Nit.** The fit itself cannot give one (finding 3). A user can pass one through `gradient=`:

| `gradient=` | parent | `726e3575e` | `10f2349c4` and now |
| --- | --- | --- | --- |
| infinite | SE and interval `nan` | `nan`, arm dropped | `nan`, arm dropped |
| NaN | `nan` | `nan`, arm dropped | `ValueError: shares must be finite` |

The reviewer is right that `inf <= 1e-8 * inf` drops the arm. No interval is ever printed, because the curve is `nan` too. The present error for NaN does not name the cause. A numerical gradient at a branch point is finite and gives a very wide interval (SE 24.6).

**Weighted centring.** A NaN weight there does no harm. The fallback does not read it.

**Smallest fix, tried.** `_delta_gradient` refuses a gradient that is not finite, with a message that says so. The merge of finding 1 tests for finite gradients first, so an infinite one keeps its arm. **Test.** NaN and infinity through `contrast()`. The present test of an unread record stays.

## 5. The losing-draw label

**The label survives. Nit, tests only.** A repeated contrast is computed in each draw and then takes the smallest count over the draws. It also takes the status of its inputs.

**One real fit.** 100 clusters of 20, treatment by cluster, 5 splits, seed 280. The ATE has 24.0 effective rows. Its leverage counts by draw are 5.44, 2.93, 3.20, **1.95** and 2.60, and the draw at 1.95 does not give the arms.

| estimate | estimate (SE), df | interval | status, parent | status now | smallest count now |
| --- | --- | --- | --- | --- | ---: |
| `ate` | 0.0735 (0.0373), 10.67 | -0.0089 to 0.1560 | `influence_curve` | `sparse_arm_plugin` | 1.95 |
| `ey1 - ey0` | the same | the same | `sparse_arm_plugin` | `sparse_arm_plugin` | 1.95 |
| `ratio(ey1, ey0)` | 1.1646 (0.0761), 10.37 | 0.9839 to 1.3786 | `sparse_arm_plugin` | `sparse_arm_plugin` | 1.95 |
| `ate - ey1` | -0.4480 (0.0257), 4.69 | -0.5154 to -0.3806 | `influence_curve` | `sparse_arm_plugin` | 1.95 |
| `ate + ey0`, which cancels the concentrated arm | 0.5202 (0.0338), 9.68 | 0.4446 to 0.5959 | `sparse_arm_plugin` | `sparse_arm_plugin` | 8.50 |

- After `dumps` and `loads`, and after `save` and `load`, the ATE has the same numbers, status, reason text and smallest count. A contrast built after loading is the same too.
- A contrast that cancels the concentrated arm keeps the label, because it takes the status of its inputs. That errs on the safe side.
- All of them read `experimental`. A second fit (seed 388) gives the same picture.

**The independent-row test is weak, as the review says.** Its changed draw wins (multiplier 2.52), so the arms alone give the label count. With the draw count removed from the code, the old test still passes.

**Smallest fix, tried.** Tests only. The real fit above through a contrast, a ratio and a reload; and a losing draw in the independent-row test. The new version fails with the draw count removed.

## 6. The concentration sentence

**Confirmed. Nit, text.** With shares of 0.6, 0.2 and 0.2, `1 - 2A + B` is 0.56, so there is no label. The new paragraph can be read the other way, and it says "weight" for the variance share. The roadmap has it right.

**Smallest fix, tried.** The paragraph names the condition, says that one cluster then holds more than half of the arm's variance share, and says that such a share alone does not suffice. No new test.

## Tests on the scratch copy

- The clustered-leverage, sparse-arm, cluster form, status and ratio, contrast, delta-method, serialization and prose tests pass. So do the pinned formatter on the changed files and the type checker on the two changed library files.
- 96 cases of the link test fail in the scratch copy with and without the patch, because the copy lacks the files that the lean checkout only indexes. In the checkout itself they pass.
- The full fast suite and the documentation site were not run. Run both on the final commit.

## Does any study need to run again?

**No.** The patch changes no fitted estimate, no label and no recorded number. The mutation gate gives the same verdict on the committed counts. `few_cluster_point_estimands`, which is running, fits `paf` and takes no contrast of it with an arm mean.

## Is another repeat needed?

**No.** The review found the fitted correction, the covariance and the repeated label right, and this check agrees. The only code change is one short function for contrasts that share an arm, and the dense calculation now covers it. An ordinary code check with the full suite is enough.

The tried fix is [fix.patch](evidence-review-2/fix.patch), against `069171ee71`.
