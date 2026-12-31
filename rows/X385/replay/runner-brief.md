# X385 replay from an empty directory

After the commit, replace the placeholder below with the full reviewed plans hash. Run from the parent of a clean plans checkout at that commit, a full BASE checkout and the pinned Linux CPython 3.13.7 environment in `env`. Use one local volume with working SQLite, flock and CPU limits. Leave Python assertions enabled. Start with an empty directory. Never import another run's outputs, ledger or stamps. This driver is for [the follow-up run](#the-follow-up-run) only.

```sh
set -eu
driver=1baf1cba7aa0bccdb9c39e4e2f12371bd446e046
. env/bin/activate
R="$PWD/plans/rows/X385/replay"
D="$PWD/plans/rows/X385/evidence/replay"
export R D PYTHONPATH="$PWD/base/src:$PWD/base" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
test "$(git -C plans rev-parse HEAD)" = "$driver"
test "$(git -C base rev-parse HEAD)" = edd7cb45c590c772503660c31868caca9dd77a6e
git -C plans diff --quiet HEAD -- rows/X385
python -c 'import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).resolve()==pathlib.Path("base/src/cleverly/__init__.py").resolve()'
mkdir -p "$D"
test -z "$(ls -A "$D")"
python "$R/replay.py" run
python "$R/replay.py" check
python "$R/replay.py" reduce
python "$R/replay.py" extend
python "$R/replay.py" final
```

## Reading the run

- `run` walks [shards.csv](shards.csv) in order, starting fresh screen and pair interpreters for each shard. Use this one dispatcher. `list` shows the individual shard commands and prices. A complete screen has 114 shards across 56 studies, 153,600 sampled keys and 68,800 known masks before any stops. The screen and pairs still project to **84.777 CPU-hours**. This includes 45 seconds per shard, 0.01 seconds per mask, 5% sampled pairs, 2.5% known flags and both sides of every thin-node mask. Planning rates are 14 seconds for longitudinal incremental, 2.7 for learned-regimen fold covariance, 0.28 for thin nodes and 1.1 elsewhere. No floor study, full gate fit or study regeneration is authorized.
- `check` must print COMPLETE for each unstopped shard with matching key and pair counts. The driver compares the checkout's plans HEAD, BASE HEAD, Python and pinned package versions, hashes of the driver and its inputs including both ruling helpers, compressed digest, registered keys, seeds, outputs and pair completion. No version override exists. A mismatch, missing input, lock error, global STOP or nonzero infrastructure exit ends dispatch. Investigate before continuing.
- The [withheld-draw ruling](../evidence-review/withheld-draws/README.md) governs study errors. The on pass applies the repaired rule in memory. Only a flagged fit with a refusal recognized by the supplied traceback reader outside a simultaneous family may record `on.withheld`. Keep the estimate name and status, empty rows, flag and pair. Require a successful off fit on identical sample seeds. Skip row comparison only for that refusal. Rule 7 of the ruling is the one exception for class A rows. Other class A pairs require equal rows. Retain the [band controls](../evidence-review/build-questions/README.md), including the exact missing members, unchanged controls, complete and partial coverage, and a stop on a split actual verdict.
- `reduce` reads committed rows. It writes `assessment.jsonl`, `changed.txt`, `queue.json` and the input seal `reduction.json`. Follow the [sampled rule](../evidence-review/sampled-gates/README.md) for every affected class B gate and every class A gate with a withheld draw. Count flags as misses and omit them separately. Use exact IDs on known screens. Otherwise use the one-sided 99% upper count rounded up and each clause's own worst set. Preserve paired draws. Keep a red baseline red and report both readings and any reversal. In a fixed window first require the committed prefix to be full. Misses retain it. Omission removes all in-window contributions of the selected draws, reduces the required size by that number and never backfills. Keep limits and bands unchanged.
- `extend` is mandatory even for an empty queue. It checks the seal and completes eligible open screens once per shared stream, cheapest remaining cost first, with the rule off and probes recording flags. Charge remaining keys at the greater of 1.1 CPU-seconds and the sampled mean on-side time for planning. Use the same ledger throughout. The **160 CPU-hour** cap covers screens, pairs and extensions. It ends all fitting. A stream that cannot fit stays unresolved with its remaining price. Open private summaries also stay priced. No selectors or discretionary extensions.
- `final` is the mandatory second reduction. It rechecks the seal, reads completed extension keys and seeds and recomputes exact readings without fitting. Use `extended.jsonl` for verdicts. The first assessment is provisional. A study stop persists in `<study>.stop`. Skip every remaining shard or stream of that study and continue the others through final. A failed off pass, changed control or failure, invalid band, other fatal reader error, known lost pass or failed exact reading requires review. The final command lists all stops together, suppresses every verdict of stopped studies and exits unsuccessfully for stops or unresolved gates. A committed red alone does not stop a study.

## The follow-up run

This driver runs only the three clustered studies of [follow-up.json](follow-up.json), which the first run (`1baf1cba`) stops. They write the diagnostic limits of an interval that the rule withholds. Rule 7 of the [withheld-draw ruling](../evidence-review/withheld-draws/README.md) reads such a draw as withheld, for these studies only.

1. Finish the first run: `run`, `check`, `reduce`, `extend` and `final`. The last command exits unsuccessfully because of the stops. When no process of it is left, create a file `STOP` in its directory. It never runs again. Record its stops, its stamp and the sum of its ledger.
2. Enter that sum as `first_run_cpu_seconds` in `follow-up.json`, by a reviewed commit. The driver refuses to fit without it. The limit of this run is 160 CPU-hours less that sum.
3. Run the commands above at that commit, in a new checkout with an empty output directory. The nine shards need about 0.2 CPU-hours.
4. Take the verdicts of these three studies from this run only, and all others from the first run. Together they must give the full inventory of 56 studies. A study that the first run stopped for another reason stays stopped. Report the sum of both ledgers.

## Recovery and return

After an infrastructure interruption keep the same directory, pins, commits, lock files, databases, sidecars, partials and ledger. Restore the shell setup through the import check, skip initialization and repeat only the interrupted command, then continue in order. Never clear a stop or reset a reservation. No second copy may spend the balance. On Linux verify a conflicting writer loses the nonblocking shard or extension lock, ledger reservations serialize, CPU limits take effect, a killed process leaves its precharge, SQLite survives interruption and resumed passes skip committed keys. Check the full committed row files and manifest parts are present before launch.

Return both revisions and package checks, the shard inventory and counts, flags by study and cell, every withheld name, status and draw ID, sample seeds and off completion, all stops and errors, the two assessments, queue, seal, changed list, band diagnostics, red reversals, report-only rows and unresolved prices. Include stopped studies in the reader repair inventory even if only SQLite holds the refusal. Every affected study needs the ruling's reader repair in the same library pull request. Keep large data and recovery files on the runner. Report location, inventory and charged seconds once writers exit, even on a nonzero final exit.

```sh
python -c 'import os,sqlite3; print(sqlite3.connect("file:"+os.environ["D"]+"/budget.sqlite?mode=ro",uri=True).execute("select sum(n) from cpu").fetchone()[0])'
```
