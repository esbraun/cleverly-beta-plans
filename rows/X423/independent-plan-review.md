# X423: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 1 major, 2 minors. Read at plans `ec6974a8`, code at cleverly-tmle `f53face3`. I do not need to read the amendment before the build.

The rule is right and is X421's: rows of weight 0 stay, and nothing the fit tunes or checks reads them. It works for both engines.

## Major

**1. The declared stopping rule is repaired for DR-TMLE only, and ordinary TMLE has the same fault, larger.** Section 3 puts the mask in an override of `_stop_context` in `drtmle.py` and says "leave other methods unchanged". The thresholds are computed in code that all
engines share (`fluctuation/_score.py:741,822`), from a context that `TMLE` builds (`estimators/tmle.py:11872`). With `targeting="one_step"` the path stops at the threshold, so the estimate itself depends on the count.

240 rows against 240 + 60 of weight 0, 12 samples ([tmle_rule.py](independent-review/tmle_rule.py)):

| `TMLE(targeting="one_step")` | largest move of the ATE, as shipped | with the mask |
| --- | --- | --- |
| `stopping="scaled_var"` | .0086 SE | 1.6e-9 SE |
| `stopping="sample_size"` | .017 SE | 1.7e-9 SE |

For comparison, the largest move the plan repairs in DR-TMLE is .0016 SE. Under `targeting="iterative"` the threshold also changes, but the estimate did not move, because Newton's method overshoots either bar.

*Fix.* Put the mask in `TMLE._stop_context` and drop the DR override. DR-TMLE and C-TMLE inherit it, so the change is smaller than the plan's. Three longitudinal places build their own context: `longitudinal/sequential.py:5245`, `longitudinal/msm.py:790` and
`longitudinal/estimator.py:4953`. Give them the same mask if each is one line; I did not run them. If one is not, open a row for it. Add one test of ordinary TMLE under each declared rule.

## Minors

2. Section 2 puts DR-TMLE's fractions of pinned rows under the mask. They only name a failure that has already happened. Do it where the mask is already at hand, and do not pass a new argument through four functions for it alone.
3. The plan leaves `AdaptiveIPTW` unmasked, which is right, but it gives no reason. The reason: its solve carries no second array, so a clip on a row of weight 0 reaches no row that counts. X415's battery checks it.

## What I ran again

All five probes, on main and with the trial.

| check | main | trial |
| --- | --- | --- |
| DR-TMLE, 20 samples: point, SE or limit moves by more than 1e-6 SE | 6 | 0 |
| DirectRiesz, 20 samples | 20, up to .061 SE in the point | 0 |
| largest gap over the 40 pairs | .095 SE | 2.2e-9 SE |
| three-fold DR-TMLE | 23 rounds against 13, .0016 SE | 13 rounds, 1.7e-15 SE |
| policies, missing outcomes, panel, repeats, appendix tuning | moves up to 6e-4 | 6.4e-11 or less |
| thresholds of both declared rules in DR-TMLE | differ | equal |

## Checks with no finding

- The factor k/n in the stall test and the unit contributions is right: the weights have mean one over all n rows, so a sum over positive rows is n/k times the sum after deletion.
- The level set, ranks, number of terms and penalty count must all read the positive training rows. Repairing the penalty alone leaves .0189 SE.
- Counting followers in place of rows at risk would be wrong, and the plan excludes it.
- The gradient and the remainder do not change. No committed study was found with rows of weight 0, so none reruns.
- The new refusal for a training fold without positive rows replaces a fit with no data. No sound answer is lost.
