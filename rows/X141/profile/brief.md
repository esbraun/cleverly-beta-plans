# X141 C1 slowdown: laptop A/B profile (local, about 30 minutes)

Status: NOT NEEDED (2026-12-09). The slowdown was found and fixed in the cloud (the hook nested once per replicate; see `../brief-c1-3.md`). Do not run this profile.

Why: queue item 80 (C1 trial at `d1158b62`) runs at about 150 core-seconds per record on the
laptop, single-threaded (all 16 workers at 1 thread, OpenBLAS at 1 thread, no swapping, about
317,000 soft page faults/s). The committed run at `c6f9e51c` took about 8.3 core-s per record on
the same laptop. On Linux the two commits time the same (about 3 core-s per record), so the cause
is Windows-specific. This profile separates code from environment.

## Steps (Windows PowerShell)

1. Stop item 80 (Ctrl+C or stop the process tree). Keep its scratch and checkpoints; it
   relaunches without `--fresh` if the cause turns out to be harmless. Keep item 81 on hold.
2. Make two detached worktrees from the main local checkout:
   ```powershell
   cd C:\Users\erics\Documents\Projects\cleverly-tmle
   git fetch origin claude/x141-c1-run-2
   git worktree add --detach C:\Users\erics\Documents\x141-prof\c1 d1158b62
   git worktree add --detach C:\Users\erics\Documents\x141-prof\base c6f9e51c
   ```
3. Copy `rows/X141/profile/time_one.py` (this folder, plans branch
   `claude/project-thread-axssn5`) to `C:\Users\erics\Documents\x141-prof\time_one.py`.
4. For each of `base` and `c1`, in a fresh shell, with the C1 brief's venv:
   ```powershell
   $PY = "C:\Users\erics\Documents\Projects\cleverly-tmle-beta-x90\.venv\Scripts\python.exe"
   foreach ($v in "OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","NUMEXPR_NUM_THREADS") { Set-Item "env:$v" 1 }
   $W = "C:\Users\erics\Documents\x141-prof\base"   # then repeat with ...\c1
   cd $W; $env:PYTHONPATH = "$W\src;$W"
   & $PY ..\time_one.py a0 0,1,2 ..\$(Split-Path $W -Leaf).prof          > ..\$(Split-Path $W -Leaf)-time.txt 2>&1
   & $PY ..\time_one.py a0 0,1 ..\$(Split-Path $W -Leaf).prof prof       > ..\$(Split-Path $W -Leaf)-prof.txt 2>&1
   ```
   The scenario name `a0` must exist in `tests/studies/adaptive_tmle_trial.py`; if it does not,
   use the first scenario that module lists, the same for both commits.
5. Report to the X141 row thread ("Land X182 findings and owed reruns"): the four text files
   (`base-time.txt`, `c1-time.txt`, `base-prof.txt`, `c1-prof.txt`) pasted or pushed to plans
   branch `claude/x141-c1-profile` under `rows/X141/profile/laptop/`.
6. Cleanup: `git worktree remove --force` both worktrees, delete `C:\Users\erics\Documents\x141-prof`.

Linux reference (4-core container, same package versions): a0 replicates 0-2 take 2.8-3.3 CPU-s
each at `c6f9e51c` and 3.3-3.5 at `d1158b62`.
