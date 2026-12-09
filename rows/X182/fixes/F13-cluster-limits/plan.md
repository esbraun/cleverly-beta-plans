# X182-F13 fix plan: every clustered row declares the cluster sizes it measured

Rev 3, 2026-12-09 (review 1 remediated: [review-1.md](review-1.md); review 2 clean, its minors applied: [review-2.md](review-2.md)). Finding: [X182-F13](../../../../external-review/library-audit-2026-12-06/findings/X182-F13.md)
(major, label). Builds on #1099 (`claude/x182-f8-study`, T12 and `large_clusters`); branch from
main once #1099 merges, else from that branch. Labels only: no study, threshold or seed moves.

## Rule

A clustered fit reads a row only when its clusters are no more unequal than the clusters the
row's licensing cells drew. Cluster-robust variance (sandwich over clusters, normal or t(J - 2)
reference) is consistent as the largest cluster's share of the information vanishes; at finite J
its accuracy depends on J (the dependence tier, unchanged) and on how unequal the clusters are,
not on the raw row count, so equal clusters of 11 on a row measured at 10 stay covered (review 1,
finding 1). The size condition is the imbalance, read two ways:

- by rows: rows in the largest positive-mass cluster over the mean rows per positive-mass
  cluster;
- by weight: the largest cluster's positive weight mass over the mean mass per cluster (equal to
  the row imbalance when the fit is unweighted; T10.cluster_average and
  T-case-control.design-ii are weighted rows, review 1, finding 3).

Both are 1.0 for equal, equally weighted clusters. A fit is covered when each of its two numbers,
rounded to two decimals, is at most the row's declared number, which is the realised maximum
rounded up to two decimals. Rounding uses `math.ceil(x * 100 - 1e-9) / 100` for the declared limit and decimal half-up
(`Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)`) for the fit, never Python's `round`,
whose banker's rounding on binary floats makes the edge tests flaky. Together they widen a row
by less than 0.015 of the mean above its realised maximum. The point is that an equal-size fit
with one row dropped in cleaning keeps its equal-size row: 18 / 17.99 = 1.0006 reads 1.00. That
holds from about 200 rows; an equal-5 fit at J = 40 with one row dropped (5 / 4.975 = 1.005)
reads 1.01 and goes experimental.

Definitions, over clusters j with positive weight mass W_j = sum of w_i over the rows of j:
by_rows = max_j n_j / mean_j n_j, where n_j counts the rows of j with w_i > 0 (zero-weight rows
add nothing to the sandwich); by_weight = max_j W_j / mean_j W_j (each maximum taken on its own,
not at the cluster that is largest by the other measure).

Imbalance, not #1099's share, is the statistic because it is comparable across cluster counts:
on the t tier a share of 1/3 measured at J = 10 must not license J = 39 (imbalance 13), while at
J >= 40 share = imbalance / J, so T12's imbalance bound implies #1099's share bound at J = 40.
#1099's DOMINANT witness `(18,) + (2,)*39` has imbalance 7.5 against T12's 2.61 and still reads
experimental. The measured largest cluster is not keyed; each row's limits text states it.

## Mechanism (`_support.py`, `_support_rows.py`)

1. Replace `LARGE_CLUSTERS`, `MEASURED_CLUSTER_ROWS`, `MEASURED_CLUSTER_SHARE` and
   `_large_clusters` with `_cluster_imbalance(data) -> tuple[float, float] | None`: `None`
   without a cluster column or with a replicate design; else `(by_rows, by_weight)` over the
   clusters with positive weight mass (the clusters `_positive_mass_clusters` counts), defined
   and rounded as in Rule. With baseline strata, take the maximum of each number over the whole
   fit and each stratum, matching `fewest_clusters`, which reads each stratum because each
   per-stratum estimate has its own sandwich.
2. `_with_dependence` (`_support.py:638`) adds the option `cluster_size=(by_rows, by_weight)`
   whenever the tier is `clustered` or `t`. Its four callers are `point_key`,
   `longitudinal_key`, `structural_key` and `blip_key`; the implementation confirms each passes
   the data whose clusters the interval reads.
3. `cluster_size` joins `RANGE_OPTIONS`, and `option_covered` holds when each fit number is at
   most the row's. Unlike `tilt_ratio` and `rr_delta`, it is required on both sides:
   `options_covered` drops a row-only range option only for those two, so a clustered row that
   holds `cluster_size` covers no fit key that lacks it (a builder that skipped
   `_with_dependence`), and a row that lacks it covers no fit that holds it. `_named_axis`'s
   matching skip for row-only range options gets the same exception.
4. Rows declare limits in one table `CLUSTER_LIMITS: dict[str, tuple[float, float]]` in
   `_support_rows.py`, keyed by exact row id with no inheritance from a parent (rows_over
   variants such as T10.* and G26.clusters_20 / clusters_200 cite different cells), applied where
   row keys are built.
5. `range_reason` gains a sentence: "The fit's largest cluster is {by_rows} times the mean
   cluster size ({by_weight} times the mean weight); the nearest row's study measured clusters up
   to {row by_rows} times the mean ({row by_weight} by weight)." `axis_words`, the nested
   function in `plain_support_reason` (`_summary/_estimates.py:124`), prints option names
   verbatim inside "estimator options (...)"; add a small option-name map (`SUPPORT_OPTIONS` in
   `_summary/vocabulary.py`) so `cluster_size` reads "cluster sizes", outside the "estimator
   options" phrase, with a rule for a mixed list ("cluster sizes and estimator options
   (n_folds=5)"). Tests cover the plain reason alone and mixed, and that the decimals survive the
   reason regexes. The `large_clusters` vocabulary entry
   goes.
6. T29.clustered drops `large_clusters` and declares `(1.0, 1.0)`; T12 declares its realised
   `(2.61.., 2.61..)` rounded up.
7. Remove every `large_clusters` reference: `docs/technical-reference/inference.md:538`,
   `method-evidence/clustered-in-sample-tmle.md:268`,
   `method-evidence/missing-outcome-attributable-effects-tmle.md:281`, the T12 limits text
   (`_support_rows.py:497,524`), `tests/unit/test_support_surfaces.py:44`,
   `tests/unit/test_support_label.py:733`; then run `docs_impact` for the rest.

## Limits (realised maxima over registered replicates; by rows, by weight)

| Row(s) | Licensing cells' law | measured largest | imbalance |
|---|---|---|---|
| T10.unweighted | `clustered_binary` equal 10; uniform 2..18 cells, J = 200 | 18 | ~2.08 |
| T10.cluster_average, D04 | uniform 2..18, J = 200 (T10.cluster_average weighted 1/n_j: weight imbalance 1.0) | 18 | ~2.08 |
| T10.fold_evaluated | `cluster_robust_fold_evaluated_cluster_covariate`, equal 30, J = 40 | 30 | 1.0 |
| T11.in_sample, T11.stacked, T11.fold_evaluated, D05 | equal 10 and uniform 2..18, J = 10/20/30 | 18 | 3.33 |
| G06 | `few_cluster_reference/ltmle_in_sample`, uniform 2..18 at J = 20/30 only (`LTMLE_MINIMUM_CLUSTERS = 20`) | 18 | ~2.56 |
| T12 | uniform 2..18, J = 40/60/100 | 18 | ~2.61 |
| T37.clustered | equal 10, J = 200 | 10 | 1.0 |
| T37.few_cluster | equal 34, J = 30 | 34 | 1.0 |
| T42.clustered, T42.clustered_equal_sizes | 5 + Binomial(10, expit(1.5 z)), J ~ 200 (both cite the unequal cell; unequal learned-rule fits also carry `unequal_clusters`, which keeps them off the equal-sizes row) | 15 | ~1.64 |
| T29.clustered, C10.clustered | equal 20, J = 100 | 20 | 1.0 |
| AI.known_clustered, AI.points_clustered | uniform 2..18, J = 200 | 18 | ~2.08 |
| T49.clustered | equal 5, J = 800 | 5 | 1.0 |
| T-case-control.design-ii | matched sets of 3, weighted (by-weight number from the recompute) | 3 | 1.0 (rows); by weight: recompute |
| G05.cross_fitted | equal 40, J = 100 | 40 | 1.0 |
| G05.in_sample | equal 25, J = 60 | 25 | 1.0 |
| G07 | equal 40, J = 20/30 | 40 | 1.0 |
| G16, G31.clustered, G31.clustered_per_horizon | equal 80, J = 25 | 80 | 1.0 |
| G26.clusters_200 | equal 10, J = 200 | 10 | 1.0 |
| G26.clusters_20 | equal 100, J = 20 | 100 | 1.0 |
| G34.clustered, G44.law_c | equal 10, J = 800 | 10 | 1.0 |
| G42.clustered | equal 10, J = 200 | 10 | 1.0 |

The table is the inventory to check, not the source: each row's limits come from the cells its
`evidence` cites, recomputed through each study's own draw function (sizes are not always the
first draw: T42 draws its cluster effects first from the cell's seed stream and its sizes after
them from the same stream, and `clustered_longitudinal_laws` draws sizes from the child stream
`[seed, 7, 0]`). The test computes each limit by running `_cluster_imbalance` itself on each
drawn cell's data, strata and weights included, so the fit and the row read one statistic (the
stratified rows at `_support_rows.py:3407` and `:3704` depend on it). Where a draw over every replicate is too slow for CI (T49 at
J = 800 has equal sizes by construction), the test reads the law's size rule and checks it against
the drawn data at replicate 0.

A registered cell of the same study that measured a wider law may join a row's licensing cells,
widening its limits, only if it is a gated cell (not a reported-only arm), it gates every kind
the row licenses (G05.cross_fitted also licenses a band from `simultaneous_coverage`), it sits in
the row's dependence tier, and every gate passes in the committed artifact. G07's `unequal40`
cells run at J = 20/30, so they can widen only the `t`-tier G07 row, and only if their coverage
gate passes (their design control reads cluster SE/SD 0.94 at J = 20). Adding a cell changes
`row.cells` and the evidence pages, which the PR updates. No new cell is run.

## Equal-size rows (decision for Eric)

About 20 rows measured equal sizes only (imbalance 1.0). Strictly, an unequal-size fit on them
reads experimental, which narrows many user-visible labels (G26, G34, G42, G44, T29, C10, T37,
T49, G16, G31, G05, G07 longitudinal and policy fits with unequal clusters). The two-decimal
reading keeps a fit with a few rows dropped in cleaning on its row. The alternative is a
theory-backed tolerance (for example imbalance up to 2 on rows measured at J >= 100), which no
cell measured. Recommendation: strict, by the project rule that a label rests on measurement;
the wider passing cells above recover part of it, and a later study can widen the rest. Put to
Eric on a decision card 2026-12-09; the implementation follows his choice and counts the
affected support cases in the PR body.

## Out of scope (stated for the reviewer)

- Cluster count inside a tier. A row measured only at J = 200 covers J = 40 to 199 under the
  `clustered` tier; the tier, not this fix, owns J, the t-tier rows bracket it, and row texts
  such as T42's already say "Fits with 40 to 199 clusters share the key". Imbalance keeps the
  share honest at the smallest J of the tier for rows measured at J near 40; for rows measured
  at J = 200 or 800 a fit at J = 40 with the same imbalance has a share five to twenty times the
  measured one. The plan review should judge whether that needs a `clusters` lower bound in the
  same option (cheap: a third number, fit J >= row smallest measured J); Rev 1 leaves it out
  because it would demote every 40-199 cluster fit on the large-J rows. Review 1 agreed; filed as
  [X182-F14](../../../../external-review/library-audit-2026-12-06/findings/X182-F14.md) with the
  second limit of max/mean below.
- Max/mean does not bound the spread of sizes: a mix of 1s and 18s at imbalance 2.08 has a
  coefficient of variation near 0.98 against 0.49 measured. Each row's limits text says the
  measured spread; an effective-cluster-count key is X182-F14's.
- Within-cluster correlation strength and cluster-level covariates: owned by each row's law
  text, not keyed.

## Tests

- `tests/unit/test_support_rows.py`, new class `TestClusterLimits` (replaces the
  `large_clusters` parts of `TestTheClusteredInSampleRowAtTheThreshold`, keeping its 40/39
  monotonicity tests):
  - every row with dependence `clustered` or `t` has a `CLUSTER_LIMITS` entry, and no entry
    names a missing or unclustered row;
  - for each entry, recompute the realised maxima by rows and by weight through the licensing
    cells' draw functions and seeds, and require the declared limit to equal the realised maximum
    rounded up to two decimals (a limit above what was measured is a silent widening);
  - every support case (`tests/studies/support_cases.py`) and one witness fit per key builder
    (`point_key`, `longitudinal_key`, `structural_key`, `blip_key`) with dependence `clustered`
    or `t` carries `cluster_size`;
  - witnesses on four representative rows (T10.unweighted cross-fitted, T11.in_sample at J = 10,
    T12, G42.clustered longitudinal): a fit at the limit reads the row `supported`; a fit just
    above it by rows reads experimental with the range sentence and the plain words "cluster
    sizes"; a weighted fit (T10.cluster_average) whose weight imbalance exceeds the limit while
    its row imbalance does not reads experimental;
  - equal clusters of 11 on G42.clustered and one row dropped from an equal-size fit both still
    read the equal-size row;
  - the X182-F13 witnesses (cross-fitted `(2000,) + (10,)*199`; in-sample `(18,) + (2,)*9`)
    read experimental;
  - mutation control: monkeypatch `_cluster_imbalance` to return `None` and require the two
    witnesses to read `supported` again, so the label change is this option's alone; a second
    control strips `cluster_size` from a fit key and requires it to match no clustered row (the
    both-sides rule);
  - `option_covered("cluster_size", ...)` doctest and unit cases at the rounding edge;
  - a stratified clustered fit takes the maximum over strata.
- The recompute test imports study modules: it joins its tier in `tests/tiers.py` and stays
  within `tests/ci-budget.json`.
- Shared-test edits (pre-approved; note in the PR body): `test_support_rows.py`,
  `test_support_label.py`, `test_support_surfaces.py`, and `tests/studies/support_cases.py`,
  whose clustered cases draw sizes from each row's licensing law (not tuned to pass); it gains a
  helper for unequal sizes, since its `np.arange(n) * clusters // n` (line 290) draws equal
  clusters only. No
  threshold or floor moves.
- Docs: `python -m tests.docs_impact --worktree`; reading-output "Read the support label" and the
  affected rows' limits text name the cluster-size condition and the measured largest cluster;
  release notes entry. Run `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`
  for any tutorial with an unequal clustered fit.
