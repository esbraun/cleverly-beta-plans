# X142 part 2 measurements (plan-part2.md section 5)

Idle 4-core cloud machine, 2026-12-16 15:36-16:08Z. A = main 69c0b783 (baseline), B = cleverly-tmle
`claude/x142-part2` 694b503f (code identical to the PR head f8adf2ea, which changed only comments
and one test guard). Nothing else ran during the cells.

| cell | script | result | gate |
| --- | --- | --- | --- |
| E-fill | `run_e_fill.sh` / `e_fill.py` -> `e_fill.out` | median paired ratio 7.0x (6.85, 6.90, 7.00, 7.82, 9.35); peak 3144 vs 3164 MiB on a 3118 MiB table | >= 4x: pass |
| Q-eq | `q_eq.py`, `compare_q_eq.py` -> `q_eq.out` | estimates, SEs, p-values and the out-of-fold bin probabilities (20000 x 26) byte-identical | exact: pass |
| D-small | `run_cells.sh` (X156 `pilot-den.json`) | overhead 30.5 / 30.2 s -> 6.4 / 7.6 s (ratio of means 0.23) | <= 1.05x: pass |
| D-30 | `run_cells.sh` (`d30.json`) | overhead 49.0 / 53.6 s -> 10.4 / 11.3 s (0.21) | timing: 4.7x |
| D-R0 | `run_cells.sh` (X156 `R0-den17.json`) | overhead 202.5 / 196.6 s -> 34.1 s (0.17x); peak RSS 6.894 / 6.916 -> 6.886 GB | <= 0.5x, peak <= 6.916 GB + 69 MB: pass |

Per-cell figures: `cells.md` (harness records stayed in scratch, per the harness HOWTO).
The table remains the fit's peak at R0 (about 21 designs); plan section 3 says why.
