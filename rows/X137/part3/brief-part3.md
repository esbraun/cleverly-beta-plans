# X137 part 3 (X165-F11): equivalence and memory ladder runner brief

Row thread: "Finish X137 part 2a" (report there). Three run-only runners, Sonnet 5.5 medium, one
cloud session each (4 cores, 15 GB). Runners 1 and 2 run ladder lanes; runner 3 runs the
equivalence checks. Not a fix study's validation run; no study artifacts change. Plan:
`rows/X137/plan-part3.md` "Evidence".

## Commits

- cleverly-tmle base: `c68e26fb` (main at part 3's branch point).
- cleverly-tmle candidate: `e2f2e78c` (branch `claude/x137-part3`).
- cleverly-beta-plans: branch `claude/x137-part3` at the commit that adds this brief (drivers
  `rows/X137/part3/study/{equivalence,route_eq,design_eq,ladder,traced}.py`, X165 routes
  `external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py`, harness `external-review/library-audit-2026-12-06`).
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
nproc --all   # expect 4
```

Shell exports do not survive between tool calls, so every launch below sets the thread
variables inline (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`,
`VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS`). `equivalence.py run` and `route_eq.py run` check the pins themselves and
exit at once on a mismatch (the log's last line says which); the ladder pins its own children.

## Runner 1: ladder lane `blip`

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part3/study/ladder.py blip \
  blip-n10k blip-n30k blip-n100k blip-p20 blipc-n10k blipc-n30k blipc-n100k blipc-p20 \
  blip-n300k blip-p300 blipc-n300k blipc-p300 \
  > /tmp/x137p3-ladder-blip.stdout.log 2>&1 &
```

Done when `/tmp/x137p3-ladder/blip.log` ends with `LANEDONE` (12 cells). Expect roughly 8 to 12
hours, the 300k and p 300 cells last. Each traced cell also walks the fitted result for its
retained records (`retained_bytes` in `traced.json`); that adds minutes, not hours.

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

Four steps, each base then candidate, each from its own worktree. Every step skips finished
output, so a relaunch resumes (study slices resume per module: a module cut short reruns whole).

1. Design witness and study slices, one thread everywhere:

```bash
mkdir -p /tmp/x137p3-eq && nohup bash -c 'for arm in base cand; do
  cd /tmp/x137p3-$arm && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=/tmp/x137p3-$arm/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/design_eq.py run \
    /tmp/x137p3-eq/design-$arm.json >> /tmp/x137p3-design-$arm.stdout.log 2>&1
  cd /tmp/x137p3-$arm && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=/tmp/x137p3-$arm/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/equivalence.py run \
    --out /tmp/x137p3-eq/$arm --jobs 4 >> /tmp/x137p3-eq-$arm.stdout.log 2>&1
done; echo STEP1DONE >> /tmp/x137p3-eq-cand.stdout.log' > /dev/null 2>&1 &
```

2. Route fits, one thread (same shape; `route_eq.py` reads `X137_THREADS`, default 1):

```bash
nohup bash -c 'for arm in base cand; do
  cd /tmp/x137p3-$arm && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=/tmp/x137p3-$arm/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/route_eq.py run \
    /tmp/x137p3-eq/route-t1-$arm.json >> /tmp/x137p3-route-t1-$arm.stdout.log 2>&1
done' > /dev/null 2>&1 &
```

3. Route fits at 4 threads: the step 2 command with all five variables set to `4`, `X137_THREADS=4`
   added to the same prefix, and output names `route-t4-$arm.json` / `route-t4-$arm.stdout.log`.

4. Compares (seconds):

```bash
P=/home/user/cleverly-tmle/.venv/bin/python; S=/home/user/cleverly-beta-plans/rows/X137/part3/study
$P $S/design_eq.py compare /tmp/x137p3-eq/design-base.json /tmp/x137p3-eq/design-cand.json \
  > /tmp/x137p3-eq/design-compare.json
$P $S/equivalence.py compare /tmp/x137p3-eq/base /tmp/x137p3-eq/cand > /tmp/x137p3-eq/compare.json
for t in t1 t4; do
  $P $S/route_eq.py compare /tmp/x137p3-eq/route-$t-base.json /tmp/x137p3-eq/route-$t-cand.json \
    > /tmp/x137p3-eq/route-$t-compare.json
done
```

Step 1 is done when `/tmp/x137p3-eq-cand.stdout.log` ends with `STEP1DONE`; steps 2 and 3 when
both arms' logs end with `ROUTEDONE`. A log whose last line starts `thread pins are not all` or
`every thread pool must be pinned` means the launch line lost a variable: fix the command, not
the driver, and relaunch. Expect roughly 8 to 12 hours in all (23 study slices, 36 route cases
per arm and thread count).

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
  `m_train.json`, `traced.json` or `traced.err`; not `learner-log/` or `worker.log`) to
  `rows/X137/part3/ladder/{base,cand}/<cell>/`, and the lane log to
  `rows/X137/part3/ladder/<lane>.log`;
- runner 3: `/tmp/x137p3-eq/{base,cand}/*.csv.gz` and `*.failed.txt` to
  `rows/X137/part3/eq/{base,cand}/` (`git add -f`, the plans `.gitignore` excludes `*.gz`),
  `threads.json` to `rows/X137/part3/eq/{base,cand}/`, and `compare.json`, every `design-*.json`
  and every `route-*.json` to `rows/X137/part3/eq/`.

Commit, `git push -u origin claude/x137-part3-results` (on a rejected push: `git pull --rebase`
and push again; the runners write disjoint folders), and post the commit to the row thread only in
the final report. If the push fails server-side ("commit_refs"), push the files through the REST
git data API. Do not open a PR; the row thread folds the results into its own plans PR.

Report to the row thread once, when your lane or steps are done (or on a failure you cannot
resume): commit of the last push, cells done with each record's `status`, any `traced.err` or
`.failed.txt`, and for runner 3 the `bitwise` field of `design-compare.json` per case, the
`bitwise` and `regenerate` fields of `compare.json` per study, and the `bitwise` field of both
route compares per case. Do not interpret, rerun to change a
result, or edit code, drivers, cells or seeds.

## How the row thread reads it (not the runners' job)

- Equivalence: every design-witness case `bitwise`; every study slice `bitwise` with no flips;
  every route case `bitwise` at one and at four threads. Any difference is a defect in part 3,
  fixed before the PR. The claim this supports is bounded: study rows, route result frames and the
  history designs are bit-identical. It is not a claim about saved results (part 3 releases the
  per-node fitted data, so a pickled result differs in what it holds).
- Ladder (candidate). Memory is the harness's tree RSS, polled every 0.2 s (`peak_rss` less the
  data), beside the traced peak. R0 (`*-n100k`) under 3 GB. Every rung's peak above data under 8
  designs for blip, SNMM and learned. Separable is judged in its own unit, the largest learner fit
  input (`m_train.json`, rows x cols x 8, the stack), not the person-level design.
- 1M x 100 extrapolation, fixed before the run: the line through the 100k and 300k rungs of peak
  above data, read at 1M. The all-rung least-squares fit is reported beside it, and a gap of more
  than 10% between the two is called out. Lines: 8 GB + one widest history design for SNMM and
  learned (Eric 12-09 19:18Z); 8 GB + M_train extrapolated to 1M for separable (same decision,
  the learner input counted like M_train); 8 GB + 2 designs + retained records for blip (Eric
  12-09 23:18Z), records taken from `traced.json`'s `retained_bytes` at the n rungs and
  extrapolated the same way. A base cell that ends `memory_budget` at 300k or p 300 is expected.
  Base vs candidate wall time per cell (SNMM's ~1.5x is a stated cost).
- Curve blip is not a ladder route (the harness has no longitudinal curve law); its fits are in
  the equivalence slices (`blip_projection_properties` V-cf and K-cf cells), and its memory path is the
  default blip's per-node release.

## Scratch

Scratch: `/tmp/x137p3-ladder`, `/tmp/x137p3-eq`, `/tmp/x137p3-*.stdout.log`, worktrees
`/tmp/x137p3-base`, `/tmp/x137p3-cand`, `/tmp/x137p3-results`. Delete each (`git worktree
remove --force` for the worktrees) once the row thread confirms receipt.
