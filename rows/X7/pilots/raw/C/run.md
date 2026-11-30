# X7 pilot, runner C

- cleverly-tmle commit: 385d0baf0becf9ac5328af8b65ab543ea260b9ca (branch claude/project-thread-w0dhq8), `git status -s` empty
- Python 3.13.14, scikit-learn 1.9.1, NumPy 2.5.4
- `nproc --all` = 4
- Design tests before the run: 28 passed, 7 skipped; 22 passed, 6 skipped
- Stage: S1 shift draws 1000 to 1499, `--jobs 4`. Started 2026-11-29T23:21:19Z, finished 2026-11-30T00:19:53Z: wall about 58.6 min. CPU time was not measured; about 3.9 CPU-h if the four workers were saturated (4 x wall).
- Draw rate checks: 76 after 12 min, 162 after 22 min, 288 after 37 min, 417 after 52 min.
- Restarts: none. Nothing reused.
- Lines: pilot_shift_1000_1499.jsonl 500 (`--count` prints 500). run.log is empty.
- Failed arms (`grep -c '"failed": true'`): 0
- Tracebacks: none
