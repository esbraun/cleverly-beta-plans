# X182-F13 fix plan: every clustered row declares the cluster sizes it measured

Rev 1, 2026-12-09. Finding: [X182-F13](../../../../external-review/library-audit-2026-12-06/findings/X182-F13.md)
(major, label). Builds on #1099 (`claude/x182-f8-study`, T12 and `large_clusters`); branch from
main once #1099 merges, else from that branch. Labels only: no study, threshold or seed moves.

## Rule

A clustered fit reads a row only when its cluster sizes lie inside the sizes the row's licensing
cells drew. Cluster-robust variance (sandwich over clusters, normal or t(J - 2) reference) is
consistent as the largest cluster's share of the information vanishes; its finite-J accuracy
depends on how unequal the clusters are, which every clustered study controlled by its law. So
"a setup like the fit" needs both the cluster count (the dependence tier, unchanged) and the
cluster sizes (new). Two numbers carry the sizes:

- `largest`: rows in the largest positive-mass cluster;
- `imbalance`: `largest` over the mean rows per positive-mass cluster (1.0 for equal sizes).

Imbalance, not #1099's share, is the second number because it is comparable across cluster
counts: on the t tier a share of 1/3 measured at J = 10 must not license J = 39 (imbalance 13),
while at J >= 40 share = imbalance / J, so a row's imbalance bound implies #1099's share bound at
its smallest J. #1099's DOMINANT witness `(18,) + (2,)*39` has imbalance 7.5 against T12's
measured 2.61 and still reads experimental.

## Mechanism (`_support.py`, `_support_rows.py`)

1. Replace `LARGE_CLUSTERS`, `MEASURED_CLUSTER_ROWS`, `MEASURED_CLUSTER_SHARE` and
   `_large_clusters` with `_cluster_size(data) -> tuple[int, float] | None`: `None` without a
   cluster column or with a replicate design; else `(largest, imbalance)` over clusters with
   positive weight mass, each counted at its full row count (the same clusters
   `_positive_mass_clusters` counts). Stratified designs read the whole data, not per stratum
   (the interval is one sandwich over all clusters).
2. `_with_dependence` (the one place all four key builders read dependence, `_support.py:638`)
   adds the option `cluster_size=(largest, round(imbalance, 6))` whenever the tier is
   `clustered` or `t`. Point, longitudinal, survival and policy keys all get it there; the
   implementation confirms each caller (`:2074`, `:2457`, `:2557`, `:2635`) passes the data whose
   clusters the interval reads.
3. `cluster_size` joins `RANGE_OPTIONS`; `option_covered` holds when fit `largest <= row
   largest` and fit `imbalance <= row imbalance`, each with `_RANGE_SLACK`. Because a range
   option the fit holds and the row lacks fails `options_covered`, a clustered row that forgot to
   declare limits matches no clustered fit: the condition is hard by construction, and a test
   pins that every row with dependence `clustered` or `t` declares it.
4. Rows declare limits through one table `CLUSTER_LIMITS: dict[str, tuple[int, float]]` in
   `_support_rows.py`, keyed by row id, applied where row keys are built (variants made by
   `rows_over` inherit their parent's entry unless listed). The value is the maximum over the
   registered replicates of the row's licensing cells, rounded up at the sixth decimal.
5. `range_reason` gains a sentence: "The fit's largest cluster holds {largest} rows, {imbalance}
   times the mean; the nearest row's study measured at most {row largest} rows and {row
   imbalance} times the mean." `differing_axis` already names a range option by name. Vocabulary:
   `large_clusters` goes; `cluster_size` enters (`_summary/vocabulary.py`).
6. T29.clustered drops `large_clusters` and declares `(20, 1.0)`; T12 declares `(18, 2.61...)`.

## Limits (measured maxima over registered replicates)

| Row(s) | Licensing law | largest | imbalance |
|---|---|---|---|
| T10.unweighted, T10.cluster_average, T10.fold_evaluated, D04 | uniform 2..18, J = 200 (plus equal 10; equal 30 at J = 40 for the cluster-covariate cell) | 30 | ~2.08 |
| T11.in_sample, T11.stacked, T11.fold_evaluated, D05, G06 | equal 10 and uniform 2..18, J = 10/20/30 | 18 | 3.33 |
| T12 | uniform 2..18, J = 40/60/100 | 18 | ~2.61 |
| T37.clustered | equal 10, J = 200 | 10 | 1.0 |
| T37.few_cluster | equal 34, J = 30 | 34 | 1.0 |
| T42.clustered | 5 + Binomial(10, expit(1.5 z)), J ~ 200 | 15 | ~1.64 |
| T42.clustered_equal_sizes | same cell (equal sizes by theory) | 15 | 1.0 |
| T29.clustered, C10.clustered | equal 20, J = 100 | 20 | 1.0 |
| AI.known_clustered, AI.points_clustered | uniform 2..18, J = 200 | 18 | ~2.08 |
| T49.clustered | equal 5, J = 800 | 5 | 1.0 |
| T-case-control.design-ii | matched sets of 3 | 3 | 1.0 |
| G05.cross_fitted | equal 40, J = 100 | 40 | 1.0 |
| G05.in_sample | equal 25, J = 60 | 25 | 1.0 |
| G07 | equal 40, J = 20/30 | 40 | 1.0 |
| G16, G31.clustered, G31.clustered_per_horizon | equal 80, J = 25 | 80 | 1.0 |
| G26.clusters_200 | equal 10, J = 200 | 10 | 1.0 |
| G26.clusters_20 | equal 100, J = 20 | 100 | 1.0 |
| G34.clustered, G44.law_c | equal 10, J = 800 | 10 | 1.0 |
| G42.clustered | equal 10, J = 200 | 10 | 1.0 |

The implementation recomputes every "~" value from the study seeds (sizes are the first draw of
each replicate) and writes the exact figure; where a row's cells mix laws, the table takes the
maximum of each number separately (T10's 30 comes from its equal-30 cell, its 2.08 from the
uniform cells). Each row's limits must be read from the cells the row's `evidence` cites, not
from the study as a whole; the table above is the inventory to check, not the source.

A registered cell of the same study that measured a wider law and passes (G05 and G07
`unequal40`, uniform 10..70) may join a row's licensing cells, widening its limits, only if every
property gate of that cell passes in the committed artifact and the row's limits text says so.
No new cell is run.

## Equal-size rows (decision for Eric)

About 20 rows measured equal sizes only (imbalance 1.0). Strictly, an unequal-size fit on them
reads experimental, which narrows many user-visible labels (G26, G34, G42, G44, T29, C10, T37,
T49, G16, G31, G05, G07 longitudinal and policy fits with unequal clusters). The alternative is a
theory-backed tolerance (for example imbalance up to 2 on rows measured at J >= 100), which no
cell measured. Recommendation: strict, by the project rule that a label rests on measurement;
the wider passing cells above recover part of it, and a later study can widen the rest. Put to
Eric on a decision card 2026-12-09; the implementation follows his choice.

## Out of scope (stated for the reviewer)

- Cluster count inside a tier. A row measured only at J = 200 covers J = 40 to 199 under the
  `clustered` tier; the tier, not this fix, owns J, the t-tier rows bracket it, and row texts
  such as T42's already say "Fits with 40 to 199 clusters share the key". Imbalance keeps the
  share honest at the smallest J of the tier for rows measured at J near 40; for rows measured
  at J = 200 or 800 a fit at J = 40 with the same imbalance has a share five to twenty times the
  measured one. The plan review should judge whether that needs a `clusters` lower bound in the
  same option (cheap: a third number, fit J >= row smallest measured J); Rev 1 leaves it out
  because it would demote every 40-199 cluster fit on the large-J rows.
- Within-cluster correlation strength and cluster-level covariates: owned by each row's law
  text, not keyed.

## Tests

- `tests/unit/test_support_rows.py`, new class `TestClusterLimits` (replaces the
  `large_clusters` parts of `TestTheClusteredInSampleRowAtTheThreshold`, keeping its 40/39
  monotonicity tests):
  - every row with dependence `clustered` or `t` has a `CLUSTER_LIMITS` entry, and no entry
    names a missing or unclustered row;
  - for each entry, recompute the realised `largest` and `imbalance` from the licensing cells'
    study modules and seeds, and require the declared limit to equal the realised maximum (not
    exceed it: a limit above what was measured is a silent widening);
  - witnesses on four representative rows (T10.unweighted stacked, T11.in_sample at J = 10,
    T12, G42.clustered longitudinal): a fit at the limit reads the row `supported`; a fit one row
    above `largest`, and one above `imbalance`, reads experimental with the range sentence;
  - the X182-F13 witnesses (cross-fitted `(2000,) + (10,)*199`; in-sample `(18,) + (2,)*9`)
    read experimental;
  - mutation control: monkeypatch `_cluster_size` to return `None` and require the two witnesses
    to read `supported` again, so the label change is this option's alone;
  - `option_covered("cluster_size", ...)` doctest and unit cases at the slack edge.
- Shared-test edits (pre-approved; note in the PR body): `test_support_rows.py`,
  `test_support_label.py` and `test_support_surfaces.py` fixtures whose clustered fits change
  key; any pinned key repr. No threshold or floor moves.
- Docs: `python -m tests.docs_impact --worktree`; reading-output "Read the support label" and the
  affected rows' limits text name the cluster-size condition; release notes entry.
