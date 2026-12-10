# X137 part 3 addendum: separable reruns at candidate `1c0afbfb`

Row thread: "Finish X137 part 2a" (report there). One run-only runner, Sonnet 5.5 medium, one
cloud session (4 cores, 15 GB). Everything in `brief-part3.md` (setup, thread pins, keepalive,
relaunch, checkpoint pushes, what to report, what not to do) applies; this file changes only the
commit, the cells and the output folders.

Why: after the first runs, part 3 moved the separable walk to row blocks (cleverly-tmle
`1c0afbfb`, branch `claude/x137-part3`). The base results stand; only the candidate side of the
separable cells and cases runs again. Expect 2 to 4 hours in all.

## Commits

- cleverly-tmle base: `c68e26fb` (unchanged). Candidate: `1c0afbfb`.
- cleverly-beta-plans: branch `claude/x137-part3` at the commit that adds this file (drivers
  unchanged). Results: `claude/x137-part3-results` (pull first; earlier results live there).

## Setup

As `brief-part3.md` Setup, except the candidate worktree: `git worktree add /tmp/x137p3-cand
1c0afbfb` (if `/tmp/x137p3-cand` exists at another commit, `git worktree remove --force` it
first). Then restore the base side from the results branch, so the drivers skip it:

```bash
cd /home/user/cleverly-beta-plans && git fetch origin claude/x137-part3-results
git worktree add /tmp/x137p3-results origin/claude/x137-part3-results 2>/dev/null || \
  (cd /tmp/x137p3-results && git checkout --detach origin/claude/x137-part3-results)
R=/tmp/x137p3-results/rows/X137/part3
mkdir -p /tmp/x137p3-ladder/base /tmp/x137p3-ladder/cand /tmp/x137p3-eq/base
for c in separable-n10k separable-n30k separable-n100k separable-p20 separable-n300k separable-p300; do
  cp -r $R/ladder/base/$c /tmp/x137p3-ladder/base/; rm -rf /tmp/x137p3-ladder/cand/$c
done
cp $R/eq/base/separable_effects*.csv.gz $R/eq/base/threads.json /tmp/x137p3-eq/base/
P=/home/user/cleverly-tmle/.venv/bin/python
for t in t1 t4; do
  cp $R/eq/route-$t-base.json /tmp/x137p3-eq/
  $P -c "import json,sys; d=json.load(open(sys.argv[1])); json.dump({k:v for k,v in d.items() if not k.startswith('separable ')}, open(sys.argv[2],'w'), indent=0)" \
    $R/eq/route-$t-cand.json /tmp/x137p3-eq/route-$t-cand-1c0a.json
done
```

The last loop keeps the candidate's non-separable route entries (unchanged code) and drops the
separable ones, so `route_eq.py run` reruns only the 10 separable cases (5 per thread count).

## Step A: ladder, candidate separable cells

```bash
cd /home/user && nohup /home/user/cleverly-tmle/.venv/bin/python \
  /home/user/cleverly-beta-plans/rows/X137/part3/study/ladder.py sep \
  separable-n10k separable-n30k separable-n100k separable-p20 separable-n300k separable-p300 \
  > /tmp/x137p3-ladder-sep.stdout.log 2>&1 &
```

Done when `/tmp/x137p3-ladder/sep.log` ends with `LANEDONE`. Its log must show `start harness
cand` lines only; a `start harness base` line means a base folder was not restored: stop and
report.

## Step B: equivalence, candidate separable slices and route cases

```bash
mkdir -p /tmp/x137p3-eq/cand-1c0a && nohup bash -c '
  cd /tmp/x137p3-cand && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=/tmp/x137p3-cand/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/equivalence.py run \
    --out /tmp/x137p3-eq/cand-1c0a --jobs 4 --only separable_effects separable_effects_properties \
    >> /tmp/x137p3-eq-cand-1c0a.stdout.log 2>&1
  cd /tmp/x137p3-cand && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=/tmp/x137p3-cand/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/route_eq.py run \
    /tmp/x137p3-eq/route-t1-cand-1c0a.json >> /tmp/x137p3-route-t1-cand-1c0a.stdout.log 2>&1
  cd /tmp/x137p3-cand && OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 \
    VECLIB_MAXIMUM_THREADS=4 NUMEXPR_NUM_THREADS=4 X137_THREADS=4 PYTHONPATH=/tmp/x137p3-cand/src \
    /home/user/cleverly-tmle/.venv/bin/python \
    /home/user/cleverly-beta-plans/rows/X137/part3/study/route_eq.py run \
    /tmp/x137p3-eq/route-t4-cand-1c0a.json >> /tmp/x137p3-route-t4-cand-1c0a.stdout.log 2>&1
  echo STEPBDONE >> /tmp/x137p3-eq-cand-1c0a.stdout.log' > /dev/null 2>&1 &
```

Steps A and B may run at the same time (A is one thread; B's slices use 4 jobs: if free memory
drops under 2 GB, let A finish first). Done when the log ends with `STEPBDONE`.

Compares (seconds):

```bash
P=/home/user/cleverly-tmle/.venv/bin/python; S=/home/user/cleverly-beta-plans/rows/X137/part3/study
$P $S/equivalence.py compare /tmp/x137p3-eq/base /tmp/x137p3-eq/cand-1c0a > /tmp/x137p3-eq/compare-1c0a.json
for t in t1 t4; do
  $P $S/route_eq.py compare /tmp/x137p3-eq/route-$t-base.json /tmp/x137p3-eq/route-$t-cand-1c0a.json \
    > /tmp/x137p3-eq/route-$t-compare-1c0a.json
done
```

The equivalence compare lists every study; only the two separable ones have both sides here, the
rest show as missing, which is expected.

## Results

Push to `claude/x137-part3-results` (check out the branch in `/tmp/x137p3-results`, pull first):

- ladder: `/tmp/x137p3-ladder/cand/<cell>/` (same files as the main brief) to
  `rows/X137/part3/ladder/cand-1c0a/<cell>/`, and `sep.log` to `rows/X137/part3/ladder/sep.log`.
  Do not touch `ladder/cand/` (the earlier candidate stays for comparison).
- equivalence: `/tmp/x137p3-eq/cand-1c0a/*.csv.gz`, `*.failed.txt`, `threads.json` to
  `rows/X137/part3/eq/cand-1c0a/` (`git add -f`), and `compare-1c0a.json`,
  `route-{t1,t4}-cand-1c0a.json`, `route-{t1,t4}-compare-1c0a.json` to `rows/X137/part3/eq/`.

Report once to the row thread: last push commit; per ladder cell its `status`, `peak_rss`, and any
`traced.err`; `bitwise` and `regenerate` per separable study in `compare-1c0a.json`; `bitwise`
per separable case in both route compares.

## Scratch

As the main brief, plus `/tmp/x137p3-*-1c0a.stdout.log`, `/tmp/x137p3-ladder-sep.stdout.log`.
