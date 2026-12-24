# Runner brief: X137 equivalence replicates

Run only. Change no code, seed, count or tolerance, and rerun nothing to change a result.

**Purpose.** X137 changes how `GLM` and the hazard walk compute, not what they compute. This run
finds every registered study that reaches the changed code and checks, on ten replicates of each,
that the estimates agree within rounding ([plan-remaining.md](plan-remaining.md), sections 4 and 6).

**Code.** cleverly-tmle, two worktrees of one clone, both with the study files:

- `base`: `eccc61e2`
- `cand`: `05080b46` (branch `claude/project-thread-yxkfho`)

**Setup.** `uv sync --locked --extra dev` in one worktree and use its Python for both. The script
sets `PYTHONPATH` and one BLAS thread itself. Script: `rows/X137/eq/eq.py` on plans branch
`claude/project-thread-yxkfho`. Use at most four processes at once (`JOBS=4`).

**Steps.** `P` is the Python above, `E` the script.

1. `P E count cand OUT/count`: one replicate of both phases of all 233 studies, with counters.
   Rerun it with `LIMIT=7200` for the phases it reports as TIMEOUT. A phase that still does not end is
   listed in the report with its study, not dropped in silence.
2. `P E plan OUT/count OUT/plan.json`.
3. `P E run base OUT/base OUT/plan.json 10`, then the same with `cand OUT/cand`. Use `LIMIT=14400`. If one phase needs more, report it and go on.
4. `P E compare OUT/base OUT/cand OUT/compare.json`.

**Expected.** Every phase `agrees`, and `hazard-multinode--primary` is `bitwise`. A `DIFFERS` is a
finding to report, with the study, the phase, the columns and the sizes. Do not explain it away
and do not rerun it. `FAILED` on both commits with one message is reported as such.

**Files to commit** on your own plans branch, under `rows/X137/eq/`: `count/*.json`, `plan.json`,
`compare.json`, `base/*.json` and `cand/*.json` (the run records), any `*.failed.txt`, and
`report.md` (counts by phase, the disagreements, the timeouts, the wall time, the machine). Leave the
`*.csv.gz` rows out unless a phase differs; then commit that phase's rows from both sides. Push at
least hourly and never end a turn while a step runs without a scheduled check.

**Report to** the X137 thread "Build faster wide longitudinal fits [X137]".
