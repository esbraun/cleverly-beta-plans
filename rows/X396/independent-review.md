# Independent review of the X396 and X384 build

**Merge after the screen; no repair by the builder** · 0 blockers, 0 majors, 4 minors. The screen's design is cleared, so **the screen may run**.

Read: `git diff aa07f609...b825d47a` of cleverly-tmle against [plan.md](plan.md) rev 2, the [build report](build-report.md) and the screen module. My commit `a78ef735` closes findings 1 and 2. It touches one annotation, one docstring and one test, and still needs an independent reading. Scripts: [evidence-review/build/](evidence-review/build/), run with the checkout on `PYTHONPATH`.

## Verified

- **The added variance.** [check.py](evidence-review/build/check.py) computes it with plain loops written from section 2 and compares it with the fit. 240 fits over six laws and both forms: fixed weights with zeros and sevens, strata, varying chances, two stochastic policies, stochastic against a rule, three treatment levels. All 288 differences agree to 1e-9, those inside strata included, and all show their interval.
- **The median.** [med.py](evidence-review/build/med.py): in 72 repeated differences over the screen's 12 laws, the squared standard error equals `median[V + T + (x - median)^2]` to 2e-16. Interval and p-value agree on rejection in all 72. No point, label or status moved.
- **Fits outside the change.** The 120 policy means of those fits are bit-identical to the base, and so are all estimates of 14 further configurations in [same.py](evidence-review/build/same.py): static effects and ratios, repeated, clustered and continuous fits, one-split policies of `TMLE`, and AdaptiveIPTW with disjoint, clustered, continuous, weighted or estimated treatment. One more, with missing outcomes, refused in both trees because my call lacked its indicator. The builder's 228 records cover that case.
- **Reload and contrast.** After a save and reload, subtracting the two means gives the same added variance in either order.
- **Planted faults.** All 15 of the builder's fail as they should. Of my eight, seven are caught. The eighth is finding 1.
- **Checks.** The 282 tests of the six affected files pass, the static tier passes (12,478), the type check passes with finding 2 fixed, and the documentation builds without a warning.

## The five points of the report

1. **The example in section 4E.** Right: T is 2.31e-5 and the standard error .00493. My reading of the plan had found the same value under the absolute tie. The plan's number used the relative tie alone.
2. **The two changed tests.** Right. They asserted that the median leaves the addition out, which is the fault this row repairs. Their flag checks are kept.
3. **The pairing study.** Right. R's `drtmle` has no such term, so the comparison of the two curves must leave it out, as it already leaves out the leverage factor. Reported standard errors and coverage keep it, and the test fails when the term is left in the comparison.
4. **Repeated `par` and `paf` with missing outcomes.** Right. The leverage factor corrects the variance of a curve, and the added part is not one. One split never multiplied it.
5. **Sixteen registered cells.** No rerun. Limits only widen, so a coverage floor that passed still holds. The standard error ratios were .988 to 1.011, and the mean change is at most 0.44% in 150 pairs a form, far inside the gates. The lines in `recorded-before.md` are the right record.

The other departures hold: a contrast under `estimated_weight_plugin` shows an interval, so it gets the check at fixed weights, and the page says that the weights' own uncertainty is not in it.

## Findings

1. **Minor, closed.** No test read the weights inside the credit. Replacing `(weights * residual) ** 2` by `residual ** 2` (`inference/_hidden.py`, `adaptive_variance`) passed all tests, because the weighted law has no followers to credit. `test_adaptive_weighted_credit` computes one case by hand and fails on it, on unweighted mass and on a missing floor.
2. **Minor, closed.** The type check fails at `inference/results.py:1461`: the slopes are an array and the signature asks for a sequence. CI would have stopped there. In the same file, the docstring of `leverage_scaled` did not say that the joint matrix of a median with added variance differs from the stored variance.
3. **Minor, open.** `docs/technical-reference/inference.md` says that the paired screen awaits review. The sentence must give the result before the merge.
4. **Minor, open.** The printed note on the widened t reads "where few outcomes deciding the contrast because the policies share rows makes misses more likely". The sentence is from X352 and now appears on more fits. Reword it in the commit for finding 3.

## Design review of the screen

**Queue as is.** No blocker, no should-fix, one nit: `evaluate` prints `clear` for `all_shown`, which has no limit. The [brief](runner-brief.md) says to ignore the word.

- **Laws.** I derived the truths again: `-.0114`, `-.011`, `+.002`, `.0014` and `.000126` are exact. 20 million draws give `.031497` (standard error `.000009`) against `.031503` for the policy pair.
- **The control is real.** On 24 fits a tree, the reconstructed main interval equals the one that the base prints under the older median rule, bit for bit, at one split and at the median.
- **It can fail.** A build that adds nothing gives the skew-only interval, which covers .72 to .84 at the fault laws in development, so it stops. Adding too much is not visible in coverage; the ratio check at the ordinary laws and the hand-computed tests see it.
- **Chance to pass.** A fit that covers .95 clears .925 with probability .889 on 1,000 draws and above .9999 with the confirmation. All ten ordinary coverages together: above .99 with it. The fault checks clear together with .768 first and above .9999 after it.
- **The ratio.** 670 `targeted` ordinary fits of mine ([ord.py](evidence-review/build/ord.py)) give 1.006 and .977 at one split, 1.005 and .977 at the median, with coverage .957 to .960. The Monte Carlo error is about .027. If .977 were the true value, .9S would probably need its confirmation, which then clears it with probability about .96. A ratio that stays inconclusive comes back to me and is not a shortfall.
- **The thin laws wait.** Their gate reads fits without a caution under X413's frozen rules, which do not exist yet. It can't clear now and **does not hold this merge**: main already covers .935 to .95 there, these contrasts stay `experimental`, and the row claims no coverage at thin data. The draws are kept, so X413 can read them.

**Before the merge**, in place of a `hold:` line, which would stop the screen too: the screen clears the ordinary and the fault laws, findings 3 and 4 are closed, `a78ef735` is read, and X352 is on main and taken in.

## Reading of the screen

**Cleared.** Run at `a78ef735`, 12,000 first draws and 3,000 for the one confirmation ([record](evidence/screen/run-record.md), [first](evidence/screen/read-first.txt), [second](evidence/screen/read-confirm.txt)). No failed and no withheld fit. I counted the hits again from the draws.

| laws | ten comparisons, new interval | the old interval on the same fits | gate |
| --- | --- | --- | --- |
| ordinary | .952 to .971 | .941 to .966 | clear |
| fault | .995 to 1.000 | .685 to .853 | both clear |
| thin | .966 to .975 over all shown | .927 to .951 | waits for X413 |

- **Ratios.** Six of the ten clear at once (.985 to 1.023). The four `targeted` ones were 1.027 to 1.040 on 1,000 draws, inconclusive, and clear on 3,000 new ones at .991 to 1.001.
- No new interval is shorter than the old one on the same fit, in any draw. All differences read `experimental`.
- At the fault laws the new interval covers more than 95% because it is long. No claim of 95% coverage is made there.
- The confirmation also reads `missing_cautions` 3,000: the thin gate stays with X413, as ruled above.

**Findings 3 and 4 are closed** in `b8f9e3b5` and `df006ab8`, with the half sentence that the [reading](fix-reading.md) of `a78ef735` asked for. X352 is taken in without a conflict. The change is cleverly-tmle PR 1399.
