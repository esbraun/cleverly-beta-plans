# X7 pilot, runner B

- cleverly-tmle commit: `385d0baf0becf9ac5328af8b65ab543ea260b9ca` (branch `claude/project-thread-w0dhq8`, detached, `git status -s` empty before and after)
- Python 3.13.14, scikit-learn 1.9.1, NumPy 2.5.4
- `nproc --all` = 4; all five thread variables = 1; `--jobs 4`
- Design tests before the run: `test_two_phase_tmle_design.py` 28 passed, 7 skipped; `test_case_control_known_prevalence_design.py` 22 passed, 6 skipped
- Command: `python -m tests.studies.two_phase_tmle_pilot --raw $HOME/x7-pilot-B --family shift --jobs 4 --first 500 --last 999`
- Stage S1 shift, draws 500 to 999: started 2026-11-29T23:21:34Z, last line written 2026-11-30T00:31Z, wall about 70 min. CPU time was not measured; 4 cores busy for 70 min implies about 4.7 CPU-h upper bound (budget 6 CPU-h, 3 h wall).
- Progress counts at about 6, 11, 16, 22, 28, 33, 39, 44, 50, 56, 61, 67, 73 min: 29, 64, 101, 136, 172, 207, 240, 276, 313, 350, 386, 420, 455, 493 draws, then 500. First checkpoint at ~16 min was 101 draws, above the 80 floor.
- Restarts: none. Nothing reused.
- Lines: `pilot_shift_500_999.jsonl` 500 lines, `replicate` values 500 to 999, each once.
- Failed arms (`"failed": true`, checked by parsing every reading): 0
- Tracebacks: none. `run.log` is empty (0 bytes).
