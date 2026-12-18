# X142 part G2 measurements (plan rev 3.1, Part G2)

Idle 4-core cloud machine, 2026-12-18, `OMP_NUM_THREADS=1`, nothing else running. Base = main
f1be1d38; head = branch `claude/x142-g2` 780fd370a8.

`cov.py` runs `coverage_test` on an n x p normal design (spline basis). `run.sh` ran every
cell; `summ.py` reads `cells.jsonl`:

```
mem 20000x50: peak 14.09 -> 14.09; stat rel diff 4.3e-13; pvalue same True; local p same True
mem 40000x100: peak 9.19 -> 9.19; stat rel diff 5.0e-13; pvalue same True; local p same True
mem 100000x100: peak 8.24 -> 8.24; stat rel diff 1.3e-12; pvalue same True; local p same True
mem 300000x100: peak 8.22 -> 8.22; stat rel diff 1.9e-12; pvalue same True; local p same True
per-draw 100k x 100 base s [0.199, 0.193, 0.185, 0.185, 0.194] head s [0.082, 0.08, 0.082, 0.089, 0.075]
speedup base/head [2.43, 2.41, 2.25, 2.08, 2.58] median 2.41 min 2.08 max 2.58
small 10k x 20 199 draws head/base [0.68, 0.67, 0.61, 0.63, 0.64] median 0.64 base median s 0.66
```

- Per draw at 100k x 100 = (wall at 41 draws - wall at 1 draw) / 40, 5 paired alternating runs:
  2.41x faster (median; 2.08 to 2.58). Gate: at least 1.6x. Pass.
- Peaks: unchanged in every cell (G2 removes no held array; G1 is the memory part). Gate: no
  regression. Pass.
- Small-data control, 10k x 20 at 199 draws: head/base 0.64 (median). Pass.
- Statistics agree to 1.9e-12 relative; every global and local p-value is equal.

Replay (`replay.py`, `cmp.py`): the coverage-test cells of `learner_assessment_dose` (B1 at
Q-ok and Q-drop, oracle D1 and D1-C) and `learner_assessment_longitudinal` (density P-dok and
P-ddrop, coverage oracle) at their declared seeds, replicates 0 to 19, from each worktree:

```
140 keys 3000 readings; worst rel diff 1.1310413819544937e-13 ; over 1e-10 or unequal: 0
```

Every decision and p-value is equal; numbers agree to 1.1e-13. The density cells run through
`result.diagnostics.learners()`, the public route. Deviation: the plan's public cell at 100k x 100
(`learners()` on a continuous-dose fit) was not run; the replay covers the public route's
identity and the kernel cells its cost, and G2 changes no held array.

Further deviations, recorded after implementation review 1:
- The kernel memory cells ran at 19 draws rather than 199. G2 holds no array per draw, so peaks
  do not depend on the draw count; per-draw time was measured separately (41 against 1 draw).
- 1M x 100 was not run. Review 1's probe at 1M rows (c = 3 and c = 21): the closed form is within
  5.4e-11 of the row pass, and both forms are within 3.4e-11 of a centred reference.
- The 1M x 500 extrapolation belongs to G1, which changes the held arrays.

Implementation review 1 (Opus medium): READY WITH MINORS. Taken: a basis with no columns now
reads r = n (it read 0 at n <= BLOCK_ROWS and raised IndexError above, also on main), with a
witness at 50 rows and above BLOCK_ROWS; the comment on why r is summed directly; these notes.
The whole-test comparison covers 9 fixtures (4 shapes x sequential, the no-intercept basis, and
the zero-column basis twice); the closed-form test covers p = 1 and the rank-deficient basis.
