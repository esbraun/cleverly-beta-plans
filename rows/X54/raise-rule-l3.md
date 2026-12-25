# X54 part S-l3: the rule for raising a floor after X319

Written 2026-12-25 before the refits below were read. Only draws 0 to 4 had been read, at the floor and the next count of each key. They showed that something moves, and that is why this rule exists.

**Why.** S-l3 ran before X319 (cleverly-tmle #1316). On the merged code no estimate moves. A coefficient that fewer than 3 clusters decide now shows no interval, and the study counts a hidden interval as a miss. So a low count that passed in the record may not pass now.

**Refits.** Committed audit draws, refitted on the merged code and paired by draw (`diag/l3-register/probe-x319.py`).

| stage | counts | draws of each cell |
| --- | --- | --- |
| 1 | the floor and the next two counts, up to 12 clusters | 30 |
| 1 | the floor and the next count, above 12 clusters | 15 |
| 2 | every key and count where stage 1 or draws 0 to 4 hid at least one interval that the record shows | 100, all the committed audit draws |

**A key and count without a newly hidden interval** in its stage 1 cells stands, as the repository's rule for a study that predates a change says, unless a cell fails the width test below.

**A key and count with one** passes only when each of its cells passes both tests on 100 draws:

1. Coverage. `B + d - 2.33 s >= 0.90`. `B` is the cell's committed lower coverage bound. `d` is the mean change of "covers" between the record and the refit, a hidden interval counting as a miss, and `s` its standard error. A cell with no change takes `s = sqrt(p (1 - p) / 100)`, with `p` the hidden share over the cells of that key and count.
2. Width. The committed upper bound of the SE ratio times the median SE change is at most 1.20, for a cell that met 1.20 in the record. This test holds in every key and count. A cell that fails it on the stage 1 draws is read again on 100.

A cell near its limit fails, because `s` works against it. So no entry rests on a near reading of a small sample.

**Entry.** The smallest count from which every later count passes. If the last count read fails, two more are read. An entry never goes below the measured floor or the raises already declared. The record, its verdicts and its measured floors do not change.

**Follow-up.** The affected low counts are rerun on the merged code as their own study run, which may lower an entry again.

## Result (2026-12-25)

65 of the 120 entries below 40 are raised, by 6 clusters at the median and at most 32. 14 of them now read 40. `diag/l3-rerun/raises.csv` has each one with its measured floor, its entry and the largest share of hidden intervals. Stage 2 took eight rounds, because two more counts are read whenever the last one fails.

The rule is strict. On most cells one hidden interval in 100 draws is enough to fail, so a raise shows that a count was not proven to pass, and not that it fails. On the designs with two nodes of three levels the hidden share is still 4% to 5% at 39 clusters, so there the raises are real.

Scripts: `diag/l3-register/probe-x319.py` refits, `next.py` lists the next counts, `raise-l3.py` applies the rule and `rerun-gates.py` writes the gates of the rerun.
