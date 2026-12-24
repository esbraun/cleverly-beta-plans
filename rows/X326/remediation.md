# X326 Part A: remediation of the independent review and of review d

The rule changed after the independent review: plan rev 7, section 2. Commits are on cleverly-tmle `claude/project-thread-r5yci1`.

## Independent review ([report](independent-review.md), [check](independent-review-check.md))

| finding | answer |
| --- | --- |
| 1, a higher level can shorten the limit; low coverage with nearly all outcomes in one arm | fixed by a new rule, the farthest move over an ellipse with the carried distance as its floor. The floor the check proposed was tried: it repairs coverage but not every level order. The reviewer's level input, 300 random ones and a strength grid are tests. The diagnostic gains three laws of this kind |
| 2, the interval audits still speak of the old rule | the reasons of the two studies name the commit they ran at and #1310; `CURRENT` says what "shipped" covers; the `ovb-limit-coverage` page says the audits read the old rule |
| 3, cancellation with repeated splits | the new rule has no root to cancel; the reviewer's five-split input is a test |
| 4, the paired evidence lacks gains, losses and gates | added to the csv files, which now sit beside the diagnostic in cleverly-tmle and are linked from the ledger |
| 5, withheld draws are read in the diagnostic | left out, and `draws` holds the count used |
| 6, "at no confounding the limits are the `ci`" lacks its scope | the page says one split and `level` 1 - alpha/2, and treats the margin and the splits apart |
| 7, the table's columns take their lowest from different cells | the page says so |

## Review d ([report](impl-review-d.md))

All ten findings adopted. 1 to 3 and 10: the tests now fail without the caps, the cut and the range width, and the inner-side controls assert their unmutated value.
4 to 6: the level claim is stated without a stopping margin, and the strength claim as a convex distance, in the docstring, `inference.md` and plan section 2.
7 to 9: the diagnostic adds the floored root and says where `normal` covers more; the plan's table adds `normal` and the emptier arms.

## Second pass of the independent review ([report](independent-review-2.md), [check](independent-review-2-check.md))

| finding | answer |
| --- | --- |
| 1, the search can take the smaller of two maxima | every peak of the periodic grid is refined, in the package and in the test oracle. Both near-tie inputs are tests at both ends, by strength and by level, and fail on the old search |
| 2, a combined bias error of 0 skips the carried distance | only a zero bias term returns early now; the five-split input is a test |
| 3, the first-order claim is too broad | its conditions are in the docstring, `inference.md` and plan section 2 |
| 4, the paired gate leaves out a covariance | plan section 5 says why that is wide. The reader gives gains and losses exact intervals |
| 5, the ellipse is unbounded at a correlation of -1 or 1 | "with abs(x) <= z" added in both texts |

## Review e ([report](impl-review-e.md))

All five findings adopted. Finding 3: the reader combines the committed coverage, the gains and the losses by MOVER, with exact 99% intervals for the last two. Simply adding the three ends, a stricter reading than the plan's, had left S7 upper at .975 below its floor (.9543 against .955).
So 3,000 more committed draws of S7 were refitted: its lower end is now .9624. All 165 gated readings pass.
