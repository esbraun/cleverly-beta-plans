# X395 probes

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
