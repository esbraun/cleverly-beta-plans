# X412: design review of the screen

**Queue as is**, at cleverly-tmle 8d5cf77d. 0 blockers, 1 should-fix that does not touch the declaration, 1 nit. The seed 41263017 has not been drawn, by the builder or here.

| part | cell | true coverage of the interval, checked here | chance to pass | smallest cell |
| --- | --- | --- | --- | --- |
| A | grid, empty, ten: 13 rows, five rates | not needed | at least .967 for right code | 4,000 draws |
| B | empty, high, low, two, tiny, one | .65, .36, .75, .70, .78, .84 (300 fits, error .02 to .03) | .95 or more at a detection rate of .85, .9998 at .90. The prototype found 71 of 72, and 10 of 12 more were found here with only 100 draws a row | 60 data sets |
| B | cancel | .62 | above .9999. Its lowest row covers .83 to .86 exactly in 160 data sets, so a data set is found with .998 | 60 |
| C | small, mean, ate, att, rr, three, ten | .97, .97, .96, .94, .96, .96, .93 (ten: 120 fits, error .02) | .998 a law at 3% alarms, all seven .985 | 60 |

- **All together.** The builder asks whether .81 for all of C is acceptable. That is the chance if every ordinary law had 5% alarms. The prototype had 0 in 107 data sets and this review 1 in 32, at 150 and 100 draws. 400 draws are less noisy, so 3% or less
  is the better guess, with .985. A chance miss costs the one repair and does not end the row. Accepted.
- **No interval shown** is an alarm in C. No draw in the 32 ordinary checks failed or was withheld, so this clause does not put the pass at risk.
- **Can it fail?** A check with the "as fitted" row alone finds 1 of 84 failing data sets in the prototype and misses all of B. A wrong group, truth or count fails A. The reference in A shares no code or output with the command, and my own third version agrees with the
  command on 871 other estimates ([review](independent-review.md)).
- **Laws.** All follow the prototype's laws line by line. Seeds differ by part, law, data set and replacement.

**1. Should-fix, does not change the declaration.** The docs will call B "known failures", but the screen records no coverage of the fits' own interval, and the plan's number for the weak law is off: .84 in the plan, .90 here and .87 in the prototype's own sweep.
Add a separate action with its own seed that fits each law 2,000 times (200 for `dr`) and writes shown and covered. It costs under 2 CPU-hours and can run after the screen. The docs then quote it.

**2. Nit.** The three controls of A edit the command's output and do not run a changed copy. The comparisons they reach are exact, so the answer is the same.

Scripts: [coverage](evidence/review-build/truecov.py), [small pilot with other seeds](evidence/review-build/pilot.py), [exact lowest rows of cancel](evidence/review-build/cancel.py).
