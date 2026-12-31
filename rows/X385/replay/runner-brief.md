# X385 status screen and flagged pairs

Use the plans checkout at `974c68013e44e1b7802a36148b27d2cc87aaee78` and the cleverly-tmle checkout at `edd7cb45c590c772503660c31868caca9dd77a6e`. The original declarations were frozen at `3447345d`. The decisions in plans at `07401ad31bc51493c56cfa27b9254d43e89534f2` govern this run. The old library commit is for provenance only. Use a clean Linux host with CPython 3.13.7, Git and access to the two repositories and pinned packages. Provide sibling checkouts named plans and base, with the full committed study rows in base. Run from their parent. Keep this checkout on local disk with working SQLite locks. All workers must share the same output directory and budget ledger.

```sh
set -eu
git -C plans switch --detach 974c68013e44e1b7802a36148b27d2cc87aaee78
git -C base switch --detach edd7cb45c590c772503660c31868caca9dd77a6e
test -z "$(git -C base status --porcelain)"
test -z "$(git -C plans status --porcelain)"
python3.13 -m venv env
. env/bin/activate
R="$PWD/plans/rows/X385/replay"
export R PYTHONPATH="$PWD/base/src:$PWD/base" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m pip install -r "$R/requirements.txt" -e ./base
python -c 'import cleverly; print(cleverly.__file__)'
test -s base/tests/canonical/default_bands/property-replicates.parquet
test -s base/tests/canonical/thin_node_supplement/property-replicates.parquet
python "$R/replay.py" list
```

Check the import is under base/src. Never use optimized Python. Each command below owns one study and half-open block of up to 400 indices. Run once per line, in order for a single worker or distribute distinct lines to processes on this host. Use a shell with the same exports in every worker. The driver takes the registered keys before dispatch, preserving the requested counts, fold streams and settings. It checks the complete known masks and samples the first 400 where fits determine support. The on process injects the rule in memory from the bundled diff on BASE. The off process fits the same flagged keys in a fresh interpreter. Neither writes library code. The three floor studies are excluded. Five-fold CV-TMLE has only static targets. The two_fold sizing rounds have no independent gates.

The projection is **84.777 CPU-hours** for 114 shards, 153,600 sampled keys and 68,800 data masks. The hours on each command include 45 seconds for setup, 0.01 per known mask, 5% extra sampled pairs and 2.5% known flags, with all thin-node masks budgeted as pairs. Per-fit planning seconds are 14 for longitudinal incremental, 2.7 for learned-regimen fold covariance, 0.28 for thin nodes and 1.1 elsewhere. These are estimates from small smokes and the original price. Large fits can exceed them.

**Stop at 160 aggregate CPU-hours** for the screen and pairs. The ledger precharges slices before work and retains the outstanding reservation after a crash. Monitor the host CPU usage too, including overhead. Stop all workers on a STOP file, a lost gate, one-reading pass, changed control, unexpected member, unequal class A rows, changed failures, missing input, version or count mismatch or any unresolved gated input. Save the error and report it. The final reduction is conservative. Sampled nonbinary and linked verdicts without a proven bound remain unresolved and trigger a review stop. Prices for potential full fits are per row and exclude further linked work. No full gate fit is authorized. Report unresolved reporting rows separately.

After an infrastructure interruption, repeat exactly the affected command in the same environment with the original directory. A committed draw is skipped. Never remove or reset a checkpoint, ledger or stop. Do not change code, gates, thresholds, seeds, counts, settings or laws. Do not rerun to change a result, launch a registered study, or use any floor pilot. Never combine old and new fits in a gate.

Check one shard by replacing `run` with `check` in its command. Expect COMPLETE, study and start, key count matching shards.csv, and pair count. The check matches versions, hashes, commits and compressed file digest. After all shards finish use

```sh
python "$R/replay.py" check
python "$R/replay.py" reduce
```

Return the results in plans under `rows/X385/evidence/replay/`. Commit each completed shard's .json and .jsonl.gz, assessment.jsonl, changed.txt and any STOP and error report on the results branch after the work stops. Record the sum of the ledger column n in seconds with the report. Keep .sqlite, .partial and .lock files locally for recovery. Do not advance either checkout during execution. A completed screen does not clear the merge. The owner must review changed studies for recorded-before.md and arrange any separately approved full fits and finished-build verification.

## Commands and projected CPU-hours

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
