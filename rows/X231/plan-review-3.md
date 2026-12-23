**Verdict: amend then implement.** All six fixes are adopted and their numbers reproduce. One new test cannot detect the error it was written for, and three statements around the fixes need a correction. Each repair is a sentence or two, so no further plan review is needed.

Counts: 0 blockers, 1 major, 3 minors, 1 nit.

# X231 plan review 3

Reviewed: plan.md rev 3 (diff `e5603743..6747781a`), fixes F1 to F6 of [review 2](plan-review-2.md) and what they touched, against cleverly-tmle `4940e26b`. `S` is `src/cleverly/longitudinal/structural.py`. Unchanged sections and settled choices were not reopened.

## Fixes

| fix | status |
| --- | --- |
| F1 weight shares | verified in sections 2 and 3; its whole-fit test needs a reference value (G1) |
| F2 exact tests | verified for clusters and HC2; the unclustered closed form is exact only at equal leverage (G2) |
| F3 memory | verified: blocks over rows and clusters, both `kept` terms, clustered records, refit |
| F4 `check_model` | verified: both read sites, further splits, sections 3, 4 and 6 agree |
| F5 scope of the refusal | verified in sections 1, 3 and 4, and both fixtures are reachable; what a withheld fit carries is not consistent (G3) |
| F6 size rule | verified: cap, inputs, `bands` at 10,000; the stated R is stale (G4) |

## Major

**G1. The whole-fit test for F1 cannot fail on a row-share factor.** Section 4 asks that the reported variance, the `covariance()` diagonal and the band terms agree, "and a row-share factor fails". All three read the same curve and the same stored `centring`, so they agree whatever factor the curve took. On the 45-cluster weighted fit of review 2:

| factor in the curve | `covariance()` / variance | band sum / variance | variance / plain sum |
| --- | --- | --- | --- |
| row shares (wrong) | 1.0000 | 0.9778 | 1.0303 |
| weight shares (right) | 1.0000 | 0.9778 | 1.0003 |

The band column is (J - 1)/J = 44/45, a constant. The unweighted clustered tests cannot see the error either, because the two shares coincide there. So nothing in section 4 pins the weight shares.
*Remediation:* also compare the reported variance with a value computed in the test: the closed form of section 2, re-centring term included, from the corrected cluster totals before the share factor and the weight shares. Require equality to rounding. The row-share mutation then misses by 3%. Keep the agreement check as a separate assertion.

## Minors

**G2. "n/(n - 1) larger" holds only when the corrected curve has mean zero.** Section 4 states it for any fixed design with `V_i = M_i V`. `influence_variance` centres the curve (`np.var(ic, ddof=1)/n`), and the corrected curve does not sum to zero when the leverages differ. The plain sum has expectation V in every case below.

| design | reported / V | n/(n - 1) | relative gap |
| --- | --- | --- | --- |
| equal leverage, n = 40 | 1.0256410 | 1.0256410 | 0 |
| 6 thin rows of 40 | 1.0256216 | 1.0256410 | -1.9e-5 |
| 6-row cell split 1 to 5, n = 40 | 1.0183342 | 1.0256410 | -7.1e-3 |

A correct implementation fails a tight test on the last two. The HC2 identity is not affected: with one binary treatment and an intercept the residuals sum to zero in each arm, and the leverage is constant within an arm.
*Remediation:* state the closed form as n/(n - 1) times (V minus the expected square of the corrected curve's summed mean, `E[(sum_i IC*_i)^2]/n^3`), which is n/(n - 1) V at equal leverage. Compute it in the test.

**G3. What a withheld fit carries is not consistent across sections.** Section 3 now says a status that withholds the interval keeps the uncorrected curve.

- Section 1 item 1 still puts the correction "in every SNMM influence curve that an estimate reports".
- The warning text says "Their intervals carry a small-sample correction". The warning fires on `k_eff` alone, so an in-sample fit with a flexible learner (`adaptive_baseline_plugin`) would print it with no interval and no correction.
- The rule needs the status before the root is taken, but `_fit_draw` calls `_check_positivity`, `_solve` and then `_status` (`S:1849-1852`). At an eigenvalue of 1 the root does not exist, so `_solve` must know the status.

*Remediation:* limit section 1 item 1 to estimates whose status supplies an interval. Print the correction sentence only on such fits. Say that `_status` moves above `_check_positivity`; it reads only the data, the folds and the learners. Add a test: a withheld fit keeps today's curve, and its warning does not mention a correction.

**G4. The stated R of about 70,000 contradicts the plan's own rule.** It is left over from `bands` at 6,000 fits. With `bands` at 10,000 the joint value over all gated cells at the present pilot values is 0.928 at R = 60,000, which meets 0.90, so the rule returns its minimum of 60,000. The plan's own figures say the same: 0.927 x 0.998 = 0.925.

| R | `bands` at 6,000 | `bands` at 10,000 |
| --- | --- | --- |
| 60,000 | 0.875 | 0.928 |
| 70,000 | 0.908 | 0.964 |

*Remediation:* write "gives R = 60,000", and return the main-cell budget to about 24 CPU-hours. Or, if a margin is wanted, raise the rule's threshold to 0.95, which gives 70,000. Decide before the declaration.

## Nit

**G5.** Section 3 still calls it "the row-share factor of section 2" beside code that passes the weights, and section 4 requires a row-share factor to fail. Write "the share factor". The section 2 table comes from `pilot/review2/exact.py`; cite it. The 1.19 beside it is from a different, simulated design (`pilot/cl2.py`); the table's own design reads 1.18 without the factor.

## Checks with no finding

- **F1, code.** `_cluster_reference` passes the weights only on a weighted fit (`estimator.py:5485-5498`), the same condition as the planned call. The unweighted fit stores no centring, and its variance is the row-share one.
- **F1, statuses.** `cluster_inference_status` reads design counts, not the curve, so the correction cannot move a status after the fact.
- **F2, table.** All five rows reproduce. The remainder is upward on the dense designs and smaller than the shipped excess in each.
- **F3.** The block bound covers both paths, and accumulating `M_g` by blocks of clusters removes the `J x P x P` array. The 64 MB is a constant, so the refitted `fixed` term can absorb it. The calibration cases hold no clustered record today, as the plan says.
- **F4, bit equality.** The pure level difference equals the stored contrast curve bit for bit on a one-split, a three-split and an in-sample fit. `_refit(folds)` returns one repeat, so `.repeats[0]` is right.
- **F5, fixtures.** The near-zero cluster feature fits today with an eigenvalue of 1. The row version fits with a penalized logistic treatment learner at five folds, `1 - eigenvalue` 4e-10, status `influence_curve`; the GLM separates, as the plan warns. Use a near-zero value of 1e-6: at 1e-3 the gap is 4e-4 and the refusal does not fire. Two clusters in sample return a point estimate with `no_cluster_variance_plugin`.
- **F6, cap.** One target at 0.943 needs 100,000 and at 0.942 needs 210,000, so the cap separates the two. `bands` budget: 148,800 kept fits at 14 a second on 4 cores is 11.8 CPU-hours.

## Commands

One BLAS thread, repo venv, `python` is `/home/user/cleverly-tmle/.venv/bin/python`. Scripts named `r2/` are in `/tmp/x231-review2`, the rest in `/tmp/x231-review3`. Output is abridged to the numbers quoted.

| command | output |
| --- | --- |
| `python agree.py` (G1) | row-share: `1.0000000000000002`, `0.97777...`, `1.0303`; weight-share: `1.0`, `0.97777...`, `1.0003` |
| `python ddof.py` (G2) | `1.0256410256`, `1.0256215613`, `1.0183342095`; plain `1.000000000000` in each; gaps `-2.3e-15`, `-1.9e-05`, `-7.1e-03` |
| `python size3.py` (G4) | `60000 rare cov 0.93 rare SE 1.0 dense 1.0`, all `0.875`, `0.928`; `70000 rare cov 0.965`, all `0.908`, `0.964` |
| `python row.py` (F5) | near 1e-06: GLM `DataError ... fitted probability is within 1e-13`; ridge logistic 1 fold `adaptive_baseline_plugin 5.82e-10`, 5 folds `influence_curve 4.08e-10`; near 0.001, 5 folds `4.07e-04` |
| `python ck.py` (F4) | `one split [True]`, `repeated [True, True, True]`, `in sample [True]`; `refit repeats 1` in each |
| `python r2/exact.py` (F2, G5) | shipped, no factor, with factor: `1. 1.0526 1.`; `1.0603 1.1823 1.0053`; `1.1786 1.477 1.0766`; thin `0.7368 1.0509 0.9984`; `0.7035 1.0049 0.9998` |
| `python r2/hc2.py` (F2) | slope leverage `1.0256410256410255`, full hat `0.9961487` |
| `python r2/wclus.py` (F1) | unweighted `centring set: False`, row-share ratio `1.0`; weighted `centring set: True`, weight-share ratio `1.0`; `1.0303`, `1.0003` |
| `python r2/refuse.py`; `r2/withheld.py` (F5) | cluster near 1e-06: `fits, status influence_curve, 1.0000000000`; `J 2 folds 1 fits ... no_cluster_variance_plugin` |
| `python r2/sz.py` (F6) | smallest R: 60,000 at 0.944, 100,000 at 0.943, 210,000 at 0.942; `bands` SE-ratio joint `0.941` at 6,000, `0.998` at 10,000 |

`size3.py` takes the pilot's coverage and SE ratios from `pilot/results.md`, an assumed SD of 1.1/sqrt(R) for the SE ratio, and the `bands` joint values from `sz.py`. I ran no repository test.

## Remediation (plan rev 4, 2026-12-22)

G1 to G5 adopted, none rejected (sections 1, 2, 3, 4 and 5). The joint pass threshold is now 0.95,
which gives R of about 70,000. The reviewer asked for no further plan review; the implementation
review checks the weighted whole-fit test (G1) by running its mutation.
