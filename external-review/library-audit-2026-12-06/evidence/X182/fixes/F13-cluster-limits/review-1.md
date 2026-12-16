# X182-F13 plan review 1 (Opus medium, 2026-12-09, on Rev 1 at 5fdfe5d)

Verdict: not clean (3 majors). Disposition of each finding in Rev 2:

1. major, `largest` is not a condition cluster-robust inference needs: adopted. The key holds
   imbalance only; the measured largest cluster stays in each row's limits text.
2. major, hard in one direction only (a fit key without the option matched every row): adopted.
   `cluster_size` is required on both sides; the row-only allowance stays for `tilt_ratio` and
   `rr_delta`. Callers named correctly (`point_key`, `longitudinal_key`, `structural_key`,
   `blip_key`); a test per builder.
3. major, weighted clusters: adopted. The option holds the imbalance by rows and by positive
   weight mass.
4. minor, limits inventory errors (T10.fold_evaluated, T10.unweighted/cluster_average/D04,
   T42.clustered_equal_sizes, "sizes are the first draw"): adopted.
5. minor, stratified fits: adopted (maximum over the whole fit and each stratum).
6. minor, cluster count within a tier and max/mean vs size spread: agreed out of scope; filed as
   X182-F14 rather than prose only.
7. minor, plain reason words: adopted (`axis_words` entry "cluster sizes").
8. minor, wider passing cells: adopted with the tighter terms.
9. minor, `support_cases.py`, tiers and budget, notebooks: adopted.
10. nit, explicit `large_clusters` references: adopted.
- Equal-size brittleness (1.0 plus 1e-9): adopted as a comparison at two decimals (see Rule).
- Limits keyed by exact row id, no inheritance: adopted.
