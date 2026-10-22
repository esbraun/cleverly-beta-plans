# X82 part I plan rev 1: review (Opus medium)

Reviewed: `X82I-plan.md` at 2b236ea5 (branch `claude/project-thread-jb62tt`), against
`X82-plan.md` rev 5 (sections 5, 5.13, 6, 7.1 row I), `X82F-plan.md` section 6 and
`X82-G-plan.md` section 2.3.

**Verdict: approve.** Implement as written, with one required correction to the witness of section 2.1 and the answer to Q1 below.

## Q1: the C-TMLE strategy on the method axis

Fix it in Part I. Part I already edits `fit_configuration` for AdaptiveIPTW, and the gap is the same encoding defect: the method axis must name the estimator variant that changes the reading. Encode the strategy in `method`, for example `CTMLE[greedy]`, `CTMLE[oat]` and `CTMLE[selector]`. Use the same bracket form as `AdaptiveIPTW[one_step]`.

Coordinate with SP before the Part I PR merges. SP must register its C1 row with the new method string that its cells actually ran, not with the class name. Add a test that this row does not cover an `oat` fit. If SP registers first, its row scope must still use the bracketed name. Tell the SP thread now, so that its registration code reads the strategy from the declaration and not from the `cells.csv` class name.

## Required

**R1 (2.1): the exact-zero mean needs unit weights.** Over the permutations, the mean of an unweighted arm mean equals the overall mean, so the ATE averages to 0 exactly. A weighted arm mean `P_n[w I Y] / P_n[w I]` is a ratio, and its permutation mean is not exactly the weighted overall mean when the weights vary. Run the 56-assignment enumeration with unit weights, as the plan's `n = 8` example implies, and state the condition. On a weighted fit, assert only the per-refit identity: each refit equals the weighted arm-mean difference to `1e-12`. Do not assert a zero mean there.

## Checked and correct

- **2.1 constant-g reduction.** A constant `g` gives a constant reduced regression, a constant tilt covariate, `g* = P_n[w I] / P_n[w]`, and the arm mean. The intercept-equivalence condition for the learner is named, and the stale-row mutation bites.
- **2.2.** The estimated-mechanism placebo has the same status as DR-TMLE: a first-order conditional mean of zero, not an exact zero. It stays descriptive, and SI measures it.
- **2.3.** On a known mechanism, no fitted function reads the noise column, so the paired shift is exactly 0. This needs complete data. A missingness learner would read the noise column, so restrict the "0 to 1e-12" assertion to a complete-data fit, or name the missingness learner as the exception.
- **3.3.** Returning the control estimator unchanged when no outcome regression exists is right. The equality witness against a direct refit is the right test.
- **3.4.** Withholding SE ratio and coverage on every status that withholds an interval matches notes 15 and n5. The change in C-TMLE `oat`/selector and F35 wording is a correct pattern fix, and no verdict moves.
- **3.5.** The reduced-learner fingerprint and the form in `method` are right, and both mutation pairs are good.
- **4.** The flip mask reads only the latent, so `g_s = (1 - s) g_0 + s g_0(1 - a)` is the perturbed law's mechanism. The direct-fit equality at `s = 0.3` is the right witness. Tell the part F thread, so that F3's enumeration test keeps AdaptiveIPTW.
- **5.** The derived risk ratio through `retarget` is fine. The four-cell same-seed equality and the status-drop mutation are good. The estimated-mechanism refusal stays.

## Nits

1. Section 1: the bootstrap row says "measurement error". `bootstrap_measurement_error` perturbs covariates that the known mechanism does not read, so say whether the declared mechanism is held fixed on a known-mechanism fit (it should be).
2. Section 2.5: say that the held design and the plasmode keep the fit's form (`targeted` or `one_step`) on every refit. Then the bias reading names one estimator.
