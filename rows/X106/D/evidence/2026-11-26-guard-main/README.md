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

## Results (11-26)

- Every cell ran: 36 + 658 + 635 + 32 rows, none failed, refused or OOM-killed (runner commits
  2f8d528a and 5996f140). The default-library gap probe at n 5,000 B 80 ran more than 3h50m on its
  first cell and was stopped (`gap-5000.log`); gap-20000 was skipped.
- `compare_rev9.py` (`compare_rev9.out`): current main peaks are 0.999 to 1.012 times rev 9's on
  every cell, and every count field rev 9 recorded is equal, except the family label of the
  separable cells (rev 9 recorded `hazard_one_node`, the fit input relabels them) and the
  default-bin `mtp` cells, which now route to the classifier families (known, `classifier.out`).
- `ratios.py` with main's constants (`ratios-fitted.out`) reproduces rev 9's fitted ranges exactly
  (minimum 1.34 to 1.35 per family, floor 1.32). `all_ratios.py` (`all_ratios.out`): the only rows
  below 1.32 are the default-library `gap` cells (0.998 `ipsi`, 1.158 `sdr`, 1.263 `ltmle`) and
  the out-of-range path cell at eight regimens (1.22), all as documented.
- Verdict: no non-refitted family moved; no refit.

Small gap probe (`runs-gapprobe.sh`, this thread, main 9525338b+; `gapprobe.out`): the default
library on the binned route reads 0.735 (n 1,000, 28 bins), 0.786 (2,000, 31), 0.886 (`sdr_mtp`
1,250, 30), and 0.599 and 0.606 at 80 bins (n 1,000 and 2,000). The uncounted bytes per pooled
row (n x bins x T) rise from about 100 at 30 bins to about 250 at 80, so the under-count deepens
with the bin count; the random forest and boosting candidates hold memory the guard does not count.

Second probe (`cases-gapprobe2-*.json`, this thread): n 1,000 at 40 bins reads 0.657 (145 uncounted
bytes per pooled row). The 160-bin cells (n 500 and 1,500) did not finish inside the two-hour
limit of a tracked task here and were stopped. Across 28, 40 and 80 bins the uncounted memory is
about 3.2 x bins bytes per pooled row, so it grows as n x T x bins^2, the shape of the pooled
hazard design (the random forest's float32 copy and the boosting's binned copy of it, by size).
