# X314 fifth independent review: the repairs to the fourth

**Verdict: the three repairs do what they claim. The hold stays, because two registered studies still lose fits.**
2 blockers, 1 major, 1 minor.

Read: [plan](plan.md) rev 12, [missing-data](missing-safety.md) and [outcome](legacy-safety.md) safety, [movement limit](movement-limit.md),
[frozen acceptance](frozen-acceptance.md) rev 5, and the library change 68579f9b8f07 to 26a892ca2a3b. "Today" is e8935ffeb594 on the
same draws and folds. I ran no launched study.

The fourth review asked for a repeat on well-specified fits only. That was too narrow. This time I also ran registered property cells
with a wrong nuisance model, a registered study with basis terms, and unit tests around the change. Findings 1 and 2 come from there.
The code behind finding 1 was already on the branch at the fourth review.

## The fourth review's findings

| Finding | Status | Evidence |
| --- | --- | --- |
| 1. Missing-outcome refusals | **Closed** for the four fits named | 0 of 160 refused, 105 before |
| 2. Outcome step at the rounding margin | **Closed** | All 22 lost keys return and meet the tolerance, including 15 and 165 |
| 3. A third of ordinary fits not converged | Answered, but the rule cannot be passed: finding 3 | Below |
| 4. Availability before proofs | Adopted in the plan | |

- **All 360 pairs of `route_probe.py`:** no fit, point, SE or interval is lost across 1,400 outputs. On the missing-outcome and
  g-only routes the largest shift is 0.00004 SE.
- **Ordinary law, automatic, 200 draws each at n = 1,000 and 2,000:** 0 withheld. Coverage EY1, ATE is .960, .950 and .945, .925.
- **Code:** the second search tests the mean score and the row-level check on the same full coefficient. The new inner tolerance has the right units. I found no error in either.

## Findings

### 1. Blocker. The displacement veto refuses the registered double-robustness cell of `composite-missing-drtmle`

First 40 draws of the property cells of `corrected_mar_inference`, three arms, outcome and treatment missing, n = 2,000:

| Cell | Refused by the candidate | With only the ratio veto off | Today |
| --- | ---: | ---: | ---: |
| `mechanism_drift` (positive) | **33** | 0 | 0 |
| `both_wrong` (control) | **40** | 0 | 0 |
| `both_wrong_low` (control) | **40** | 0 | 0 |

The reason is `treatment_ratio_high` in 112 and `treatment_ratio_low` in 1. With the veto off, all 113 refused fits return and
match today's points to 0.0003 SE. The published record for `mechanism_drift` has coverage .948 and .960 on 800 draws with
no failed fit, so the veto stops fits that are known to be sound. The study allows 1% lost fits.

**Cause.** The mechanism is wrong there on purpose, and the update corrects it. That moves a group's probability by more than
three, which is the job of a double robust update. The veto reads this as damage. The third review asked not to extend this rule before measuring
it, and the plan still calls it provisional. This is the measurement.

The other 21 cells of `corrected_mar_inference` and `correction_necessity` in the three missing-outcome studies, sampled with 14 draws
each, lose nothing.

Fix: make the group ratio on the missing-outcome routes a diagnostic, as on complete data. Keep the check that a solve reached its
root, which is what the [route audit](route-audit.md) needed. Then measure the log 3 rule and the likelihood-gain rule the same way. Neither fired
in these studies, but both refuse fits in existing unit tests (finding 4).

### 2. Blocker. Complete-data fits with basis terms are refused, in the registered `projection-methods` study too

| Fits, first 40 draws each | Refused by the candidate | Today |
| --- | ---: | ---: |
| `projection-methods`, `dr_glm_4k` | **8** | 0 |
| `dr_slow_64k` | **7** | 0 |
| `dr_slow_4k` | **3** | 0 |
| `dr_known_4k` | **1** | 0 |
| `dr_both_4k`, `dr_slow_16k` | 0 | not run |
| Unit-test law P (one modifier), n = 600 and 2,000, estimated and declared mechanism | **14** of 160 | 0 |

"Today" was run on the 19 lost keys of the study. The published record has no failed fit in 17,600 for `dr_glm`, and the
study allows 1%.

**Cause.** All 19, and 10 of the 14, are the outcome solve for equation (10). It is not the rounding problem that was fixed.
In the traces of law P a few predictions sit at the edge that the shrinkage allows (.0005). Each iteration then removes only about 10 to 50% of the leftover
score, and the 20 iterations run out at $10^{-4}$ to $10^{-10}$. Today's code has unconverged steps too, in 17 of the 19 keys,
usually one of 24 to 102 solves. The next round repairs it.

The other 4 of the 14 are the free treatment solution entering the numerical exclusion zone. There the certified proposal moves a row's
log odds by 25 to 44. The limited step would keep that row within a factor of three, but the raw proposal is checked first and ends the fit.

Fix for the outcome step: treat an unfinished solve that is finite and does not lower the likelihood as a partial step, as the treatment step already does.
The final equations still decide convergence. Raising the iteration limit alone would not
be enough at a 10% rate. Fix for the treatment step: apply the exclusion zone to the accepted probability, and require only a finite logit
of the proposal, as carried rows already do.

### 3. Major. The movement-limit rule would fail every acceptance run

The size part works. Over all 145 unconverged ordinary fits the share before cancellation is at most .028 SE for the ATE and .042 SE for EY1,
against the limit of .10. I bounded it by summing all six leftover scores.

The label does not work. [Frozen acceptance](frozen-acceptance.md) allows **no** newly unconverged fit without a verified zero last step. But:

| n | Unconverged | Last closing step zero | A tiny positive step | A full free step at the closing cap |
| --- | ---: | ---: | ---: | ---: |
| 1,000 | 72 | 69 | 2 (33, 189) | 1 (143) |
| 2,000 | 73 | 69 | 2 (59, 103) | 2 (70, 98) |

The tiny steps take a fraction between $6\times10^{-10}$ and $4\times10^{-4}$, with 2 to 22 rows held. They are the same event as a zero step. Today's code
converges on all 1,000-row draws and misses 2 at 2,000. So about 1% of keys break the rule, and with 800 keys a cell passes
with probability well under .001.

Fix: count a fit as held when the last closing step was projected and its fraction is below 1. Judge the slow free steps by the
.10 SE limit instead of forbidding them, and report their number. Fix this now, before any acceptance reading exists.

### 4. Minor. Sixty unit tests that pass today fail on the candidate

I ran 485 tests around the change: 60 fail, and `test_x141_p3_traced` fails too, as the [caller review](coupling-review-12.md) already
notes. The six files that hold 59 of the 60 all pass today (458 tests). Two more files did not import here because `polars` is missing.
Some failures only need new expectations, such as one older helper call and tests that expect a converged projection fit. Others are refusals:

- 19 in `test_composite_missing_data.py`. One group checks that the estimate is **exact** under a wrong mechanism, and the candidate refuses it.
- `test_drtmle_missing.py` and `test_drtmle_missing_multi_arm.py`: the log 3 rule, the ratio and "negative mechanism likelihood gain".
- `test_stratified_drtmle_exact.py`: two missing-outcome fits stop as `singular_hessian` although every score is near $10^{-16}$.

Go through them one by one. A test of a supported fit that is now refused is evidence, not an outdated expectation.

## To clear the hold

1. No loss against today on the first 40 draws of **every** property cell of the affected registrations. `cell_probe.py` does this for `composite-missing-drtmle`,
   `mar-drtmle`, `multi-arm-mar-drtmle` and `projection-methods`.
2. `route_probe.py` and the ordinary panels stay at no loss.
3. The movement-limit rule is one that the 400 ordinary keys above would pass.
4. The failing unit tests are sorted into outdated and refused, with none left in the second group.

The [fourth review's](independent-plan-review-4.md) advice still holds: ship the complete-data step alone and give the missing-outcome checks their own row.
Finding 1 would then leave this row, and finding 2 would stay.

## How to reproduce

`cell_probe.py LIBRARY MODULE DRAWS OUT.jsonl WORKERS [CELL_TEXT]` gives findings 1 and 2, with `NOGATE=1` for the middle column.
`route_probe.py` now writes every estimate, and `fit_probe.py` the last closing step and all leftover scores. Law P is `law_p` and its two
fits in `tests/unit/test_drtmle_projection.py`, seeds 0 to 39. Python 3.13, one BLAS thread per process. These are diagnostic counts on
small panels, not evidence for a registered claim.
