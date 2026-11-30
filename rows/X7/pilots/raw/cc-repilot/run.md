# X7 case-cohort re-pilot at the 200-step tilt cap

- cleverly-tmle commit: 0bbdd1826bb0eb8175b8ce438acedeef6292d5a9 (MAX_TILT_STEPS = 200; design tests 39 passed)
- Python 3.13.14, scikit-learn 1.9.1, NumPy 2.5.4
- `nproc --all`: 4, `--jobs 4`
- Command: `python -m tests.studies.two_phase_tmle_pilot --raw $P --family case_cohort --jobs 4 --first 0 --last 1999`
- Wall time: 279 s (about 4.7 min) from launch to count check. CPU time was not measured separately; at 4 jobs it is at most about 18.6 CPU-min.
- Restarts: none. One launch, no resume.
- Lines: 2000 (`--count` printed 2000)
- Failed arms (`grep -c '"failed": true'`): 0
- Tracebacks: none. run.log is empty. cleverly-tmle `git status -s` stayed empty.
