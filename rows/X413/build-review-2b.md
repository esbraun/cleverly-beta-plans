# Second reading of part 2, after its repair

2027-01-01 · cleverly-tmle `codex/x413-repair` at `d78172a3` against `be5b4277` · [first reading](build-review-2.md), [repair report](repair-report.md) · outputs in [evidence/build-review-2b](evidence/build-review-2b/)

**Verdict: all ten findings are repaired. The study `caution_counts` is cleared to run on `d78172a3`. One new minor goes into part 3.**

## What was checked

The whole diff was read, and the scripts of the first reading ran again on the repaired code.

| finding | before | now |
| --- | --- | --- |
| 1, 3: five routes on one data set ([route.py](evidence/build-review-2/route.py)) | `TMLE` and the default `AdaptiveIPTW` left no caution | all five leave both; shifts 1.41 to 1.85, the plan's script 1.48 |
| 2: a contrast carries the marks of its means | `ate` and `ey1` differed | the same marks |
| 4: staying in the study under the plan | shift 0.41, silent | 1.65, as the plan's count, fires |
| 5: a policy that repeats the natural choice | chance to stay 0.50 and 0.25 | 1 and 1 |
| 6: two row orders of the same clusters | 1.54 and 1.85 | 1.65 twice |
| 8: merge of two scores | kept 0.02 | keeps 0.5 |
| 9: time with and without counts, 10,000 rows | over 2% | no difference that could be measured here (575.7 and 574.9 ms) |

Findings 7 and 10 were checked in the diff and by the new tests. The tests of the six files that the repair touches pass here: 3 in `test_caution_counts.py` and 148 in the other five.

**Trial of the study.** 400 draws of each of 18 laws with a seed of my own, so no registered key was drawn ([screen.txt](evidence/build-review-2b/screen.txt)).

- The repaired library now fires where the caution is for: `poor_overlap` on 93 to 100% of samples of G1 to G5, whose intervals for E[Y(1)] cover 32 to 81%. Before the repair it fired on none of G1 and G2.
- Silent misses are at most 2.5% of all draws on every estimate of a thin group (4% allowed).
- On the sound laws M2, normal200 and k2_l2_none_end it fires on at most 1.5% of samples (10% allowed).
- The three laws of several visits that must fail without the caution do: V5 covers .755, N2 .815, and `never` of k3_l3_none_end .734.

This is a trial, not evidence for the claim. Thirteen one-visit laws, five laws of several visits and one clustered law of the study were not in it.

## New finding

**11 (minor). `AdaptiveIPTW`, default form, counts its own targeting as the work of a limit.** `limits_bind` compares the fitted chance before limits with the final mechanism, and the final mechanism also holds the targeting tilt. So its bias is not zero when no limit touches anybody: 0.10 to 0.49 standard errors in a group of 4% with chance 0.03, and up to 0.37 on ordinary data, where the one-step form reads 0.00 to 0.01 ([aiptw2.txt](evidence/build-review-2b/aiptw2.txt), [aiptw.py](evidence/build-review-2b/aiptw.py)). It stayed below the line of 0.65 in all 112 fits, so no wrong mark was seen, but the number would be printed as the bias of a limit.
Fix in part 3: for `limits_bind` compare the fitted chance with the same chance after its limits, as the one-step form does. The count of followers keeps the final weight. Test: with limits that touch nobody the bias is exactly 0 in both forms, and the route test still shows both cautions.
The study fits only `TMLE` and `LTMLE`, so this does not touch it.

## Left for part 3

- Finding 11.
- Continuous outcomes of the point incremental route reach no count record. Count them, or print "not checked".
- One fit per row of the mapping, and the full replay, which runs once on Google at the end of part 3.
- The whole suite, in parts, once the repair and part 3 are joined. Its run at 1e0aa8e1 stopped at 67% for lack of memory with three failures whose names were lost. Those three are unexplained until it reruns.
