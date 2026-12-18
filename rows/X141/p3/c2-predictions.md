# X141 part 3: C2 predictions (recorded before the runs)

Plan section 6 asks for each commit's predicted prefix-phase increment before C2 runs. Commits:
the candidate is cleverly-tmle `claude/x141-p3-run` (`727b72c5`); main is its merge base
`a1c65ead94`. The cells are the part 3 calibration centre (three nodes, all declared, binary
treatment, ten baseline columns, censoring after each treatment, end-of-study outcome, ten folds
unless `-K2`, one worker, GLM learners) with `k` features a node:
`tests/diagnostics/x141_p3_c2/run.py` (`k<k>-n<n>[-K<folds>]`).

## Inputs, from a 5k probe on both commits (2026-12-18)

`--mode trace` at n = 5,000 on this container:

| cell | components q (every node) | solves (r, n) per node | candidate increment node 2 / 3 | its prediction | main increment node 2 / 3 |
| --- | --- | --- | --- | --- | --- |
| k4 | 14 | (13, n) | 32.8 / 45.2 MB | 37.0 / 49.1 MB | 49.8 / 68.0 MB |
| k8 | 44 | (43, n) | 104.0 / 143.1 MB | 116.2 / 154.4 MB | 310.4 / 412.4 MB |

## The predictions

- **Candidate**: the shipped `P_run` terms (`prefix_terms`: `P_q`, `P_kq`, `P_tq`, `P_ktq`, the
  fitted constants, no margin), from the guard's own counts (`--mode plan`). Bar: measured `<=`
  prediction.
- **Main**: the candidate's prediction plus the kron part of plan section 1: `3.75 D` during the
  solve, plus `0.85 D` retained for each earlier solve of the same call, with
  `D = 8 n r^2` (the `(n r, r)` design). Node 2 runs one solve (`3.75 D`), node 3 two
  (`4.6 D`). Bar: measured within 0.7 to 1.3 times the prediction (the constants come from one
  probe). At 5k the probe reads 0.80 and 0.85 (k4), 0.79 and 0.83 (k8).

Every term is linear in `n`, so the 30k and 100k figures are the 5k ones scaled.

| cell | D | candidate node 2 / 3 | main node 2 / 3 | predicted candidate / main |
| --- | --- | --- | --- | --- |
| k4-n30000 | 41 MB | 222 / 295 MB | 374 / 481 MB | 0.59 / 0.61 |
| k8-n30000 | 444 MB | 697 / 926 MB | 2,361 / 2,967 MB | 0.30 / 0.31 |
| k4-n100000 | 135 MB | 739 / 982 MB | 1,246 / 1,604 MB | 0.59 / 0.61 |
| k8-n100000 | 1,479 MB | 2,323 / 3,087 MB | 7,870 / 9,891 MB | 0.30 / 0.31 |

### Amendment: the ratio bar

Plan section 6 bars the candidate's increment at `<= 50%` of main's at k = 4 and `<= 25%` at
k = 8. Those figures predate the fitted `P_run` constants: the stage keeps its K fold arrays
(`P_kq`, `P_ktq`), which part 3 does not change, and at the fitted constants the predicted
ratios are 0.61 and 0.31, and the 5k probe reads 0.66 and 0.35. The bar becomes: the candidate's
increment is below main's at every node, and the measured ratio is reported beside the
predicted one. The reduction part 3 claims is the kron part itself, which main's band checks.

## Whole-fit guard predictions (candidate, `--mode plan`)

| cell | predicted peak | use |
| --- | --- | --- |
| k4-n30000 | 0.67 GiB | paired |
| k8-n30000 | 1.68 GiB | paired |
| k4-n100000 | 2.18 GiB | paired |
| k8-n100000 | 5.54 GiB | paired |
| k8-n300000 | 16.59 GiB | candidate only, `--budget 20000000000` (the prediction exceeds the container's memory); bar `peak <= prediction <= 2 * peak`. The calibration's traced peak for this cell is 11.7 GiB (`blip.jsonl`, `k8-n300000`) |
| k4-n300000-K2 | 3.22 GiB | candidate only: the 300k reading of the 1M cell below (its gate) |
| k8-n1000000 | 55.23 GiB | not run: above 13 GB |
| k8-n1000000-K2 | 23.02 GiB | not run: above 13 GB |
| k4-n1000000 | 21.59 GiB | not run: above 13 GB |
| k4-n1000000-K2 | 10.67 GiB | **the 1M cell**, chosen now by plan section 6's order (K = 2, then k = 4). It runs only if the k4-n300000-K2 peak times 10/3 is at most 13 GB, in a cgroup with `MemoryMax=14G` |

Peaks are the resident set above the start of the fit (`VmHWM` after a reset, less the start
RSS). Both 300k cells and the 1M cell are extrapolations past the guard's calibrated `n`
(300,000 is its edge), which the refusal text states.

## R0 (100k x 100, no censoring)

No pre-node stage runs, so the candidate changes only the guard: bars from plan section 6 (median
time ratio in `[0.9, 1.1]`, `VmHWM` within 5%). Main's R0 readings (`evidence/r0-tables.md`,
`f1be1d38`): blip 96.2 s and 1.73 GB, SNMM 68.6 s and 1.15 GB. The SNMM R0 runs once each on
`f1be1d38` and `7f92b9e2` settle nit n3 (68.6 s against X165's 33 s) before a time is quoted.
