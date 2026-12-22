# Batch B implementation review 1

2026-12-22, fresh-context review of cleverly-tmle `a01c52c9e..9577bd6c9` (X214, X215, X225, X227,
X233, X284, X302, X305) against the scopes and plan rev 3. No blocker, no major, 7 minor, 2 nits.
Verdict: approve after small fixes, no further full review needed. The fixes are in `e82398f4b`.

| # | row | finding | answer |
| --- | --- | --- | --- |
| F1 | X302 | a jackknife or replicate-weight estimate read "no correction for the leverage", though its variance is computed that way on purpose | its own plain sentence, `SPARSE_ARM_OWN_VARIANCE` |
| F2 | X284 | roadmap X54 and `cv-tmle.md` still said no study measured the estimate | both now say that no study sets a floor |
| F3 | X214 | "neither Kish size separates" was too general | limited to the pairs read |
| F4 | X225 | the binary-outcome and `complement` guards had no control | both cases tested |
| F5 | X227, X305 | near ties untested at four call sites | parametrized test over tilt ratio, risk-ratio deltas and cluster size, and one for the mediation tilt |
| F6 | X302 | the bootstrap branch was untested | tested through `attach_bootstrap` |
| F7 | X284, X302 | no leverage-capped few-cluster estimate and no replicate-weight fit in the tests | a four-arm fit at 35 clusters covers the first. A replicate-weight fit is not tested: it stores the same record as the tested jackknife (`scales_variance` false), which is all the sentence reads |
| F8, F9 | X302, X227 | a Riesz band repeats the sentence; `distinct_texts` edge cases that no caller reaches | left |

The review also named `survival/result.py`, which printed a value and the limit it exceeds both to
three decimals. X227 fixes it with the same helper.

The review confirmed the plan's rev 3 changes (N1 to N8), and that no estimate, variance, interval,
threshold or status changes. The only label change is X225's.
