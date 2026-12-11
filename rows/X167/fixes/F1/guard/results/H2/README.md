# X167-F1 job H2 (heldout-2)

Machine: 4 cores (`nproc --all` 4), Intel Xeon @ 2.10GHz, 15 GiB RAM, cloud container, torch 2.15.0+cpu.
Commits: cleverly-tmle 99b2c364 (claude/x167-f1); plans 6b6862370.
Started 2026-12-10 22:59Z. An environment restart at 23:49Z killed the second cell; `run.py` was relaunched (skipped the finished cell, reran the second from scratch), finished 01:29Z. The run log shows both launches.

| cell | status | peak_rss (bytes) | wall (s) |
| --- | --- | --- | --- |
| held-R0-default-j4-rss (n=100,000, default network, 4 jobs) | completed | 3,940,544,512 | 2535 |
| held-R0-default-rss (n=100,000, default network, 1 job) | completed | 1,650,290,688 | 5431 |

Guard records: `held-cells.jsonl` (collect.py ran with prefix `held-`). Peak in the run.py summary: 3.67 GB (j4), 1.54 GB (j1).
