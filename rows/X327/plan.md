# X327 plan: structural nested mean intervals sized by the rows that decide them

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `36e56a91`. `structural.py` is `src/cleverly/longitudinal/structural.py`. Measurements are in [evidence/results.md](evidence/results.md); scripts are beside it.

## 0. Sources read

| source | what it gives |
| --- | --- |
| cleverly-tmle `36e56a91`: `inference/_projection_leverage.py`, `inference/influence.py`, `docs/technical-reference/inference.md` ("Leverage of a projection coefficient") | the X319 rule: a correction that is exact under a weighted working model, the deciding degrees of freedom, and the test for coefficients that only constant-outcome cells set |
| [X319's closed file](../../archive/closed/2026-12-25-X319.md) and its four review checks | the ways that rule failed before it was right: an empty cell below the 1% share, separated cells, functions of coefficients |
| Bell and McCaffrey (2002), as the cleverly docs cite it | the adjusted residual `(I - H)^(-1/2) r` and a Satterthwaite df under a working model. **Not re-read for this plan.** Section 2.2 proves what the plan needs, and `exact.py` checks it |
| Albert and Anderson (1984), as the docs cite it | separation. **Not re-read.** The code that applies it shipped with X319 |

## 1. Scope

**Ships**, for `StructuralNestedMean` on rows and on clusters, single splits and repeats:

1. **Withholding.** An estimate whose variance reads more than 1% from rows with a constant outcome gets the status `few_deciding_units_plugin` and no interval.
2. **The weighted leverage correction.** The curve's correction becomes the one that is exact under unequal weights. On unweighted fits the standard errors move by less than .4% in the laws tried, and mostly by less than 1e-4.
3. **The deciding rows.** An estimate that fewer than 40 rows decide reads a Student t at their degrees of freedom, as a clustered fit does since X318. Below 3 rows it is withheld.
4. **A label.** An estimate of a binary outcome, or of a weighted fit, that too few rows decide reads `sparse_arm_plugin` (interval shown, `experimental`).
5. **Rounding**, for every estimator: one helper decides which rows of a curve are 0.

**Changes for a user.** Some intervals of rare events disappear. Unweighted thin intervals get 2% to 4% wider at the median, and at most 11% in 40 fits. With weights of log SD .75 and 12 deciding rows the median is 14%, and one fit in 40 more than doubled ([equal.py](evidence/equal.py)). A fit with one estimate that fewer than 40 rows decide reports no normal simultaneous band (`influence.py:1498`), as on clusters.

**Does not change.** The model check. It already reads a Hotelling reference and holds its level (2.5). No new estimand, engine or option.

**Refused.** Nothing new. The refusal of an estimate that one row alone sets (`_refuse_sole_unit`, `structural.py:3883`) stays, and still reads `largest_shares`.

**Out of scope.** Constant outcomes in the other longitudinal estimators, which X319 and X336 own.

## 2. Theory

The estimand, identification and first-order influence curve are unchanged. Everything here concerns the finite-sample variance and the reference, with the nuisances held fixed.

**Linear-remainder verdict: not affected.** No reduced regression is fitted on an estimated index.

### 2.1 Notation

T nodes, P blip coefficients, weights w with mean 1. Row i has node residuals r_i (length T), and U_i (T × P) holds w_i Z̃_{t,t,i} in the block of node t. D_i (T × P) is the derivative of r_i in ψ, with a minus sign. G = Σ U_i' D_i / n. The working model of `_ReferenceDesign` (`structural.py:926`) gives every row one covariance Σ of its residuals, pooled with the weights, and no correlation between rows.

### 2.2 The correction

The fitted residual is r_i − D_i G⁻¹ Σ_j U_j' r_j / n. With E_i = D_i G⁻¹ / n and V = Σ_j U_j' Σ U_j, its working covariance is

Ω_i = Σ − E_i U_i' Σ − Σ U_i E_i' + E_i V E_i'.

Today's root is (I − H_i)^(−1/2) with H_i = E_i U_i' (`_structural_leverage.py:213`). It takes the pull of a row as if E_i V E_i' were E_i U_i' Σ. That holds for one node with equal weights. It fails under unequal weights, and to a small degree between nodes, where D_i also holds the later blocks. The new root is R_i = (Σ Ω_i⁻¹)^(1/2), computed as

R_i = Σ^(1/2) (Σ^(1/2) Ω_i⁻¹ Σ^(1/2))^(1/2) Σ^(−1/2),

so only symmetric square roots of T × T matrices are taken. R_i Ω_i R_i' = Σ, so U_i' R_i r_i has the working covariance U_i' Σ U_i exactly, and the sum over rows is V exactly. `exact.py` confirms it on fitted designs:

| fit | no correction | today | new |
| --- | --- | --- | --- |
| no weights | .922 | 1.000 | 1.000 |
| weights with log SD .75 | .710 | .884 | 1.000 |

(expected corrected variance over the truth, thin coefficient.)

A row with r_i = 0 keeps a score of exactly 0.

**Clusters.** The same root with the cluster's rows stacked. It is computed in the score space (P × P) by `_unit_roots` (`_projection_leverage.py:1095`), which accepts the non-symmetric pull G⁻¹U_g'D_g. The row form is the T × T one, because P × P per row is too large. The two agree to 1e-10 on rows (`run2.py`, "root gap").

**Guards.** An eigenvalue of the symmetrized Ω_i Σ⁻¹ below `ZERO_VARIANCE` (1e-10) is a unit that sets a coefficient alone. That case is refused before the root is used. Σ can be singular when a node's residuals are all 0; the directions with eigenvalue below 1e-12 of the largest are dropped from the root and keep a zero score.

### 2.3 The deciding rows

`_ReferenceDesign.deciding_df` gives d for the linear combination that an estimate is, from each unit's working variance (`structural.py:986`). For unclustered fits each row is its own unit. The rule is the one that X319 ships for rows (`deciding_reference`, `influence.py:1050`):

- d + 1 < 3: withheld as `few_deciding_units_plugin`.
- d + 1 rounds below 40: the estimate stores `deciding_df = d`, which caps today's degrees of freedom (`_capped_by_rows`, `influence.py:2700`).
- otherwise: today's rule.

The measured alternatives (`run3.py`): the new root without d leaves weighted fits at .92 to .94. A floor of 5 on d loses up to 1.7 points on weighted binary fits. The cap with no floor is right or conservative everywhere except where section 2.6 says so.

**Repeats.** Each split gives its own d, and the report reads the smallest, as on clusters.

**Functions.** `contrast()` and the other derived estimates read d of their own gradient through `_derived_reference` (`structural.py:4824`). It returns nothing for an unclustered fit today, so the derived estimate would keep the smallest count of its inputs. That is wrong in both directions, as its docstring says.

### 2.4 Rows with a constant outcome

Take a binary outcome and a cell with 12 rows and no event. The blip fits the cell's mean exactly, every residual there is 0, and the estimate's variance omits the cell. **This is the row's main defect:**

| law | fits in this state | coverage there | all fits today | the other fits, new rule |
| --- | --- | --- | --- | --- |
| 12 rare rows, event risk about .05 to .1 | 18% | .000 | .814 | .997 |
| the same, rare at the reference level | 33% | .000 | .672 | .998 |
| 40 rare rows, risk about .03 | 6% | .000 | .933 | .996 |
| 150 rare rows, risk about .01 | 19% | .467 | .899 | .998 |
| 12 rare rows, risk about .7 | 2% | not separated | .952 | .977 |

The interval at the oracle SD covers .94 to .96 on the same fits, so the estimate is fine and its SE is not.

**The rule.** At node t the model mean is linear in the columns [φ_t(H), coding ⊗ φ_t(H)]: the features, and the features times the coded treatment. A row is *silent* at node t when its design row reads a direction that only cells with one outcome value set. X319's functions give those directions: `_distinct_cells`, `_leverages`, `_separated`, `_null_space` (`_projection_leverage.py:1530` to `1590`). The *silent share* of an estimate is

Σ_t Σ_{i silent at t} Σ_tt (w_i Z̃_{t,t,i} h_t)² / Var_working, with h = G⁻ᵀ l and l the gradient of the estimate.

Above `UNESTIMABLE_SHARE` (1%) the estimate takes `few_deciding_units_plugin`.

**Choices, with reasons.**

- *The reference arm is part of the design.* Without φ_t alone, a silent reference level is missed (second line of the table).
- *A share, and not any loading.* Dense coefficients read a silent cell of 12 in 2,000 rows with a share below 1%, and cover .943 to .957. Any-loading would withhold them.
- *The observed Y at every node.* The blipped-down outcome of an earlier node is Y minus fitted terms, so rounding would decide whether it is constant. A cell with one value of Y at node t also has one value at every later node inside it. The rule can withhold too much at an early node when later blips are not 0. It cannot miss a cell.
- *Clusters* use the same row flags. A cluster's share is the sum over its rows.
- *Only outcomes with ties can trigger it.* A continuous outcome has silent cells only when a cell holds one row, and `_refuse_sole_unit` or the information floor owns that case. The scan still runs, screened on 512 rows as in `constant_cells` (`_projection_leverage.py:1454`).

**After withholding.** The remaining intervals over-cover on those laws (.98 to .998), because the fits with no event are the ones far from the truth. The docs say so.

### 2.5 The model check

`check_model` (`structural.py:4870`) already reads a Hotelling law at a finite ν (`_wald_pvalue`, `structural.py:1640`). The scope's worry was a chi-square reading. Size at a nominal 5%, 1,000 to 2,500 draws each:

| design | contrasts | shipped | chi-square, for comparison |
| --- | --- | --- | --- |
| dense, n = 500 and 2,000 | 3, 7, 7 | .037, .036, .042 | .056, .117, .074 |
| 45, 60 and 100 clusters | 3, 7, 7 | .041, .028, .021 | .066, .146, .128 |
| thin, rows and clusters | 3 or 7 | .014 to .046 | .086 to .246 |
| binary, n = 1,000 and 4,000 | 7, 7 | .063, .055 | .081, .056 |

So the check needs no change. Its one excess, .063 with seven binary contrasts at n = 1,000, goes into the docs. An estimate that 2.4 withholds cannot enter the check, because the check already refuses an input whose status supplies no inference.

### 2.6 Where the new rule is not .95

| case | today | new | what the user reads |
| --- | --- | --- | --- |
| weights with log SD 1, 20 to 30 rare rows, binary | .884 to .913 | .937 to .964 | `sparse_arm_plugin` |
| the same, with few events (risk about .2) | .864 | .905 | `sparse_arm_plugin` |
| the same, Gaussian, 12 to 30 rare rows | .929 to .949 | .972 to .979 | `sparse_arm_plugin` |
| centred exponential noise, 8 to 12 rare rows | .921 to .933 | .927 to .934 | the documented limit on skewed noise |
| Gaussian, 6 rare rows, no weights | .947 to .950 | .952 to .960 | supported, gated in section 5 |

**The label's floor.** 24 deciding rows for a cross-fitted fit (`ATT_ARM_FLOOR`) and 40 in sample (`FEW_CLUSTER_THRESHOLD`), the pair X319 uses (`_projection_leverage.py:491`). It applies to a binary outcome and to unequal weights. Unweighted continuous outcomes are exempt, because the study gates them at 6 rows. This is a rule on evidence, not theory, and the status text says "measured". Binary SNMM fits read `experimental` today already, because every `G42` support row holds a continuous outcome. The label adds the reason.

### 2.7 Rounding

`_carrying_curve` counts the rows with `curve != 0.0` (`influence.py:2654`). For a blip intercept with a binary modifier, the curve is 0 by algebra on part of the rows, and 145 to 575 of them survive at 1e-16 of the largest term. The degrees of freedom then depend on row order: 974, 1,037 or 1,043 on one estimate, against 1,098.3 in every order when rows below 1e-12 of the largest term count as 0.

**The rule.** A row counts when |curve_i| > 1e-12 · max |curve|. The threshold is relative, so units do not matter. A real contribution that small cannot move a variance in double precision. All-zero curves count no row.

## 2a. Early challenge

The row is not in the trial (five rows have joined). The four questions are answered because they are cheap here.

1. **Can it work at all?** Yes. The correction is exact (2.2). The version that knows the truth, the oracle-SD interval, covers .94 to .96 on every law, and the kept fits cover at least .94 with the new rule, except in the cases of 2.6.
2. **Which routes reach the code?**

| route | handling |
| --- | --- |
| single split, repeats | covered; repeats read the smallest d, and one withheld split withholds the estimate (`with_precedent_status`, `structural.py:2136`), as today on clusters |
| `n_folds=1` | covered, floor 40 |
| clusters | covered; weighted clusters change, others move by rounding-size amounts to about 1e-3 |
| clusters of one row each | treated as rows, as today (`structural.py:3158`) |
| rows of weight 0 | no share, no flag, no row count |
| `contrast()`, `ate_regimen`, levels | covered, own gradient |
| three nodes, categorical and continuous doses, covariate features | covered by the generic design; tests on each |
| refits by refuters and frozen folds | covered, same `_fit_draw` |
| model check | inputs' statuses only |
| stored copies | `StructuralRepeat.reference_design` holds the silent flags, so a loaded result answers `contrast()` |
| simultaneous band | not reported when any estimate reads `deciding_df` and the band asks for the normal |

3. **Which input breaks the rule?** Few events with very uneven weights: .905. Skewed noise: .927. Both are labelled or documented.
4. **What ends the row?** If the pilot's kept coverage is below .94 on an unweighted cell of section 5, stop and replan. The rounding fix (2.7) and the withholding (2.4) can then ship alone.

## 3. Code

| file | change |
| --- | --- |
| `inference/_projection_leverage.py` | new `silent_rows(design, weights, values) -> BoolArray` beside `constant_cells`, from the same private functions. No signature changes, because X336 edits this module too |
| `longitudinal/_structural_leverage.py` | `corrected_scores` (213) takes Σ and uses the root of 2.2. `largest_shares` (279) stays. `_root_solve` goes when nothing calls it. Module docstring |
| `longitudinal/structural.py` | `_solve` (829) passes Σ of the first-order residuals. `_ReferenceDesign` (926) gains the `(n, T)` flags and `silent_share(coefficients)`. `_estimates` (3158 to 3172) builds the design for unclustered fits too and sets `deciding_df`, the withheld status and the label. `_derived_reference` (4824) returns d for rows. `StructuralRepeat.reference_design` (1428) docstring |
| `structural.py:2141` | `_warn_thin_cell` reads `reference_design is not None` as "clustered". It must read the data instead, and its sentence names the t of the deciding rows on unclustered fits |
| `inference/results.py` | `DerivedReference` (905) and its reader (1091) also carry `deciding_df`: on rows d is a cap and not a `reference_df` |
| `inference/influence.py` | new `carrying_rows(curve)`; `_carrying_curve` (2654) reads it |
| `effect_curves.py:729`, `inference/cluster.py:233` and `928`, `inference/replicate.py:418` and `781` | read `carrying_rows` |
| `longitudinal/_structural_memory.py` | `root_bytes` (185) for the T × T arrays; `_kept_columns` (201) counts the design on unclustered fits, with the flags at one byte each |
| `_inference_status.py` | `few_deciding_units_plugin` (1515): name the SNMM beside the longitudinal working model. `sparse_arm_plugin` (1756): name the SNMM |
| `_support_rows.py` | limits of `G42.two_nodes` and `G42.weighted` (7503, 7548), evidence `snmm-few-rows` |

An interval that reads `deciding_df` keeps `reference_df=None`, so its support kind stays `wald` (`_support.py:4446`), as for X319's rows. No `wald_t` licence is needed on rows.

**Shared code with X336.** Only additions in `_projection_leverage.py`. Whichever is ready first lands first, and the other merges main.

## 4. Tests

| test | fails when |
| --- | --- |
| exact variance: E of the corrected variance equals the truth to 1e-10 on a weighted design of two and three nodes, rows and clusters | the root is today's root (.884) |
| row form equals cluster form with one row a cluster | either root is wrong |
| one node, equal weights: the new curve equals (1 − h_i)^(−1/2) times the plain one to 1e-10 | the root is wrong in the classical case |
| a cross-node witness: Σ with correlation .6 between nodes | the root ignores the off-diagonal of Σ |
| silent cell at the treated level, at the reference level, at one of three levels, at a dose of 0 | φ_t is left out of the design |
| all-event cells as well as no-event cells | only one end is read |
| two silent cells that a direction separates, and two at opposite values that none does | `_separated` is skipped |
| a dense coefficient with a silent share of 0 < s ≤ 1% stays shown | the rule becomes any-loading |
| node-1 cell with one value of Y | flags read only the last node |
| `contrast()` whose silent loadings cancel is shown, and one whose loadings add is withheld | the smallest input rule returns |
| repeats: withheld in 0 and in 1 of 3 splits; the smallest d of the shown splits is read | the median drops a split's status or d |
| weight-0 rows in a silent cell do not make it vary | weights ignored in the scan |
| save, load, then `contrast()` | flags are not stored |
| unclustered fit with d + 1 = 2.5, 3.5 and 39.6 | a threshold moves |
| `carrying_rows`: scale by 1e-200 and 1e200; a permutation of rows leaves the df equal to 1e-9; a real row at 1e-9 of the top still counts | the threshold is absolute, or too high |
| label: binary at d = 23 and 25, weighted continuous, unweighted continuous at 6 rows (no label) | the exemption or the floor |
| memory prediction for unclustered fits stays above the measured peak | `_kept_columns` |

Update `test_structural_deciding_clusters.py` lines 540 and 795, which assert that an unclustered fit has no reference design, and the pinned numbers of `test_structural_leverage.py` for weighted fits.

## 5. Studies

### 5.1 New study `snmm-few-rows`

`snmm-near-floor` does not rerun. Its bands, spline arms and dense cell keep their numbers or move inside wide bands. Its three rare laws do change, by about +.01 against margins of .010 to .022, so the new study gates the same laws under the shipped rule and becomes the evidence that `G42.two_nodes` cites for thin estimates. A new study keeps the old record intact and does not pay for 12 unaffected cells.

One split of five folds, GLM nuisances, n = 2,000, targets per law as below. Fits are conditional on returning, and `attempts.csv` counts what is lost, as in `snmm-near-floor`.

| cell | law | kept fits | gate |
| --- | --- | --- | --- |
| `rare0`, `rare1`, `r04b` | the laws of `snmm_near_floor.py`, at least 6 rare rows, Gaussian | 30,000 each | exact 99% coverage interval inside [.94, .97]; 99% bootstrap interval of the SE ratio inside [.93, 1.07] |
| `binary0`, `binary1` | binary, risk about .3 to .7, 30 rare rows at either level | 60,000 each | the same |
| `silent0`, `silent1` | binary, risk .05 to .1, 12 rare rows at either level | 10,000 returned each | coverage of the shown intervals: 99% lower limit at least .94 |
| `silent40` | binary, risk about .03, 40 rare rows | 10,000 returned | the same |
| `weighted50` | Gaussian, weights with log SD .5, 50 rare rows | 30,000 | coverage inside [.94, .97] and the SE ratio, as above. It supports the label's floor of 24 rows on weighted fits |
| `weighted12` | Gaussian, weights with log SD 1, 12 rare rows | 20,000 | 99% lower limit at least .94; SE ratio inside [.93, 1.07] |
| `weighted_binary`, `weighted_events` | the first two lines of 2.6 | 10,000 each | reported, no verdict |
| `skewed` | centred exponential noise, 12 rare rows | 10,000 | reported, no verdict |

Targets are the two thin estimates of each law: the first and modifier blips when the rare level is the reference, the modifier and the contrast otherwise.

**Controls**, on the same fits:

| control | reading | must |
| --- | --- | --- |
| today's rule on `silent0`, `silent1`, `silent40` | all returned fits, status ignored | 99% upper limit below .95 |
| today's curve and df on `weighted12`, first blip only (it covers .935; the modifier's .941 is too near .95 to gate) | the X231 root with today's reference | 99% upper limit below .95 |
| no correction on the three Gaussian laws | the first-order curve | 99% upper limit below .95 |

**Red reading, declared before the run.** Red coverage with a green SE ratio points at d or the skew term. A red SE ratio points at the root. A red shown-coverage in a silent cell points at the flags. A red control means that the study cannot see its defect. None moves a band, a size, a law or a seed.

**Comparator.** None. No package reports this correction for an SNMM. EconML's `DynamicDML` has a sandwich variance and no leverage correction.

**Sizes.** An exact 99% interval inside [.94, .97] passes with these probabilities:

| true coverage | 20,000 | 30,000 | 60,000 |
| --- | --- | --- | --- |
| .945 | .664 | .870 | .996 |
| .947 | .954 | .996 | 1.000 |
| .950 to .960 | 1.000 | 1.000 | 1.000 |
| .963 | .998 | 1.000 | 1.000 |
| .965 | .921 | .989 | 1.000 |

The controls pass with probability at least .995 up to a coverage of .940 at 10,000 or more fits (.964 at 10,000 for .940 itself).

Coverage measured under the new rule on these laws (`run4.py`, 1,982 to 6,000 fits a law, two targets each):

| cell | new coverage | SE ratio |
| --- | --- | --- |
| `rare0` | .958, .960 | 1.001, 1.003 |
| `rare1` | .957, .958 | 1.000, .994 |
| `r04b` | .957, .956 | .985, .987 |
| `binary0` | .951, .946 | 1.007, 1.010 |
| `binary1` | .9475, .9521 | 1.005, 1.010 |
| `weighted12` | .977, .979 | 1.003, 1.017 |

At these values each coverage gate passes with probability at least .996, the .946 included.

**Pilot before the declaration.** 10,000 kept fits per gated cell with excluded seeds, about 5 CPU-hours. The design test then computes the joint pass probability from the pilot, averaged over the pilot's error. All misses together must be at most .10. The declared sizes above are minimums, and the pilot can only raise them. If a cell's pilot coverage is outside [.943, .967], the plan returns to section 2 before any declaration.

**Budget.** About 19 CPU-hours for the run, at .17 s per attempt measured here, plus 5 for the pilot. It shards by replicate key.

### 5.2 Registered studies on the changed path

| study | judgement | why |
| --- | --- | --- |
| `snmm-near-floor` | stands, `recorded-before` row | the new study gates its thin claims; its bands get a paired probe of 200 fits per GLM band |
| `snmm-clustered-thin` | stands | no weights and a continuous outcome: d and the flags do not change, and the root moves standard errors by an amount that a paired probe of 200 fits measures (about 1e-4 is expected) |
| `structural-nested-mean`, `structural-nested-mean-repeated` | stand | every cell holds many rows. A paired probe counts the estimates with d + 1 below 40; any in a gated cell gets 200 paired fits |
| every other registered study | rounding only | one replicate each with a counter in `carrying_rows`: name the studies where the count moves, then compare the interval multipliers. Expected size: below 2e-3 relative, always narrower. A gate whose margin is smaller gets a paired probe |

Each study that moves gets its `recorded-before` row and note. The implementation review checks the list.

## 6. Plots and assessment

No result class, engine, family, estimand, method or support-key value is added, so no new sweep kind or plot matrix entry.

| operation | answer |
| --- | --- |
| estimate and regimen plots | unchanged code. A withheld estimate draws as a point with no interval, the path that `few_deciding_units_plugin` takes on clusters. One test on an unclustered SNMM |
| simultaneous band plots | the band is absent when `deciding_df` is set. The refusal text exists. One test on rows |
| `check_model` | unchanged, with a test that a withheld input is refused with its reason |
| refuters, placebo and subset refits | unchanged; they refit through `_fit_draw` |
| sensitivity | operations that read a standard error refuse a withheld estimate already. One test |
| bootstrap | unchanged. The status's bootstrap note applies |

## 7. Docs

- `docs/technical-reference/structural-dynamic-effects.md`: leverage correction, clusters, status, support label, model check (the size table of 2.5), refusals, memory, validation.
- `docs/technical-reference/inference.md`: which rows the small-sample degrees of freedom count, the projection leverage section's list of users, the status table.
- `docs/technical-reference/scope-and-refusals.md`, `evidence.md`.
- `docs/technical-reference/method-evidence/`: a page for `snmm-few-rows`; the recorded-before note on `snmm-near-floor.md` and on each study of 5.2 that moves.
- `tests/canonical/recorded-before.md`, `tests/docs_map.py`, `tests/tiers.py`.
- `docs/roadmap.md`: the row has no roadmap entry of its own. The line that names SNMM thin cells is checked and corrected.
- Run `python -m tests.docs_impact` and `nox -s docs`.

## 8. Order of work

1. `carrying_rows`, its tests and the counting probe over the registered studies.
2. The root, with the exact-variance tests.
3. `deciding_df` for rows, derived estimates, memory.
4. Silent rows, withholding and the label.
5. Study code, pilot, design test, probes of 5.2.
6. Docs, own review, independent review of the finished change, declaration, run, registration, one PR.

Dependencies: none. X336 touches `_projection_leverage.py`; X340 and X338 do not touch these files' SNMM parts. Take main before the PR.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Should `snmm-near-floor` be rerun instead of a new study? | No (5.1). |
| Should unweighted continuous fits keep today's reference, which covers .947 to .950 on `rare0`? | No. One rule for rows and clusters, exact under the working model before the skew widening, for a cost of about .01 in coverage. A data-read count can fall on either side of the truth. |
| Should this row add a support row for binary outcomes? | No. That needs evidence on dense estimates and size ladders. The binary cells here support the label's text only. |
