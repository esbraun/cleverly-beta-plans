# X359 runner brief

## Rules fixed before reading draws

Use the existing seed 20261531 and resampling seed 20261532. Keep the existing sample and fold streams per group. Use pilot_sample and pilot_fold_partition for dr_known_three_4k, indices 0 through 9999, independently of the old pilot. Use only its three positive arms. Stop if any 99% SE-ratio interval lies wholly outside [0.95, 1.05]. Apply projection_methods_pilot.x32a_replicates to those ratios and their error correlations with 10000 pilot draws. Take max(5600, R). If no solution or R exceeds 17600, return to planning. Require joint pass probability at least 0.90 including pilot error before declaration. Keep all previous sizes. For the run retain the registered coverage [0.92, 0.98] and SE ratio [0.93, 1.07] gates. The third coefficient's control must have its entire 99% SE ratio interval above 1.07. A red calibration arm stops shipment of that supported interval.

Use property draws 0 through 399 at 20 clusters and 0 through 199 at 30 and 39, on both BASE and head. Count withheld intervals as misses, inspect every lost fit. Extend a flagged law and count on both sides to 2000 before deciding. Stop on a persistent failure. No change to point-floors-registered.csv.

## Commands for the clean runner

Use separate checkouts BASE at fcae02df915bfdb07c1e94d8c87d6d709453331f and HEAD at the reviewed build commit. Set BASE, HEAD, OUT and PY to absolute paths, OUT outside both repositories, PY pointing to the study interpreter. Start in HEAD. Use a fresh output folder. Set OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS, NUMEXPR_NUM_THREADS and PYTHONDONTWRITEBYTECODE to 1. Use four single-thread slots, including any concurrently running fits. Complete the probe and sizing checks before declaration. Do not run a declared study from this unfinished build.

### Few-cluster screen

Run the following from HEAD with Bash, using the head script in both processes. Every key has its own output file and checkpoint folder. Four shards take successive lines modulo four. The 21 tasks use study seed 20261130 keyed by property, law, projection_difference, count and replicate, and resampling seed 20261131. Both sides together cost about 4.26 CPU hours by the two-draw timings at 20, 30 and 39 clusters on equal10. A 2000-draw extension for one key costs roughly 1.35 to 1.98 CPU hours before checkpoint reuse.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
probe="$HEAD/tests/diagnostics/x359_projection/run.py"
mkdir -p "$OUT/paired"
export PYTHONPATH="$HEAD/src:$HEAD"
"$PY" "$probe" planted
"$PY" "$probe" tasks > "$OUT/tasks"
pids=()
for shard in 0 1 2 3; do
  (
    set -e
    awk -v k="$shard" '(NR-1)%4==k' "$OUT/tasks" |
    while read -r law count draws; do
      PYTHONPATH="$BASE/src:$BASE" "$PY" "$probe" refit "$OUT/paired/base" "$law" "$count" "$draws"
      "$PY" "$probe" refit "$OUT/paired/head" "$law" "$count" "$draws"
    done
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
"$PY" "$probe" read "$OUT/paired"
```

For a flagged law and count set law and count to the printed key, then run

```bash
PYTHONPATH="$BASE/src:$BASE" "$PY" "$probe" refit "$OUT/paired/base" "$law" "$count" 2000
"$PY" "$probe" refit "$OUT/paired/head" "$law" "$count" 2000
"$PY" "$probe" read "$OUT/paired"
```

Only if every cell stands, update the note in tests/canonical/recorded-before.md and the few-cluster page.

### Projection methods

Use the unchanged seed streams for all existing groups. Each joblib command below distributes individual independent keys over four slots. Set the numerical thread environment before starting any job. Limit fits are serial. Run commands sequentially. New probe blocks must be tied to the source commit. Historical blocks retain their numbers. Use the full study checkout including the first-run objects.

```bash
cd "$HEAD"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HEAD/src:$HEAD"
"$PY" -m tests.studies.projection_methods_limit --jobs 4 --commit "$(git rev-parse HEAD)"
"$PY" -m tests.studies.projection_methods_pilot --jobs 4 --raw "$OUT/pilot" --replicates 10000 --groups dr_known_three_4k --stream pilot
mkdir -p "$HEAD/tests/studies/dr_known_three_4k"
cp "$OUT/pilot/dr_known_three_4k/"{summary,correlations}.csv "$HEAD/tests/studies/dr_known_three_4k/"
```

The pilot writes its summary and correlations in $OUT/pilot/dr_known_three_4k. Copy summary.csv and correlations.csv into tests/studies/dr_known_three_4k/ for the design test and declaration. Apply the rule above to THREE_R before the declaration. Record the new probe blocks, sizing evidence and resulting declaration in a clean reviewed commit. Use that commit for the declared run.

```bash
"$PY" -m pytest -q tests/unit/test_projection_methods_design.py
"$PY" -m tests.canonical.projection_methods.regenerate --jobs 4 --output "$OUT/declared"
```

The two-draw smoke used process CPU time with one numerical thread. These estimates exclude job startup, summaries and IO. The new group includes the second fit for the control. Pilot cost is 0.304 CPU hours. At the planning floor the declared run costs 1.176 CPU hours and at the ceiling 1.541. The primary is 0.026, dr_known_4k 0.267, dr_known_three_4k 0.170 to 0.535, dr_both_4k 0.042, dr_glm_4k 0.267, the three rungs 0.017, 0.052 and 0.308, and ctmle_points_4k 0.026. These estimates do not guarantee an eight-hour finish. Run each phase separately under the eight-hour allocation. Check memory with a smoke on the runner before the large fits.


The six finite probe modes project to 0.0775 CPU hours. Scaling the slower 4,000-row 0.172 second fit linearly for ten serial 200,000-row fits gives another 0.024 hours. The large-fit figure is an extrapolation only. Use the 14 GB allocation as a hard job limit. No large fit has been timed here. Check that the new limit rows have the reviewed source commit, that all 42 paired readings stand including licensed control checks, and that the three-term declaration test runs without skipping.
