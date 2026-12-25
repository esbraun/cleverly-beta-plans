# X327 plan: structural nested mean intervals sized by the rows that decide them

Rev 4, 2026-12-25

Code is cited at cleverly-tmle `36e56a91`. `structural.py` is `src/cleverly/longitudinal/structural.py`. Measurements are in [evidence/results.md](evidence/results.md); scripts are beside it.

## 0. Sources read

| source | what it gives |
| --- | --- |
| cleverly-tmle `36e56a91`: `inference/_projection_leverage.py`, `inference/influence.py`, `docs/technical-reference/inference.md` ("Leverage of a projection coefficient") | the X319 rule: a correction that is exact under a weighted working model, the deciding degrees of freedom |
| [X319's closed file](../../archive/closed/2026-12-25-X319.md) and its four review checks | the ways that rule failed before it was right: an empty cell below the 1% share, separated cells, functions of coefficients |
| Bell and McCaffrey (2002), as the cleverly docs cite it | the adjusted residual `(I - H)^(-1/2) r` and a Satterthwaite df under a working model. **Not re-read for this plan.** Section 2.2 proves what the plan needs, and `exact.py` checks it |

## 1. Scope

**Ships**, for `StructuralNestedMean` on rows and on clusters, single splits and repeats:

1. **Withholding.** An estimate whose deciding rows show less than half an event, or that takes more than 10% of its variance from cells whose outcome never varies, gets the status `few_deciding_units_plugin` and no interval.
2. **The weighted leverage correction.** The curve's correction becomes the one that is exact under unequal weights. On unweighted fits the standard errors move by less than .4% in the laws tried, and mostly by less than 1e-4.
3. **The deciding rows.** An estimate that fewer than 40 rows decide reads a Student t at their degrees of freedom, as a clustered fit does since X318. Below 3 rows it is withheld.
4. **A label.** An estimate of a binary outcome, or of a weighted fit, that too few rows decide, and any estimate that takes 1% to 10% of its variance from constant cells, reads `sparse_arm_plugin` (interval shown, `experimental`).
5. **Rounding.** One helper decides, for every estimator, which rows of a curve are 0. The SNMM also clears the rows that are 0 by algebra where they arise.

**Changes for a user.** Intervals of rare events disappear where the data cannot size them. In 2,000 rows that is 9% to 40% of the thin estimates of a weighted binary fit (log SD 1, 20 to 30 rare rows, often with 4 to 12 rows of the rarer value among them). It is 17% to 35% of the average effects of a saturated blip with 2 or 3 binary modifiers and a risk of .01 to .02. Unweighted thin intervals get 2% to 4% wider at the median, and at most 11% in 40 fits. With weights of log SD .75 and 12 deciding rows the median is 14%, and one fit in 40 more than doubled ([equal.py](evidence/equal.py)). A fit with one estimate that fewer than 40 rows decide reports no normal simultaneous band, as on clusters. `band_reference="t"` still gives one.

**Does not change.** The model check. It already reads a Hotelling reference and holds its level (2.5). No new estimand, engine or option.

**Refused.** Nothing new. The refusal of an estimate that one row alone sets (`_refuse_sole_unit`, `structural.py:3883`) stays, and still reads `largest_shares`.

**Out of scope.** Constant outcomes in the other longitudinal estimators, which X319 and X336 own.

## 2. Theory

The reviews are [plan-review-1.md](plan-review-1.md), [plan-review-2.md](plan-review-2.md) and [plan-review-3.md](plan-review-3.md). Each ends with its answers.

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

"Exact" holds for the blips and for contrasts with no own term. The own term of `ey_reference` and `ey_regimen` stays uncorrected, as the docs say today; `deciding_df` counts it.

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

Take a binary outcome and a cell with 12 rows and no event. The blip fits the cell's mean, the residuals there nearly vanish, and the estimate's variance omits the cell. **This is the row's main defect:**

| law | fits in this state | coverage there | all fits today | the other fits, new rule |
| --- | --- | --- | --- | --- |
| 12 rare rows, event risk about .05 to .1 | 18% | .000 | .814 | .997 |
| the same, rare at the reference level | 33% | .000 | .672 | .998 |
| 40 rare rows, risk about .03 | 6% | .000 | .933 | .996 |
| 150 rare rows, risk about .01 | 19% | .467 | .899 | .998 |
| 12 rare rows, risk about .7 | 2% | not read apart | .952 | .977 |
| 12 rare rows, risk about .05 to .1, a continuous blip feature (`silent3.py`) | 16% | .012 | .839 | .991 (today's curve) |

The interval at the oracle SD covers .94 to .96 on the same fits, so the estimate is fine and its SE is not.

**The rule has two parts.** Let v_i be row i's share of the estimate's working variance (`_ReferenceDesign`, the shares behind d), with Σ v_i = 1.

*Part 1: events.* For an outcome value y, the rows with another value hold the share o_y = Σ_{Y_i ≠ y} v_i. The **events behind the estimate** are

e = min_y o_y / Σ v_i².

1 / Σ v_i² is the number of equal rows that would carry the same variance, so one row of another value among K equal deciding rows gives e = 1 at any K. **e < 1/2 withholds.** The variance then rests on less than half of an average deciding row with another value. Under unequal weights that can happen with several raw events, when a few heavy rows of one value carry the variance. The cut is set by the gap in the laws below, and coverage under it is poor: .00 to .25 in the unweighted laws, .65 to .79 in the weighted ones (2.6). For a continuous outcome e = (1 − max v_i) / Σ v_i², which is at least .58 when 1 / Σ v_i² ≥ 2, about where d + 1 reaches 3. So part 1 adds nothing to the d rule there.

*Part 2: constant cells.* Part 1 can miss an estimate that reads a constant cell beside a cell that varies. At node t take the design row d_i = [φ_t(H_i), coding(A_i) ⊗ φ_t(H_i)]. Row i with value y is *silent* when d_i reads a direction that no row with another value reads: with orthonormal columns Q, an eigenvector of Q_y'Q_y with eigenvalue above 1 − 1e-10. The scan covers each value that two or more rows share. The *silent share* s is 1 − V₀ / V, where V₀ is the working variance with the silent rows' own-node residuals set to 0, cross-node covariance included. A share below 0 counts as 0. **s > .10 withholds, and .01 < s ≤ .10 takes the label.**

*Why .10 and not X319's 1%.* A missing share s shortens the SE by √(1 − s). A nominal 95% interval then covers .944 at s = .05 and .937 at s = .10. With rare events and several binary modifiers, a dense average effect takes a median 6% of its variance from cells with no event, and today's interval covers .95. A cut at 1% would hide 58% of those intervals. The label tells the reader of the cost.

**What the two parts do** (`silent_rule/`, "constant" means that the deciding rows have one outcome value):

| law | fits | constant | withheld | mismatch | coverage today, all | shown, new |
| --- | --- | --- | --- | --- | --- | --- |
| `silent0` (12 rows, reference level) | 600 | 182 | 182 | 0 | .697 | 1.000 |
| `silent1` (12 rows, treated level) | 468 | 65 | 65 | 0 | .859 | .998 |
| `silent40` | 600 | 47 | 47 | 0 | .922 | .998 |
| continuous feature, zero-inflated cost: `blip[A2:1:A1]` | 800 | 200 | 200 | 0 | | .925 |
| 12 high doses, the others 0 to .02 | 400 | 99 | 99 | 0 | .750 | .997 |
| 12 high doses, the others 0 to .1 | 400 | 99 | 99 | 0 | .777 | .997 |
| 60 randomised rows among 1,940 with a fixed treatment | 600 | 127 | 171 | 44 more | .783 | .998 |
| 3 modifiers, saturated, risk .02: average effect | 500 | | 17% | | .946 | .952 |
| 2 modifiers, saturated, risk .01: average effect | 400 | | 35% | | .955 | .969 |

On every constant fit e is at most .41, and on every other fit of the first six laws at least .78 (the dose laws; 1.03 in the others). Of the 44 extra fits of the randomised group, e is below 1/2 because a row with an unlikely treatment carries most of the variance. On all 171 withheld fits together today's interval covers .246.

**Part 2 on hard inputs** (`silent3.py`, 12 rare treated rows):

| outcome in the 12 rows | features at node 2 | residual SD there, and overall | share of the thin blip | result |
| --- | --- | --- | --- | --- |
| zero-inflated cost, all 0 | A1, L2, A1 × L2 | .020, .789 | .927 | withheld |
| counts 0 to 2, all 0 | A1, L2 | .016, .821 | .940 | withheld |
| binary, 1 when L2 > 0 | A1, L2, A1 × L2 | .320, .460 | 0 | shown |
| binary, one event | A1, L2 | .285, .460 | 0 | shown |
| binary, one event | A1, L2, A1 × L2 | .278, .460 | .817 | withheld: one event cannot show the noise of two coefficients |
| normal | A1, L2, A1 × L2 | | 0 | shown |

On 112 node designs of the table above, 19 with a flag, part 2 gives the flags of rev 1's rule.

**Choices, with reasons.**

- *Not X319's `constant_cells`.* That test is built for cell means that may have a log or logit link. The SNMM equations are linear. With a continuous feature it misses the first two rows and withholds the third.
- *Not "the least-squares fit is exact".* It misses the second row, where the residuals are small and not 0.
- *The reference arm is part of the design.* Without φ_t alone, a silent reference level is missed (second line of the first table).
- *A share, and not any loading.* A dense coefficient reads a silent cell of 12 in 2,000 rows with a share below 1% and covers .943 to .957. With several cells the share grows, so the cut follows the coverage that it costs.
- *Events of the estimate, and not of a direction with a tolerance.* A tolerance on part 2's eigenvalues caught the dose laws too, but it withheld .80 of the fits of the randomised group whose outcome varies, and those cover .994.
- *The observed Y at every node.* The blipped-down outcome is Y minus fitted terms, so rounding would decide whether it is constant.
- *Clusters* use the row flags and the row shares v_i of the same working variance. Events are rows, because the question is whether any outcome differs.
**Known misses.** The list is what the reviews and these checks found, not a proof of completeness. (a) A direction that only an all-0 cell and an all-1 cell read together, neither alone. (b) An earlier node where Y varies but the blipped-down outcome does not, such as Y = A2 wherever A1 = 1. The thin node-2 blip is then withheld, and the first blip can still be shown. (c) A constant group of any size, when the other rows read the estimate weakly and events are common among them. For K high doses near 1 among N rows whose other doses have variance V and risk p, those rows add about p (K² / N + N V) to e. With 12 high doses, the others 0 to .1 and a risk falling from .3 to .1, e is .65 to .93 on the 289 constant fits of 1,000. None is withheld, they cover .640, and all shown fits cover .894. With 60 high doses, the others 0 to .02 and a risk from .3 to .03, all shown fits cover .898 (`dose_common.py`). A higher cut has no margin, because varying fits start at .78. All three go in the docs, and a test pins each, (c) with both laws. The docs say it in plain words: with a continuous dose, few high doses and no event among them, the interval can be too short.

**After withholding.** The remaining intervals over-cover on those laws (.98 to .998), because the fits with no event are the ones far from the truth. The docs say so.

### 2.5 The model check

`check_model` (`structural.py:4870`) already reads a Hotelling law at a finite ν (`_wald_pvalue`, `structural.py:1640`). The scope's worry was a chi-square reading. Size at a nominal 5%, 1,000 to 2,500 draws each:

| design | contrasts | shipped | chi-square, for comparison |
| --- | --- | --- | --- |
| dense, n = 500 and 2,000 | 3, 7, 7 | .037, .036, .042 | .056, .117, .074 |
| 45, 60 and 100 clusters | 3, 7, 7 | .041, .028, .021 | .066, .146, .128 |
| thin, rows and clusters | 3 or 7 | .014 to .046 | .086 to .246 |
| binary, n = 1,000 and 4,000 | 7, 7 | .063, .055 | .081, .056 |

So the check needs no change. **One cell does not meet "holds its level".** In sample, seven binary contrasts at n = 1,000 reject .062 to .068; at n = 4,000 they reject .055. With five folds the same cell rejects .033. With the true covariance the in-sample size is .055 (standard error .004), so the likely cause is the check's covariance, which is about 4% too small on average (`oracle.py`, [review 2](plan-review-2.md), finding 8). That covariance is first-order on purpose (`structural.py:5034`): the difference of the two fits can be exactly 0, and correcting one side alone would give it a variance. Correcting both needs the leverage of the LTMLE side, which no code gives. The plan accepts this cell: the default fit is cross-fitted, and the docs state the in-sample size. An estimate that 2.4 withholds cannot enter the check: the check already refuses an input whose status supplies no inference.

### 2.6 Where the new rule is not .95

| case | today | new | what the user reads |
| --- | --- | --- | --- |
| weights with log SD 1, binary, 20 rare rows, risk about .3 to .65 | .880 to .921 | shown .954 to .981; 16% to 31% withheld | `sparse_arm_plugin`, or no interval |
| the same, 30 rare rows | .899 to .925 | shown .949 to .959; 9% to 17% withheld | the same |
| the same, 20 rare rows, risk about .1 to .2 | .853 to .861 | shown .992; 37% to 40% withheld | the same |
| weights with log SD 1, Gaussian, 12 to 30 rare rows | .929 to .949 | .972 to .979 | `sparse_arm_plugin` |
| centred exponential noise, 8 to 12 rare rows | .921 to .933 | .927 to .934 | the documented limit on skewed noise |
| Gaussian, 6 rare rows, no weights | .947 to .950 | .952 to .960 | supported, gated in section 5 |

The weighted binary rows are `silent_rule/wbin.py`, 700 draws a law. Today's interval covers .65 to .79 on the fits that lose it.

**The label's floor.** 24 deciding rows for a cross-fitted fit (`ATT_ARM_FLOOR`) and 40 in sample (`FEW_CLUSTER_THRESHOLD`), the pair X319 uses (`_projection_leverage.py:491`). It applies to a binary outcome and to unequal weights. Unweighted continuous outcomes are exempt, because the study gates them at 6 rows. This is a rule on evidence, not theory, and the status text says "measured". Binary SNMM fits read `experimental` today already, because every `G42` support row holds a continuous outcome. The label adds the reason.

### 2.7 Rounding

`_carrying_curve` counts the rows with `curve != 0.0` (`influence.py:2654`). For a blip intercept with a binary modifier, the curve is 0 by algebra on part of the rows, and 145 to 575 of them survive at 1e-16 of the largest term. The degrees of freedom then depend on row order: 974, 1,037 or 1,043 on one estimate, against 1,098.3 in every order when rows below 1e-12 of the largest term count as 0.

**The rule.** A row counts when |curve_i| > 1e-12 · max |curve|. The threshold is relative, so units do not matter. A real contribution that small cannot move a variance in double precision. All-zero curves count no row. The threshold is safe at every site of section 3: dropping such rows can only raise the df.

**It is not enough for the SNMM.** The rounding error grows with the conditioning of the features. With a calendar year as a feature (mean 2,020, SD 1) the algebraic zeros reach 1e-10 of the top, 934 of 1,039 are still counted at 1e-12, and the df move between 117.8 and 118.7 with the row order. So `_solve` changes the basis:

1. Scale each node's own-node residual design to orthonormal columns (QR), and solve in that basis.
2. Map each curve back to the reported coefficients.
3. Set an entry to 0 when it is below 1e-9 of the sum of the absolute values of the terms that form it.

`round2.py`: every algebraic zero clears on five feature scales, no real row does (their smallest ratio is 4.8e-4), real rows move by at most 3e-8 of the top, and the df are 121.0675 in four row orders. A curve that combines blips (`_level_curve`, `contrast()`) cancels once more, up to 8.3e-13 of the top in one case, too close to 1e-12. So those builders apply step 3 to their own terms. A feature set close to the identification floor (`_check_positivity`, 1e-8) can still keep a few such rows.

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
| `contrast()`, `ate_regimen`, levels | covered, own gradient; needs the change of `results.py` in section 3 |
| three nodes, categorical and continuous doses, covariate features | covered by the generic design; tests on each |
| refits by refuters and frozen folds | covered, same `_fit_draw` |
| model check | inputs' statuses only |
| stored copies | `StructuralRepeat.reference_design` holds the silent flags and the outcome codes, so a loaded result answers `contrast()` |
| simultaneous band | normal: not reported when any member reads `deciding_df`. t: reported, each member capped at its `deciding_df` (`multiplier.py:1339`) |

3. **Which input breaks the rule?** A constant group of high doses beside common events: 2.4, miss (c), shown coverage .89. Skewed noise: .927, and .925 on the shown fits of the zero-inflated cost. Both are documented.
4. **What ends the row?** If the pilot's kept coverage is below .94 on an unweighted cell of section 5, stop and replan. The rounding fix (2.7) and the withholding (2.4) can then ship alone.

## 3. Code

| file | change |
| --- | --- |
| `longitudinal/_structural_leverage.py` | new `one_value_rows(design, weights, values) -> BoolArray` and `events_behind(shares, values) -> float` (2.4). `corrected_scores` (213) takes Σ and uses the root of 2.2. `largest_shares` (279) stays. `_root_solve` goes when nothing calls it. Module docstring |
| `longitudinal/structural.py` | `_solve` (829) passes Σ of the first-order residuals, and solves in the basis of 2.7. `_bands` (3199) reads `bars_default_band(chosen, self.band_reference)` (`influence.py:1476`) in place of `has_t_reference`. `_ReferenceDesign` (926) gains the `(n, T)` flags, the coded outcome, `silent_share(coefficients)` and `events(coefficients)`. `_estimates` (3158 to 3172) builds the design for unclustered fits too and sets `deciding_df`, the withheld status with its `design_status`, and the label. `_derived_reference` (4824) returns d for rows. `StructuralRepeat.reference_design` (1428) docstring |
| `structural.py:2141` | `_warn_thin_cell` reads `reference_design is not None` as "clustered". It must read the data instead, and its sentence names the t of the deciding rows on unclustered fits |
| `inference/results.py` | `DerivedReference` (905) returns the status, `reference_df`, `deciding_df` and the label's note. With `reference_of`, `smooth_contrast` starts from each input's `design_status` where the input is `few_deciding_units_plugin`; today `_status_before_deciding` (935) does so only for inputs with a `deciding` record, so a combination of withheld inputs can never be shown (1091). **Clustered fits share this path**: a contrast that many clusters decide becomes visible although an input is withheld. Tested there too |
| `inference/influence.py` | new `carrying_rows(curve)`; `_carrying_curve` (2654) reads it |
| `effect_curves.py:729`, `inference/cluster.py:233` and `928`, `inference/replicate.py:418` and `781` | read `carrying_rows` |
| `longitudinal/_structural_memory.py` | `root_bytes` (185) for the T × T arrays; `_kept_columns` (201) counts the design on unclustered fits, with the flags at one byte each and the outcome codes |
| `_inference_status.py` | `few_deciding_units_plugin` (1515): add both parts of 2.4 for an SNMM. The text must also fit a fit whose outcomes vary but where a few heavy rows of one value carry the variance. `sparse_arm_plugin` (1756): name the SNMM. The 1% to 10% label gets its own note, because its estimates can rest on thousands of rows: part of the variance comes from cells whose outcome never varies, so the interval can be slightly short. A test reads both texts |
| `_support_rows.py` | limits of `G42.two_nodes` and `G42.weighted` (7503, 7548), evidence `snmm-few-rows` |

An interval that reads `deciding_df` keeps `reference_df=None`, so its support kind stays `wald` (`_support.py:4446`), as for X319's rows. No `wald_t` licence is needed on rows.

**Shared code with X336.** `_projection_leverage.py` does not change. Both rows may touch `results.py` and `_inference_status.py`. Whichever is ready first lands first, and the other merges main.

## 4. Tests

| test | fails when |
| --- | --- |
| exact variance: E of the corrected variance equals the truth to 1e-10 on a weighted design of two and three nodes, rows and clusters | the root is today's root (.884) |
| row form equals cluster form with one row a cluster | either root is wrong |
| one node, equal weights: the new curve equals (1 − h_i)^(−1/2) times the plain one to 1e-10 | the root is wrong in the classical case |
| a cross-node witness: Σ with correlation .6 between nodes | the root ignores the off-diagonal of Σ |
| silent cell at the treated level, at the reference level, at one of three levels, at a dose of 0 | φ_t is left out of the design |
| all-event cells as well as no-event cells | only one end is read |
| the six inputs of 2.4's second table, with their results | the rule returns to cells, to separation, or to an exact fit |
| the three misses of 2.4, asserted as today's behaviour | the docs and the code part ways |
| two nodes whose residuals correlate at .99 | the share drops the cross-node covariance |
| shares of .005, .05 and .15: shown, labelled, withheld | a cut moves |
| one event among 12, 40, 150 and 1,000 equal rows: e = 1 and shown; no event: withheld | e depends on K |
| the dose law and the randomised group, one constant and one varying draw each | part 1 is dropped |
| a constant cell of 150 beside a varying cell, risk .3 elsewhere: e > 1/2 and s > .10 | part 2 is dropped |
| values shared by two rows, and a value of one row | the scan's rule and the text part ways |
| node-1 cell with one value of Y | flags read only the last node |
| band: normal absent and t present on a thin unclustered fit, for one split and for repeats | `has_t_reference` returns |
| `contrast()` of two withheld inputs whose silent loadings cancel is shown, and one whose loadings add is withheld; on rows and on clusters; a thin contrast of labelled inputs keeps the label | the smallest input rule returns |
| repeats: withheld in 0 and in 1 of 3 splits; the smallest d of the shown splits is read | the median drops a split's status or d |
| weight-0 rows in a silent cell do not make it vary | weights ignored in the scan |
| save, load, then `contrast()`: one that each part withholds stays withheld | flags or outcome codes are not stored |
| one heavy row of one value and several light rows of the other: withheld; the same rows at equal weights: shown | e ignores the weights |
| unclustered fit with d + 1 = 2.5, 3.5 and 39.6 | a threshold moves |
| `carrying_rows`: scale by 1e-200 and 1e200; a permutation of rows leaves the SNMM's df equal to 1e-6 relative, with a binary modifier and with the calendar-year features, for blips and for `contrast()`; a real row at 1e-9 of the top still counts | the threshold is absolute, or too high |
| label: binary at d = 23 and 25, weighted continuous, unweighted continuous at 6 rows (no label) | the exemption or the floor |
| memory prediction for unclustered fits stays above the measured peak | `_kept_columns` |

Update `test_structural_deciding_clusters.py` lines 540 and 795, which assert that an unclustered fit has no reference design, and `test_structural_leverage.py`: `test_the_corrected_curve_is_the_inverse_root...` pins `(I − M)^(−1/2)` and is replaced by the exact-variance test. `test_a_zero_score_stays_an_exact_zero...` stays: the clustered P × P root must set the score of a cluster with only zero scores to 0 explicitly.

## 5. Studies

### 5.1 New study `snmm-few-rows`

`snmm-near-floor` does not rerun (5.2). The new rule shifts its three rare laws by about +.01, so the new study measures the same laws under the shipped rule, with a control that works, and becomes the evidence that `G42.two_nodes` cites for thin estimates.

One split of five folds, GLM nuisances, n = 2,000, targets per law as below. Fits are conditional on returning, and `attempts.csv` counts what is lost, as in `snmm-near-floor`.

| cell | law | kept fits | gate |
| --- | --- | --- | --- |
| `rare0`, `rare1`, `r04b` | the laws of `snmm_near_floor.py`, at least 6 rare rows, Gaussian | 30,000 each | exact 99% coverage interval inside [.94, .97]; 99% bootstrap interval of the SE ratio inside [.93, 1.07] |
| `binary0`, `binary1` | binary, risk about .3 to .7, 22 rare rows at either level, so d is about 24 to 26, the label's floor | 60,000 each | the same |
| `silent0`, `silent1` | binary, risk .05 to .1, 12 rare rows at either level | 10,000 returned each | *decision*: every fit whose rare cell has one outcome value is withheld for the two thin targets, and every other fit is shown. *Coverage* of the shown intervals: 99% lower limit at least .94. At least 5,000 shown |
| `silent40` | binary, risk about .03, 40 rare rows | 10,000 returned | the same |
| `silent_continuous` | zero-inflated cost, probability of a cost .1, features A1 and L2, 12 rare treated rows | 10,000 returned | the same decision gate for `blip[A2:1:A1]` alone: a time-varying feature allows no regimen contrast (`structural.py:2065`). Coverage is reported, because a cost is skewed, and so is the label of `blip[A2:1:L2]` |
| `silent_dose` | a continuous dose: 12 rows at .9 to 1.1, the others 0 to .02; risk .05 + .05 × dose | 10,000 returned | the decision gate and the coverage gate for the node-2 blip |
| `saturated` | three binary modifiers with all interactions, risk .02 | 10,000 | reported: the withheld and labelled rates and the coverage of the average effect |
| `weighted34` | Gaussian, weights with log SD .5, 34 rare rows, so d is about 24 | 30,000 | coverage inside [.94, .97] and the SE ratio, as above. It supports the label's floor of 24 rows on weighted fits |
| `weighted12` | Gaussian, weights with log SD 1, 12 rare rows | 20,000 | 99% lower limit at least .94; SE ratio inside [.93, 1.07] |
| `weighted_binary`, `weighted_events` | the second and third lines of 2.6 | 10,000 each | reported, no verdict: the withheld rate and the shown coverage |
| `skewed` | centred exponential noise, 12 rare rows | 10,000 | reported, no verdict |

Targets are the two thin estimates of each law: the first and modifier blips when the rare level is the reference, the modifier and the contrast otherwise.

**Added in the implementation** (independent review, findings 7, 8 and 10): a `cases` gate on every decision cell, at least 5% constant and 5% varying samples among the returned ones; the `former` control computes the X231 root in full; `decisions.csv` gives each estimate's coverage over every returned fit that shows it, and the share of constant samples that a fit refused. A kept fit is one that returns and shows every estimate the cell reads, so the silent cells hold 10,000 shown fits.

**Controls**, on the same fits:

| control | reading | must |
| --- | --- | --- |
| today's rule on `silent0`, `silent1`, `silent40`, `silent_dose` | all returned fits, status ignored | 99% upper limit below .95 |
| today's curve and df on `weighted12`, first blip only (it covers .935; the modifier's .941 is too near .95 to gate) | the X231 root with today's reference | 99% upper limit below .95 |
| no correction on the three Gaussian laws | the first-order curve with its own moment df and **no** `deciding_df` | 99% upper limit below .95 |

The last control must not read the new df. With it the uncorrected curve covers .942 to .952, because the wider t hides the missing correction. With its own df it covers .926 to .938 ([review](plan-review-1.md), finding 5), and .932 to .935 in the 60,000 fits of `snmm-near-floor`.

**Red reading, declared before the run.** Red coverage with a green SE ratio points at d or the skew term. A red SE ratio points at the root. A red decision gate points at the flags, and a red shown-coverage at the reference. A red control means that the study cannot see its defect. None moves a band, a size, a law or a seed.

**Comparator.** None. No package reports this correction for an SNMM. EconML's `DynamicDML` has a sandwich variance and no leverage correction.

**Sizes.** An exact 99% interval inside [.94, .97] passes with these probabilities:

| true coverage | 20,000 | 30,000 | 60,000 |
| --- | --- | --- | --- |
| .945 | .664 | .870 | .996 |
| .947 | .954 | .996 | 1.000 |
| .950 to .960 | 1.000 | 1.000 | 1.000 |
| .963 | .998 | 1.000 | 1.000 |
| .965 | .921 | .989 | 1.000 |

The controls pass with probability at least .995 up to a coverage of .940 at 20,000 or more fits, and up to .938 at 10,000.

Coverage measured under the new rule on these laws (`run4.py`, 1,982 to 6,000 fits a law, two targets each):

| cell | new coverage | SE ratio |
| --- | --- | --- |
| `rare0` | .958, .960 | 1.001, 1.003 |
| `rare1` | .957, .958 | 1.000, .994 |
| `r04b` | .957, .956 | .985, .987 |
| `binary0`, `binary1`, at 30 rare rows | .946 to .952 | 1.005 to 1.010 |
| `binary0` at 22 rare rows (review, 4,000 fits) | .947, .945 | |
| `weighted34`, at 50 rare rows (review 2, 4,000 fits, d = 35) | .954, .959 | .996, 1.000 |
| `weighted12` | .977, .979 | 1.003, 1.017 |

At these values each coverage gate passes with probability at least .99, at the .945 of the last binary line included (.996).

**Pilot before the declaration.** 10,000 kept fits per gated cell with excluded seeds, about 5 CPU-hours. The design test then computes the joint pass probability from the pilot, averaged over the pilot's error. All misses together must be at most .10. The declared sizes above are minimums, and the pilot can only raise them. If a cell's pilot coverage is outside [.943, .967], the plan returns to section 2 before any declaration.

**Budget.** About 20 CPU-hours for the run, at .17 s per attempt measured here, plus 5 for the pilot. It shards by replicate key.

### 5.2 Registered studies on the changed path

| study | judgement | why |
| --- | --- | --- |
| `snmm-near-floor` | stands, `recorded-before` row | the projection below; its GLM bands get a paired probe of 200 fits each |
| `snmm-clustered-thin` | stands | no weights and a continuous outcome: d and the flags do not change, and the root moves standard errors by an amount that a paired probe of 200 fits measures (about 1e-4 is expected) |
| `structural-nested-mean`, `structural-nested-mean-repeated` | stand | every cell holds many rows. A paired probe counts the estimates with d + 1 below 40; any in a gated cell gets 200 paired fits |
| every other registered study | rounding only | one replicate each with a counter in `carrying_rows`: name the studies where the count moves, then compare the interval multipliers. Expected size: below 2e-3 relative, always narrower. A gate whose margin is smaller gets a paired probe |

**`snmm-near-floor`, projected** (committed values plus the paired shift):

- *Coverage gates pass.* The projected 99% intervals run from .951 to .962, inside [.94, .97]. SE ratios move by less than 1e-3. So the positive verdicts, which license the label, hold for the new code.
- *Mutation gates.* The study builds the uncorrected interval with `rebuilt` (`snmm_near_floor.py:508`), which would now carry the new `deciding_df` along. The control would then cover .943 to .950 and no longer show the missing correction. The control is defined as the first-order curve with its own df, so `uncorrected` (`snmm_near_floor.py:492`) clears `deciding_df`. `rebuilt` must not: a design test rebuilds the reported curve and expects the reported interval. `test_the_mutation_changes_the_curve_and_nothing_else` and the docstring are updated. For the committed run that edit changes nothing, because its unclustered estimates had none. The control then covers .926 to .938, and the gate passes.

So every declared reading passes in projection, and by the rerun rule the result stands. The `recorded-before` row names the new study as the current evidence for thin intervals. The row of this study exists already (`recorded-before.md:161`) and says that every gated cell keeps its numbers. It is rewritten. The implementation repeats the paired probe on the merged code with 2,000 fits a law and the study's own seeds (200 fits leave a standard error of .007 against a margin of .008), and reruns the three rare laws if a projected gate fails.

Each study that moves gets its `recorded-before` row and note. The implementation review checks the list.

## 6. Plots and assessment

No result class, engine, family, estimand, method or support-key value is added, so no new sweep kind or plot matrix entry.

| operation | answer |
| --- | --- |
| estimate and regimen plots | unchanged code. A withheld estimate draws as a point with no interval, the path that `few_deciding_units_plugin` takes on clusters. One test on an unclustered SNMM |
| simultaneous band plots | the normal band is absent when `deciding_df` is set, and its refusal text exists. The t band draws. One test each on rows |
| `check_model` | unchanged, with a test that a withheld input is refused with its reason |
| refuters, placebo and subset refits | unchanged; they refit through `_fit_draw` |
| sensitivity | operations that read a standard error refuse a withheld estimate already. One test |
| bootstrap | unchanged. The status's bootstrap note applies |

## 7. Docs

- `docs/technical-reference/structural-dynamic-effects.md`: leverage correction (lines 230 to 276: the derivation, the rows "several nodes" and "unequal weights", and the .90 to .93 probe of a binary outcome are all out of date), clusters, status, support label, model check (the size table of 2.5), refusals, memory, validation.
- `docs/technical-reference/inference.md`: which rows the small-sample degrees of freedom count, the projection leverage section's list of users, the status table.
- The cost of the withholding rule, with the rates of section 1.
- `docs/technical-reference/scope-and-refusals.md`, `evidence.md`. The `G42.weighted` limit that quotes .940 and .941 describes the old interval.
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
