# X106 D implementation evidence, 2026-11-25

Candidate: cleverly-tmle `claude/x106-part-d` (local base `f733ac21`, Fix-9 frozen code merged
with main). Cloud container, 4 cores, thread variables at 1. Run every script with
`PYTHONPATH=<worktree>/src` and **without** `python -I` (it ignores `PYTHONPATH` and imports the
installed tree; an early run made that mistake and was discarded).

| file | what | result |
| --- | --- | --- |
| `bitwise_run.py`, `bitwise_cmp.py` | four dose-response fits (binary and gaussian, strata, weights, in-sample, nodes_per_piece 2 to 8; n 777 to 2,049) on base and candidate, default and 64-row tiles | every psi, SE, influence-curve byte, support row, score and quadrature shift equal (after the tail-tile fix; before it, one IC entry moved 1 ulp at n mod 64 = 1) |
| `c-*.json/.err`, `ct-*` | stage profile, 100k fixed 10, lbfgs, untraced and traced (harness `../2026-11-25-profile/profile_dose.py`, `_target` extra adapted to the rule list) | whole fit 44 to 46 s, 755 MiB peak RSS (base 48.7 s, 2.37 GiB); `_target` 63 MiB above start, band 54 MiB |
| `tile.py` | node-pass tracemalloc per tile | 18.7 to 19.0 row-by-node arrays per tile; about 6 per-row arrays per cell |
| `w10.py` | D3 prediction against the tracemalloc peak from the outcome fit's start to the band's end | measured 0.73 to 0.94 of the prediction over 8 configurations (n 2k to 100k, 3 to 200 pairs, strata, linear and logistic outcome); parallel cells count workers the parent's tracemalloc cannot see |
| `m.py` | binned density fit, 30k growing (111 bins), liblinear, dense forced vs sparse | dense 27.7 s, 1,464 MiB RSS; sparse 18.9 s, 592 MiB |
| `j2d.py` | longitudinal guard on LTMLE/SDR shift cells (2,000 units, T 4, R 4, F 3), lbfgs vs liblinear treatment learner | LTMLE: lbfgs 2.64 (60 bins), 3.52 (200); liblinear 2.64, 7.62, 13.99 (320). SDR liblinear 1.53, 3.99, 6.66. At 12 bins both solvers read 0.88 (LTMLE) and 0.68 (SDR), the same on the base: a pre-existing under-prediction on fits under about 30 MiB |

Base-tree note: `tests/unit/test_longitudinal_memory_guard.py` has 9 failures on the local base
`f733ac21` (the stale local merge); the candidate has 7 of the same and none new.
