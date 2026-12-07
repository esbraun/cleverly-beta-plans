# X141 C1 runner brief: adaptive TMLE studies with the dense equivalence hook

Status: DRAFT. Do not run until this line reads "READY" with the final commit filled in (the run
waits for implementation review 2 and the C1 study design review, plan section 5).

## Placement

| option | estimate |
| --- | --- |
| cloud | no `--shard` in these drivers, so one runner per study on 4 cores: about 28 h (trial) and 92 h (selective) from the run logs' 110 and 370 CPU hours plus the reference (about 10%). Both exceed the 24 h runner limit. |
| local (16 cores) | trial about 7.5 h, selective about 25 h (the studies' own last local runs, 24,739 s and 83,323 s, plus the reference), run one after the other; the local queue is empty. |

Choice: **local**, queue items 69 (trial) and 70 (selective), trial first.

## What runs

The two registered studies `adaptive-tmle-trial` and `adaptive-tmle-selective`, declared runs at
their declared budgets, through `tests/canonical/atmle_equivalence.py`, which runs the study's own
`regenerate.py` and, inside every replicate, also computes every `select_working_model` and
`WorkingDictionary.fit` call with the dense `bcf54f01` code and records the comparison. The hook
returns the candidate's results, so the study's artifacts are the candidate's.

- Repository: cleverly-tmle, branch `claude/project-thread-dy0om6`, commit `<FINAL>`.
- Environment: `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`,
  `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS` all `1` (the declared-run guard refuses
  otherwise). Jobs: `nproc --all` (16 on the laptop).
- The declared-run guard needs a clean tree and `HEAD` equal to its pushed upstream.

PowerShell, from the checkout (`$R` and `$O` are new, empty directories outside the repository;
keep logs outside `$O`):

```powershell
git fetch origin claude/project-thread-dy0om6; git checkout claude/project-thread-dy0om6; git reset --hard origin/claude/project-thread-dy0om6
git rev-parse HEAD   # must print <FINAL>
$env:OMP_NUM_THREADS=1; $env:OPENBLAS_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:VECLIB_MAXIMUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
$R = "C:\Users\erics\Documents\x141-c1\trial-records"; $O = "C:\Users\erics\Documents\x141-c1\trial-out"
python -m tests.canonical.atmle_equivalence run trial --record $R --output $O --jobs 16 *> "C:\Users\erics\Documents\x141-c1\trial.stdout.log"
python -m tests.canonical.atmle_equivalence summarize $R > "C:\Users\erics\Documents\x141-c1\trial-summary.json"
```

Then the same with `selective`, `selective-records`, `selective-out`, `selective.stdout.log` and
`selective-summary.json`.

## Checkpoints and restarts

The replication driver checkpoints every finished replicate in its cache; a restarted declared run
of the same command resumes from them (do not pass `--fresh`). The hook writes one JSON line per
replicate into `$R` (one file per worker process) and `summarize` keeps the last line of each
replicate, so a replicate fitted twice after a restart is counted once. If the run stops, rerun the
same command with the same `$R`; `$O` must be emptied first (a declared run refuses a non-empty
`--output`), the cache keeps the finished replicates.

## Where results go

The run's declared copy writes the study's artifacts into `tests/canonical/adaptive_tmle_*/` in
the checkout. Do not commit them and do not change them: the row thread decides from the summary
(plan section 5: all replicates match, "study moved: none", the run's artifacts are discarded; any
mismatch, the study is regenerated from this run's artifacts). Push, on plans branch
`claude/project-thread-dy0om6`, under `rows/X141/c1/<study>/`: the summary JSON, the record
files (`$R/*.jsonl`, gzip them if over 20 MB), the run's `run.log` and `manifest.json` from the
checkout's study directory, and the stdout log's last 200 lines. Then
`git checkout -- tests/canonical/` in the code checkout. Report to the X141 thread with the
summary's `replicates`, `replicates_mismatched`, `largest_coef_relative` and the wall time.

## Expected rate (check at the first checkpoint)

Trial: about 2,800 x 17 = 47,600 primary fits in about 7.5 h, so about 105 fits a minute on 16
jobs. Selective: about 2,400 replicates of its cells in about 25 h. Tell the X141 thread when the
rate is more than 50% slower.
