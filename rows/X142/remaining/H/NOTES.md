# X142 part H working notes (not yet a brief)

Copied from plans 6e0b8606d97^ rows/X106/D/evidence/2026-11-25-j2d-recal/: cases.py, tfix.py,
grid.py, fit.py, fit_families.py, extbox.py, runs.sh, cases-{2000,5000,20000,100000}.json, and
X106's README as X106-README.md.

Smoke on main f1be1d38 (n 2,000): the X106 builders still run. The guard's width at T = 2 is
P + 3 (P = baseline columns), so widths 30, 60, 100 at T = 2 are P = 27, 57, 97.

X106's grid cost on the continuous families (sum of cell seconds): 2,000: 7,497 s; 5,000:
21,648 s; 20,000: 11,180 s (largest traced peak 11.0 GiB); 100,000: 1,869 s. About 11.7
CPU-hours before the new width cells. The default-library allowance cells ran 480 s at n 1,250,
width 5 (part_d/allowance.jsonl), so wide default-library cells need a cost pilot first.

Next: the cell list (width, T = 4 pair, allowance), a pilot of the largest cells, the design
review, then a runner brief.

## Pilot (main f1be1d38, n 20,000, T 2, R 2, 3 folds, P 97 so width 100, B 93; pilot-20000.jsonl)

| est | family | traced peak | seconds | draw / peak | predicted / peak | outside_range |
| --- | --- | --- | --- | --- | --- | --- |
| mtp | ltmle_continuous | 1.96 GiB | 157 | 0.92 | 1.24 | 100 design columns |
| sdr_mtp | sdr_continuous | 2.35 GiB | 378 | 0.91 | 1.22 | 100 design columns |

The guard's draw falls under the peak at width 100 (0.92; fitted cells read 1.35 to 1.96 times
MARGIN x draw), which is the missing width x bins term Part H adds. Both cells are cheap
enough that the width grid (36 cells at T 2, 6 at T 4) fits in about 3 CPU-hours.
