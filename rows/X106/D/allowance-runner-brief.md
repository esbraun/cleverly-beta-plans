# Runner brief: X106 D allowance runs (two runners)

Run only. Do not change code, cells, thresholds or harness; do not rerun a finished cell to change
a result.

- Plans repo `esbraun/cleverly-beta-plans`, branch `claude/project-thread-8ggjk5`, commit named in
  the request. Harness: `rows/X106/D/evidence/2026-11-28-allowance/` (read `run.py`'s docstring).
- Code: `git clone https://github.com/esbraun/cleverly-tmle /work/main && git -C /work/main checkout <commit named in the request>`,
  then `pip install -e "/work/main[all]" psutil`. Run every command with `PYTHONPATH=/work/main/src`.
- Runner A: `cd <harness> && for i in 1 2 3 4; do PYTHONPATH=/work/main/src python run.py base check > out/driver-$i.log 2>&1 & done`.
  Runner B: the same with `run.py final`.
- Keep the session active for the whole run: foreground `sleep 240; ls out/*.json | wc -l; tail -n 3 out/driver-*.log`
  loops, never ending the turn mid-run (cloud machines restart idle sessions and kill background jobs).
- After any restart: `python run.py --reset`, then start the four drivers again. Finished cells
  (`out/<id>.json`) are skipped.
- A cell in `out/failed/` is retried once by restarting drivers; if it fails twice, stop and report it.
- Checkpoints: every hour, commit `out/*.json`, `out/*.log`, `out/failed/` to the branch and push
  (`git pull --no-rebase` first; runners A and B write different files).
- Runner B (final): report only "N of 10 done" and failures. Do not read or quote any number from
  `out/h*.json`; the row thread reads them after it commits the constants.
- Done when every cell of your sets has `out/<id>.json`: commit, push, and message the row thread
  "Finish X106 D memory allowance" with the commit hash (runner A may include the per-cell
  `peak`/`rise`).
- Expected: runner A about 25 CPU-h (6 to 8 h on four cores), runner B 30 to 38 CPU-h (12 to 16 h,
  bound by h1 traced).
