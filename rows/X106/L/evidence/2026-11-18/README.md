# X106 part L acceptance evidence, 2026-11-18

Arms: baseline `5d34744c` (main), candidate `8934df03` (cleverly-tmle branch
`claude/project-thread-bqc5rh`), as detached worktrees; isolation by `PYTHONPATH=<arm>/src`.
Cloud box: 4 cores, 16 GB; `OMP_NUM_THREADS=1`.

- `stage.py`: one measurement per fresh process (fixture, workload W, modes `timed`, `trace`,
  `evict`); records `cleverly.__file__`, HEAD and the `_cached` code-object sentinel.
- `run.py`: the driver (cells `sentinels`, `m1`-`m6`, `m5-floor`), alternating pairs with a
  recorded order seed per pair, parent-side tree RSS polling every 20 ms, 12 GiB guard,
  600 s / 300 s budgets. Every attempt is in `results.jsonl`; `accept.log` is its console.
- `analyze.py`: verdicts into `verdicts.json`.
- `stage0_scale.py` / `stage0_scale.jsonl`: stage 0 at scale (counted bytes per entry).

Reproduce: `python run.py <venv python> <base worktree> <cand worktree> sentinels m1 m2 m5 m3 m4 m6`,
then `m5-floor`, then `python analyze.py`.
