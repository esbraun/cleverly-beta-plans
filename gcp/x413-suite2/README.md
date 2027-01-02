# X413 fast suite on the join, 2027-01-02

- cleverly-tmle `35cd5d74f6738d6162fedbe45761313dc4147e55`, full checkout, Python 3.13, locked `dev` and `docs` extras (`packages.txt`).
- `CLEVERLY_TEST_SHARD=i/8 python -m pytest -q -v -rf -n 8 --dist loadgroup`, i = 1 to 8, two parts on each of four Spot c3d-standard-8. No slow notebook cells, no study run. No part ran short of memory and no worker was lost.
- 104,492 tests: 101,083 passed, 3,300 skipped, 10 failed as expected by their marks, 99 failed. 27 failures in 9 files are outside the twelve modules the brief expected; 72 are inside.
- `failures.md` lists every failure, those outside the twelve first. "Not run" means the failure was not rerun alone: the owner explained parts 1 to 4, and of parts 5 to 8 only kinds not seen before were rerun.
- The eight tests rerun alone all fail on `35cd5d74` and pass on main `b325bfca559e06fb0c0ce079793ad0a9c9b8022a`. Logs are in `alone/`: `-c` is the branch, `-n` is main.
- Names of machines, users and folders are replaced in the logs.
