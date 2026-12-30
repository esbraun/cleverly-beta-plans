# X380: independent review of plan rev 2

**Verdict: amend, then implement.** The rule stands as written. The two majors change the text, the tests and the study list, so no second round is needed: the review of the finished change reads the amendments.

Read at plans `0edc509a`, on cleverly-tmle main `fcae02df` (the plan cites `3447345d`; between them only X345 touched the files of the rule). 0 blockers, 2 majors, 6 minors. Scripts and outputs are in [evidence-review](evidence-review/README.md).

## The four questions asked first

**1. Is the benchmark derived or fitted?** Partly each, and the declared test is clean.

- `K = 1/(1 - 1/√2) = 3.41` is derived, and I checked the derivation: in one direction with share `p` and pull `l` the fitted share is `p(1-p) + (l-p)²`, so the correction multiplies a variance by at most `1/(1-p)`. An interval is shown only from 2 deciding degrees of freedom, which needs `p ≤ 1/√2`.
- A stronger statement follows, and the plan should make it: where one direction decides a coefficient that is shown, the fallback `√K X` is never narrower than today's corrected curve. This is why coverage hardly falls.
- Three things are choices, made on draws that were already used: the allowance of one working variance `T`, the weight `min(1, 1/e)`, and `√K` in place of `√1.5` or 1 ([feasibility](feasibility.md)). None was made on a design that then tested it.
- The limits are the same four numbers. The exemption for point designs is that of the second test, and no design needed it.
- The declaration came first. GitHub received `76e3a297` at 07:47:55Z, the log starts the draws at 07:48:45Z, and the results arrived at 11:02:09Z. The hashes of the declaration and its three scripts still match. The start time is the log's own word.

**2. The extra width on an orthogonal coefficient.** `.2500` to `.3074` reproduces ([exact.py](probes/exact.py)). It is 11% in standard error, and it understates the cost: see A3.

**3. Coverage, and the hard cases.** The eight declared designs leave out the ones that failed the first two rules, and four of them have 24 to 64 clusters, where fewer fits go wrong. So I ran those six designs, 4,000 new draws each (120000 to 123999), against the same limits. All pass.

| design, clusters | fits | weight below 1 | over 10 / 30 medians, main | the same, rule | worst change in coverage | lost |
| --- | --- | --- | --- | --- | --- | --- |
| `k3_l2_censored_survival`, 12, identity | 3,118 | 32% | 323 / 116 | 0 / 0 | -.0007 | .08% |
| `k3_l3_none_survival`, 18, known, identity | 2,381 | 37% | 327 / 102 | 0 / 0 | -.0009 | .11% |
| `k3_l3_censored_end`, 10, log | 3,587 | 54% | 228 / 93 | 1 / 0 | +.0035 | .35% |
| `k2_l3_censored_survival`, 10, known, identity | 3,209 | 22% | 170 / 59 | 0 / 0 | -.0007 | .06% |
| `k3_l2_none_survival`, 14, identity | 3,680 | 10% | 66 / 21 | 0 / 0 | -.0003 | 0 |
| `k2_l2_censored_competing`, 12, identity | 3,004 | 14% | 82 / 24 | 0 / 0 | -.0003 | .003% |

The lowest coverage of a coefficient under the rule is .937, in the last design, where main has .937 too.

**4. One weight for all coefficients.** It is right under the present limits. I tried one weight for each direction of the pair `(B - KF, T)`, which is also one joint curve and does not depend on the coding ([dirs.py](evidence-review/dirs.py)). It removes the large errors and leaves the other coefficients at .96 of today's width, against 1.36 to 1.38 with one weight. But coverage falls by .0065 and .0079 in the two designs tried (1,250 and 950 fits, critical values held), over the limit of .005. Its lowest coverage was still .957, so the limit is missed against main, whose own coverage is high there.

## Majors

**A1. The defect without clusters is missing from the plan.** [blip-evidence.md](blip-evidence.md) arrived after rev 2: `BlipProjection` on 500 independent rows, errors up to 4,519 against .18. The plan has no witness on rows for it: every draw in T4 is clustered, and section 1 reads as if point and row fits were clear.

- The rule reaches this route (`longitudinal/blip.py:895` calls `correct_working_model`) and repairs it. The four named draws go from 813–4,520 to .27–.35 ([blip.py](evidence-review/blip.py)).
- Over 3,000 draws at five folds, 16 errors above ten medians become 0, the largest is 3.3 medians, no interval is lost and coverage moves by at most .0003. The weight is below 1 in 47 fits.
- *Fix.* Add draw 227 (two folds, split 1) to T4 as the witness on rows. State the rate in section 1. Add X310's two-fold study to section 5: its `BlipProjection` cells read these errors, and its registration is being prepared now. X310 registers first. If its PR is on main when X380 is built, the build adds a "Recorded before" row for that study (`BlipProjection`) to `tests/canonical/recorded-before.md`, and the note on its evidence page.

**A2. The study in section 5 is priced four times too high, and most of it would be overwritten.**

- 2,873 CPU-hours assume 8,000 draws for every fit and twice the time per fit that the runners recorded. The two earlier reruns of the same 4,738 configurations used **681 CPU-hours** with early stopping (390 and 291; [x54.py](evidence-review/x54.py)). On the plan's 96 sampled configurations this machine runs at about the recorded speed, and the rule adds no visible time. Expect about 700, reserve 850.
- [X385](../X385/plan.md), section 5, sets all 94 working-model floors of the categorical designs to 40 until a complete run on its own code. Of the 681 hours, 552 are on twelve designs that it leaves at 40, 81 on five designs that it measures again, and 48 on continuous designs that it does not reach.
- The floors can be measured again: at 11 clusters (`k2_l2_none_survival`) and at 30 (`k3_l2_censored_survival`) the mean standard error over the spread is at most 1.05 under the rule, against the limit of 1.20 ([c2.out](evidence-review/c2.out), 1,975 and 1,791 fits). These are point values and no verdict.
- *Fix.* Replace the price. Let X54's run wait for one main that holds X380, X353 and X385, and share it with X385's queue. The owner decides whether the twelve designs run at all.

## Minors

- **A3. Say what the shared weight costs.** In the six designs above, 10% to 54% of fits have a weight below 1. A coefficient that is not oversized itself then gets a standard error 1.31 to 1.38 times today's in the median of five designs, and up to about 1.9 times. The intervals of these coefficients are too wide on those fits: in the same five designs they miss .5% to 1.2% of the time, against 2.3% to 3.1% today. At 11 and 30 clusters only 1% to 2% of fits are touched. The docs should give these numbers beside the small example.
- **A4. Joint tests were not in the declared test.** I ran the Wald test at the truth with the library's own reference in the first design: 3,118 fits, rejections at 5% go from 100 to 88 for two slopes and from 134 to 101 for all slopes. Put it in section 2a.
- **A5. The benchmark is looser for a cluster with a large share of the rows.** `F` keeps the divisor `1/(1 - s_g)` of the clustered variance and `Y` cancels it (`_centring_factor`). The error is towards width. One sentence in section 2.
- **A6. The weight is applied to the curve, so its variance shrinks with the square.** Far above the benchmark the part from `Y` tends to 0 and the fallback alone holds the interval. I tried the weight `√a`, which keeps one working variance: no material difference in the six designs. Keep `a`, and say so.
- **A7. The record of the selection was pushed with the results**, not with the declaration that cites it. The declaration holds the rule and the limits in full, so the test stands. Say this in [progress.md](progress.md).
- **A8. Build on main as it is.** X345 changed the silent-outcome code after `3447345d`. My runs used `fcae02df` with X345 in, and `guard.py` ran there unchanged.

## Other inputs tried

- A correct working law with one row deciding one coefficient and a second coefficient at every leverage up to .7: ten settings, 4,000 draws each. No coverage is lost ([two.out](evidence-review/two.out)).
- Zero weights, an outcome that varies in one cluster only, a constant outcome, columns rescaled by 1e-6 to 1e6, working variances of 1e-8 in two clusters, and a contrast of two affected coefficients. Coverage never falls by more than .001 ([attack2.out](evidence-review/attack2.out)).
- 200 clusters with a group of 2%: the rule never acts in 400 fits.

## Plan claims checked

| claim | verdict |
| --- | --- |
| Derivation of `K`, the bound `KF + T`, the same weight under recoding | right |
| Every call of the correction goes through `correct`; the structural nested mean keeps its own | right: `influence.py:7241`, `effect_curves.py:2880`, and `correct_working_model` from `msm.py`, `hazard.py`, `blip.py` |
| Cited lines at `3447345d` | the 19 I opened match |
| `exact.py`, `bounds3.py` and the draws of the scope | reproduced |
| S2 | stands. The blip intervals read `experimental` too |
| The two studies of thin projections stand | not rerun; the plan's own replay is the evidence |

**Open questions of the plan.** Both answers are accepted: keep one joint curve and disclose its cost, and clear no count by a short replay.
