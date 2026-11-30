# X54 (l) confirmation (plan 5.1)

**Verdict: not confirmed.** No gating cell fails. Of the 112 gating cells, 98 read adequate and
14 read inconclusive. There are no defect rows: the largest gap between the package SE and the
recomputed cluster sandwich is 4.8e-16. Under the plan's outcome table (section 9, "inconclusive
or adequate everywhere"), nothing changes. S-l1's transfer cells, at R = 8,000, decide the
consequence.

## Run

- Code: `tests/studies/few_cluster_confirm.py` at cleverly-tmle `80ba97d3f` ("Add the share laws
  and the X54 (l) confirmation module", the PR 0 branch, #942). It ran with `src` from that
  commit and the declared seed, at 3,000 disjoint draws per cell.
- It ran as one cloud process with 3 jobs and finished at 06:47 UTC on 2026-11-30.
- Files:
  - `rows-0.csv.gz` (27 MB, one row per fit and estimate) stays in the thread's scratchpad and
    is not committed.
  - The summary files here come from `python -m tests.studies.few_cluster_confirm summarize`:
    `verdict.txt`, `readings.csv` (the 112 gating cells), `cells.csv` (all 224 cells with the
    diagnosis columns) and `paired.csv` (stacked against in-sample on the same draws).

## Readings

| fit | estimand | gated coverage, min to max | lowest oracle coverage | lowest coverage on $t_{J-2-1}$ |
| --- | --- | --- | --- | --- |
| in-sample, estimated $g$ | ATE | 0.881 to 0.941 | 0.936 | 0.905 |
| in-sample, estimated $g$ | ey0, ey1 | 0.909 to 0.938 | 0.934 | 0.914 |
| in-sample, known $g$ | ATE | 0.883 to 0.942 | 0.937 | 0.910 |
| in-sample, known $g$ | ey0, ey1 | 0.910 to 0.935 | 0.936 | 0.913 |
| stacked, estimated $g$ | ATE | 0.909 to 0.953 | 0.938 | 0.923 |
| stacked, estimated $g$ | ey0, ey1 | 0.923 to 0.945 | 0.932 | 0.925 |
| stacked, known $g$ | ATE | 0.901 to 0.948 | 0.936 | 0.921 |
| stacked, known $g$ | ey0, ey1 | 0.913 to 0.938 | 0.934 | 0.917 |

- Two cells come closest to failing. Both are the in-sample ATE on `unequal_share` at 6 clusters:
  - estimated mechanism: 2,644 of 3,000 hits (0.881), Holm p 0.054;
  - known mechanism: 2,650 of 3,000 hits (0.883), Holm p 0.176.
- The other 12 inconclusive cells read 0.900 to 0.914, which is the range the plan says the
  confirmation cannot resolve (0.909 reads inconclusive with probability 0.84).
- These two cells are the ones S-l1's transfer cells should watch. The plan's power to confirm a
  single cell at 0.88 is 0.36, so a true coverage near 0.88 is not ruled out here.
- (i) The oracle interval covers at 0.932 or above in every gated cell. (ii) The package SE runs
  below the empirical SD on the in-sample fit (SE/SD about 0.87 to 0.94), while the stacked fit
  reads about 0.95 to 1.05. So the shortfall is finite-sample, the cluster sandwich on estimated
  nuisances. It is not a defect.
- (iv) At 10 clusters, drawing $V$ per row instead of per cluster leaves coverage within about
  0.02 of the cluster-level law, and slightly lower on `unequal_share` (in-sample ATE 0.919 per
  cluster against 0.902 per row). So the shortfall does not need a covariate that is constant
  within clusters. Plan section 10 item 1, a law-specific axis, is not reached.
- (v) On $t_{J-3}$ every gated cell reads 0.905 or above.

## Lost fits

26 of 168,000 fits were lost, all at 6 clusters: 24 on `unequal_share` and 2 on `equal10_share`.
Each lost fit is a GLM `DataError` at separation or a singular information matrix, the library's
own refusal on a tiny cell. The cell readings count a lost fit as a draw that missed.
