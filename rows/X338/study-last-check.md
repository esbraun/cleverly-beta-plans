# X338: last check of the study repairs

Scripts and outputs: [study-last-check](study-last-check/). The report calls that folder `scratch`.

**Yes. The pilot may start on Linux at `d41222c4`.**

**7 of 9 closed. 0 blockers, 0 majors, 3 minors** including two carried forward and one new reporting issue. No redraw is needed. All 62 selected tests passed.

## Nine findings

| Finding | Result |
|---|---|
| B1 · Missing or contradictory codes | **Closed.** O stopped for 320 W losses in 16,000. Blank or invalid codes and substituted C4 open rows were refused. Swapping two reference bits while preserving their total also failed, as did showing W against the rule. |
| B2 · Lost evidence | **Closed.** C7 retained 8,001 of 12,000 prefix values as clipped, separately from 5,227 node clips. Both arms matched the fits. Upper limits one floating-point step below, at and above a non-target truth survived Parquet as miss, hit, hit. |
| Major · Exact truths | **Closed.** All six 50-pair blocks written under Nehalem passed under Haswell with the same code digest. |
| Major · Equal estimates | **Closed.** Two identical shown C4 estimates gave an undefined SE ratio. Collection wrote all tables and returned 0 for the passing fixture. |
| M3 · Resume | **Closed.** Resume and collection use `_record`. Missing failures forced a refit. A duplicate arm failed both checks even with a matching row digest. |
| M4 · Limits | **Closed.** Six failures on the last block returned 3 twice. Resume respected CPU and longest-block history. Simulated 7 GB and 1 GB workers completed despite repeated peaks from the first. |
| Minor 1 · Citation | **Pending.** The study-page citation is promised at registration. |
| Minor 2 · Seed reduction | **Retained.** E2 pilot 2361 and C3 declared 3101 share both 32-bit split and learner seeds but have different data identities. |
| Minor 3 · No successful fit | **Closed.** With all 6,000 C4 fits failed, collection returned 1 and whole predictive probability was zero. It stayed zero with a passing S1 alongside. |

## Sound blocks and stops

I found no false rejection of a sound block or false statistical stop. Shuffled pairs passed. C8, I8, C9, S4, O and C4 crossed kernels. On both sides of the absolute `1e-9` tolerance, the closest tested values inside passed and the next representable values outside failed. Both intervals used the stored truth even when the local truth missed every interval.

Interrupting a private C7 pair after Parquet replacement and before JSON replacement left no finished block. Refitting reproduced every field except seconds. A third call reused the record. In a three-ID fixture, IDs 0–2 replayed from the start and failure 1 counted once.

A sound shard **can pause for the configured reserve**. With 20 CPU-hours recorded and four slots, a longest block of 900 wall seconds stopped dispatch at the 21-hour boundary. At 899 seconds dispatch continued. Interrupted work adds no recorded CPU time. Completed blocks remain usable.

## New minor

With no successes, `gates.csv`, `readings.csv` and `terms.csv` have only a `code` header. The old collector probe raised when it read `terms.draws` after collection. Preserve the usual empty-table columns for readers. The decision is correct and the CSVs can be regenerated from saved blocks. See `collect.out` and `empty.py` / `empty.out`.

## Design and scope

**No gate, law, size, seed or cell moved.** The totals remain 340,000 pilot and 416,000 declared pairs. The eight shards partition 6,800 blocks into 850 each.

No pilot or study ran. I used synthetic fixtures and private C7 pairs. I tested two OpenBLAS kernels on one machine. Windows import passed. I used a memory stand-in and simulated workers. I could not verify live Linux limits, eight-machine timing, absent study artifacts or the future page. All three worktrees were clean.

## Commands and evidence

I used `git rev-parse HEAD`, `git diff 05dc4009 d41222c4`, `git diff --check 05dc4009 d41222c4`, `git status --short`, `Get-Content` and `Select-String`. I copied the second-reading scripts into `scratch/`. `adapt.py` updates fixtures, expected refusals, thread settings and the private seed. The replay checks the library import and writes matching `.out` files. `targeted.py` selects the repair tests with a single pytest worker and a fresh temporary directory.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OMP_NUM_THREADS=$env:NUMEXPR_NUM_THREADS='1'
$env:TEMP=$env:TMP="$(Resolve-Path tmp)"
& env/Scripts/python.exe -B scratch/adapt.py
. ./scratch/replay.ps1
& env/Scripts/python.exe -B -u scratch/replay.py empty variations witness
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& env/Scripts/python.exe -B -u scratch/replay.py targeted
& env/Scripts/python.exe -B -u scratch/replay.py reserve
```
