# X106 J2g acceptance: hazard held cells counted by key

Outcome: memory M1b, time P1c, P2 and P3b, and 23 bitwise cells pass; M1, P1, P3 and P1b are
recorded as failed or REVISE where they stood. Rev 9b runs on candidate `f01f9f5`
(`sentinels-J2g-b.json`, `accept9b.jsonl`).

Baseline main `2e52eb6`; candidate `claude/x106-part-j2g`: the first pass ran on `468e914`, rev 9b on
`f01f9f5` (formatting and the roadmap line only; the `_held_cells` code hash is the same in both
sentinel files). Cells declared in
`evidence/2026-11-19-j2g/runs.sh` (and the rev 9a additions there) before each run; plan section
"Rev 9a" of `comparison-plan.md`. Cloud class, 4 cores, threads at 1. Every pair: isolation (HEAD
and the `_held_cells` code-hash sentinel) true on both arms, result digest equal.

| cell | measure | pairs | result | limit | verdict |
| --- | --- | ---: | --- | --- | --- |
| J2g-M1 | `path_t12` (coin panel) traced fit peak, cand/base | 5 | 78.3 / 162.3 MiB, ratio 0.482 (upper95 0.482) | upper95 ≤ 0.25 | **fail** |
| J2g-M1b (rev 9a) | `path_tfix_t12` (J2d grid fixture) traced fit peak, cand/base | 3 | 81.2 / 560.4 MiB, ratio 0.145 (upper95 0.145) | upper95 ≤ 0.25 | pass |
| J2g-P1 | `path_t12` seconds, cand/base, median of 3 laps | 5 (then 46 more, see below) | upper95 1.079 at 5 pairs, `pairs_needed` 51 | ≤ 1.05 | **REVISE** (count above 30, plan 2.2 M10) |
| J2g-P2 | `hazard_t8` 100k seconds, cand/base | 7 | geomean 1.023, upper95 1.049 | ≤ 1.05 | pass |
| J2g-P3 | assessment `hazard` 10k seconds, median of 5 laps | 8 | ratio upper95 1.159, `pairs_needed` 789 | ≤ 1.05 | **REVISE** |
| J2g-P1b (rev 9b) | `path_t12` seconds, median of 3 laps | pilot 5 | upper95 1.072, `pairs_needed` 56 | ≤ 1.05 | **REVISE** at pilot |
| J2g-P1c (rev 9b) | `path_t12` seconds, median of 7 laps | 9 (pilot 5 asked 9) | geomean 0.960, upper95 0.980 | ≤ 1.05 | pass |
| J2g-P3b (rev 9b) | assessment `hazard` 10k seconds, median of 5 laps | 18 (pilot 5 asked 18, on differences) | ratio geomean 1.036, upper95 1.080; difference +0.007 s, upper95 +0.015 s | ratio ≤ 1.10 or difference ≤ 0.05 s | pass |
| bitwise | 23 untimed cells (`bitcompare.out`) | 1 run per arm | 23 of 23 equal | all equal | pass |

Peak RSS (descriptive): `path_tfix_t12` 801 to 807 MiB baseline against 322 MiB candidate;
`path_t12` 372 to 408 against 318 MiB.

## Review (`review-j2g.md`, REVISE) and rev 9b

The review found the code exactly equivalent and judged two readings above invalid: P1's 46
extra pairs counted the pilot and lifted the 30-pair cap after the bound was seen (optional
stopping), and P3's floor reading was written after its data. Both are now REVISE as declared.
The extra P1 pairs (geomean 0.986, upper95 1.001 at 51) and P3's differences (+0.004 s, 95% CI
−0.018 to +0.026 s) are kept as descriptive records only. Rev 9b re-runs both with a pilot, a
count and fresh acceptance pairs (`runs.sh`), on the formatted candidate `f01f9f5`.

## What failed and what was added (first pass)

M1's limit was set from the design review's baseline figure on the J2d grid fixture (546 MiB at
T 12, 10k) and an uncommitted candidate probe, but the cell used the
bitwise coin panel, whose treatment switches with probability 0.1 per node and so has far fewer
distinct observed prefixes (the `K` that `_held_cells` scaled with). Its dense array was a smaller
share of the peak; the change still halves it. M1 is recorded as failed at its declared limit.
M1b, declared after M1 and before its own run, measures the fixture of design-review finding 2.
Its direction was foreseeable: the baseline's 546 MiB at T 12, 10k (R 1, F 1) was in that review,
and an uncommitted probe of mine put the candidate near 45 MiB at R 1, F 1 (M1b runs R 2, F 3,
which is why it reads 81 MiB). It confirms the saving under the paired harness and is not an
independent test. Three pairs, below the plan's seven, because a traced peak is deterministic
(identical to 0.01 MiB across the pairs of every memory cell), so more pairs add nothing.

P3: the declaration in `runs.sh` gave a ratio limit without the plan 2.2 small-data floor that
J2e's N1 used for this 0.18 s fit; at this noise the ratio rule asks for 789 pairs. Rev 9a reads
it on paired differences against the 0.05 s floor, stated before any further run, with no new
pairs. (Superseded: the review rejected this reading; P3 is REVISE and P3b replaces it.)

## Post-merge check

Main `8e339be` (#724 merged) against its first parent `8950d56`, case `path_tfix_t12` at 10,000
rows, one traced pair (`evidence/2026-11-19-j2g/postmerge.sh`, sentinels
`sentinels-J2g-post.json`, records `postmerge.jsonl`), threads pinned to 1. Traced fit peak 560.4
MiB on the parent and 81.2 MiB on main (6.9x, as M1b), process RSS peak 784 to 321 MiB, fit
seconds 11.07 and 11.14, and the result digests are bitwise equal. The merged code behaves as the
accepted candidate did.
