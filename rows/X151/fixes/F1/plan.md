# X151-F1 fix plan: read the effective number of clusters, not the raw count

Rev 1, 2026-12-06. Finding [X151-F1](../../../../external-review/library-audit-2026-12-06/findings/X151-F1.md)
(blocker, fix table 1b). Evidence: study S1 (`rows/X151/studies/S1-cluster-mass/result.md`).
Theory: [sources-1.md](../../sources-1.md), read first-hand.

## 1. The defect in one paragraph

Every clustered interval floor, status and t reference reads `J`, the count of positive-mass
clusters (`fewest_clusters`, `cluster_reference_df`, `cluster_inference_status`, `_support.py`).
The cluster-robust variance is consistent only when no cluster holds a non-vanishing share of the
mass: Hansen and Lee (2019), Assumption 2 (6) and Theorems 3 and 4, need `max_g n_g^2 / n -> 0`,
and Assumption 1 (`sum_g n_g^2 / n^2 -> 0`) is necessary even for the WLLN. Carter, Schnepel and
Steigerwald (2017) show that the effective number of clusters `G*`, not `G`, governs the t-test.
S1 shows the failure: one cluster with 50% to 90% of the rows covers 0.89 to 0.47 while reading
`supported`.

## 2. The fix

**2.1 One quantity.** A new `effective_clusters(cluster, *, weights=None, rows=None, strata=None)`
in `inference/cluster.py` returns `J* = (sum_g m_g)^2 / sum_g m_g^2` over the positive-mass
clusters of the rows an estimate reads, with `m_g` the cluster's weight mass (its row count when
unweighted); with strata, the smallest per-stratum value, as `fewest_clusters` does. `J*` is
CSS's `G*(0)` for a mean (the constant "regressor", identity within-cluster covariance; derivation
in sources-1), so it equals `J` exactly at equal masses and falls below it otherwise. It is a float.

- Why `G*(0)` and not CSS's feasible `G*_A` (within-cluster correlation 1, gamma_g proportional
  to m_g^2): `G*_A` flags designs that S1 measured as calibrated (four clusters of 15%: `G*_A`
  about 4, coverage 0.92 to 0.93; `G*(0)` 10.9) and is called conservative by its authors. `G*(0)`
  is the Hansen and Lee quantity (`sum m_g^2 / (sum m_g)^2 -> 0`). Plan review to confirm.
- Why mass and not the estimand's denominator mass (treated mass for `att`): the curve of every
  estimand is summed over all rows of a cluster; the denominator-mass rule already exists for the
  fold-evaluated refusal (`unequal_positive_cluster_mass`). Open question for the plan review: does
  an `att` with one cluster holding most treated rows need the treated-mass `J*`? Default here:
  take the smaller of the total-mass and the denominator-mass `J*` for `att` and `atc`.

**2.2 Where it is read.** `J*` replaces the raw count in every place the count gates inference:

| rule | now | after |
| --- | --- | --- |
| no interval (`no_cluster_variance_plugin`) | `J < 3` | `J* < 3` |
| few-cluster status, experimental | `J <` the fit's floor (10, 20, or a family's measured floor) | `J* <` that floor |
| t reference | `J < 40`, df `J - 2` | `J* < 40`, df `J* - 2` (a real df; `scipy.stats.t` takes it) |
| fold-evaluated df | `J - V` | `J* - V` |
| support-key dependence tier (`_support.py:581`, `:721`) | count | `J*` |
| replicate df cap "positive-weight PSU groups minus 1" | groups | `J*` of the PSU groups minus 1 |
| summaries | "J clusters" | "J clusters (effective J*)" whenever `J* < 0.95 J`, with one note sentence |

`FEW_CLUSTER_THRESHOLD`, the floors and `MINIMUM_T_REFERENCE_CLUSTERS` keep their values (red-cell
rule: no floor moves). Only the quantity compared changes. The callers are listed by
`grep -rn "fewest_clusters(\|cluster_reference_df(\|cluster_inference_status(" src/`: point TMLE
(`estimators/tmle.py`, `base.py`, `_point_summary.py`), `effect_curves.py`, `exposure_ranking.py`,
`inference/{influence,replicate,results,multiplier}.py`, the longitudinal estimator, structural
and blip summaries. Each switches through the two central functions, so no caller keeps its own count.

**2.3 What S1 says the fix gives** (computed from S1's table, to be measured by the study):
`giant0.9` (`J*` 1.2) withholds the interval; `giant0.7` (2.0) withholds it; `giant0.5` (4.0)
reads experimental with t(2); `giant0.3` (11.1) and `fewlarge` (10.9) read supported on t(9) and
t(8.9); `tenlarge` (36.4) on t(34.4); equal sizes unchanged.

**2.4 Why not correct the variance instead.** A leverage correction (S1's `se_lev`) does not
repair share 0.9 (coverage 0.71 to 0.77) or the `re` law at 0.5 (0.886): a dominant cluster's own
variance cannot be estimated from one draw (Hansen and Lee, Assumption 1 is necessary). A
correction alone could not carry `supported` there; the effective count is the honest gate. A
wild cluster bootstrap (DMN) is not a TMLE-family change and DMN Figure 3 shows it fails too at
half the sample in one cluster.

## 3. Steps

1. **Inventory (before code).** A script over every registered study with `cluster=`
   (`grep -l cluster tests/studies/*.py`) computes `J` and `J*` per cell at its declared n and
   lists the cells whose status, df or support tier would move. A study whose result moves is
   regenerated after the fix (CLAUDE.md "Regenerate only the studies whose results a
   result-determining change can move"); one whose cells all have equal masses does not move.
   The plan review reads this list before implementation.
2. **Code.** `effective_clusters`; switch the two central functions and `_support.py`; summaries;
   docstrings. Unit tests: `J* == J` at equal masses (exact, sizes 1 to 6 and weighted equal
   masses), the S1 designs' `J*` by hand, strata minimum, zero-mass clusters, the df on a real
   value, and a **deliberate-mutation witness**: a test that fails when `fewest_clusters`' raw count
   is read in place of `J*` (giant0.5 design reads `supported` under the mutation).
3. **Registered study `cluster-mass-concentration`.** Declared in `tests/studies/`, law and
   designs from S1 (iid and `re`, shares 0.1 to 0.9, fewlarge, tenlarge, equal controls, and a
   realistic Poisson-size design), default cross-fitted TMLE ATE and arm means, correctly
   specified learners. Gates: every cell that reads `supported` passes the SE-ratio band and
   coverage rule of `guide/studies.md` at its reported reference; the cells that now withhold or
   read experimental are reported; the mutation control (raw count) must fail on `giant0.5`. Opus
   medium design review first; runs on Sonnet runners if over an hour.
4. **Docs.** `inference.md` "Clusters", "Unequal cluster sizes", "Few clusters";
   `natural-extension-verdicts.md` (g) (cite Hansen and Lee and CSS; the bounded-size condition is
   now checked through `J*`); `replicate-weights.md` "Conditions"; `data-design.md` one plain
   sentence; `scope-and-refusals.md` if a status text changes; the docs-impact tool's list.
5. **Regenerate** the studies step 1 lists, once, after the code lands; then the PR, CI, admin
   merge.

## 4. Out of scope

Leverage-adjusted or bootstrap variances; a family-specific `J*` floor (the floors keep their
measured values); multi-way clustering.
