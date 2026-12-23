# X318 Give clustered SNMM intervals a reference for the clusters that decide them

Fix · priority proposed as S1, the level of X231 for a smaller shortfall · found while reading `snmm-near-floor` (X231)

## Evidence

`cluster_reference_df` (cleverly-tmle `src/cleverly/inference/cluster.py`) counts the effective clusters of the
whole fit. At 40 or more it returns the normal reference. A `StructuralNestedMean` coefficient can rest on far fewer.

In `snmm-near-floor` (cleverly-tmle `tests/canonical/snmm_near_floor/`, run at `2ab5edb8`), two ungated laws put about
six rows at the rare level in 200 clusters, 10,000 kept fits each. Every interval used the normal reference.

| cell | coverage | root-mean-square SE over SD | 95% point of the absolute t ratio | coverage on a t with 5 df |
| --- | --- | --- | --- | --- |
| `clustered_equal`, first blip | 0.893 | 0.993 | 2.57 | 0.950 |
| `clustered_equal`, modifier | 0.894 | 0.992 | 2.56 | 0.951 |
| `clustered_unequal`, first blip | 0.895 | 0.998 | 2.50 | 0.956 |
| `clustered_unequal`, modifier | 0.897 | 0.996 | 2.49 | 0.954 |
| the other four estimates of each law | 0.944 to 0.950 | 0.992 to 1.007 | 1.96 to 2.01 | 0.987 to 0.990 |

So the standard error is right and the reference is wrong, for some estimates of a fit and not for others. One df for the
whole fit cannot serve both. The t column is a reading of the committed rows, not a declared result.

The same study's weighted cells cover 0.940 and 0.941 with a right-sized SE. That gap is smaller and may share the
cause: the variance estimate varies more than its df allows.

The package documents this limit since X231 (the technical page, support rows `G42.clustered` and `G42.weighted`,
and the user guide). A thin cell warns.

## First step

Read how an unclustered fit gets its per-estimate df (`curve_t_reference` and the skew-widened t) and derive the
clustered analogue from cluster totals. A Satterthwaite df or the Bell and McCaffrey (2002) df are candidates;
check the primary sources. Then check whether other clustered estimators have the same gap when few clusters
decide one estimate. X238 covers population ATE inference when few sites respond.

## Acceptance criteria

- Each clustered SNMM estimate reads a reference for the clusters that decide it, and dense estimates of the same
  fit do not widen materially.
- A declared study gates clustered thin-cell coverage, with the fit-wide reference as its failing control. Its
  laws and seeds are not those of `snmm-near-floor`, which suggested the rule.
- The documented limits are updated with the result.
