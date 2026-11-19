# X106 J2g acceptance: hazard held cells counted by key

Baseline main `2e52eb6`; candidate `claude/x106-part-j2g` `468e914`. Cells declared in
`evidence/2026-11-19-j2g/runs.sh` (and the rev 9a additions there) before each run; plan section
"Rev 9a" of `comparison-plan.md`. Cloud class, 4 cores, threads at 1. Every pair: isolation (HEAD
and the `_held_cells` code-hash sentinel) true on both arms, result digest equal.

| cell | measure | pairs | result | limit | verdict |
| --- | --- | ---: | --- | --- | --- |
| J2g-M1 | `path_t12` (coin panel) traced fit peak, cand/base | 5 | 78.3 / 162.3 MiB, ratio 0.482 (upper95 0.482) | upper95 ≤ 0.25 | **fail** |
| J2g-M1b (rev 9a) | `path_tfix_t12` (J2d grid fixture) traced fit peak, cand/base | 3 | 81.2 / 560.4 MiB, ratio 0.145 (upper95 0.145) | upper95 ≤ 0.25 | pass |
| J2g-P1 | `path_t12` seconds, cand/base, median of 3 laps | 51 (5 + the 46 `pairs_needed` asked) | geomean 0.986, upper95 1.001 | ≤ 1.05 | pass |
| J2g-P2 | `hazard_t8` 100k seconds, cand/base | 7 | geomean 1.023, upper95 1.049 | ≤ 1.05 | pass |
| J2g-P3 | assessment `hazard` 10k seconds, median of 5 laps | 8 | ratio upper95 1.159 (pairs_needed 789); mean difference +0.004 s, 95% CI −0.018 to +0.026 s on a 0.176 s fit | difference upper95 ≤ 0.05 s (plan 2.2 small-data floor, rev 9a) | pass on the floor |
| bitwise | 23 untimed cells (`bitcompare.out`) | 1 run per arm | 23 of 23 equal | all equal | pass |

Peak RSS (descriptive): `path_tfix_t12` 801 to 807 MiB baseline against 322 MiB candidate;
`path_t12` 372 to 408 against 318 MiB.

## What failed and what was added

M1's limit came from the J2d grid fixture (546 to 45 MiB at T 12, 10k), but the cell used the
bitwise coin panel, whose treatment switches with probability 0.1 per node and so has far fewer
distinct observed prefixes (the `K` that `_held_cells` scaled with). Its dense array was a smaller
share of the peak; the change still halves it. M1 is recorded as failed at its declared limit.
M1b, declared after M1 and before its own run, measures the fixture of design-review finding 2,
on which the 546 to 45 MiB figure had already been seen, so its outcome was foreseeable; it is
there to confirm that figure under the paired harness, not as an independent test.

P3: the declaration in `runs.sh` gave a ratio limit without the plan 2.2 small-data floor that
J2e's N1 used for this 0.18 s fit; at this noise the ratio rule asks for 789 pairs. Rev 9a reads
it on paired differences against the 0.05 s floor, stated before any further run, with no new
pairs. Both deviations are for the reviewer to accept or reject.
