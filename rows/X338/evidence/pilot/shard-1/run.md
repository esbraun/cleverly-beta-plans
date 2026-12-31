# X338 pilot, shard 1 of 8: run record

Run only: no code, seed, size or limit changed, no result table or row opened, no `--collect`.

- Commit: cleverly-tmle `d41222c49c80eda88193a2cda85c44ad33568738`, lean checkout, clean tree.
- Code digest printed: `7155f57cedc3`. The other shards must print the same.
- Environment: `uv sync --locked --extra dev` (uv 0.11.32). Python 3.13.14, numpy 2.5.4, scipy 1.18.1,
  pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1. Linux 6.18, 4 cores, 15 GB.

## Command

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python -W ignore -m tests.studies.msm_cumulative_bound_pilot --output <out> --jobs 4 --shard 1/8 >> <out>.log 2>&1
```

## Run

- 2026-12-31 01:11:19 to 03:09:32 UTC, one call, exit 0, `shard complete`. No limit was reached.
- 850 of 850 blocks, 0 failed draws.
- CPU-hours 7.76 (sum over the block records). Peak memory of a worker 0.33 GB.
- A block: 6 to 111 CPU-seconds, median 20. The first 20 blocks had a median of 64 CPU-seconds and 84 s wall.

## Archives

`blocks-01.tar` to `blocks-04.tar` hold the 850 `<block>.parquet` and `<block>.json` pairs, each once. Unpack all of
them into one `<out>/blocks`.
