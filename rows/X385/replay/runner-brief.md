# X385 replay, second run

Run from the parent of a clean plans checkout at that commit, a full BASE checkout and the pinned Linux CPython 3.13.7 environment in `env`. Use one local volume with working SQLite, flock and CPU limits. Leave Python assertions enabled. Start with an empty directory. Never import another run's outputs, ledger or stamps. This driver runs [the second run](#the-second-run) only. The first run keeps `1baf1cba` and its own brief, continued as in [first-run.md](first-run.md).

```sh
set -eu
driver=d04f6e100fdfeaf14613ecef412514083b3b8f9e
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
# run: see "The second run"
python "$R/replay.py" check
python "$R/replay.py" reduce
python "$R/replay.py" extend
python "$R/replay.py" final
```

## Reading the run

- `list` shows the 25 shards of this run with their prices, about 76 CPU-hours. Each starts fresh screen and pair interpreters. A finished shard only checks itself. No floor study, full gate fit or study regeneration is authorized.
- `check` must print COMPLETE for each unstopped shard with matching key and pair counts. The driver compares the checkout's plans HEAD, BASE HEAD, Python and pinned package versions, hashes of the driver and its inputs including both ruling helpers, compressed digest, registered keys, seeds, outputs and pair completion. No version override exists. A mismatch, missing input, lock error, global STOP or nonzero infrastructure exit ends dispatch. Investigate before continuing.
- The [withheld-draw ruling](../evidence-review/withheld-draws/README.md) governs study errors. The on pass applies the repaired rule in memory. Only a flagged fit with a refusal recognized by the supplied traceback reader outside a simultaneous family may record `on.withheld`. Keep the estimate name and status, empty rows, flag and pair. Require a successful off fit on identical sample seeds. Skip row comparison only for that refusal. Rule 7 of the ruling is the one exception for class A rows. Other class A pairs require equal rows. Retain the [band controls](../evidence-review/build-questions/README.md), including the exact missing members, unchanged controls, complete and partial coverage, and a stop on a split actual verdict.
- `reduce` reads committed rows. It writes `assessment.jsonl`, `changed.txt`, `queue.json` and the input seal `reduction.json`. Follow the [sampled rule](../evidence-review/sampled-gates/README.md) for every affected class B gate and every class A gate with a withheld draw. Count flags as misses and omit them separately. Use exact IDs on known screens. Otherwise use the one-sided 99% upper count rounded up and each clause's own worst set. Preserve paired draws. Keep a red baseline red and report both readings and any reversal. In a fixed window first require the committed prefix to be full. Misses retain it. Omission removes all in-window contributions of the selected draws, reduces the required size by that number and never backfills. Keep limits and bands unchanged.
- `extend` is mandatory even for an empty queue. It checks the seal and completes eligible open screens once per shared stream, cheapest remaining cost first, with the rule off and probes recording flags. Charge remaining keys at the greater of 1.1 CPU-seconds and the sampled mean on-side time for planning. Use the same ledger throughout. The **110 CPU-hour** cap covers screens, pairs and extensions. It ends all fitting. A stream that cannot fit stays unresolved with its remaining price. Open private summaries also stay priced. No selectors or discretionary extensions.
- `final` is the mandatory second reduction. It rechecks the seal, reads completed extension keys and seeds and recomputes exact readings without fitting. Use `extended.jsonl` for verdicts. The first assessment is provisional. A study stop persists in `<study>.stop`. Skip every remaining shard or stream of that study and continue the others through final. A failed off pass, changed control or failure, invalid band, other fatal reader error, known lost pass or failed exact reading requires review. The final command lists all stops together, suppresses every verdict of stopped studies and exits unsuccessfully for stops or unresolved gates. A committed red alone does not stop a study.

## The second run

Five studies (`follow-up.json` at the driver of that run, `d04f6e10`) run here and not in the first run:

- `learned-rule-ep-declared` and `learned-rule-ep`. One draw takes about 36 and 28 CPU-seconds, not the 1.1 of the first plan. They were taken out of the first run before any of their draws was fitted, for their price alone. They are cut into blocks of 50 draws, so that several can run at once. Draws, seeds and gates are the same.
- Three clustered studies, which the first run stops. They write the diagnostic limits of an interval that the rule withholds. Rule 7 of the [withheld-draw ruling](../evidence-review/withheld-draws/README.md) reads such a draw as withheld, for these studies only.

1. This run has its own directory and ledger, and a limit of 110 CPU-hours. It can run beside the first one, whose limit stays 160. Never start it in a second directory or on a second machine, because each ledger would allow the full limit again.
2. In place of one dispatcher, start each shard as `python "$R/replay.py" run <study> <start>` from one queue, up to four at a time, one thread each, the largest `expected_hours` first. If one exits nonzero, start no more, let the others end, and investigate. A study stop exits zero. Two shards of one study that fail at the same moment can make one of them exit nonzero. Then check that the study's `.stop` file exists, and repeat the same command.
3. After the queue run `check`, then report to the reviewer before `reduce`, `extend` and `final`.
4. Each hour copy every database through SQLite's backup call, and the `.json`, `.jsonl.gz` and `.stop` files, to a place off the machine. From `reduce` on also copy `assessment.jsonl`, `changed.txt`, `extended.jsonl` and a global `STOP` file if there is one. The copy is for recovery only. After a restore, tell the reviewer before continuing, because the time since the copy must be charged.
5. Take the verdicts of these five studies from this run only, and all others from the first run. Together they must give the full inventory of 56 studies. A study that the first run stopped for another reason stays stopped. Report the sum of both ledgers.

6. Two changes were made while this run was going, both recorded in [replay-room](../replay-room/README.md). Every command starts through `replay_room2.py` of that folder instead of `replay.py`, and the limit is 150 CPU-hours in place of the 110 named above.

## The third run

[follow-up.json](follow-up.json) names the studies that the first run stopped because an older check, already in BASE, hides an interval with the rule on and off. Rule 8 of the [withheld-draw ruling](../evidence-review/withheld-draws/README.md) reads such a draw. They are `learned-rule-fold-covariance` and `learned-rule-optimal-regret`, planned at 6.2 CPU-hours for their screens and pairs.

1. Do not start before the reviewer sends the driver commit. The first run's queue has ended, so the list is complete.
2. Use a new directory with its own ledger, one directory only, and a new checkout of the plans at that commit. The limit is 40 CPU-hours for this run, extensions included. BASE, the Python environment and one thread per process stay as in the first run.
3. Use `replay.py` of the checkout. A draw takes about one CPU-second, so the changed time reservations of the second run are not needed.
4. Points 2 to 4 of the second run hold here too: dispatch, `check` and a report before `reduce`, and the hourly copy.
5. Take the verdicts of these studies from this run only. The three runs together must give the 56 studies once each. Report the sum of the three ledgers.

## Recovery and return

After an infrastructure interruption keep the same directory, pins, commits, lock files, databases, sidecars, partials and ledger. Restore the shell setup through the import check, skip initialization and repeat only the interrupted command, then continue in order. Never clear a stop or reset a reservation. No second copy may spend the balance. On Linux verify a conflicting writer loses the nonblocking shard or extension lock, ledger reservations serialize, CPU limits take effect, a killed process leaves its precharge, SQLite survives interruption and resumed passes skip committed keys. Check the full committed row files and manifest parts are present before launch.

Return both revisions and package checks, the shard inventory and counts, flags by study and cell, every withheld name, status and draw ID, sample seeds and off completion, all stops and errors, the two assessments, queue, seal, changed list, band diagnostics, red reversals, report-only rows and unresolved prices. Include stopped studies in the reader repair inventory even if only SQLite holds the refusal. Every affected study needs the ruling's reader repair in the same library pull request. Keep large data and recovery files on the runner. Report location, inventory and charged seconds once writers exit, even on a nonzero final exit.

```sh
python -c 'import os,sqlite3; print(sqlite3.connect("file:"+os.environ["D"]+"/budget.sqlite?mode=ro",uri=True).execute("select sum(n) from cpu").fetchone()[0])'
```
