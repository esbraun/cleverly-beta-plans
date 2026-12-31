# X385 reduction and extension

The [sampled-gate rule](../evidence-review/sampled-gates/README.md) and [band conditions](../evidence-review/build-questions/README.md) govern this handoff. The screen is already running. Leave its plans checkout at `974c68013e44e1b7802a36148b27d2cc87aaee78` through the last pair. The original commands below are only for that checkout. Resume an interrupted shard there with its original directory and command. Never launch it again to change an outcome.

## Transfer once

Wait for all writers to exit. A STOP, incomplete shard, changed control or failure, unexpected band member, unequal class A rows or exhausted ledger requires review. Do not clear a hold. Preserve the entire original `plans/rows/X385/evidence/replay/` directory, including the 114 pairs of JSON metadata and compressed draws, the **same** `budget.sqlite`, all shard SQLite files and sidecars, locks, partials and any STOP or errors. Take a consistent copy while idle. Keep the original for recovery. Only one copy can spend the balance.

Use a clean Linux checkout of the reviewed reduction revision in `plans`, the full BASE checkout in `base` and the same pinned CPython 3.13.7 environment in `env`. Record the reduction commit. Use local storage with reliable SQLite transactions, nonblocking exclusive `flock` and enforced process CPU limits. Confirm a second writer cannot acquire the lock, a crash retains its precharge, and a restart skips committed draws. Never use optimized Python. Run from the parent directory. Set `SNAPSHOT` to the idle copy of the output directory. Only the first transfer uses these commands.

```sh
set -eu
D="$PWD/plans/rows/X385/evidence/replay"
test ! -e "$D"
mkdir -p "$D"
cp -a "$SNAPSHOT/." "$D/"
```

## Commands in order

```sh
set -eu
. env/bin/activate
R="$PWD/plans/rows/X385/replay"
D="$PWD/plans/rows/X385/evidence/replay"
export R D PYTHONPATH="$PWD/base/src:$PWD/base" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
git -C plans rev-parse HEAD
test "$(git -C base rev-parse HEAD)" = edd7cb45c590c772503660c31868caca9dd77a6e
test -s "$D/budget.sqlite"
test ! -e "$D/STOP"
python -c 'import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).resolve()==pathlib.Path("base/src/cleverly/__init__.py").resolve()'
python "$R/replay.py" check
python "$R/replay.py" reduce
python "$R/replay.py" extend
```

Expect COMPLETE for each shard, with study, start, key count matching `shards.csv` and pair count. Check validates run stamp, versions, SHA-256, registered keys and seeds. Stop on any mismatch, missing input, error or hold. The reduction reads committed rows, writes `assessment.jsonl` and `changed.txt`, and seals `queue.json` and the inputs in `reduction.json`. A passing sampled gate must survive misses and each clause's worst omissions. Red stays red, with any green reading recorded. Band misses affect only the band. Keep the paired plug-in controls and report the incomplete-band diagnostics separately.

Always run `extend` after a successful reduction, even with an empty queue. No gate selector is accepted. The command completes eligible screens once per registered stream, cheapest remaining cost first. It prices remaining draws at the greater of 1.1 CPU-seconds and the stream's mean sampled on-side CPU time. The probes record flags with their effect on inference disabled. Only the flags are used to reread the committed rows. The screen, pairs and extension share **160 CPU-hours**. Monitor total CPU including overhead. No full gate fit, study run or floor pilot is authorized.

On an infrastructure interruption restore the exports, keep both commits and the same directory and repeat only the interrupted command. Keep `extension.sqlite`, the seal and all reservations. Never edit the queue, reset the ledger, copy a second snapshot over it or clear STOP. A failing exact gate stops immediately for review. Unaffordable streams and still-open private summaries remain unresolved with prices. The command exits unsuccessfully if any remain. Report a one-reading pass of an actual band immediately. A committed red gate alone never stops the run.

## Return

Return both commits, the BASE and package checks, shard counts, flags, both assessments (`assessment.jsonl`, `extended.jsonl`), queue, seal, changed studies, exact flagged IDs, red reversals, unresolved streams with remaining prices, report-only rows, band diagnostics, any STOP and the exact error. Keep large data and recovery files on the runner. Supply their inventory and location separately. For the charged CPU seconds after all workers stop, run

```sh
python -c 'import os,sqlite3; print(sqlite3.connect("file:"+os.environ["D"]+"/budget.sqlite?mode=ro",uri=True).execute("select sum(n) from cpu").fetchone()[0])'
```

The owner reviews changes for `recorded-before.md` and decides on separately priced full fits and finished-build verification. Completion alone does not clear a merge.

## Original screen reference only


Check the import is under base/src. Never use optimized Python. Each command below owns one study and half-open block of up to 400 indices. Run once per line, in order for a single worker or distribute distinct lines to processes on this host. Use a shell with the same exports in every worker. The driver takes the registered keys before dispatch, preserving the requested counts, fold streams and settings. It checks the complete known masks and samples the first 400 where fits determine support. The on process injects the rule in memory from the bundled diff on BASE. The off process fits the same flagged keys in a fresh interpreter. Neither writes library code. The three floor studies are excluded. Five-fold CV-TMLE has only static targets. The two_fold sizing rounds have no independent gates.

The projection is **84.777 CPU-hours** for 114 shards, 153,600 sampled keys and 68,800 data masks. The hours on each command include 45 seconds for setup, 0.01 per known mask, 5% extra sampled pairs and 2.5% known flags, with all thin-node masks budgeted as pairs. Per-fit planning seconds are 14 for longitudinal incremental, 2.7 for learned-regimen fold covariance, 0.28 for thin nodes and 1.1 elsewhere. These are estimates from small smokes and the original price. Large fits can exceed them.

### Original commands and projected CPU-hours

```sh
python "$R/replay.py" run canonical-stratified-incremental-msm 0 # 0.398
python "$R/replay.py" run few-cluster-cross-fitted-ltmle 0 # 0.02
python "$R/replay.py" run few-cluster-cross-fitted-ltmle 400 # 0.02
python "$R/replay.py" run few-cluster-cross-fitted-ltmle 800 # 0.016
python "$R/replay.py" run longitudinal-repeated-crossfit 0 # 0.911
python "$R/replay.py" run learned-rule-cvtmle 0 # 1.039
python "$R/replay.py" run learned-rule-cvtmle-boundary 0 # 0.269
python "$R/replay.py" run learned-rule-fold-covariance 0 # 3.606
python "$R/replay.py" run learned-regimen-fold-covariance 0 # 8.518
python "$R/replay.py" run learned-rule-compositions 0 # 1.039
python "$R/replay.py" run learned-rule-split-mean 0 # 0.526
python "$R/replay.py" run learned-rule-learners 0 # 0.782
python "$R/replay.py" run learned-rule-strata 0 # 1.424
python "$R/replay.py" run learned-rule-stacked 0 # 0.782
python "$R/replay.py" run learned-rule-in-sample 0 # 0.782
python "$R/replay.py" run learned-rule-contrast 0 # 0.526
python "$R/replay.py" run learned-rule-arms 0 # 0.526
python "$R/replay.py" run learned-rule-optimal-value 0 # 0.654
python "$R/replay.py" run learned-rule-intermediate 0 # 0.526
python "$R/replay.py" run learned-rule-optimal-compositions 0 # 1.424
python "$R/replay.py" run learned-rule-optimal-regret 0 # 2.579
python "$R/replay.py" run learned-rule-contrast-comparators 0 # 0.526
python "$R/replay.py" run learned-regimen-ltmle 0 # 0.782
python "$R/replay.py" run learned-regimen-ltmle-three-node 0 # 0.782
python "$R/replay.py" run learned-regimen-ltmle-three-node-adaptive 0 # 0.269
python "$R/replay.py" run projection-thin-cells 0 # 1.167
python "$R/replay.py" run replicate-thin-projections 0 # 0.141
python "$R/replay.py" run working-model-few-events 0 # 2.322
python "$R/replay.py" run learned-rule-ep 0 # 1.167
python "$R/replay.py" run learned-rule-ep-declared 0 # 1.424
python "$R/replay.py" run hazard-msm 0 # 2.066
python "$R/replay.py" run hazard-multinode 0 # 0.398
python "$R/replay.py" run incremental-interventions 0 # 1.681
python "$R/replay.py" run stochastic-categorical-ltmle 0 # 0.141
python "$R/replay.py" run longitudinal-mtp 0 # 0.269
python "$R/replay.py" run longitudinal-sdr 0 # 0.276
python "$R/replay.py" run longitudinal-sdr 400 # 0.02
python "$R/replay.py" run longitudinal-sdr 800 # 0.016
python "$R/replay.py" run longitudinal-incremental 0 # 26.146
python "$R/replay.py" run longitudinal-incremental-dropout 0 # 1.167
python "$R/replay.py" run categorical-incremental 0 # 2.066
python "$R/replay.py" run longitudinal-msm 0 # 1.681
python "$R/replay.py" run cross-fitted-longitudinal-msm 0 # 2.066
python "$R/replay.py" run canonical-ltmle-survival 0 # 0.027
python "$R/replay.py" run canonical-ltmle-survival 400 # 0.027
python "$R/replay.py" run canonical-ltmle-survival 800 # 0.02
python "$R/replay.py" run canonical-ltmle-survival 1200 # 0.02
python "$R/replay.py" run canonical-ltmle-survival-crossfit 0 # 0.027
python "$R/replay.py" run canonical-ltmle-survival-crossfit 400 # 0.027
python "$R/replay.py" run canonical-ltmle-survival-crossfit 800 # 0.02
python "$R/replay.py" run canonical-ltmle-survival-crossfit 1200 # 0.02
python "$R/replay.py" run canonical-ltmle-competing 0 # 0.027
python "$R/replay.py" run canonical-ltmle-competing 400 # 0.027
python "$R/replay.py" run canonical-ltmle-competing 800 # 0.027
python "$R/replay.py" run canonical-ltmle-competing 1200 # 0.027
python "$R/replay.py" run canonical-ltmle-competing-crossfit 0 # 0.02
python "$R/replay.py" run canonical-ltmle-competing-crossfit 400 # 0.02
python "$R/replay.py" run canonical-ltmle-competing-crossfit 800 # 0.02
python "$R/replay.py" run canonical-ltmle-competing-crossfit 1200 # 0.02
python "$R/replay.py" run longitudinal-repeated-outcome 0 # 0.063
python "$R/replay.py" run longitudinal-repeated-outcome 400 # 0.063
python "$R/replay.py" run longitudinal-repeated-outcome 800 # 0.063
python "$R/replay.py" run longitudinal-repeated-outcome 1200 # 0.052
python "$R/replay.py" run longitudinal-repeated-outcome 1600 # 0.034
python "$R/replay.py" run longitudinal-repeated-outcome 2000 # 0.02
python "$R/replay.py" run longitudinal-repeated-ipsi 0 # 1.424
python "$R/replay.py" run longitudinal-repeated-sdr 0 # 0.056
python "$R/replay.py" run longitudinal-repeated-sdr 400 # 0.056
python "$R/replay.py" run longitudinal-repeated-sdr 800 # 0.038
python "$R/replay.py" run longitudinal-repeated-sdr 1200 # 0.02
python "$R/replay.py" run longitudinal-repeated-sdr 1600 # 0.02
python "$R/replay.py" run long-horizon-ltmle 0 # 0.269
python "$R/replay.py" run thin-node-supplement 0 # 0.646
python "$R/replay.py" run thin-node-supplement 400 # 0.646
python "$R/replay.py" run thin-node-supplement 800 # 0.583
python "$R/replay.py" run thin-node-supplement 1200 # 0.519
python "$R/replay.py" run thin-node-supplement 1600 # 0.519
python "$R/replay.py" run thin-node-supplement 2000 # 0.519
python "$R/replay.py" run thin-node-supplement 2400 # 0.139
python "$R/replay.py" run thin-node-supplement 2800 # 0.139
python "$R/replay.py" run thin-node-supplement 3200 # 0.139
python "$R/replay.py" run thin-node-supplement 3600 # 0.139
python "$R/replay.py" run thin-node-supplement 4000 # 0.076
python "$R/replay.py" run thin-node-supplement 4400 # 0.076
python "$R/replay.py" run thin-node-supplement 4800 # 0.076
python "$R/replay.py" run thin-node-supplement 5200 # 0.076
python "$R/replay.py" run thin-node-supplement 5600 # 0.076
python "$R/replay.py" run few-cluster-floor-cross-fitted-ltmle 0 # 0.02
python "$R/replay.py" run few-cluster-floor-cross-fitted-ltmle 400 # 0.02
python "$R/replay.py" run few-cluster-floor-cross-fitted-ltmle 800 # 0.016
python "$R/replay.py" run few-cluster-arm-means-cross-fitted-ltmle 0 # 0.02
python "$R/replay.py" run few-cluster-arm-means-cross-fitted-ltmle 400 # 0.02
python "$R/replay.py" run few-cluster-arm-means-cross-fitted-ltmle 800 # 0.016
python "$R/replay.py" run point-treatment-survival-policies 0 # 0.02
python "$R/replay.py" run point-treatment-survival-policies 400 # 0.02
python "$R/replay.py" run point-treatment-survival-policies 800 # 0.02
python "$R/replay.py" run point-treatment-survival-policies 1200 # 0.02
python "$R/replay.py" run riesz-regimen 0 # 0.02
python "$R/replay.py" run riesz-regimen 400 # 0.02
python "$R/replay.py" run riesz-regimen 800 # 0.02
python "$R/replay.py" run riesz-regimen 1200 # 0.02
python "$R/replay.py" run riesz-regimen 1600 # 0.02
python "$R/replay.py" run riesz-regimen 2000 # 0.02
python "$R/replay.py" run riesz-regimen 2400 # 0.02
python "$R/replay.py" run riesz-regimen 2800 # 0.02
python "$R/replay.py" run in-sample-design-width 0 # 0.141
python "$R/replay.py" run sequential-baselines 0 # 1.681
python "$R/replay.py" run learned-rule-ovb-limits 0 # 2.322
python "$R/replay.py" run default-simultaneous-bands 0 # 0.284
python "$R/replay.py" run default-simultaneous-bands 400 # 0.027
python "$R/replay.py" run default-simultaneous-bands 800 # 0.027
python "$R/replay.py" run default-simultaneous-bands 1200 # 0.027
python "$R/replay.py" run default-simultaneous-bands 1600 # 0.027
python "$R/replay.py" run default-simultaneous-bands 2000 # 0.027
```
