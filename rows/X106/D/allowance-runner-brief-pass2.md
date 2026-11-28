# Runner brief: X106 D allowance, second pass (pass2)

Run only. Do not change code, cells, thresholds or harness; do not rerun a finished cell to change
a result.

- Plans repo `esbraun/cleverly-beta-plans`, branch `claude/project-thread-8ggjk5`, at or after
  commit 930e9d87 (it adds `cells-pass2.json`). Harness:
  `rows/X106/D/evidence/2026-11-28-allowance/` (read `run.py`'s docstring).
- Cells: the 10 RSS cells of `cells-pass2.json` (repeat samples of b5, b6, c1, c2 and two new
  b7 samples), about 3,400 cost units, roughly 4 to 6 CPU-hours; the longest (two n 10,000 cells)
  take about 1.5 h each.
- Code: `git clone https://github.com/esbraun/cleverly-tmle /work/main && git -C /work/main checkout 454e38a1701352d9830cf7f7c2a5d602951d307c`,
  then `pip install -e "/work/main[all]" psutil`. Run every command with `PYTHONPATH=/work/main/src`.
- Start: `cd <harness> && mkdir -p out && for i in 1 2 3 4; do PYTHONPATH=/work/main/src python run.py pass2 > out/driver-pass2-$i.log 2>&1 & done`.
  (`run.py pass2` touches only the pass2 cells; other runners' files in `out/` are left alone.)
- Keep the session active for the whole run: foreground `sleep 240; ls out/*-r[23].json out/b7-*.json 2>/dev/null | wc -l; tail -n 3 out/driver-pass2-*.log`
  loops, never ending the turn mid-run (cloud machines restart idle sessions and kill background jobs).
- After any restart: `python run.py --reset`, then start the four drivers again. Finished cells
  (`out/<id>.json`) are skipped.
- A cell in `out/failed/` is retried once by restarting the drivers; if it fails twice, stop and report it.
- Do not open, read or quote `out/h*` files (a sealed set another runner writes).
- Checkpoints: every hour, `git pull --no-rebase`, then commit only the pass2 files
  (`out/b5-*-r[23].*`, `out/b6-*-r[23].*`, `out/c1-*-r[23].*`, `out/c2-*-r[23].*`, `out/b7-*`, `out/driver-pass2-*.log`, new files in `out/failed/`)
  and push to the same branch.
- Done when all 10 cells have `out/<id>.json`: commit, push, and message the thread
  "Finish X106 D memory allowance" with the commit hash and each cell's `rise`.
