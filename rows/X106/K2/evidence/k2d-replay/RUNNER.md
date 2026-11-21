# Runner brief: X106 K2d replay

Run-only. Do not edit code or harness files. Owner: the "Speed up C-TMLE candidate search" thread.
Plan: `rows/X106/K2/K2d-plan.md` rev 3.1, "Mode and replay rule".

The replay fits 22,022 study keys twice: once on main `4fca3008` (the old built-in L1 solver,
arm `baseline`) and once on the K2d head (the new solver, arm `candidate`, which also re-solves
every path call with the old solver in the same call). Pilot cost: about 2.9 CPU-seconds per key
on the baseline and 4.4 on the candidate, so about 18 and 27 CPU-hours.

## Setup

1. cleverly-tmle, two worktrees from one clone:
   - `BASE`: commit `4fca30081730768e8b57c762ffcc7c8656ba1f96` (`git worktree add $BASE 4fca3008`).
   - `CAND`: branch `claude/project-thread-dowgzn` at `2455a6ab6` or later, provided
     `src/cleverly/learners/` and `src/cleverly/estimators/ctmle.py` are unchanged since
     `11d1de649` (the judge refuses a run whose candidate solver blobs differ from the
     tolerances').
2. One environment for both: in the clone, `uv sync --locked --extra all --extra dev`. Use its
   python for both arms; `PYTHONPATH` picks the arm's source.
3. cleverly-beta-plans at branch `claude/project-thread-dowgzn`, the commit that holds this file,
   for `rows/X106/K2/evidence/k2d-replay/` (`H` below).
4. `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
   NUMEXPR_NUM_THREADS=1`.
5. `OUT=<scratch>/k2d-replay-out; mkdir -p $OUT; cp $H/pilot/{replay-keys.json,tolerances.json} $OUT/`

## Runs (each resumes from its .jsonl if restarted)

```bash
PY=<clone>/.venv/bin/python
J=$(nproc --all)
# Self-test first: must print "judge controls: ok, 33 cases", "blob guard: ok", "tolerance controls: ok".
$PY $H/selftest.py judge
# Baseline arm, from the BASE worktree.
(cd $BASE && PYTHONPATH=$BASE/src:$BASE $PY $H/replay.py replay --arm baseline --out $OUT --jobs $J)
# Candidate arm, from the CAND worktree; --reference is the BASE worktree.
(cd $CAND && PYTHONPATH=$CAND/src:$CAND $PY $H/replay.py replay --arm candidate --reference $BASE --out $OUT --jobs $J)
$PY $H/judge.py replay $OUT
```

Check the first lines of each `replay-<arm>-environment.json`: `cleverly` must lie under that
arm's worktree. Foreground polling, with no sleep longer than a few minutes between checks. A
key whose fit fails records its error in its line and the run continues; report the count of
lines with a non-null `error` on each arm.

## Deliver

Gzip both jsonl files (`replay-baseline.jsonl.gz`, `replay-candidate.jsonl.gz`) and commit them
with `replay-baseline-environment.json`, `replay-candidate-environment.json` and
`replay-verdict.json` under `rows/X106/K2/evidence/k2d-replay/run/` on a new plans branch
`claude/x106-k2d-replay-run`, push it, and report: the branch and commit, the two HEADs used,
`nproc --all`, wall time per arm, the error counts and the `replay-verdict.json` header
(`keys`, `outcomes`, `regenerate`). Do not open a PR.
