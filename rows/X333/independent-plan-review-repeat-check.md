# X333 check of the independent plan review, repeat

Checked: plan rev 5 against the library at `0c2e4d0b`. The report is [independent-plan-review-repeat.md](independent-plan-review-repeat.md).

**Recommendation: write the five points below into the plan, then code may start once the owner has chosen the direction. No further plan review is due.** No blocker. Both majors are gaps in
how R5 would be built. They do not change what R5 promises.

| finding | their rating | verdict | checked severity | before code |
| --- | --- | --- | --- | --- |
| 1. R5 misses the losses to the older rank refusal | major | confirmed | **major** | yes, a sentence and a test |
| 2. A derived estimate shows the interval that R5 withheld | major | confirmed | **major** | yes, a sentence and a test |
| 3. Half is a policy, and a total loss is unspecified | minor | confirmed | minor | yes, a sentence |
| 4. The loop in `effect_curves.py` has no test of its own | minor | confirmed | minor | a test |
| 5. R3 is tested for two links | minor | confirmed | minor | a test |

## 1. The losses that R5 does not count

A resample without the feature fails the older check of the whole sample (`msm.py:226`), which raises a plain `DataError`. `_run_draws` drops it like any other failure, and only a private
subclass is counted. `resample_losses.py` gives the shares for 300 rows with one rare row in each arm:

| the resample holds | exact share (100,000 draws) | refused by |
| --- | ---: | --- |
| neither rare row | .135 | the older check, not counted |
| one of them | .467 | R2, counted |
| both | .398 | nothing |

So .60 of the replicates are lost to the same cause, the count reads .47, and the interval shows. The case is extreme, but it is the case that R5 is for.

**Change, section 3 item 5:** "The existing check of the whole sample (`msm.py`) raises the same private subclass, with its text unchanged, so a resample that lost the feature counts too. A
replicate counts once. Failures of a learner, of convergence or of positivity stay apart." **R5** then reads "when the rank rules (R2, R3 and the shipped check of the whole sample) drop more than half".
**Test:** the law above, where the first two shares are each below half and their sum is above.

## 2. Derived estimates

`derived_bootstrap` (`results.py:2284`) builds a new `BootstrapResult` from the draws and passes the requested and failed counts only. A field that is not passed reads its default, so the
derived interval would be computed. A contrast of a coefficient with itself is the simplest case.

**Change, section 3 item 5:** "`derived_bootstrap` passes `n_unidentified` on, and a derived summary keeps the withheld state and the reason." **Test:** `contrast()` of one coefficient,
above half, is NaN with the reason.

## 3 to 5

- **3.** Say what happens when every replicate is lost. Today `_run_draws` raises and the whole fit is gone, although its estimate is sound. The smallest rule is to keep
  that error and to name the cause in it ("no resample identified the terms"). The promise that "the estimate, the draws and the counts stay" then holds for some replicates left. Test 100 and 101 of 200.
- **4.** Add a test on a fixed score that fails when the shift is read on the coefficients.
- **5.** Run the R3 tests over the identity, log and logit links.

## What the report confirms

R6 under strata, R2 on `DRTMLE` and per-arm `CTMLE`, and the fold that only the unscaled rule refuses gave no finding, on real fits. These were the four open questions of the row. They
were not repeated here.

## Is a repeat due?

No. The two majors complete a rule that both reviews have read, and each closes with a test that fails without it. The independent review of the finished change should read the
bootstrap accounting.

## Remediation (rev 6)

All five points adopted: 1 to 3 in R5 and section 3 item 5, their tests and 4 and 5 in section 4.
