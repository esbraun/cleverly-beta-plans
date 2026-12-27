# X339 plan: point working-model floors hold only for the models that the study ran

Rev 1, 2026-12-27

Code is cited at cleverly-tmle `45645f68`. `_kinds` is `src/cleverly/estimators/_estimand_kinds.py`,
`_lkinds` is `src/cleverly/longitudinal/_estimand_kinds.py`, `_status` is
`src/cleverly/_inference_status.py`. Numbers are in [evidence/results.md](evidence/results.md).

## 0. Sources read

No paper. The rule limits a claim to what a registered study ran. The study is
`few-cluster-point-estimands` (`tests/studies/few_cluster_point_estimands.py:208` for the working
model `(1, a, W1, a W1)`, `:296` for the projection on `(1, W1)`, `few_cluster_point_laws.py:292` for
its draws). Both ran on two arms, with equal projection weights, on a W1 drawn by row. The pattern is
the one that X54 S-l3 shipped for `LTMLE` (`_lkinds:216`, `:261`, `:339`).

## 1. Scope

**Ships.** An `msm[...]`, `cate_projection[...]` or `log_crr_projection[...]` coefficient keeps its entry
in `POINT_ESTIMAND_FLOORS` only when all of these hold. Otherwise its kind is `None` with the reason
`"outside the measured magnitudes"`. It then reads 40 and, below 40 effective clusters, takes
`"unmeasured_estimand_plugin"`: the interval stays and its label is experimental.

| check | read from | same as `LTMLE` |
| --- | --- | --- |
| A. The treatment has two arms | the prepared data | `LTMLE` has it through the panel design |
| B. The projection weights are equal on every row of positive weight and every arm | the evaluated model | yes |
| C. No combination of the terms varies only between clusters | the evaluated design | yes |
| D. The clusters that decide the coefficient are at least .65 of the fit's effective clusters | design, projection and observation weights | yes, with its own bound (.75 there) |

A to C apply to the whole model. D applies to one coefficient, so the others keep their entry.

- **A is a gap this row found.** `_kinds:309` and `:315` read the link and the number of terms but no arm
  count, so three arms and a dose read the two-arm entry. Defects found in a row are fixed in it.
- **D closes the edge of C.** C is exact, so a site covariate plus 1% noise passes it. D takes that
  coefficient off its entry on all but a few draws. It also covers a subgroup that few clusters hold.
- **D's bound** is the 1st percentile of the study's own coefficients at the count where it is lowest, as
  S-l3 set .75 from its draws. With .75, 1% to 7% of this study's own draws would leave their entry.

**Does not change.** Every estimate, standard error, interval, p-value, band and degree of freedom.
`LTMLE` labels. The entries. A model whose entry is 40 already (`msm_identity`) changes its reason, and its
status name from `few_cluster_estimand_plugin` to `unmeasured_estimand_plugin`; it is experimental under both.

**Out of scope, and why.**
- A fit outside the floor families (`repeats=` above 1, `DRTMLE` with an estimated mechanism) keeps the
  default floor of 10 for every estimate. That is X54's rule for all kinds, not a working-model entry.
- Observation weights. They already lower the effective count: with `exp(W)` no draw at 15 clusters was
  without a label.
- 40 clusters or more. No floor of any kind reaches past 40.

**Why not a study instead.** The acceptance allows either. A study could cover one more weight function
or one site covariate, never the open set of weights and designs that a user can declare. The claim would
stay too wide.

## 2. Theory

No estimand, influence curve or remainder changes, so the linear-remainder question does not arise. The
row changes a support label only.

For D, a least-squares coefficient is $\sum_{c,i} \ell_{c,i}\, m_{c,i}$ with
$\ell_{c,i} = (X^\top W X)^{-1} w_i h_{c,i} x_{c,i}$ over the cells $c$ (the arms of a working model, one cell for a
projection). A cluster's part is $p_g=\sum_{i\in g,c}\ell_{c,i}^2$, the effective number of parts is
$(\sum p_g)^2/\sum p_g^2$, and the share divides it by the same count of the observation weights. It reads
the design, never an outcome or a learner. For a log or logit link it is the share of the linear
projection, a design summary and not the link's own leverage, as in `LTMLE`. X319's `deciding_df` reads the
fitted curve and still sets the interval's degrees of freedom.

## 2a. Early challenge

**1. Can it work at all?** The row fails if the classifier cannot see the model, or if the checks take the
study's own model off its entry. `nuisance.msm` and `nuisance.effect_modification` hold the evaluated
arrays at the call (`tmle.py:9927`). On the study's draws, C never fired on W1, and D fired on under 1%. On
W drawn by row at 40 rows a cluster, neither fired in 1,000 draws. Unequal weights are the case with
a real shortfall: coverage .916 to .949 at 15 to 30 clusters where no floor label shows. A label is
all that this rule gives those intervals. It does not repair them.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| in-sample and stacked `TMLE`, `msm=` and `effect_modification=` | covered, tests 1 to 6 |
| cross-fitted `DRTMLE` with a declared mechanism, `cate_projection` | covered, test 6 |
| fold-evaluated `TMLE` | refuses both models |
| `repeats=`, an estimated `DRTMLE` mechanism | untouched, no family |
| strata | 40 already, for both models and every stratum: the stratum names count as terms, so the term count is outside ([strata.py](evidence/strata.py)). The term test stays first, so the new checks never see a stratum name |
| `retarget`, truncation curve, refutations | covered: they pass the same call and the stored arrays (test 7) |
| saved and loaded results | covered: the arrays are stored, no callable is read (test 7) |
| two-phase and case-control designs | reach the same call through `retarget_design`; test 7 runs one |
| missing outcomes | the projection averages over all rows, and so do the checks |
| contrasts after the fit | read 40 already ("derived after the fit") |
| jackknife and replicate refits | read the status of the fit; test 7 runs the jackknife |
| data without clusters | returns before the checks, no floor applies |
| the study's own call (`few_cluster_point_estimands.py:769`) | must pass the model too (section 3) |

**3. Which input would break the rule?** Tried, with equal weights: V with 50%, 90% and 99% of its variance
between clusters, V held in 4, 8, 10 or 12 clusters, a V with t tails (3 df), and a site V. At the entries' counts they cover .936 to
.984. So C and D remove a claim that no study supports; they do not hide a known failure. The cost of D is
a label on good intervals: a t covariate with 3 df loses its entry on 25% to 39% of draws. This is
accepted. The label says that nothing was measured, which is true, and `LTMLE` says the same. The one
measured shortfall that stays without a label is at 40 clusters and above (weights, .92 to .94 in
[scope.md](scope.md)), outside any floor.

**4. What ends the row?** If a reviewer shows that the equal-weight check misses a weight function that
is unequal, or that a coefficient of the study's own model leaves its entry on more than 2% of its draws
at a measured count, the bound or the check is redone. If X54 or a later study registers unequal weights
or site terms at an entry's count, the check for that condition goes.

## 3. Code

1. **New `src/cleverly/_model_scope.py`.** Move `_between_cluster_term`, `_loadings`, `cells_read` and
   `_cluster_shares` there from `_lkinds:261-355`, with `_FLAT`, unchanged in arithmetic, and add
   `equal_weights(weights, rows)` from `_lkinds:215`. Their arguments become arrays (`design`, `weights`,
   `cluster`, `observation_weights`), because the point and longitudinal containers differ. `_lkinds` and
   `longitudinal/estimator.py:395` import them. This is the one shared check of the acceptance criteria.
   - B reads rows with positive observation weight in both estimators. Today `LTMLE` reads all rows, so an
     unequal projection weight on a row that counts for nothing took the model off its entry. That is the only `LTMLE` label
     that can move, from 40 to its entry, and test 5 pins it.
2. **`_kinds`.** `point_estimand_kind` takes a required keyword `model`, the evaluated `MSMSet`,
   `EffectModificationSet` or `None`. Required, so that a caller cannot leave the checks out by omission. The
   `msm` branch (`:309`) and the projection branch (`:315`) first test the terms as now, then call
   `_model_scope_reason(model, column, data)`:
   - A first, `_n_arms(data) == 2`, because a dose stores a row-constant `(K, p)` design (`msm.py:1196`).
   - A model of `None` on these stems raises `RuntimeError`: it is an internal error, not a user state.
   - A projection enters as `(n, 1, p)` with weights of one.
   - `column` is the coefficient's place in `model.terms`.
   - Without `data.cluster` the checks are skipped.
   A to D are computed once per fit, not once per coefficient (a small frozen record built beside `family`
   at `tmle.py:9898`, passed as `model`).
3. **`tmle.py:9927`.** Pass the record built from `nuisance.msm` or `nuisance.effect_modification`.
4. **`_status`.** Add `"point_msm_cluster_share": 0.65` to `KIND_RANGES` (`:529`) with its source in the
   comment.
5. **`tests/studies/few_cluster_point_estimands.py:769`.** Pass the model. Only the recorded
   `package_kind` can change, on under 1% of draws of a later run. `kind` is the declared one, and the floor
   reads that.
6. **`tests/docs_map.py:349`.** Add the new module to "inference statuses and intervals".

## 4. Tests

In `tests/unit/test_estimand_floors.py`, in a class `TestThePointModelScope` beside the `LTMLE` one
(`:1155`). Each fits a real model at a count between its entry and 40, and compares the floor, the reason and
the status. Each row names the mutation that must make it fail.

| test | case | fails when |
| --- | --- | --- |
| 1 | weights absent and constant keep the entry; weights by row, and by arm, read 40 | B returns true |
| 2 | V by row keeps the entry; V by site, and V by site plus W1 beside a W1 term, read 40, for `msm` and both projections (the combined case for `msm` alone, since a projection of the measured size has one covariate) | C returns false; C tests one column at a time |
| 3 | an indicator held in 2 of 32 clusters: `msm[V]` and `msm[aV]` read 40, `msm[1]` and `msm[a]` keep the entry where their own share is above the bound | D returns ones; D is applied to the whole model |
| 4 | three arms for `msm` and for a projection of one pair, and a dose, read 40 | A is dropped |
| 5 | an unequal weight on a row of observation weight 0 keeps the entry, point and `LTMLE` | B reads all rows |
| 6 | cases 1 to 3 in sample and stacked, and cases 2 and 3 for `DRTMLE` with a declared mechanism | a family skips the call |
| 7 | the reading is the same after `retarget`, after `save` and `load`, with the jackknife, and on one two-phase fit | a route drops the model |
| 8 | psi, SE, interval and `reference_df` equal those of the same fit with the checks patched out, to `rtol=1e-12` | the label moves a number |
| 9 | on 200 draws of the study's `equal10` and `unequal_informative` laws at 9, 15 and 30 clusters, at most 2% of W1's coefficients leave their entry | the bound is set too high |
| 10 | the shared functions give the same arrays for a longitudinal model as before the move, against explicit small matrices | the move changes `LTMLE` |

Existing stubs (`:222`, `:232`) pass a small evaluated model. The snapshot test
(`test_estimand_floor_snapshot.py`) uses W1 by row and must pass unchanged. Before the PR, a census runs the
unit files that fit a clustered working model or projection, and lists each status that moves. No
example notebook fits one with clusters.

Shared-test edits to list in the PR body: the stubs above, and `docs_map.py`.

## 5. Studies

None. No number changes, so no registered result is false or needs a rerun
(`docs/development/method-benchmarking.md`, "When a study reruns"). `few-cluster-point-estimands` keeps its
committed rows and its pending rerun. No row in `recorded-before.md` is needed, because no recorded
number would move. The pilots in `evidence/` are plan evidence and are never cited as registered.

## 6. Plots and assessment

No estimator, engine, target, option, result class, estimand or support-key value is added, and no
KINDS entry or plot-matrix entry. `KIND_RANGES` gains one key. Every plot and every refutation, validation and
sensitivity operation reads the status that the fit stamped, and `unmeasured_estimand_plugin` is one that
each of them already handles for other point estimates. The support label of an affected coefficient reads
experimental below 40 clusters; test 1 asserts it through `estimate.support`.

## 7. Docs

- `docs/technical-reference/inference.md`, section "Clusters": a paragraph beside the table of point families
  with the four conditions, and "Working-model coefficients" of `LTMLE` links to it for B to D.
- `docs/technical-reference/method-evidence/few-cluster-point-estimands.md`, "Limitations": the entries of
  the coefficient kinds hold for two arms, equal projection weights and a covariate that varies within
  clusters.
- `docs/technical-reference/msm-projections.md` (cluster text at `:294`) and `conditional-effects.md` (`:637`):
  one sentence each, with a link.
- Then `python -m tests.docs_impact`. The row has no entry in `docs/roadmap.md`, so none is removed.

## 8. Order of work, and the changes in flight

Nothing here waits for another row. The implementation starts from main and merges main again before its
review. The table was read from the branches on 2026-12-27.

| row | shares | order |
| --- | --- | --- |
| X336 (PR 1333) | `tmle.py` at other functions, `_status` status texts, `longitudinal/estimator.py`, `inference.md` | it is ahead, so it lands first; then repeat test 7's jackknife case, whose curves it changes |
| X341 (PR 1332) | one line of `tmle.py` (`:5217`) | either order |
| X337 | `tmle.py` near `:9646`, `_status`, `longitudinal/estimator.py`, `inference.md`, `msm-projections.md` | either order; whoever is second merges the text of the two pages |
| X332 | `tmle.py` up to `:9828`, just above the call that this row edits, and `inference.md` | either order; learned rules never reach the changed branches |
| X340 (PR 1329) | `longitudinal/estimator.py`, which imports `cells_read` | either order; if it lands first, take its `_msm_estimates` and change the import alone |
| X338 (waits for X340) | will edit the same `_msm_estimates` | this row should land first, since it only moves the helper |

None of these branches edits `_kinds`, `_lkinds` or `test_estimand_floors.py`.

Steps: shared module with test 10; the classifier and the call; tests 1 to 9; census; docs; implementation
review; independent review of the finished change; docs review; PR.

## 9. Open questions

1. Is D worth its labels on good intervals? Recommended: yes. Without it, 1% of noise in a site covariate
   turns the label off, and the two estimators would read one model differently.
2. Should B allow weights that are nearly equal? Recommended: no. No study gives a tolerance, and `LTMLE` allows
   rounding error only.
