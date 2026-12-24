# X319 implementation review 1a: the statistics and the curves

**Verdict: merge after fixes.** Reviewed at cleverly-tmle `f59f8347` against plan rev 7.

Counts: 0 blockers, 3 majors, 2 minors, 0 nits.

## Verified, no finding

- *Exactness, own dense residual maker, designs the tests do not use* (n = 84, unequal `v`, residual spreads and weights within a row). The expected
  corrected variance equals the truth within 2e-15 relative with rows at R = 3 and q = 4, with 17 unsorted unequal clusters at R = 1, and with clusters nested in
  two blocks at R = 3. One configuration fails: finding 1.
- *Joint reference, own simulation* (40,000 samples a design). The p-values at the simulated 0.10, 0.05 and 0.01 critical values:

  | design | 0.10 | 0.05 | 0.01 |
  | --- | --- | --- | --- |
  | 300 rows, one term on 6 rows, q = 2 | 0.0997 | 0.0494 | 0.0099 |
  | the same, q = 4 | 0.1007 | 0.0514 | 0.0101 |
  | 50 unequal clusters, dense, q = 2 | 0.0996 | 0.0492 | 0.0101 |
  | the same, q = 4 | 0.1014 | 0.0504 | 0.0100 |

  `T^2` = 0 gives 1. 1e3, 1e8 and infinity give a flagged bound near 0.0008. A singular working variance raises `LinAlgError` (read in its test).
- *The point pulls are right.* Central differences through the shipped solver match `D B^-1 U'` to 5e-10 for the difference projection (pooled, by fold, by stratum, and with
  the linear fluctuation) and for the MSM fluctuation (pooled and by stratum). For the log ratio the gap is 4e-3 at a residual SD of 0.03 and falls in proportion to the
  noise, as it must when the covariate depends on the fitted means. Only the tests are missing (finding 2).
- *Mutations that a test catches:* the log-ratio sign, folds ignored in `B`, the fluctuation read as solving nothing, half the pull of a cluster, the blip's weight scale, the pre-node
  offset of a blip, and `reference_df` read for `design_df` in the joint test.
- *Read against the plan, by code and existing tests:* signs, masks and loadings of the point, MSM, SDR and IPSI, iterated-mean, hazard and blip pieces; the tuner and `DRTMLE` correction terms as fixed terms; the
  stratum embedding; the median over splits; jackknife and replicate fits, which keep the first-order curve.
- *Readers of a curve.* `score`, the curve's residual margin, `score_check`, the replicate centring check, the fold-level diagnostic and the study helpers in `tests/studies` that read a projection curve each read the
  right one. The one reader left on the old curve is the golden test of finding 3.
- *Nuisances.* The diff adds no learner to the library, and no label, key or reason reads one. The one new learner class is a fixed function in a test.
- *Numerics.* Zero-weight rows, near-collinear features, one row in a block and n below p give finite curves, and what cannot be estimated is reported. Nothing found that depends on the Python version. Only 3.13 was run.

## Findings

### 1. Major: a cluster that spans strata is corrected with one stratum's equations

`src/cleverly/inference/_projection_leverage.py:1102`, `fold = piece.fold[rows[starts]]`.

`fold` is read from the first row of each cluster. Under `strata=` the marginal fluctuation solves one block a stratum (`estimators/tmle.py:11160`), and a cluster can hold rows of several strata, such as a
household with both sexes. All its rows then take the basis, the total and the root of its first row's stratum. Folds do not show this, because they keep clusters whole.

- Dense residual maker, 17 clusters over two blocks: the expected variance over the truth is 0.44 to 2.54 by coefficient, where it should be 1.
- Whole fits, `TMLE(msm=MSM.linear(modifiers=("V",)))` with `strata=` and `id=`, 200 clusters of 4, `V` on 16 clusters, 900 draws:

  | curve | root-mean-square SE over SD, V | the same, a:V |
  | --- | --- | --- |
  | shipped | 1.103 | 1.073 |
  | corrected by (cluster, stratum) | 1.047 | 1.015 |
  | first order | 0.966 | 0.932 |

  Fit by fit, the shipped SE over the right one runs from 0.97 to 1.30 (1st and 99th percentiles) for V. Dense coefficients move by 0.1% to 0.2%.
- The result also depends on the order of the rows, through the first row of each cluster.

It affects the marginal coefficients of a stratified clustered fit: the MSM and the difference projection. The marginal log ratio pools its strata, and a stratum's own coefficients hold one block.

*Fix.* Take (cluster, block) as the unit of the correction for a piece with `fold`, and keep the cluster for `by_unit` and for the centring factor. Blocks are independent under the working law, so this is
exact: 1e-15 on the same three designs. Add a case to `CASES` in `test_projection_leverage.py` whose folds cut across clusters. Today's `clusters, weights, folds` takes `cluster % 2`.

### 2. Major: no test sees most of the pull factors that the fits build

Plan section 4 asks, for each family, for finite differences on the shipped solver, and for a failing mutation. `test_longitudinal_projection_pieces.py` does it for the iterated mean on the identity link and for the
hazard walk. The point family has none. The pull vanishes from the first-order curve, so the exact-law tests cannot see it. These mutations pass every test they were run on:

| mutation | place |
| --- | --- |
| `v` replaced by 1 in the point fluctuation | `_projection_leverage.py:681` |
| the weighted form's `1 / size` dropped | `_projection_leverage.py:683` |
| the fold and stratum blocks dropped (`block=None`) | `estimators/tmle.py:11160` |
| the slope of the log-ratio projection replaced by 1 | `inference/influence.py:6407` |
| `dm/deta` replaced by 1, point MSM | `inference/influence.py:6210` |
| `dm/deta` replaced by 1, iterated mean, SDR and IPSI | `longitudinal/msm.py:1167` |
| `dm/deta` replaced by 1, hazard | `longitudinal/hazard.py:4200` |
| the slope of the log-ratio calibration projection replaced by 1 | `effect_curves.py:2639` |

The first five were run one at a time on ten projection modules (569 tests), and then together on 1,665 tests of the MSM, projection, stratified, conditional-contrast, score-assessment and stopping-rule modules. Only
the two golden tests of finding 3 failed there, and they fail without a mutation. The two longitudinal ones were run on the pieces module, with
`test_longitudinal_msm.py` and `test_hazard_msm.py` in turn, and the last one on `test_score_assessment_tmle.py`.

*Fix.* One parametrized point test in the form of `_mean_moves`: a learner that reads no outcome, a small change of the outcome, and `D B^-1 U'` against the move of the targeted mean and of the fitted projection. Cases:
difference, log ratio (small residuals), MSM with a logit link, the log-ratio calibration, `target_weights=True`, fold targeting, strata. Add a log-link and a hazard case for the projection slope of the longitudinal families.

### 3. Major: three tests are red on the branch

`tests/unit/test_stratified_alternating_bit_identity.py::test_each_shipped_fit_is_unchanged[continuous_msm_identity]` and `[strata_msm_identity]` fail on the unmodified checkout. The golden
values hold first-order curves and their variances, and the fits now report corrected ones, so the numbers move as intended. The points agree.

`tests/unit/test_serialization.py::test_every_memo_owner_either_drops_its_memos_or_reaches_no_artifact` fails too: `PooledCovariance._factor` (`_projection_leverage.py`) is a `cached_property`, and the class writes it into its
pickled state. `DecidingCombination` already drops its memos.

These came up in about 4,200 tests of the modules that use a working model or a projection. The fast suite was not run, so others can be red.

*Fix.* Give `PooledCovariance` the `__getstate__` of `DecidingCombination` (or name it in `_UNREACHABLE_MEMO_OWNERS`, if no artifact can hold it). Put the `first_order_projection` fixture on the two golden cases. The golden values then stay as recorded and still check the pieces. Do not record them again from the corrected curve.

### 4. Minor: the rank cut reads the terms' units, and what it drops is not reported

`_projection_leverage.py:901`. `keep = values > ZERO_VARIANCE * max(values)` reads the raw Gram matrix, and a direction it drops is in neither `white` nor `unread`. So the piece loses its variance there and nothing withholds the
coefficient. `check_projection_rank` refuses a design at the same 1e-10, but on another matrix: weighted, or the design and not the hazard walk's covariate. Between the two the loss is silent.

- Difference projection on income in dollars (median 38,000), weighted and clustered: the weighted reciprocal condition number is 1.4e-10 and passes, the unweighted one is 8.8e-11. The projection piece of the intercept is 0. The
  reported SE moves by only 0.3% there, because the piece is small on that law.
- Hazard MSM on income in dollars against the same fit in thousands: the plug-in SE is 0.58 to 0.71 of the right one. Every such fit found was withheld for other reasons, so no shown interval was seen wrong.

It also breaks the claim that recoding a basis moves no interval.

*Fix.* Scale the metric to a unit diagonal before `eigh`, and scale the basis back.

### 5. Minor: a block with no scored row crashes a clustered fit's correction

`_projection_leverage.py:987`. When every weight of a block is 0, `white` has no row, and `eigvalsh(variance)[:, -1:]` leads to an `IndexError` on clusters. On rows the same input gives a share of 1 for *every* coefficient, so all are withheld, although a
block without weight holds none of the variance. Shown by a direct call of `correct` only. No whole fit was found that reaches it.

*Fix.* Skip a block whose summed pull and variance are both 0, in `_totals` and in the loop over units.

## Seen beside the row

`targeting_scheme="fold"` with a modifier level that has no row in some fold ends in a bare `numpy.linalg.LinAlgError: Singular matrix` from `EffectModificationSet.project` (`effect_modification.py:769`). `origin/main` does the same, so it is
not counted. On 1,500 rows with 20 thin ones and five folds it came up within 12 draws.
