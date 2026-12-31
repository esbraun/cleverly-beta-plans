# X338 pilot, shard 7 of 8: run record

Run only. No code, seed, size or limit was changed, no draw was refitted, and no result was read.

- Commit: cleverly-tmle d41222c49c80eda88193a2cda85c44ad33568738, lean checkout, clean tree, `uv sync --locked --extra dev`.
- Code digest: 7155f57cedc3.
- Command, with one BLAS thread per process: `python -W ignore -m tests.studies.msm_cumulative_bound_pilot --output <out> --jobs 4 --shard 7/8`
- Start 2026-12-31T03:33:49Z, end 2026-12-31T05:46:00Z, one call, return code 0, `shard complete`.
- 850 of 850 blocks, 0 failed draws, 8.79 CPU-hours, peak 0.33 GB per worker.
- Linux, 4 cores, 15 GB.
- Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1.
- Blocks: the 4 archives here hold 1700 files (850 `.parquet` and `.json` pairs). Unpack them all into `<all>/blocks`.
