# X395 probes

## Rev 2

Use the environment below. The older commands below describe rev 1, including
its wider t. For rev 2 run these commands from this directory.

```
python revision.py
python check2.py
python inventory2.py
python timing.py
python refit.py 11 -11
python refit.py 12
python refit.py 16
python moves.py 500/555 500/1156 1000/212
python verify2.py
python ledger.py
```

`revision.txt` uses suffixes 0, 1 and 2 for today, rev 1 and rev 2.
Lengths are per-fit ratios to today. Rejection uses shown intervals.
`checks2.txt` contains both binomial grids and the fitted route checks.
Each shared-law line sums one batch of the X352 pilot. Columns are attempts,
finite positive base lengths, then coverage count, sum of log length factors
and rejection count for each reading in the order used in the review check.
The scripts reuse the original designs in memory and never launch their pools.

[Audit procedure, costs and limits](audit2.md). Use only disjoint refit
shards concurrently. Each resumes from its last complete batch. The guard
reserves CPU for imports and checking and stops at the budget of this run.
Use a fresh row copy for a new timing budget. Keep one numerical thread.

## Rev 1

Run with the library's src and root first on PYTHONPATH, no bytecode and
one numerical thread. Use Python 3.13 from the supplied environment.
Commands here run in this directory. Sample files append from the last
complete row. For a clean replication run the scripts alone in a fresh
directory at the same depth in the plans tree. The study audit uses that
layout and the adjacent library checkout.

```
python reproduce.py
python sample.py 300 low low2 middle equal upper edge mix high
python sample.py 350 s34 s36 s31 s38 s32 s35 s50 s52 reverse
python witness.py
python sample.py 3200 trial
python sample.py 30 known iid
python sample.py 3100 trial_15
python sample.py 800 small wide near tiny common rare_r
python sample.py 3200 trial_15b
python sample.py 3000 weak lowcontrol
python read.py rare rare_r small wide near tiny common
python compare.py full
python compare.py select
python compare.py oracle
python grid.py
python routes.py
python compare.py three
python compare.py oracle3
python audit.py
python replay.py tmle3
python replay.py tmle3_cvtmle
python classify.py
python targets.py
python size.py
```

Search, baseline and worst use read.py with the keys down the left.
The earlier full, select and oracle logs predate trial_15b. The first two
estimate the cost of applying the existing formula everywhere or only
above the sharper cutoff. The final switch is three, from |6a| > 3s.
Changed counts read eligibility for the switch, lengths and rejection
rates average over shown intervals. Above means the lower limit exceeds
truth. All means covered and shown divided by attempts. Each seed index
within a law uses its own draw, with the same fit read for all prototypes.
CPU seconds include the fit and extracting diagnostics, exclude imports.
Warnings in sample.py omit FutureWarning. Times vary.
