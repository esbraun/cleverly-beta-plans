# X142 9y measurements (plan-9y.md section 5)

Idle 4-core cloud machine (15 GB), 2026-12-16 17:05-17:35Z. A = cleverly-tmle main f152f0ce (the
PR's base), B = branch `claude/x142-9y` 5901e854. `run.sh` ran every cell; `diag_fitmem_abs.py` is
X143's `diag_fitmem.py` plus the pre-fit RSS and the absolute VmHWM. Nothing else ran meanwhile.

| cell | A | B | gate |
| --- | --- | --- | --- |
| M-30 (`m30.out`, 3 + 3) | 4.84 designs, 414 MB, 5.48 s (5.21-5.70) | 2.44 designs, 208 MB, 4.59 s (4.55-4.69) | time within 5%: pass (16% faster) |
| M-100 (`m100.out`, 3 + 3) | 4.94 designs, 1,407 MB, 25.4 s (24.8-25.8) | 2.15 designs, 613 MB, 20.5 s (20.0-20.8) | <= 2.6 designs: pass |
| M-1M (`m1m.out`, B once) | not run (about 14 GB) | `hwm_MB` 5,583 (1.96 designs), pre-fit RSS 3,758 MB, absolute VmHWM 9,341 MB, 226 s | < 8,000 MB: pass |
| 30k-100k ladder, linear extrapolation to 1M | 14,174 MB | 5,820 MB | |
| V-30 (`v30.out`) | 4.23 designs | 4.23 designs | <= A + 0.05: pass (9ab) |
| Q-eq (`q_eq.py`, `q_eq.out`) | | | estimates, SEs and p-values byte-identical: pass |

Medians over three runs, with min and max. The 30k memory includes the 32 MB fill block (about
0.37 designs there), which is why 30k reads higher than 100k and 1M.
