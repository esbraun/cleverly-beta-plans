# X7 pilot runner D

- cleverly-tmle commit: 385d0baf0becf9ac5328af8b65ab543ea260b9ca (branch claude/project-thread-w0dhq8), `git status -s` empty before and after
- Python 3.13.14, scikit-learn 1.9.1, NumPy 2.5.4
- `nproc --all` = 4, all five thread variables 1
- Design tests: 28 passed, 7 skipped (two-phase); 22 passed, 6 skipped (case-control)
- Stage: S1 shift, draws 1500 to 1999, `--jobs 4`. Wall 2026-11-29 23:22Z to 2026-11-30 00:18Z, about 57 min. CPU time not measured separately (4 busy cores, so at most about 3.8 CPU-h).
- Checkpoint at 15 min: 122 draws (brief expects about 123), on pace.
- Restarts: none. Nothing reused.
- Lines: pilot_shift_1500_1999.jsonl 500 lines, replicates 1500..1999 each once. run.log empty.
- Failed arms: 0 (3,500 arm records, all `"failed": false`).
- Tracebacks: none.
