# X339 plan: point working-model floors hold only for the models that the study ran

Rev 3, 2026-12-27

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
| T. The model itself has the measured number of terms (4, or 2 for a projection) | the evaluated model, beside the count of reported names | yes |
| A. The treatment has two arms | the prepared data | `LTMLE` has it through the panel design |
| B. The projection weights are equal on every row of positive weight and every arm | the evaluated model | yes |
| C. No combination of the terms varies only between clusters | the evaluated design | yes |
| D. The clusters that decide the coefficient are at least .75 of the fit's effective clusters | design, projection and observation weights | yes, the same constant |

T and A to C apply to the whole model. D applies to one coefficient, so the others keep their entry.

- **A is a gap this row found.** `_kinds:309` and `:315` read the link and the number of terms but no arm
  count, so three arms and a dose read the two-arm entry. Defects found in a row are fixed in it.
- **T is a second gap.** The count of reported names includes stratum names. A model of one term with three
  strata reports four names, and its whole-sample coefficient reads the entry of a four-term model without a
  label. The name count stays beside T. With T alone, a stratified fit would gain entries that it does not have today.
- **D closes the edge of C.** C is exact, so a site covariate plus 1% noise passes it. D takes that
  coefficient off its entry on all but a few draws. It also catches a skewed covariate whose extreme rows sit in
  few clusters, where intervals without a label cover too little (section 2a, question 3).
- **D's bound** is `LTMLE`'s `KIND_RANGES["msm_cluster_share"]`, .75. The study's own 1st percentile would allow .65, and
  the pilots reject it. Between .65 and .75, intervals without a label cover .904 to .923 on five coefficients, and above .75
  they cover .923 to .954. For a t covariate, where both groups are large, it is .922 (SE .010) against .954 (.005). The
  price is that 1% to 8% of the study's own draws leave their entry, most at 9 clusters. One constant also serves both estimators.

**Does not change.** Every estimate, standard error, interval, p-value, band and degree of freedom.
The entries. `LTMLE` labels, apart from the one case in section 3, item 1. A model whose entry is 40 already (`msm_identity`) changes its reason, and its
status name from `few_cluster_estimand_plugin` to `unmeasured_estimand_plugin`; it is experimental under both.

**Out of scope, and why.**
- A fit outside the floor families (`repeats=` above 1, `DRTMLE` with an estimated mechanism) keeps the
  default floor of 10 for every estimate. That is X54's rule for all kinds, not a working-model entry.
- Observation weights. They lower the effective count that every kind compares with its floor. With `exp(W)`
  that count still reaches the stacked logit entry of 15 on 46% of draws at 20 clusters and 87% at 30, and a few of
  those intervals carry no label (6% and 19% of the two V coefficients at 30, covering .932 and .957; [plan-review.md](plan-review.md), finding 8). The study
  ran no weights, for any kind, and its page says so. This is X54's rule for all kinds.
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
$(\sum p_g)^2/\sum p_g^2$, and the share divides it by the same Kish count of the observation weights. (That count is not
`effective_clusters`, which the floor compares. The docstring says so.) It reads
the design, never an outcome or a learner. For a log or logit link it is the share of the linear
projection, a design summary and not the link's own leverage, as in `LTMLE`. X319's `deciding_df` reads the
fitted curve and still sets the interval's degrees of freedom.

## 2a. Early challenge

**1. Can it work at all?** The row fails if the classifier cannot see the model, or if the checks take the
study's own model off its entry. `nuisance.msm` and `nuisance.effect_modification` hold the evaluated
arrays at the call (`tmle.py:9927`). On the study's draws, C never fired on W1, and D fires on 1% to 8%, falling with
the count. On
W drawn by row at 40 rows a cluster, neither fired in 1,000 draws. Unequal weights and
a skewed covariate have a real shortfall: with weights, coverage is .916 to .949 at 15 to 30 clusters. A label is
all that this rule gives those intervals. It does not repair them.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| in-sample and stacked `TMLE`, `msm=` and `effect_modification=` | covered, tests 1 to 8 |
| cross-fitted `DRTMLE` with a declared mechanism, `cate_projection` | covered, test 8 |
| fold-evaluated `TMLE` | refuses both models |
| `repeats=`, an estimated `DRTMLE` mechanism | untouched, no family |
| strata | the stratum names have no kind. The whole-sample coefficient is covered by T and the name count (test 1). [strata.py](evidence/strata.py) shows 40 for four terms, and a one-term model with three strata reads the entry today |
| `retarget`, truncation curve, refutations | covered: they pass the same call and the stored arrays (tests 9 and 10) |
| saved and loaded results | covered: the arrays are stored, no callable is read (test 9) |
| two-phase and case-control designs | refuse both models (`two_phase.py:1057-1070`) |
| missing outcomes and treatments | covered: the projection averages over all rows, and so do the checks (test 9) |
| contrasts after the fit | read 40 already ("derived after the fit") |
| jackknife | covered for a stacked `msm`, the one combination that it runs (test 9). In sample, and for a stacked projection, it is refused |
| replicate weights | treat the two floor statuses as one set (`replicate.py:115`) |
| data without clusters | returns before the checks, no floor applies |
| the study's own call (`few_cluster_point_estimands.py:769`) | must pass the model too (section 3) |

**3. Which input would break the rule?** Two groups, with equal weights ([results.md](evidence/results.md)).

- *No shortfall found.* V with 50%, 90% and 99% of its variance between clusters, V held in 4, 8, 10 or 12
  clusters, and a site V cover .936 to .984 at the entries' counts.
- *A shortfall that D labels.* A lognormal V, drawn by row. Coverage of the intervals that carry no
  label today, by the share that D reads:

  | V, fit, clusters | below .5 | .5 to .65 | .65 to .75 | above .75 |
  | --- | --- | --- | --- | --- |
  | lognormal, in-sample CATE, 30 | .813 | .895 | .923 | .923 |
  | lognormal, stacked logit `msm[V]`, 15 | .869 | .860 | .909 | .930 |
  | lognormal, stacked logit `msm[aV]`, 15 | .879 | .892 | .917 | .951 |
  | lognormal, in-sample log CRR, 15 | .830 | .895 | .904 | .928 |
  | t with 3 df, in-sample CATE, 30 | .885 | .924 | .922 | .954 |

  The rows condition on a draw without a label, which the sparse-arm rule also decides.

So C removes a claim that no study supports, and D also labels intervals that fail. D's cost is a label on some
intervals that cover: with half of V's variance between clusters it takes 53% of draws at 15 clusters and 74% at 30, where coverage is
.943 to .957. Above .75 two lognormal cells still cover .923 and .930, so D narrows this shortfall and does not end it.
What stays without a label is a shortfall at 40 clusters or more (weights, .92 to .94 in [scope.md](scope.md)),
outside every floor.

**4. What ends the row?** If a reviewer shows that the equal-weight check misses a weight function that
is unequal, or that a coefficient of the study's own model leaves its entry on more than 10% of its draws
at a measured count, the bound or the check is redone. If X54 or a later study registers unequal weights
or site terms at an entry's count, the check for that condition goes.

## 3. Code

1. **New `src/cleverly/_model_scope.py`.** Move `_between_cluster_term`, `_loadings`, `cells_read` and
   `_cluster_shares` there from `_lkinds:261-355`, with `_FLAT`, unchanged in arithmetic, and add
   `equal_weights(weights, rows)` from `_lkinds:215`. Their arguments become arrays (`design`, `weights`,
   `cluster`, `observation_weights`), because the point and longitudinal containers differ. `_lkinds` keeps a thin
   `cells_read(model, data)` that unpacks the arrays, so the import (`:395`) and the call (`:6974`) in
   `longitudinal/estimator.py` do not change, and other rows edit that function. This is the one shared check of the acceptance criteria.
   - B reads rows with positive observation weight in both estimators. Today `LTMLE` reads all rows, so an
     unequal projection weight on a row that counts for nothing took the model off its entry. That is the only `LTMLE` label
     that can move, from 40 to its entry, and test 7 pins it.
2. **`_kinds`.** A frozen record `PointModelScope` and its builder
   `point_model_scope(nuisance, data)` hold, for the fit's one evaluated model: the number of terms, the reason that
   applies to the whole model (or none), and the reason of each term. The builder returns `None` when the fit has
   neither `nuisance.msm` nor `nuisance.effect_modification`.
   - T, then A, `_n_arms(data) == 2`. A runs before B to D, because a dose stores its weights as one row (`(96,)`)
     and, without modifiers, its design too (`msm.py:1196`).
   - B to D use the shared functions. A projection enters as `(n, 1, p)` with weights of one.
   `point_estimand_kind` takes a required keyword `scope`, so that a caller cannot leave the checks out by
   omission. The `msm` branch (`:309`) and the projection branch (`:315`) test the link and the name count as now,
   and then read `scope` for the bracketed term. `None` there raises `RuntimeError`: an internal error, not a user state.
   Update the module docstring (`:3-10`).
3. **`tmle.py`.** Build the record beside `family` (`:9898`) when `family` is not `None` and the data have
   clusters, and pass it at `:9927`. Without a family every kind reads the default floor, and without clusters no floor
   applies. In both cases pass `PointModelScope.unread()`, a record without any reason: the link and the
   name count are read as today, and nothing else is. `None` is only for a fit that has no such model.
4. **`_status`.** No new constant. The comment on `"msm_cluster_share"` (`:544`) says that both estimators read it, and why
   the point study's lower percentile is not used. Bring the comment on the table (`:525-528`) and the status
   reason (`:1751`) up to date.
5. **`tests/studies/few_cluster_point_estimands.py:769`.** Pass `point_model_scope(result.nuisance, result.data)`. Only the recorded
   `package_kind` can change, on 1% to 8% of draws of a later run. `kind` is the declared one, and the floor
   reads that.
6. **`tests/docs_map.py:349`.** Add the new module to "inference statuses and intervals".

## 4. Tests

In `tests/unit/test_estimand_floors.py`, in a class `TestThePointModelScope` beside the `LTMLE` one
(`:1155`). Each fits a real model at a count between its entry and 40, and compares the floor, the reason and
the status of **every** coefficient. The module's autouse fixture strips the point entries, so each test ships its own
with `ship_point` (`:128`) and asserts the reason `"outside the measured magnitudes"`. A missing entry reads
`"no floor study"` and cannot pass for a check. Clusters hold 40 rows: smaller ones take `sparse_arm_plugin`, which hides
the status. Each row names the mutation that must make it fail.

| test | case | fails when |
| --- | --- | --- |
| 1 | one term and three strata: the whole-sample coefficient reads 40 | T is dropped |
| 2 | weights absent and constant keep the entry; weights by row, and by arm, read 40, and `estimate.support` is experimental | B returns true |
| 3 | V by row keeps the entry on every coefficient. With V by site, and with V by site plus W beside a W term, every coefficient reads 40, the intercept and `a` too. The test asserts that the share of the intercept is above .75 at its seed, so that D cannot stand in for C. The site case runs for `msm` and both projections, the combined case for `msm` | C returns false; C tests one column at a time |
| 4 | V an indicator held in 6 of 32 clusters: `msm[V]` and `msm[aV]` read 40, `msm[1]` and `msm[a]` keep the entry. Held in 2 clusters the interval is withheld already, which hides the status. A lognormal V at a seed whose share is below .75 reads 40 | D returns ones; D is applied to the whole model |
| 5 | three arms, for `msm` and for a projection of one pair, read 40 | A is dropped |
| 6 | a dose reads 40 (`density_bins=4`, GLM). It is a route case: without A it reaches B, so it does not isolate A | the dose raises |
| 7 | an unequal projection weight on a row of observation weight 0 keeps the entry, point and `LTMLE` | B reads all rows |
| 8 | tests 2 to 4 in sample and stacked, and 3 and 4 for `DRTMLE` with a declared mechanism | a family skips the call |
| 9 | the reading holds after `retarget`, after `save` and `load`, with the jackknife on a stacked `msm`, with a missing outcome, with a missing treatment, and on the composite missing-data route (in sample: a missing treatment refuses cross-fitting). An `msm=` fit without clusters, and one with clusters and `repeats=2`, run and read what they read today | a route drops the scope, or passes `None` |
| 10 | psi, SE, interval, p-value, `reference_df`, one contrast and a truncation curve equal those of the same fit with the checks patched out, exactly | the label moves a number |
| 11 | on 1,000 draws, with seeds declared before the run, of the study's `equal10` and `unequal_informative` laws at 9, 15 and 30 clusters, at most 10% of W1's coefficients leave their entry (8% at most in 1,500; at .85 it is 32% or more). It reads the design and fits nothing | the bound is set too high |
| 12 | the shared functions give the arrays of explicit small matrices for a longitudinal model, and a longitudinal fit reads what it read before | the move changes `LTMLE` |

Existing stubs (`:222`, `:232`) pass a small `PointModelScope`. The snapshot test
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
KINDS entry or plot-matrix entry. Every plot and every refutation, validation and
sensitivity operation reads the status that the fit stamped, and `unmeasured_estimand_plugin` is one that
each of them already handles for other point estimates. The support label of an affected coefficient reads
experimental below 40 clusters; test 2 asserts it through `estimate.support`.

When every coefficient of a fit leaves its entry, `result.inference_status` reads `unmeasured_estimand_plugin`
instead of `influence_curve` (`results.py:302`). `msm_identity` fits already read a labelled status there. The plan
review traced its readers, and none changes a number on it. Test 10 holds that.

## 7. Docs

- `docs/technical-reference/inference.md`, section "Clusters": a paragraph beside the table of point families
  with the conditions; the list of what puts an estimate at 40 (`:2155-2159`); and "Working-model coefficients" of
  `LTMLE` links to it for B to D.
- `docs/technical-reference/method-evidence/few-cluster-point-estimands.md:412`, the "Measured magnitudes" bullet: rewrite it
  with the conditions, and add what stays unread. The study ran `(1, a, W, aW)` with levels 0 and 1, a normal covariate
  and a binary outcome, and the entry applies to any four-term model that meets the conditions.
- `docs/technical-reference/msm-projections.md`, the section on the point working model (not `:294`, which is on
  cross-fitted `LTMLE`), and `conditional-effects.md:637`: one sentence each, with a link.
- Then `python -m tests.docs_impact`. The row has no entry in `docs/roadmap.md`, so none is removed.

## 8. Order of work, and the changes in flight

Nothing here waits for another row. The implementation starts from main and merges main again before its
review. The table was read from the branches on 2026-12-27.

| row | shares | order |
| --- | --- | --- |
| X336 (PR 1333) | `tmle.py` at other functions, `_status` status texts, `_msm_estimates` in `longitudinal/estimator.py`, `docs_map.py`, `inference.md`, `msm-projections.md`, `conditional-effects.md` | it is ahead, so it lands first; then repeat test 9's jackknife case, whose curves it changes |
| X341 (PR 1332) | one line of `tmle.py` (`:5217`) | either order |
| X337 | `tmle.py` in many places, none at the call, `_status`, `_msm_estimates`, `docs_map.py`, `inference.md`, `msm-projections.md`, `conditional-effects.md` | either order; whoever is second merges the text of the pages |
| X332 | `tmle.py` up to `:9828`, just above the call that this row edits, and from `:11055`, and `inference.md` | either order; learned rules never reach the changed branches |
| X340 (PR 1329) | `longitudinal/estimator.py`, which imports `cells_read`, `_status`, `inference.md` | either order; if it lands first, take its `_msm_estimates` as it is |
| X338 (waits for X340) | will edit the same `_msm_estimates` | this row should land first, since it only moves the helper |

After each merge of main, rerun the docs-map test. None of these branches edits `_kinds`, `_lkinds` or `test_estimand_floors.py`.

Steps: shared module with test 12; the classifier and the call; tests 1 to 11; census; docs; implementation
review; independent review of the finished change; docs review; PR.

## 9. Open questions

1. Is D worth its labels on good intervals? Recommended: yes. It labels the draws of a skewed covariate whose
   intervals fail, and without it 1% of noise in a site covariate turns the label off.
2. Should B allow weights that are nearly equal? Recommended: no. No study gives a tolerance, and `LTMLE` allows
   rounding error only.
