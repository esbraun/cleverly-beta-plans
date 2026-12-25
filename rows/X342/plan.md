# X342 plan: support scopes wider than their studies
Rev 1, 2026-12-25

Code is cited at cleverly-tmle `36006ebb`. The tests of X330 part B are cited at `1bc3063d` (branch
`claude/project-thread-81yrvy`), in `tests/unit/test_support_scope_sources.py`, called "the scope test" below. X330 part A splits
`_support_rows.py`, so the implementer finds each table by name and not by line.

## 0. Sources read

No paper. The row changes no estimator, standard error or critical value. Read first-hand: the registry, the classifier, the scope
test, the committed `properties.csv` of each study named here, and Eric's decision of 2026-12-15 in
[decisions](../../guide/decisions.md): a clustered row covers only what its cells measured, and no tolerance is argued from theory.

## 1. Scope

| scope | what a fit reads today | decision |
| --- | --- | --- |
| `G08.in_sample`, `t` band over stochastic plans | reproduced: `supported` on 3 of 3 draws | **study** S1. The scope stays if it passes |
| `G08.cross_fitted`, the same | reproduced: `experimental` on 3 of 3 draws, because the row declares no level of a stochastic plan | **narrow** the band to static plans. No label changes |
| `C11.binary`, ratios in a fit that holds P4 | reproduced: `supported` | **keep**. The numbers are the same with and without P4, and a test pins that |
| `T31`, bootstrap for a fit that holds P2 or P3 | reproduced: the ATE reads `supported`, all other targets `experimental` | **keep**, on the same ground |
| `T12`, 3 columns on 40 clusters | reproduced: 44 to 78 clusters read `supported` when treatment shares differ and vary within clusters. Clusters treated whole read `experimental` below 80 | **study** S2. The pair stays if it passes, and rises if it fails |

Found on the way and fixed here: the limits of `T12` quote coverages from before two corrections (section 3, item 5).

**The rule for `C11.binary` and `T31`.** A study's label belongs to a number. When a fit reports the same number, bit for bit, whether
or not other targets are requested, the study of the smaller request measured the number of the larger one. Narrowing would then give
one number two labels, depending on what was printed beside it. The rule needs equality of the estimate, the standard error and both
limits. It never applies to a band, whose critical value depends on every member. That is why `G08` needs a study.

Out of scope: the narrower-than-study labels in [findings](findings.md); a cross-fitted stochastic `t` band, which would also need the
levels of a stochastic plan measured; T01.binary, which restricts the bootstrap to P1 and so is narrower than this rule allows.

## 2. Theory

No estimand, influence curve or remainder changes, and no new interval ships. The linear-remainder check does not apply.

- **`C11.binary`.** The stack solves one system per arm. `ey_obs` adds the equation `w (Y - psi_obs)`, which reads no other parameter,
  and `par` and `paf` are smooth maps of `psi_obs` and the reference arm mean (`src/cleverly/estimators/ctmle.py:982`). So the arm
  means, and the ratios built from them, cannot move. Checked on 12 draws of the study's law at n = 500 and 1,500: the largest
  difference in the estimate, standard error and limits of `ey0`, `ey1`, `ate`, `rr` and `or` is exactly 0
  ([script](pilot/c11.py)).
- **`T31`.** A refit draws the same rows from the same seed, and each arm mean has its own fluctuation. At 200 refits the ATE and its
  percentile limits are identical when `ey1`, `ey0`, `rr`, `or`, `att` and `atc` are added ([script](pilot/t31c.py)).
  `_ATE_ONLY_PERCENTILE_ROWS` (`src/cleverly/inference/results.py:2071`) keeps every other target experimental.
- **`G08`.** The multiplier argument does not read whether a plan is static, but the `t` reference is a small-sample rule with no
  theorem. Only a measurement supports it for the curves of a stochastic plan.
- **`T12`.** `T12` holds a clustered fit when at least 40 effective clusters remain, counted per arm when treatment shares differ
  (`_effective_on`, `src/cleverly/inference/cluster.py:1929`). With shares of squared variation `v` that count is about
  `J / (1 + v)`. The fits on the edge of the row therefore run from 40 clusters with nearly equal shares to 80 clusters treated
  whole. `whole_80` measured one end alone. S2 measures the rest of the edge.

## 2a. Early challenge

The trial has its five rows, so this row is outside it. The finished change gets one independent review before its PR merges, because
it decides support labels.

## 3. Code

All in the support registry, after X330 parts A and B are in main. Items 1 and 4 depend on a study's result.

1. `T_BAND_CELLS["G08.in_sample"]` gains the cell of S1. The builder adds the one slug `T_BAND_STUDY` to a row's evidence
   (`_support_rows.py:3988`). It must add the study that each cell names instead, so `G08.in_sample` cites S1's slug and no other row
   changes.
2. `G08.cross_fitted` gets `kind_families=(("band", {"end_of_study", "regimens", "static"}),)`. It licenses the `t` band alone, so
   this touches nothing else.
3. The registry comments of `C11.binary` and `T31` state the rule of section 1 and name its test.
4. `STUDIED_DESIGNS["T12"]` stays `StudiedDesign(3, 40, "clusters")` when S2 passes. Its comment, the last limit of `T12`, and the
   `EXEMPT_STUDIES` table then name S2 in place of the argument about the standard error. If a cell fails, the pair follows
   section 5.
5. The limits of `T12` state the lowest coverage at 40 and 60 clusters as 0.934, 0.932 and 0.924 (`_support_rows.py`, row `T12`).
   The committed study reads 0.953 (`ey0`, equal clusters, 60), 0.959 (`ey0`, informative sizes, 60) and 0.956 (`ey0`,
   cluster-randomized, 60), and its lowest SE ratios are 1.047, 1.056 and 1.020. Its own page says the corrected intervals now err
   wide. Correct the three sentences and the "40, 60 and 100 clusters" row of `clustered-in-sample-tmle.md`, and add a test that reads
   the numbers from `properties.csv`. This changes no label.

## 4. Tests

- **Same numbers.** For `C11.binary`, fit the study's law with and without `ey_obs`, `par` and `paf`, and compare estimate, standard
  error and both limits of the five arm targets with `==`. For `T31`, do the same for the ATE and its percentile limits with every P2
  and P3 target added, at a small number of refits. Each has a control that must differ: another `g_bounds` for `C11.binary`, and
  another bootstrap seed for `T31`. The labels of the `T31` fit are checked at 200 refits on a draw with no sparse arm: `ate` reads
  `supported` and every other target `experimental`.
- **The scope test.** `KNOWN` loses all five entries that X342 owns. `C11.binary` and `T31` move to a table `SAME_NUMBERS`, which
  names the row, the extra families and the test above. A check fails when an entry has no such test, or when the scope no longer
  needs it. `t_band_fits` and `_clustered_designs` read S1 and S2.
- **Narrowing.** A cross-fitted static fit keeps its supported `t` band. One with a stochastic plan reads `experimental` with a reason
  that names the families. Dropping the new `kind_families` entry must fail the scope test.
- **Labels.** Dump the label of every scope test fit and support case before and after. The only differences allowed are reasons,
  limits and evidence. If a study fails, the differences are exactly the ones section 5 declares.
- **Fallback witness.** With `StudiedDesign(3, 50, "clusters")` in place, a fit on 44 clusters reads `experimental` and one on 50 reads
  `supported`. This shows that the pair, and not another rule, decides the label.

## 5. Studies

Both are Python only, gated, with no comparator (`reference=None`), and new. No registered study reruns, because none is invalidated.

### S1. `band-t-reference-stochastic`

- **Fit and law.** The in-sample fit of `stochastic-categorical-ltmle` (`canonical_stochastic_categorical_ltmle.fit`) at n = 2,000:
  one static plan and two known stochastic plans, five members (three levels, two differences). It reads `G08.in_sample`.
- **Cells.** Those of `t_band_rows`, as in `band-t-reference`: the `t` band (gated, 99% interval of joint coverage inside 0.92 to
  0.98), the pointwise control (gated, joint coverage below 0.95), the normal-reference control and the df diagnostics (reported). It
  uses the `Declaration` class, as `band-t-reference-held-out` does, with its own seed streams.
- **Pilot.** 2,400 draws: `t` band 0.9525, normal reference 0.9508, pointwise 0.8475 ([numbers](pilot/t-band-pilot.txt)).
- **Size.** 5,600 replicates. The predictive pass probability of the gated band cell is above 0.999, and the pointwise control is more
  than 10 standard errors from its gate. The primary runs the same fit at 1,000 replicates.
- **Cost.** About 0.5 CPU-hours.
- **Red reading.** If the band cell is red, `G08.in_sample` licenses the `t` band for static plans alone. Its default band is
  experimental already, so the narrowing costs nothing else. The shortfall sentence, which offers the `t` band, then says "for static
  plans".

### S2. `in-sample-design-width-clusters`

- **Law.** `by_row` of `_design_width_law.py` with treatment shares that differ by cluster: two cluster-level covariates, independent
  uniform arm risks per cluster, `Y` binary, true `ey0` = 0.4 and `ey1` = 0.5. Cluster-level covariates are the hard case, because
  each column then spends clusters and not rows. Three columns, logistic outcome model, `GLM` propensity.
- **Cells.** Each sits on the edge of the row, at about 40 effective clusters:

| cell | clusters | rows each | treatment share of a cluster | fits in the row and unit |
| --- | --- | --- | --- | --- |
| `j40` | 40 | 200 | U(.42, .58) | 89% of draws |
| `j50` | 50 | 20 | U(.1, .9) | 77% |
| `j68` | 68 | 20 | Beta(.25, .25) | 31% |

- **Conditioning.** A draw repeats until its shares differ by the library's test and its effective count keeps it in the `clustered`
  tier. Both read the treatment, the clusters and the weights, never the outcome, so the truth stays the same. This is the population
  that `T12` labels. The design test checks that a permuted outcome leaves the decision unchanged. At 40 clusters of 20 or 60 rows no
  pilot draw qualified, so the large clusters are needed to reach the count that the pair states.
- **Gated.** `ate`, `ey1`, `ey0`, log `rr` and log `or` in each cell, on the calibration rule: 99% SE-ratio interval inside 0.93 to
  1.07 and 99% coverage interval inside 0.92 to 0.98. The pair answers for all five, and the parent study gated the ATE alone.
- **Controls.** `j68_wide`: the same clusters with 20 covariates (21 columns) and the constant propensity. The upper end of the SE
  ratio of the ATE must be below 0.95. It shows that the study can see a width that is too large. Pilot at 2,000 draws: 0.782,
  coverage 0.884. Ten covariates read 0.913, and with a fitted propensity the effect is weaker and not monotone, so neither is the
  control. Each ATE cell also carries the shrunken-SE control. The share of draws that read `supported` is reported: 0.999 to 1 in the
  pilot, short of 1 through the sparse-arm rule.
- **Pilot.** 4,000 draws per cell ([numbers](pilot/width-pilot.txt)). SE ratio 0.970 to 0.995 at `j40`, 0.990 to 1.014 at `j50`,
  0.987 to 1.001 at `j68`. Coverage 0.943 to 0.957.
- **Size.** 20,000 replicates per cell, and 8,000 for the control. With the pilot's own error carried through, the misses of the 15
  gated readings sum to 0.078, so all pass with probability at least 0.92 ([script](pilot/pp.py)). At 12,000 the bound is only 0.81.
  The lowest reading is the ATE at `j40`, 0.970. The design test recomputes this from the committed pilot, with the controls and the
  primary in the sum, and raises the size if the sum passes 0.10.
- **Primary.** `j50`, the five targets, 2,800 replicates, as in the parent study.
- **Cost.** About 2 CPU-hours.
- **Red reading.** The pair takes the smallest count at which that cell and every larger one passed: 50 when `j40` is red, 68 when `j50`
  is red, and 80 when `j68` is red. No cell reruns with other settings, and no threshold moves.

Both runs fit in one cloud runner. They read only the estimator and not the registry tables that X330 moves, so their design review and
runs can start before X330 lands. Their registration waits for it.

## 6. Plots and assessment

Unchanged. The row adds no estimator, engine, target, option, result class, fitted method or support-key value. Plots, refutation,
validation and sensitivity operations read a label from the classification, and the label dump of section 4 covers that. No new sweep
kind and no new entry in the plot result matrix.

## 7. Docs

- `docs/technical-reference/inference.md`: "Studied designs past the limit" and "What the study measured" (S2), and the paragraph on
  the `t` band (S1, and static plans alone for the cross-fitted fit).
- Two new pages under `method-evidence/`, with their entries in `method-evidence/index.md`, `validation-grid.md`, `evidence.md` and
  `docs/technical-reference/index.md`.
- `method-evidence/clustered-in-sample-tmle.md`: the stale limit row. `in-sample-design-width.md` and `band-t-reference.md`: a pointer
  to the new study.
- `tests/studies/evidence/descriptions.py` and `registry.py`, `tests/tiers.py`, `tests/ci-budget.json` and `tests/docs_map.py`, for the
  new modules.
- `docs/roadmap.md` has no entry for X342, so none leaves it.

## 8. Order

1. Now: the declarations of S1 and S2 with their design tests, on the row's branch. They touch no registry table.
2. Design review, then one runner for both.
3. After X330 parts A and B are in main: merge main, then the registry changes, tests, registration and docs.
4. Implementation review, and one independent review of the finished change.
5. PR. It lists every edit to `KNOWN` and the shared tests.

Shared test edits: the scope test, `test_band_cell_mapping.py`, `test_band_t_reference_design.py` and
`test_in_sample_design_width_design.py`, where they pin the evidence of a row or the source of a pair.

## 9. Open questions

None for Eric. Both forks were settled on the merits: a study where a measurement can earn the label, a narrower scope where it
could earn nothing that prints.
