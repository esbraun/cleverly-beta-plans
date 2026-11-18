# X106 B evidence, 2026-11-14

Cloud machine (4 cores, 15.7 GiB, see `environment.json`); baseline `1e6b8c8d` in worktree
`/home/user/x106b-base`, candidate `755a13e6` in `/home/user/x106b-cand`, one venv with
`PYTHONPATH=<arm>/src` per run. Each record carries `cleverly_file`, `head` and the
`sentinel_block_bytes` sentinel (False baseline, True candidate); `run_one.py` exits 3 if the
import path is outside the arm worktree (no run did).

- `run_one.py` one run (stage markers, VmHWM after `clear_refs`, ru_maxrss, polled RSS, CSV of
  the curve and `control_values` in `float.hex`);
- `driver.py` phases `pilot`, `count`, `accept`, `singles` (order and counts as the plan);
- `analyze.py` the acceptance summary, output in `summary.txt`;
- `raw/` every record (`records.jsonl`), log, CSV and exit code (`exits.txt`, 64 runs, all 0);
- `probe-raw/` two harness smoke pairs run before the protocol, while a pytest job shared the
  cores; kept for completeness, not used.
