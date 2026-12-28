# X331: review of the registered study's claims

Reviewed 2026-12-28 by a fresh reviewer: the commit that registered `learned-rule-optimal-regret`
in cleverly-tmle. All 38 cells were recomputed from the stored draws and match the tables.
0 blockers, 5 should-fix, 5 nits.

| finding | answer |
| --- | --- |
| the reason given for misses at small effects was incomplete: at a constant blip of .05 the allowance is right on average and still does not follow the regret of the single draw | fixed on the evidence and reference pages. The averages quoted are of the draws whose interval ends too low (.43 and .19 SE), recomputed |
| the guide left out the visible sign of the worst case, a contrast of 0 with the interval [0, 0] | added to the guide and the evidence page |
| the guide's table compared two different effects, and ridge was missing | both stated |
| a source comment called the allowance right on average | replaced by the measured ratios |
| the cause given for the 82% unsettled share was wrong | fixed: 100% in the 58% of draws where every fold drops the effect, 56% in the others |
| five nits | fixed. The rows of the composition table other than the EP learner are left as they are |
