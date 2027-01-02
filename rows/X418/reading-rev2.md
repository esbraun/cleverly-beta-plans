# X418: second reading, rev 2
**Cleared, with three small changes made here.** 2027-01-02. Plan rev 2 at `3ab00366`. The builder reads the changes before the draw.

**The findings of the first reading are all taken in**: coverage in place of counts, one line on the raw effective clusters, the separate check on degrees of freedom, no table as a fallback, deletion in X414.

**In-sample competing risks are not a weak cell.** 140 of 162 and 196 of 216 pool up to 18 outputs of the same few samples. A screen with own seeds first read the risk of relapse at the first visit at 0.899 in 159 unmarked samples. The same cell with 1,212 fresh samples reads 0.940 there, and its lowest target, the risk of death at the first visit, 0.931 ([dev.txt](evidence/plan-review/dev.txt)). At 30 clusters the group covers 0.943. Four other cells that looked low read 0.940 to 0.947. The later visits play no part, because they carry other cautions already.

**Changed here**

1. *The gate had a step.* With 999 unmarked draws it allowed 80 misses, with 1,000 draws 112. A target that truly covers 0.92 passed or failed on that one draw. This came from the gate that the first reading named. Now a target passes if its misses are at most 0.04 of all draws **or** the lower limit of its coverage is at least 0.87. Nothing that failed the limit with 1,000 draws passes now.

   | true coverage of every target | chance that all 804 pass at one line |
   | --- | --- |
   | 0.95 | over 0.9999 |
   | 0.94 | at least 0.9998 |
   | 0.93 | at least 0.953 |

   One target at 0.90 passes with 0.90 to 0.99 from 1,000 draws on, and one at 0.85 with 0.0003 or less. The first version reached 0.952 only if every target covers 0.95.
2. *A target without any shown interval* counted as failed at every line and would have stopped the study. There is no interval to mark, so it is reported as not judged.
3. *The pin.* The study needs X413's readers as reviewed, not merged. It starts when the joined build is cleared, and the reviewer sends both pins.

**Checked:** the size controls of `gate.py` run with the change, the shards cover each draw once, the seeds differ from every earlier screen, and every target was shown at least twice in 80 draws of the first review. The equality of numbers stands from the first reading ([floorless.txt](evidence/plan-review/floorless.txt)).

**Not checked:** the log and logit projections beyond the builder's 3 draws per cell, which cover 70 of 71 and 71 of 75.
