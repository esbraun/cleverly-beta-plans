# S1 part C pilot, declared before its first draw (2026-11-29 20:25Z)

Eric chose "Drop variance part; pilot member" (card, 20:20Z). Part B, the one-step variance, is
shelved in this row (`design-review.md`, item 2): it is not built, and S2 and S3's claim 2 do not run.

**Pilot.** Laws K and J at n = 8,000, replicates 3000 to 3009 (a block no fit has read), driver
`s1.py --arms A1` (A0 and A0 plus the fixed sieve from one shipped fit), cleverly-tmle
`claude/fix18-lawh` b715140c2.

**Controls first.** On every pilot draw: the oracle's relative MSE is 0; the positive control's
relative-MSE ratio to A0 is 0.25; r^1.2's median ratio to A0 is above 0.75 (it fails go C).
A failed control stops the pilot before any arm is read.

**Rule.** Read the median over draws of the paired ratio rel_mse(A1) / rel_mse(A0), on each law.
- If either law's median is above 0.85, part C stops: it cannot meet go C's 0.75 (the paired
  log-ratio SD is 0.04 to 0.07, so ten draws put the median's SE near 0.02).
- Otherwise the declared confirmation (R = 40 a cell, replicates from 2000, every law and size)
  runs for part C. A1 is the arm, since the growing setting is dropped under the cost rule.

If part C stops, the next step is S3's law H pilot on the fixed harness with b28b848's library,
which is Eric's question 2 choice, and then a waiver card.
