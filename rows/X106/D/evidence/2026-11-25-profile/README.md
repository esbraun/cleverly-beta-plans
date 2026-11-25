# X106 D stage-0 profile, 2026-11-25

Local base: cleverly-tmle `claude/x106-part-d` @ `f733ac21` (fix9/landing `a9cd3fbc` + main
`a5d13ce6`). Cloud container, 4 cores, 15 GiB, thread variables 1, Python 3.13, NumPy 2.5.5 on OpenBLAS.
Commands: `PYTHONPATH=<worktree>/src python profile_dose.py --n N [--bins 10] [--trace] [--skip-preflight]`.

| file | what |
| --- | --- |
| `t-grow-10000.json`, `t-fixed10-100000.json` | traced stage profile (`--trace`) |
| `u-fixed10-100000.json`, `u-fixed10-300000.json` (+ `.err` stage stream) | untraced timing; 300k with the preflight bypassed |
| `u-grow-100000.err` | 100k growing, preflight bypassed: the preflight line (3,408 nodes, 17.8 GiB), then the process was killed for memory inside the density fit (no stage completed); the traced attempt was killed the same way |
| `cprof-fixed10-100000.txt` | cProfile, 100k fixed 10 (the .prof binary is not committed) |
| `census_cells.py`, `census-cells.jsonl` | every registered dose-response cell at the preflight |
| `probe_sparse.py`, `probe-sparse.txt` | D1b dense against CSR LogisticRegression |
| `probe_gemv_tiles.py` | D2c row-tiled gemv identity (0 of 252 differ) |
| `show.py` | prints a record |
