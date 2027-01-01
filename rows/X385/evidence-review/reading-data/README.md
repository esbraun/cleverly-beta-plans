# Draws for the independent reading of the second and third runs

Temporary data on a branch. Not for main.

- `learned-rule-*.sqlite.xz`: the finished screens of the third run (8,000 and 11,200 draws). Unpack with `xz -dk` or Python's `lzma` module. They are the input of `off.py`, `gates.py`, `screen_rate.py` and `fold_extend.py` in `../third-run/`.
- `floor_lib.parquet`, `floor_bld.parquet`: the full floor fits on BASE and on the branch, written by `../second-run/floor_full.py` and read by `floor_read.py`. That script has a fixed path, so change it to these files.
- `second-run/`: the shards, the assessment and the queue of the second run.
