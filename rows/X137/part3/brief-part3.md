# X137 part 3 (X165-F11): equivalence and memory ladder runner brief

Row thread: "Finish X137 part 2a" (report there). Three run-only runners, Sonnet 5.5 medium, one
cloud session each (4 cores, 15 GB). Runners 1 and 2 run ladder lanes; runner 3 runs the
equivalence checks. Not a fix study's validation run; no study artifacts change. Plan:
`rows/X137/plan-part3.md` "Evidence".

## Commits

- cleverly-tmle base: `c68e26fb` (main at part 3's branch point).
- cleverly-tmle candidate: `e2f2e78c` (branch `claude/x137-part3`).
- cleverly-beta-plans: branch `claude/x137-part3` at the commit that adds this brief (drivers
  `rows/X137/part3/study/{equivalence,route_eq,ladder,traced}.py`, X165 routes
  `rows/X165/probes/x165_routes.py`, harness `external-review/library-audit-2026-12-06`).
- Results branch (plans): `claude/x137-part3-results`; checkpoint pushes go to the same branch.

## Setup (every runner)

```bash
cd /home/user/cleverly-beta-plans && git fetch origin claude/x137-part3 && \
  git checkout claude/x137-part3 && git pull --ff-only
cd /home/user/cleverly-tmle && git fetch origin main claude/x137-part3
git worktree add /tmp/x137p3-base c68e26fb
git worktree add /tmp/x137p3-cand e2f2e78c
uv sync --extra dev   # only if /home/user/cleverly-tmle/.venv is missing
/home/user/cleverly-tmle/.venv/bin/python -c "import sklearn; print(sklearn.__version__)"
# if it prints 1.10 or later: uv pip install --python /home/user/cleverly-tmle/.venv/bin/python 'scikit-learn<1.10'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all   # expect 4
```

## Runner 1: ladder lane `blip`

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part3/study/ladder.py blip \
  blip-n10k blip-n30k blip-n100k blip-p20 blipc-n10k blipc-n30k blipc-n100k blipc-p20 \
  blip-n300k blip-p300 blipc-n300k blipc-p300 \
  > /tmp/x137p3-ladder-blip.stdout.log 2>&1 &
```

Done when `/tmp/x137p3-ladder/blip.log` ends with `LANEDONE` (12 cells). Expect roughly 8 to 12
hours, the 300k and p 300 cells last.

## Runner 2: ladder lane `other`

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part3/study/ladder.py other \
  snmm-n10k snmm-n30k snmm-n100k snmm-p20 learned-n10k learned-n30k learned-n100k learned-p20 \
  separable-n10k separable-n30k separable-n100k separable-p20 \
  snmm-n300k snmm-p300 learned-n300k learned-p300 separable-n300k separable-p300 \
  > /tmp/x137p3-ladder-other.stdout.log 2>&1 &
```

Done when `/tmp/x137p3-ladder/other.log` ends with `LANEDONE` (18 cells). Expect roughly 8 to
14 hours.

A harness cell that ends `memory_guarded` (the library's own guard refused) or `memory_budget`
(the harness stopped it at 13 GB) is a result, not a failure: record it and go on.

## Runner 3: equivalence

Three steps, each base then candidate, each from its own worktree. Run each loop under
`nohup bash -c '...' &` so it survives; every step skips finished output, so a relaunch resumes.

1. Study slices, one BLAS thread:

```bash
for arm in base cand; do
  cd /tmp/x137p3-$arm && PYTHONPATH=/tmp/x137p3-$arm/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/equivalence.py run \
    --out /tmp/x137p3-eq/$arm --jobs $(nproc --all) > /tmp/x137p3-eq-$arm.stdout.log 2>&1
done
/home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part3/study/equivalence.py compare \
  /tmp/x137p3-eq/base /tmp/x137p3-eq/cand > /tmp/x137p3-eq/compare.json
```

2. Route fits, one BLAS thread (the exports from Setup in force):

```bash
for arm in base cand; do
  cd /tmp/x137p3-$arm && PYTHONPATH=/tmp/x137p3-$arm/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/route_eq.py run \
    /tmp/x137p3-eq/route-t1-$arm.json > /tmp/x137p3-route-t1-$arm.stdout.log 2>&1
done
```

3. Route fits at 4 BLAS threads: the same loop with `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
   MKL_NUM_THREADS=4` set in the loop and output names `route-t4-$arm.json`.

Then:

```bash
for t in t1 t4; do
  /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/route_eq.py compare \
    /tmp/x137p3-eq/route-$t-base.json /tmp/x137p3-eq/route-$t-cand.json \
    > /tmp/x137p3-eq/route-$t-compare.json
done
```

A step is done when its stdout log ends with the last study's `done`/`FAILED` line (step 1) or
`ROUTEDONE` (steps 2 and 3). Expect roughly 6 to 10 hours in all.

## Keepalive and relaunch

- Cloud machines restart when a session sits idle, killing background jobs. Keep the session
  active for the whole run: foreground sleep-and-check polling every few minutes (an `until`
  loop under a 10-minute tool timeout), never end the turn mid-run. Each check prints one line:
  process alive, cells done (count `record.json` under both sides / 2) or studies/cases done,
  last log line.
- After a restart: redo Setup (worktrees may be gone), restore checkpoints from the results
  branch into `/tmp/x137p3-ladder/` and `/tmp/x137p3-eq/` (copy the committed files back to the
  same paths), then relaunch the same command. Finished cells, studies and cases are skipped. A
  ladder cell that was mid-run restarts from scratch: delete its partial folder on both sides
  first if it has a `spec.json` but no `record.json`.

## Checkpoint pushes and results

From a second plans worktree (`git worktree add /tmp/x137p3-results -b claude/x137-part3-results
origin/main`, or check out the branch if it exists, pulling first since three runners push
there), copy after each finished cell or step, at least hourly:

- runners 1 and 2: `/tmp/x137p3-ladder/{base,cand}/<cell>/` (`spec.json`, `record.json`,
  `traced.json` or `traced.err`; not `learner-log/` or `worker.log`) to
  `rows/X137/part3/ladder/{base,cand}/<cell>/`, and the lane log to
  `rows/X137/part3/ladder/<lane>.log`;
- runner 3: `/tmp/x137p3-eq/{base,cand}/*.csv.gz` and `*.failed.txt` to
  `rows/X137/part3/eq/{base,cand}/` (`git add -f`, the plans `.gitignore` excludes `*.gz`),
  `compare.json` and every `route-*.json` to `rows/X137/part3/eq/`.

Commit, `git push -u origin claude/x137-part3-results` (on a rejected push: `git pull --rebase`
and push again; the runners write disjoint folders), and post the commit to the row thread only in
the final report. If the push fails server-side ("commit_refs"), push the files through the REST
git data API. Do not open a PR; the row thread folds the results into its own plans PR.

Report to the row thread once, when your lane or steps are done (or on a failure you cannot
resume): commit of the last push, cells done with each record's `status`, any `traced.err` or
`.failed.txt`, and for runner 3 the `bitwise` and `regenerate` fields of `compare.json` per study
and the `bitwise` field of both route compares per case. Do not interpret, rerun to change a
result, or edit code, drivers, cells or seeds.

## How the row thread reads it (not the runners' job)

- Equivalence: every study slice `bitwise` with no flips; every route case `bitwise` at one and
  at four threads. Any difference is a defect in part 3, fixed before the PR.
- Ladder (candidate, RSS): R0 (`*-n100k`) under 3 GB; every rung's peak above data under 8
  designs; the 1M x 100 extrapolation (linear fit of peak above data over the n rungs) under its
  line: 8 GB + one widest history design for SNMM, learned and separable (Eric 12-09 19:18Z), 8 GB
  + 2 designs + retained records for blip (Eric 12-09 23:18Z). Traced and RSS side by side;
  base vs candidate wall time per cell (SNMM's ~1.5x is a stated cost).
- Curve blip is not a ladder route (the harness has no longitudinal curve law); its fits are in
  the equivalence slices (`blip_projection_properties` V-cf and K-cf cells), and its memory path is the
  default blip's per-node release.

## Scratch

Scratch: `/tmp/x137p3-ladder`, `/tmp/x137p3-eq`, `/tmp/x137p3-*.stdout.log`, worktrees
`/tmp/x137p3-base`, `/tmp/x137p3-cand`, `/tmp/x137p3-results`. Delete each (`git worktree
remove --force` for the worktrees) once the row thread confirms receipt.
