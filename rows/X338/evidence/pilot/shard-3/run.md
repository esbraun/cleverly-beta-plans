# X338 pilot: run record, shard 3 of 8

Run only. No code, seed, size or limit was changed. No result was read.

- Commit: cleverly-tmle d41222c49c80eda88193a2cda85c44ad33568738, lean worktree, clean tree.
- Code digest (first line of the log): `7155f57cedc3`. Every block record carries it.
- Command, with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1`:
  `python -W ignore -m tests.studies.msm_cumulative_bound_pilot --output <out> --jobs 4 --shard 3/8`
- One call, no resume. Start 2026-12-31 01:17:19 UTC, end 03:58:10 UTC, `shard complete`, exit 0.
- 850 of 850 blocks. 10.68 CPU-hours (sum of the block records). Peak memory of a worker 0.33 GB.
- Cloud container, Linux, 4 cores, 16 GB. Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
  scikit-learn 1.9.1, pyarrow 26.0.1, joblib 1.6.0 (`uv sync --locked --extra dev`).
- First blocks (C1): 95 to 98 CPU-seconds per block of 50 pairs on average, longest 113 s.
- The thread's worker process was restarted during the run. The run was detached and went on.

## Failed draws: 1

Stream `I8`, replicate 5737, block 5700 to 5750. `AssertionError: Not equal to tolerance rtol=1e-09,
atol=1e-11`, 1 of 4530 elements, at index 3185: actual 0.010376409095391656, desired
0.010376407838533436. It was not retried.

## Archives

The `.tar` files here hold the 1,700 block files. Unpack all into `<all>/blocks`. The pushed
copies were unpacked and match the run's own files byte for byte.
