# X381: independent review of the finished change

**Verdict: merge after fixes.** 0 blockers, 1 major, 2 minors, all repaired in cleverly-tmle bd5f8c44, which a second reader checks before the merge. The repair of the major was wrong and has been replaced: such comparisons are now refused by name ([check](repair-reading-check.md)).

Reviewed: PR 1380 at 0d8a2302 against [plan rev 4](plan.md), 2026-12-30.

## Verified, no finding

- **The curves and points.** An own implementation from the formulas, in extended precision and in the raw units of the score, against the code: independent rows, weights with zeros, clusters, both, and missing outcomes; both scales; units 1, 1e-11 and 1e11, and a level of 3 with a spread of 1e-4. Points agree to 6e-10 of a standard error and curves to 3e-10 of their spread ([own.py](evidence-review/build/own.py)).
- **The two measures of a lost difference.** An own computation of the lost share and of its error agrees within 3% in 120 of 120 fits, by row, weight, cluster and replicate design, both scales ([lost.py](evidence-review/build/lost.py)).
- **Mutations of my own.** The sign of the paired loading at the reference arm, and the paired loading left out of the rule for silent cells, each fail two tests.
- **Shared tests.** No threshold, seed or gate moved without a reason in the plan or in main's fold floor. The one new exemption (`_pair_lost.error`) reads a fixed score, never a learned rule.
- **The second label loss** (seeds 22 and 165) follows the existing rule of 40 deciding rows on a copy with noise of 1e-8. It is accepted.
- No study reruns: the replays of the build stand, and the repairs change only fits listed below.

## Findings

1. **Major, repaired. Two scores that carry the same information are refused or crash when the design variance is 0** (`_pair_lost`). The report has one case, 80 identical clusters, that raises `ZeroDivisionError`. The defect is wider. The standard error is seldom exactly 0: with other identical clusters it is about 1e-17, the ratio of two roundings came out between 6 and 46, and the call said that `S` and `-S` are "too close" ([zero.py](evidence-review/build/zero.py)). Of the eight fits with identical units and redundant scores, four were refused in this way and four crashed. A ninth, with a second score of its own, was refused at a lost share of 3e-15.
   *Decision:* main's answer is kept, an `experimental` assessment. Nothing was lost in these fits: the lost share is 1e-15 to 1e-14, the rounding of the projection. A lost part of at most (length of the loading) times the machine precision now leaves no error. That is the usual rounding limit of a rank, no new constant. A real loss beside a variance of 0 is still refused (`Z = S + 1e-11 W`, share .66 to .75).
2. **Minor, repaired. A division by 0 when two close scores differ only on rows without an outcome.** The clever covariate of the pair is 0 there. The comparison is refused, as other lost differences are.
3. **Minor, repaired. `targeting_curve` still took a copy of a fitted curve that differs only on rows of weight 0.** The build had split the shared check to keep this. Plan section 3, item 8 asks for the rows of positive weight in that check, and such rows have no mass in the ranks either. One check serves both again.

Each repair has a test that fails without it. After the repairs: 12,258 static tests, 2,493 tests of the 37 files that touch a score or targeting curve, the docs build and the docs impact check pass. `mypy` stops with an internal error on this machine in a file outside the change, so CI decides it.
