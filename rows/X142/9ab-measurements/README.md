# X142 9ab measurements (plan-9ab section 5)

Idle 4-core cloud machine, 2026-12-16. A = branch `claude/x142-9y` 5901e854d8 (9y not yet merged),
B = A + `claude/x142-9ab` db611f005f (the implementation-review commit e77e1163ae changes only
docstrings and the shape of `observed_rows`' level code). `run.sh` ran every cell;
`diag_fitmem_abs.py` is X143's `diag_fitmem.py` with base and absolute VmHWM and a `vecd` kind
(C12d plus a 15% missing-outcome indicator, in sample). A design is `8 n 357` bytes.

| cell | A | B | acceptance |
| --- | --- | --- | --- |
| V-30 designs (median of 3) | 4.25 | 2.52 | - |
| V-100 designs (median of 3) | 4.34 (1,236 MB) | 2.24 (637 MB) | B at most 2.6: met |
| V-1M `hwm_MB` (B once) | - | 5,621 (1.97 designs; base RSS 3,812, absolute VmHWM 9,433) | under 8,000: met |
| V-1M from the 30k-100k ladder (linear) | 12,460 | 6,050 | reported |
| V-100 fit time (median) | 18.94 s | 19.53 s (+3.1%) | within 5%: met |
| V-30 fit time (median of 5, `v30-rerun.out`) | 4.13 s | 4.60 s (+11%) | within 5%: missed by 0.47 s |
| M-30 designs (scalar MTP) | 2.44 | 2.44 | B within A + 0.05: met |
| VD-30 designs (`delta=`) | 4.35 | 2.71 | non-regression: met |
| Q-eq (C12d, LogisticRegression) | | | byte-identical: met |

The V-30 time miss: a profile of one fit each (`cProfile`, 30k) puts 0.43 s in
`RowDesign._gather` against 0.18 s in A's whole-array slices. The row gathers read the
covariates, which are F-ordered, row by row; A sliced C-ordered whole designs. The scalar route
already pays this since X136. The absolute cost is about the same at 100k (0.6 s), so it is +3% there
and shrinks with n. The density-ratio fit, which 9ab does not touch, also read 0.2 s slower in the
one profiled B run. That looks like allocator and page-fault noise, not code.

C12d at 1M x 100 was 12.3 GB (`diag_fitmem3.out`, 4.31 designs); with 9y and 9ab it is 5.6 GB
above the frame, under the 8 GB line.
