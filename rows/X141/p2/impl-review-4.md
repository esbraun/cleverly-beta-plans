# X141 part 2: implementation review 4 (direct Riesz memory guard)

Opus medium, 2026-12-18, read-only, on cleverly-tmle `claude/x141-p2` b07793c9f0..5cc6410738
(review 3's answers, the one-inner-fold block term, the shipped constants from 36 records:
margin 1.4, factor 2.75). Probes in the thread's scratch (`r4/probe_nocache.py`,
`r4/probe_single.py`). `test_riesz_memory_guard.py`: 22 passed; `fit.py` reproduces the shipped
constants.

Verdict: **not ready: 1 blocker, 2 majors, 6 minors.**

## Review 3 findings

| finding | status |
| --- | --- |
| B1 | Partly. The shape is fixed (per-member accumulators and triangles, exact floors, member cells, leave-one-cell-out margin), but `problems` is unidentified and no `inner_folds` variation was added (B1 below). |
| M1 | Resolved: preview and fit read one threshold; the test compares preview, refusal and an uncached fit. |
| M2 | Pages resolved; no release-notes entry (minor; the PR body carries it). |
| M3 | Mostly resolved; no refutation-refit or replicate spy (minor). |
| M4 | Mostly resolved; one policy copy missed (m1). |

## Blocker

**B1. Appendix fits run above the guard's own prediction when the block cache is dropped or
`inner_folds` grows.** Under `tuning="appendix"` every `(K+1)m` training problem is live, each
holding an unpacked `8p^2` Gram and a full-rank boundedness basis (`~16p^2` each, true
coefficient about 1). Every appendix grid cell kept its cache or had small `p`, so the cache
column `16 m n_train p` stood in for `16 p^2 (K+1) m` (n_train/p about 3 to 7, K fixed at 5);
the LP chose `problems` 0.17, `block` 1.65. Leave-one-cell-out cannot see the collinearity.
Measured (real fits, whole-fit VmHWM against the guard's spied `predicted`):

| configuration | measured | predicted | ratio |
| --- | --- | --- | --- |
| user-3376-appendix-m2, `max_memory_bytes=3.2e9` (cache dropped) | 2,043 MiB | 1,992 MiB | 0.975 |
| user-1729-appendix-m2, `inner_folds=20` (cached) | 2,401 MiB | 2,627 MiB | 1.09 |
| user-1729-appendix-m2, `inner_folds=32` (cached) | 3,375 MiB | 3,249 MiB | 0.96 |

A cache over 2 GiB is dropped at any budget, so the same holds with no budget. `inner_folds` has
no upper bound; the slope is about 85 MiB an inner fold against the guard's 41.5. Fix: hold
`problems` at 1 or more and refit with uncached-appendix cells (p 1,729 and 3,376) and
`inner_folds` 10 and 20 cells; read each record's inner folds instead of `INNER = 5`.

## Majors

**M1. The linear program's and eigendecomposition's terms are priced at 0.** Only two readings
(`ltmle-3-n2000`, p = 257) ran `linprog`, so `program`, `solver` and `transient` fit to 0 and the
guard's conservative `program=True` adds nothing. A one-member fit's real p^2 cost is about
61-68 p^2 (numpy `eigh`, dsyevd: a copy plus a 2p^2 workspace); the guard's unmargined p^2 mass
is 37.8 p^2; margined over real is 1.43 at p = 2,000, 1.06 at 4,000 and 0.99 at 6,000. Nothing
measures a declared basis wider than its rows or a wide singular-Gram node. Fix: floor
`transient` and `program` at 1; add a wide singular-Gram cell.

**M2. The block cache is decided on the maxima of `p` and `n_train`.** A narrower fold or node
can cache while the maxima together do not (ltmle-3-n30000: 865 columns at 8,106 rows, 344 at
27,000; maxima 374 MB, the 344-column node 149 MB). With a budget in [596 MB, 1.5 GB) the guard
prices 323 MiB margined without the cache, below its own 524 MiB model of the node that caches.
Fix: price each planned dictionary with its own counts and take the largest.

## Minors

- m1. A policy fit holds two observed-history copies (`history_columns` in `_nuisances` and in
  `point_history`); the count is `1 + m`.
- m2. The block term assumes equal inner folds; inner folds deal cluster units, so one can hold
  nearly every row.
- m3. The dropped-term test skips the zero-priced terms (`transient`, `program`, `solver`).
- m4. `np.ceil(x*100)/100` has no tolerance: a 1e-12 drift at a bound turns 1.0 into 1.01.
- m5. The Riesz page states neither the margin, the factor nor the 64 MiB floor; it lists the
  eigendecomposition and program among the terms while their coefficients are 0; "it is now
  checked" is change-log wording.
- m6. Review 3's n3 is still open: members counted from `len(self.policies)`.

Test gaming: none found. The `test_riesz_streamed.py` change is a legitimate fix.

## Answers

On cleverly-tmle `claude/x141-p2` 2c906153d0, with the program term revised in 9b0140045c and
44ba04f62c (review 5).

| finding | answer |
| --- | --- |
| B1 | Fixed. Six review cells added to `cases.py` (`REVIEW4_CELLS`: uncached appendix at 1,729 and 3,376 columns, `inner_folds` 10 and 20, theorem at k20, n = 6,000), so `problems` is identified apart from the cache; 42 records refit (`records.jsonl`). Every reading is covered before the margin. |
| M1 | Fixed. `transient` is `32 p^2` (eigh copy, eigenvectors, `dsyevd` workspace) at a floor of 1. The program is measured alone (`program.py`, `program.jsonl`, 17 cells to 4,096 columns) and, after review 5, checked when it runs instead of counted upfront. |
| M2 | Fixed. `largest_phase` prices each planned dictionary with its own columns, training rows and cache decision. |
| m1 | Fixed: policy history `8 n d (2 + members)`. |
| m2 | Fixed: a clustered stage's block holds every training row. |
| m3 | Fixed: the dropped-term test covers every term but `solver` (no reading exercises it). |
| m4 | Fixed: `ceil(x * 100 - 1e-9) / 100`. |
| m5 | Fixed: the Riesz page states the margin, the factor and the 64 MiB floor. |
| m6 | Fixed with m1 (members from the planned policies). |
