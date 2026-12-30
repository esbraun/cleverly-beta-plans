# X394: independent review of the finished change

**Verdict: merge.** Build `5bf72736`, with main merged in at `c150140e` (PR 1374). 0 blockers, 0 majors, 1 minor, which
concerns the report and not the code. No repair run.

## What was checked

| question | result |
| --- | --- |
| does the guard refuse exactly the fits that would write one key twice? | yes. My own list of the written keys, over 4,000 random declarations with ordinary and separable plans, any ordinary reference and 0 to 2 causes, has 223 clashes. The guard agrees on all 4,000 ([build.py](review-probes/build.py)) |
| fold-average plans | right as the arm and as the reference: the reference is read under its final name, in the summary and in plots too |
| the same text for a plan and a difference, without restriction times | raw fits, `RegimeMean` and `RegimeContrast`, in both orders: every row names its own plan and reference |
| the plan review's majors | all three are in: refutation gives 1, 1, 2 for all three names, the `RegimeContrast` refusal is documented, and the rest went to X400 |
| places outside the plan (E-values, centring diagnostic, plots) | right, and needed: each told a level from a difference by its text |
| remaining splits at ` vs ` | only `estimators/_estimand_kinds.py`, which X400 owns |
| can the tests fail? | two mutations of mine, the raw reference name and separable plans left out, are both caught |
| tests on the merged tree | 146 in the two changed files and 12,215 in the static tier pass. The builder's 13 `bash` failures and two missing data files do not occur here |
| thresholds, seeds, labels, studies | none changed |
| shared test `test_plotting_curves.py` | needed: private helpers take the declared sides. No assertion on a result was weakened |

## The builder's open question

Should the interval scale with the time unit? It should, but that is an older fault of another method, so X394 may merge
without it. T2 is right to check scaling where the method stays fixed.

**Minor.** The report says that X334 replaces the method. It does so only for strongly correlated means. For two static
plans the correlation is .005 to .029 here, and X334 keeps the method up to .3. The fault is now
[X404](../X404/scope.md), S3.
