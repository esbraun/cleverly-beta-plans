# X338 build probes: run record (no verdict)

## Code
- Library: cleverly-tmle `4b3b7f7f99160285b31cf44482f944f783b41894` (branch `codex/x338`), lean worktree, unchanged.
- Script: `rows/X338/evidence/build/build_probes.py` at plans `d0e6adcc5ef7eccf275243bfb464f07c55982c2e`.
- Source digest (the script's folder name): `6fd44921d4e400340ece1ac6c622ea5b0b287b91dbcc3c7943e0f5d45a767e35`.
- SHA-256: `build_probes.py` a0c1a2bb5b6040847fc3bcba5babc71dea53bb8a5cfb546270647aa84457d017;
  `tests/studies/msm_cumulative_bound.py` c38c6fa68660ea05d976bf168fa652b444c9fef83c622833358513649bc6f289;
  `tests/studies/_msm_cumulative_bound_law.py` c3b4c65123527ca13512b61b36eb82a5f1deebaa3b4b498350e3a75a33716fe0.

## Commands
From the library root, `PYTHONPATH="$PWD/src:$PWD"`, `PYTHONDONTWRITEBYTECODE=1`, as written in `drive.sh`:
- `python build_probes.py <out> --key KEY --start A --stop B` for A-B = 0-500, 500-1000, 1000-1500, 1500-2000, in four processes;
- then `--start 0 --stop 2000` once, which reads the saved draws and writes the summary.
Keys ran one at a time in the order C4, C2, C3, C9, E2. All share one output folder (one file per draw).

## Times and cost
- Start 2026-12-30T20:36:43Z, end 2026-12-30T21:42:08Z (`drive.log` has each process).
- CPU-hours, summed over the draws' `cpu` field: C4 0.397, C2 1.224, C3 1.319, C9 0.243, E2 0.986; total 4.169.
  This leaves out process start-up.
- Peak resident memory of one process: 457 MB (C3); C4 425, C2 455, C9 414, E2 435 MB.

## Pairs
2,000 done and 0 failed for each of C4, C2, C3, C9 and E2.

## Environment
Linux 6.18.44 x86_64, 4 cores of Intel Xeon @ 2.10GHz, Python 3.13.18. numpy 2.6.0, scipy 1.18.1,
scikit-learn 1.10.0, narwhals 2.31.0, joblib 1.6.0, pandas 3.1.2, pyarrow 27.0.0, threadpoolctl 3.8.0,
cloudpickle 3.1.3. A virtual environment with the library's `dev` extra (importing the study needs
pyarrow), and the library itself uninstalled so that `src` on the path is what runs.

## Check against probes.txt
Before the run, C4 draws 0 and 1 were run into a separate folder and compared with `probes.txt`
(`compare-two-draws.py`). 37 fields differed: `peak_bytes`, `cpu_hours_2000`, and floating-point values
in the last digits (relative differences of order 1e-13 or smaller). Counts and verdict fields were equal.

## Files
`KEY-summary.json` is the script's `summary.json`. `KEY-draws.tar.gz` holds the 2,000 draw files of the key.
