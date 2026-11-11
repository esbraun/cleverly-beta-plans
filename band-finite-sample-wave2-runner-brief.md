# Runner brief: band-finite-sample Wave 2 (one share of the wave)

For a run-only thread (cloud, about 4 cores) or the local machine (16 cores). You run the
targeted band rerun for the studies of your share, push the outputs to a results branch, and
report to the band-finite-sample thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9U7s9FBHmjdbd7DZtZZUUvu).
You change no code, seed, count or threshold. You do not decide the wave and you install nothing.
Declaration: plans repo `band-finite-sample-wave2-declaration.md` (branch
`claude/project-thread-obrtl5`).

```bash
RUN_BRANCH=claude/project-thread-obrtl5        # esbraun/cleverly-tmle
RUN_COMMIT=91a56e7bfa463e4bfa56bbbadc081406cef9584b   # decision_rule "paired"
SHARE=<A|B|C|L>
STUDIES="<the slugs of your share, from the table below>"
RESULTS_BRANCH=band-wave2/$SHARE               # or your session's designated branch, if it must be
```

| share | where | studies | about CPU-h |
| --- | --- | --- | --- |
| A | cloud | default-simultaneous-bands ctmle-oat-per-arm-parametric-extensions ctmle-oat-per-arm canonical-multi-arm-tmle multi-arm-mar-drtmle composite-missing-drtmle adaptive-iptw | 23 |
| B | cloud | canonical-ltmle-survival point-survival-curve point-survival-curve-crossfit point-survival-hazard point-treatment-survival point-treatment-survival-crossfit | 22 |
| C | cloud | mar-attributable-tmle stacked-mar-arm-indexed-cvtmle dose-response canonical-stratified-tmle canonical-stratified-incremental-msm cross-fitted-longitudinal-msm clustered-cross-fitted-ltmle longitudinal-incremental longitudinal-incremental-dropout longitudinal-mtp canonical-ltmle stochastic-categorical-ltmle | 20 |
| L | local | longitudinal-repeated-sdr long-horizon-categorical-ltmle long-horizon-ltmle longitudinal-repeated-crossfit longitudinal-repeated-outcome longitudinal-repeated-ipsi canonical-ltmle-competing | 110 |

Estimates come from stratified `--timing` where measured and 1.35 s a fit elsewhere; the untimed
large-n studies of share L may take longer.

## Setup

```bash
git clone https://github.com/esbraun/cleverly-tmle.git && cd cleverly-tmle   # or an existing clone
git fetch origin "$RUN_BRANCH" && git checkout --detach "$RUN_COMMIT"
uv sync --frozen --python 3.13 --extra dev      # never uv pip install
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
JOBS=$(nproc --all)
W="$HOME/band-wave"; mkdir -p "$W/out" "$W/cache" "$W/reports"
```

The tool refuses to fit unless all five thread variables are 1. Replaying on the uv-locked stack is
declared; the tool records any difference from each study's recorded stack.

## Run guard (before each study and before any resume)

```bash
test "$(git rev-parse HEAD)" = "$RUN_COMMIT"
test -z "$(git status --porcelain --untracked-files=all)"
python -m tests.studies.evidence.band_rerun --check-plan
python -c "import json;r=json.load(open('tests/canonical/band-rerun-plan.json'))['decision_rule'];assert r in ('strict','paired'),r;print('rule',r)"
```

If any check fails, stop and report.

## For each study of your share, in the order listed

1. **Smoke** (salted stream, nothing kept in the repo):
   `python -m tests.studies.evidence.band_rerun --study "$S" --smoke --jobs "$JOBS" --cache "$W/cache" --report "$W/reports/$S-smoke.json"`.
   Stop the share and report if it refuses (for example an unsalted key), raises, records a failed
   key, or shows a cell whose refused share would empty it. Otherwise note the minimum Kish count,
   refused share and out-of-range count per cell for your report.
2. **Run**:

   ```bash
   nohup python -m tests.studies.evidence.band_rerun --study "$S" --jobs "$JOBS" \
       --cache "$W/cache" --output "$W/out" > "$W/$S.log" 2>&1 &
   echo $! > "$W/pid"
   ```

   On share L, if memory runs short on a large-n study, rerun the same command with a smaller
   `--jobs` (it resumes from the cache).
3. **Wait** without ending your turn (the cloud container restarts when a session idles): start
   `until ! kill -0 "$(cat $W/pid)" 2>/dev/null; do sleep 30; done; echo EXITED` with your tool's
   background option and wait for its notice, checking `tail -n 5 "$W/$S.log"` every 10 to 15
   minutes. With no background option, poll in the foreground in loops of at most ten one-minute
   sleeps. If the log has not grown for 45 minutes while the process runs, report the last 60 lines
   and `ps -eo pid,etime,pcpu,rss,args | grep -i python`; do not kill it unless told to.
4. **Check**: the process exits 0, `$W/out/$S/manifest.json` and `run.log` exist, and there is no
   `$W/out/$S/replay-miss.json`. A replay miss, a summary miss or a traceback: stop the share, keep
   everything, and report the last 60 lines of the log and the miss file. Do not rerun.

Do **not** run `--decide` or `--install-wave`, do not open `properties.csv` or the band rows to read
coverages, and do not commit anything into `tests/`. The thread reads the wave as one unit.

## If the machine restarts

Rebuild the venv only if it is gone (the same `uv sync --frozen`), rerun the run guard, and run the
same command with the same `--cache` and `--output`. The cache is stamped by commit and plan hash
and refuses anything else. If `$HOME` was wiped, start the study again from its smoke.

## When your share is done

```bash
git switch -c "$RESULTS_BRANCH"
mkdir -p wave2-output && cp -r "$W/out/"* wave2-output/ && cp "$W/reports/"*.json wave2-output/
git add wave2-output && git commit -m "band-finite-sample Wave 2 outputs, share $SHARE (run at $RUN_COMMIT)"
git push -u origin "$RESULTS_BRANCH"
```

End the commit message with your session's attribution trailers. Retry the push after 2, 4, 8
and 16 s on a network error; if it fails server-side ("commit_refs"), use the GitHub push_files
tool. Never push to `main` or `$RUN_BRANCH`, never force-push, open no PR.

## Report back

The results branch and SHA, core count and wall time per study, and per study: exit status, the
smoke summary (minimum Kish, refused share, out-of-range count per cell), and the replay summary
line from `run.log` (rows compared, largest difference). Nothing about coverages.

## Complete rerun of a study with a replay miss

The declaration sends a study whose targeted rerun missed the replay rule to a complete rerun, a
normal regeneration at the same `RUN_COMMIT`, written outside the repository. Its band cells are
read with the rest of the wave. As of 2026-11-11 one study takes it: `default-simultaneous-bands`
(share A missed at `missing_outcome_drtmle__pointwise_joint_control` r111, 6.3e-8, which the
thread reproduced on the same commit; the fit is identical on code at `4fcc80d6`, so the
baseline's replicate came from a different platform, not from a code change).

Same setup and run guard as above.
Then, for `S=default-simultaneous-bands` (directory `default_bands`):

```bash
D=default_bands; S=default-simultaneous-bands
mkdir -p "$W/complete/$S" "$W/complete-cache"
nohup python "tests/canonical/$D/regenerate.py" --jobs "$JOBS" \
    --cache "$W/complete-cache" --output "$W/complete/$S" > "$W/$S-complete.log" 2>&1 &
echo $! > "$W/pid"
```

Wait as in step 3. A restart resumes with the same command and `--cache`. Write the driver's exit
code to `$W/complete/$S/exit.json` as `{"command": ..., "returncode": N}`. Check: exit 0, and
`$W/complete/$S/manifest.json`, `properties.csv` and `property-replicates.parquet` exist. Any
traceback or refused gate: stop, keep everything, report the last 60 lines. Do not open
`properties.csv` or read coverages. Push to `band-wave2/complete-$S`:

```bash
git switch -c "band-wave2/complete-$S"
mkdir -p wave2-complete && cp -r "$W/complete/$S" wave2-complete/
git add wave2-complete && git commit -m "band-finite-sample Wave 2 complete rerun, $S (run at $RUN_COMMIT)"
git push -u origin "band-wave2/complete-$S"
```

Report the branch and SHA, cores, wall time, exit status, and the regeneration's closing lines
(gate summary only, no coverages). About 10 CPU-h.

### The two drtmle complete reruns (local machine only: they run the R comparator in Docker)

`multi-arm-mar-drtmle` and `composite-missing-drtmle` missed on share A. Their drivers are the
declared run form, which takes only `--output`, `--jobs` and `--fresh` and needs a clean tree
whose `HEAD` equals its upstream. The branch `band-wave2/run-commit` is pinned at the run commit
for this:

```bash
git fetch origin band-wave2/run-commit
git switch -C band-wave2/run-commit --track origin/band-wave2/run-commit
test "$(git rev-parse HEAD)" = "$RUN_COMMIT"
# run guard as above, then for each pair:
#   multi-arm-mar-drtmle      tests/canonical/drtmle_mar_multi_arm/regenerate.py
#   composite-missing-drtmle  tests/canonical/drtmle_composite/regenerate.py
python tests/canonical/drtmle_mar_multi_arm/regenerate.py \
    --output "$W/complete/multi-arm-mar-drtmle" --jobs "$JOBS" > "$W/multi-arm-mar-drtmle-complete.log" 2>&1
echo "{\"returncode\": $?}" > "$W/complete/multi-arm-mar-drtmle/exit.json"
```

The output directory must not exist or be empty before the run. Push each, as above, to
`band-wave2/complete-<slug>` (create the results branch from the run commit; never push to
`band-wave2/run-commit`). Run these two before share L.

Share L after the 20:15Z re-cut: `longitudinal-repeated-sdr long-horizon-categorical-ltmle
long-horizon-ltmle canonical-ltmle-competing` (the three `longitudinal-repeated-*` studies other
than SDR moved to a cloud runner).
