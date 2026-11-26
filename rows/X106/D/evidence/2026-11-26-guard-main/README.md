# X106 D follow-up: the other longitudinal guard families on current main

Why: the refit review (`../../recal-review.md`, M5 and M6) found that every longitudinal guard
family other than the four refitted continuous ones (`ltmle`, `sdr`, `ipsi`, `hazard_*`, the
classifier families) is calibrated on J2d rev 9 runs, and main has moved since. It also found that
the default-library `gap` cells on the binned route read 0.74 and 0.89 from two cells of one shape.
Eric's rule is to settle both inside X106.

Cases: every rev 9 case of those families that completed (`cases-N.json`, built from the rev 9 fit
inputs of `recal.py`'s `OLD` list with the four refitted families removed): 36 at n 2,000
(classifier `dens` rows), 658 at 5,000, 635 at 20,000, 32 at 100,000. The gap probe
(`cases-gap-N.json`) runs `mtp` and `sdr_mtp` with the default learner library at T 2, R 2, F 3:
B 80 and 320 at n 5,000, and B 20 and 80 at n 20,000.

Run: `MAIN=<cleverly-tmle at main> PY=<python> ./runs-main.sh` (the D recal `grid.py`), on a cloud
runner; `main-head.txt` records the commit.
