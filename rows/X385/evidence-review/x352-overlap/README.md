# The constant-level rule and the ratio intervals of X352

2027-01-01, independent review, found when X352 (cleverly-tmle 584db511) was merged into PR 1392. Head of the merge: `ed1d27b30308`.

**Finding, major, for the plan.** With both rows, the constant-level rule withholds many ratio intervals that X352 has just corrected for the same gap. X352 adds to the ratio of two policy means the variance of outcomes that the followers may have missed, which X334 did for the difference. The [revision of the plan](../../plan.md#revision-of-2026-12-31-contrasts) gives back the difference and not the ratio. It was written before X352 existed, and its reason, that nothing pays for the hidden variance of a ratio, no longer holds.

**Measured.** The first 1,000 draws of ten cells of the study `policy-ratio-interval`, fitted again with both rows. The committed rows say whether X352's interval covered ([script](coverage.py), [output](coverage.txt)).

| cell | draws with a constant level | of these, covered | lost before this row |
| --- | --- | --- | --- |
| `empty_shared` | 604 | 580 (.960) | 0 |
| `shared_event` | 529 | 529 (1.000) | 0 |
| `natural` | 370 | 343 of 343 shown (1.000) | 27 |
| `shared_rare` | 156 | 156 (1.000) | 0 |
| `two_ways` | 72 | 68 (.944) | 0 |
| `empty_side` | 32 | 27 of 27 shown (1.000) | 5 |
| `early_event` | 12 | 12 (1.000) | 0 |
| all | 1,775 | **1,715 of 1,743 shown (.984)** | 32 |

`two_parts`, `hidden_side` and `regimens` have none. Left as it is, the merge would turn the floor of four or more cells of that study red for intervals that work.

**What the plan should decide**

1. A direct ratio (risk or odds ratio) of two means of one fit gets the same exception as the difference, with X352's bound in place of X334's: both means yes/no, same records, no other check that withholds, and with two decisions the same limit on the unpaid part. Both means still show no interval.
2. A transformed contrast of two means goes the same way or stays withheld. X352 gives it the same bound. No study cell measures it, so this needs a small screen first.
3. `par` and `paf` have a bound of their own in X352. Twelve draws of each of its cells lost none, so this may be rare. Count it before choosing.
4. Further functions of a returned ratio stay withheld, as for the difference.
5. Coverage given a constant level needs fresh draws, as in the [screens of the first revision](../../evidence/overlap/report.md). The numbers above come from the draws of X352's own study.

The replays are not affected: BASE has no X352, and its study is not among the 56. Its committed results are checked against the finished rule here instead, by the same script on all draws of the cells above.

**A fault of X352, fixed in the merge.** `interval_reference` at a moved end point added the hidden variance of `result.contrast()` twice, so the limits were too wide (.0254 to .0805 in place of .0264 to .0795 in one fit). The package's own contrasts were right. One line and a test.

**The merge itself.** Six files had conflicts. The level rule is resolved before X352's record, a returned difference drops that record, and X352's variance is not read on it. On 17 kinds of fit with 150 seeds each, every returned difference equals the fit without the rule ([script](../contrasts-build/onoff.py)). The static tier (12,480) and 750 tests of the touched files pass.
