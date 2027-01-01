# X426: independent review of plan rev 1

2027-01-01, plan at b1c248cf, library at `ab7b9df6` (main), cautions at X413's `d78172a3`. I wrote the rule again from the targeted surfaces before I used the plan's probes ([mar.py](independent-plan-review/mar.py)). The two agree to 2e-13 on 24 draws.

**Verdict: amend, then one reading of the amendment.** 0 blockers, 3 majors, 4 minors. The fitted part is right, also with 5 folds. Two things are not: ratios get intervals far wider than they need, and ordinary fits pay although the plan says that they don't change.

## M1 (major). Ratios: drop the slope floor, and add the noise on empty cuts

The slope of a logarithm is 1/x. After a move that lowers x a lot, slope times mass is many times the real movement. `rr` and `or` have no addition today, so no old interval needs this floor.

Median length of the 95% interval of `rr`, on the log scale, and coverage. `few`, `extrap` and `ref_p2` are the plan's laws, in sample.

| law | fits | main | plan | proposal |
| --- | ---: | --- | --- | --- |
| `extrap` | 250 | .672, length 1.6 | .920, length **29.3** | **.996**, length 5.8 |
| `extrap`, empty group | 81 | .000, 0.3 | **.765**, 5.4 | **1.000**, see below |
| `few` | 120 | .475, 1.7 | .983, **9.6** | .983, 4.0 |
| `ref_p2` | 120 | .392, 1.4 | 1.000, **9.5** | 1.000, 3.8 |

A length of 9.6 means that the upper limit is 15,000 times the lower one. At 4.0 it is 55 times.

The misses of `extrap` come from empty groups. There the move is a fixed bound and no random error, so its square must not be added to the variance: the truth can lie at the bound, and the noise then comes on top. The noise must also be taken at the moved means, because the relative error of a ratio grows when a mean shrinks.

**Repair, tried** (column `line`). For `rr`, `or` and ratios of means on the log or logit scale:

- Use the exact move only. Where main already pays an addition (`ey0` over `ey_obs`), keep that old addition as the lower bound.
- On a cut with no responder let the squared reach be (D + z s')² − z² s², with s the standard error at the reported means and s' the one at the moved means.
- On other cuts let it be D² + z² max(0, s'² − s²).

This covers `or` .996 and `ey0` over `ey_obs` .996 in `extrap` (plan .920 and .952). For an empty group the median length rises by a quarter. Means and differences keep the plan's floor: without it `ate` falls from .996 to .908 in `extrap`. I have not run the repair for the grouped fits.

## M2 (major). Ordinary fits do change, and that is the owner's choice

The plan reports no change on `ordinary`, where the one covariate is binary. With three continuous covariates and correct models many fits are widened, although main already covers. Event rate, n and overlap are in the name of the law.

| law | fits | `ate` widened | median width against main | 95% quantile | main covers | plan covers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,000 people, 2% events, good overlap | 80 | 74% | 1.10 | 1.45 | .938 | .975 |
| 2,000, 5%, good overlap | 120 | 8% | 1.00 | 1.03 | .967 | .967 |
| 500, 10%, good overlap | 150 | 25% | 1.00 | 1.18 | .973 | .980 |
| 1,000, 30%, poor overlap | 150 | 35% | 1.00 | 1.21 | .960 | .980 |
| 1,000, 10%, poor overlap | 150 | 87% | 1.20 | 1.75 | .947 | .987 |
| 2,000, 5%, poor overlap | 120 | 95% | 1.35 | 1.91 | .950 | .983 |
| 500, 5%, poor overlap | 150 | 99% | 1.66 | 2.68 | .980 | 1.000 |

Cause: with rare events a long run of people with extreme weights all have outcome 0, so the cut qualifies and is large. For complete data main adds nothing for hidden outcomes in the three of these laws that I tried.

**Option tried** ([cautions.py](independent-plan-review/cautions.py)): widen only where X413's `poor_overlap` count fires.

- It fires in 80 of 80 fits of `few`, `extrap` and `ref_p2` for each affected estimate, so the repair keeps its whole effect there.
- It fires in 1% to 5% of fits with good overlap, or with 30% events, so these keep main's interval.
- Where it is silent, main covers 661 of 694 readings of `ate`, `ey1` and `rr` (.952) in the first, third and fourth law, 80 new fits each: no sign of a shortfall.
- Fits with poor overlap and few events are still widened, and then the printed reason says why.

A gate on the size of the move (columns `gateD`, `gate1`) helps less: `ate` in the last law stays at 1.62 and 1.70.

`guide/cautions.md` says that a caution never changes a number. So the count would decide both the addition and the caution, each on its own. It must be computed with the standard error before the addition, or the addition can switch its own reason off. The choice is on a card for Eric: widen where the count fires (recommended), widen everywhere, or leave the intervals and rely on the caution.

## M3 (major). Study design

Not cleared. Needed before it runs:

1. `extrap` with 5 folds as a gated cell. All six cells fit in sample with a saturated model, the blind spot that hid X424's fault. In my runs the plan's rule gives the same there (`rr` .920 of 200 fits, `ate` 1.000).
2. Two laws with continuous covariates, one with good and one with poor overlap. Report width against main. On the good one gate that fits without the count keep main's interval.
3. The thin line at .92, as in X424. It was put at .90 because `rr` reached only .914. The repair of M1 reaches .996 in 250 fits.
4. A control that keeps the slope floor for `rr`, reported for its width.

The truths, the six focal counts and the controls for an omitted addition are right.

## Minors

1. Clusters were tried only with independent rows inside. Add one law with shared outcomes inside a cluster, from X428's screen.
2. §2a names 26 of 150 ordinary fits at n = 400 that are widened. That belongs in the user impact, with the width.
3. The docs must say that a group with both outcomes among few responders gets no addition, as in X424.
4. State what happens when every candidate of an empty cut is rejected at a pole. The interval is then finite only because the unbounded case was skipped. I met no such fit in any run.

Priority stays S2: every thin fit carries the caution once X413 is merged. Shared helpers still wait for X424 rev 3 and X428.
