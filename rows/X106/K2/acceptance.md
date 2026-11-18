# X106 part K2 acceptance packet (K2a, K2b)

Plan: [comparison-plan.md](comparison-plan.md) rev 2.1. Reviews: [design-review.md](design-review.md)
(review 1 REVISE, review 2 READY for K2a and K2b), [implementation-review.md](implementation-review.md)
(MERGE AFTER FIXES for both, remediation recorded there). Evidence:
`evidence/2026-11-18/` (`results.jsonl`, `pilot.log`, `accept.log`, `bitwise.log`,
`bitwise.log.first`, `desc2.log`, `environment.json`, harness `child.py`, `drive.py`, `stats.py`,
scripts `pilot.sh`, `accept.sh`, `bitwise.sh`).

Arms: baseline main `70ccd44`; K2a `075ac8b`; K2b `20afa1a` (on K2a). Cloud 4-core container,
Python 3.13.14, numpy 2.5.4, thread variables at 1. Each arm a fresh subprocess with
`PYTHONPATH=<worktree>/src`; every record has the imported path under its worktree and differing
sentinels (`isolation_all: true` in every cell below). Stage `fit` is `CTMLE.fit` on the
assessment probe fixture (seed 20261114) unless stated. Arm order per pair from the stated seed.

## K2a: verdict READY

| cell | rule | pairs | ratio (baseline / K2a) | 95% bounds | outcome |
| --- | --- | ---: | ---: | --- | --- |
| A1 greedy 100k | lower bound at least 1.10 | 8 (pilot asked 8) | 1.241 | 1.222 to 1.260 | PASS |
| N1 greedy 10k, wall | upper bound of K2a / baseline at most 1.10 | 7 (pilot asked 7) | 1.127 (K2a faster) | K2a / baseline at most 1 / 1.073 = 0.932 | PASS |
| N1 greedy 10k, incremental stage RSS | at most 1.05 (20 MiB floor) | 7 | 28 MiB both arms, every pair | | PASS |
| D1 greedy 300k | descriptive | 3 | 1.245 | 1.234 to 1.255 | |
| D2 greedy 1m | descriptive (assessment's 120 s timeout cell) | 3 | 1.230 | 1.178 to 1.285 | median 115.0 s to 94.1 s; incremental RSS 2.08 GiB both |
| D3 lasso default grid 100k | descriptive | 3 | 1.235 | 1.181 to 1.291 | |
| D4 greedy p = 10, 100k | descriptive | 3 | 1.223 | 1.159 to 1.291 | |
| D5 greedy three arms, 100k | descriptive | 3 | 1.177 | 1.149 to 1.207 | |

Pilot (5 pairs each, not counted): A1 1.231 (sd of log ratio 0.043, pairs needed 8); N1 1.151
(pairs needed 7). A1 medians: 11.91 s to 9.59 s; peak RSS 470 MiB both.

Bitwise: every timed pair above has equal digests (estimates, influence curves, inference, every
selection-record field, the selected mechanism and targeting outcome). Untimed bitwise cells at 2k
(label `bitwise2`, baseline against K2b, which contains K2a): greedy, greedy with `patience=1`,
ordered (logistic and partial correlation preorders), discrete, lasso (default grid and
`(0.1, 0.01)`), learners, derivative, outcome adaptive (shared and per-arm designs), three-arm
greedy, greedy with weights and missing outcomes (in sample, `delta=`), greedy without penalty:
14 of 14 equal. The first run (label `bitwise`, before the harness fix) is kept; its
weights-with-missing-outcomes cell failed on both arms for the harness reason the implementation
review found, and the other 13 were equal.

Fast-suite witnesses: `tests/unit/test_ctmle_search_speed.py` (15 tests): `columns_for` against
the per-row lookup on every input class, the error text, mutation controls (sorted position,
last match on duplicate arms), the treatment-risk formula bitwise, and the work guard on greedy,
derivative and shared-design outcome-adaptive fits (zero per-row lookups at n = 1,000 and 2,000;
the baseline makes 19,000, 1,000 and 1,000; the positive control counts at least n).

Study impact: none (bitwise).

## K2b: verdict READY

- No timing acceptance (integer counters). Descriptive 10k, K2a against K2b, 3 pairs (label
  `desc2`): ratio 0.985 (0.917 to 1.059), digests equal. An earlier 3-pair run (label `desc`) used a
  stale K2b sentinel (the harness still looked for the pre-rename field `candidates`), so its
  isolation flag reads false; the imported paths and the differing K2a code hashes show the arms
  were isolated, and the cell was rerun as `desc2` after the sentinel fix.
- Witnesses: `tests/unit/test_ctmle_search_counts.py` (10 tests): hand count of the analysis
  branch, per-branch equality with independent wrappers (selector creation order), the cache-hit
  mutation control, patience, lasso under patience, logistic preorder, discrete, learners with
  `PropensityArrays`, repeats (first draw), counters made inert leave every other field bitwise, and
  the summary row. A mutant reversing the fold order fails 7 of 10.
- Docs: technical reference paragraph; prose check has no new finding, ledger unchanged.

## After merge

Rerun A1 once on main (`drive.py greedy 100000 3 postmerge --arms base,main`, with a `main`
worktree) and record it here. Both subparts are bitwise, so a digest equal to the acceptance
records confirms the merge.
