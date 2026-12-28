# X339 plan: point working-model floors hold only for the models that the study ran

Rev 4, 2026-12-28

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
`"unmeasured_estimand_plugin"`: the interval stays, and its status and reason say that no study set its floor.

**What the user sees.** `estimate.support.label` already reads `experimental` for these coefficients with or without the entry
("No registered study covers this configuration"; [results.md](evidence/results.md), last section). The entry adds a second claim, that the interval is
above its own cluster floor, and this row withdraws it. What moves is the floor, its reason, `estimate.inference`, the text of the
support reason, and every reader of the status (section 2a). In this plan "without a label" means a status of `influence_curve`.

| check | read from | same as `LTMLE` |
| --- | --- | --- |
| T. The model itself has the measured number of terms (4, or 2 for a projection) | the evaluated model, beside the count of reported names | yes |
| A. The treatment has two arms | the prepared data | `LTMLE` has it through the panel design |
| B. The projection weights are equal, to a relative 1e-12, on every row of positive weight and every arm | the evaluated model | yes |
| C. No combination of the terms, taken over both arms together, varies only between clusters | the evaluated design | per plan, not together |
| D. The clusters that decide the coefficient are at least .75 of the fit's effective clusters | design, projection and observation weights | yes, the same constant |

T and A to C apply to the whole model. D applies to one coefficient, so the others keep their entry.

- **A is a gap this row found.** `_kinds:309` and `:315` read the link and the number of terms but no arm
  count, so three arms and a dose read the two-arm entry. Defects found in a row are fixed in it.
- **T is a second gap.** The count of reported names includes stratum names. A model of one term with three
  strata reports four names, and its whole-sample coefficient reads the entry of a four-term model without a
  label. The name count stays beside T. With T alone, a stratified fit would gain entries that it does not have today.
- **C asks for some variation within clusters, not for much.** A site sign plus 1% noise in one site passes C, and D too, because balanced sites
  share the leverage. No shortfall was found there: it covers .945 and .951, as a covariate by row does. So C has no
  threshold: no study gives one.
- **C reads both arms together.** In `(1, a, U, aU)` with `U = W + .1 a S`, S a site sign, every arm varies by row and the difference between
  the arms varies only by site. A check of one arm at a time misses it.
- **D is a screen, not a promise of coverage.** It catches a skewed covariate whose extreme rows sit in
  few clusters, where intervals without a label cover too little (section 2a, question 3), and most site covariates with normal effects.
  Above .75 a law can still fail: with a rare kind of cluster (probability .02 each, 30 clusters) that the sample misses 55% of the time,
  coverage is below .46. Every cluster floor has this limit, and the support reason already states it.
- **D's bound** is `LTMLE`'s `KIND_RANGES["msm_cluster_share"]`, .75. The study's own 1st percentile would allow .65, and
  the pilots reject it. Between .65 and .75, intervals without a label cover .904 to .923 on five coefficients, and above .75
  they cover .923 to .954. For a t covariate, where both groups are large, it is .922 (SE .010) against .954 (.005). The
  price is that 1% to 8% of the study's own draws leave their entry, most at 9 clusters, and that some good designs do. A modifier that
  varies in 22 of 30 sites has a share of .73 and covers .948. One constant also serves both estimators.

**Does not change.** Every estimate, standard error, interval, p-value, band and degree of freedom.
The entries. `LTMLE` labels, apart from the two cases in section 3, item 1. A model whose entry is 40 already (`msm_identity`) changes its reason, and its
status name from `few_cluster_estimand_plugin` to `unmeasured_estimand_plugin`; the interval is shown under both. A status that takes precedence, such as `sparse_arm_plugin`
or one that withholds, still does.

**Out of scope, and why.**
- The form of the four terms. The study ran `(1, a, W, aW)` and `(1, W)`. `(1, a, W, W2)` or `(1, a, W, W^2)` keeps the entry if it passes T
  and A to D. This extrapolates, as `LTMLE` does. No shortfall is known, and the documentation says it (section 7).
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
`effective_clusters`, which the floor compares and which arm sizes can lower further. The share can exceed one, 1.01 on one draw. The docstring says both.) It reads
the design, never an outcome or a learner. For a log or logit link it is the share of the linear
projection, a design summary and not the link's own leverage, as in `LTMLE`. X319's `deciding_df` reads the
fitted curve and still sets the interval's degrees of freedom.

## 2a. Early challenge

**1. Can it work at all?** The row fails if the classifier cannot see the model, or if the checks take the
study's own model off its entry. `nuisance.msm` and `nuisance.effect_modification` hold the evaluated
arrays at the call (`tmle.py:9927`). On the study's draws, C never fired on W1, arms together included, and D fires on 1% to 8%, falling with
the count, on `V` and `aV` alone. On
W drawn by row at 40 rows a cluster, neither fired in 1,000 draws. Unequal weights and
a skewed covariate have a real shortfall: with weights, coverage is .916 to .949 at 15 to 30 clusters. A label is
all that this rule gives those intervals. It does not repair them.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| in-sample and stacked `TMLE`, `msm=` and `effect_modification=` | covered, tests 1 to 8 |
| cross-fitted `DRTMLE` with a declared mechanism and `reduced_crossfit="foldwise"`, `cate_projection` | covered, test 8. It has no `msm=` and no other projection |
| fold-evaluated `TMLE` | refuses both models |
| `repeats=`, an estimated `DRTMLE` mechanism, a pooled reduced fit, a stacked `TMLE` with truncation bounds that no study ran (`_status:880-892`) | untouched, no family (test 9) |
| strata | the classifier calls itself for the base name (`_kinds:285`) and must forward `scope`. The stratum names have no kind. The whole-sample coefficient is covered by T and the name count (test 1). [strata.py](evidence/strata.py) shows 40 for four terms, and a one-term model with three strata reads the entry today |
| `retarget`, truncation curve, refutations | covered: they pass the same call and the stored arrays (tests 9 and 10) |
| saved and loaded results | covered: the arrays are stored, no callable is read (test 9) |
| two-phase and case-control designs | refuse both models (`two_phase.py:1057-1070`) |
| missing outcomes and treatments | covered: the projection averages over all rows, and so do the checks (test 9) |
| contrasts after the fit | read 40 already ("derived after the fit") |
| jackknife | covered for a stacked `msm`, the one combination that it runs (test 9). In sample, and for a stacked projection, it is refused |
| replicate weights | treat the two floor statuses as one set (`replicate.py:115`) |
| bootstrap refits (`tmle.py:11708`) | call `_retarget_detailed` with new nuisances, so the scope is built for each. A refit's status is not read: the summary takes the fit's own (`inference/results.py:2639-2677`) (test 9) |
| bootstrap summaries, reports and plots (`results.py:2340`, `_summaries.py:535`, `_point_summary.py:577`, `plotting/_diagnostics.py:1361`) | read either status through `ESTIMAND_FLOOR_STATUSES`. `below_floor` turns true and `cluster_floor` 40 (test 9) |
| contrasts built by `results.py:1038` and `:1993` | both call `derived_floor`, which reads 40 below 40 clusters today (test 10) |
| sensitivity: `marginal.py:532`, `:607`; `_derived.py:54`; `omitted_variable.py:1531` | the first refuses a fit whose status is not `influence_curve`, which can now be true of a fit made of coefficients alone. The bounds have no working-model target, so no bound is lost. The implementer confirms this for all four, one refusal case in test 9 |
| `CTMLE` and the Riesz engine (`ctmle.py:4378`, `riesz/engine.py:716`) | inherit the call. Where they refuse the model or have no family nothing changes; the implementer lists which |
| data without clusters | returns before the checks, no floor applies |
| the study's own call (`few_cluster_point_estimands.py:769`) | must pass the model too (section 3) |

**3. Which input would break the rule?** Two groups, with equal weights ([results.md](evidence/results.md)).

- *No shortfall found.* A site sign with 1% noise in one site (.945 and .951). V with 50%, 90% and 99% of its variance between clusters, V held in 4, 8, 10 or 12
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

**4. What ends the row?** If a reviewer shows that the equal-weight check misses a weight function whose values
differ by more than a relative 1e-12 (below that the difference is rounding, and moves a coefficient by as little), or that a coefficient of the study's own model or projection leaves its entry on more than 10% of its draws
at 9, 15, 20, 30 or 39 clusters, the bound or the check is redone. If X54 or a later study registers unequal weights
or site terms at an entry's count, the check for that condition goes.

## 3. Code

1. **New `src/cleverly/_model_scope.py`.** Move `_between_cluster_term`, `_loadings`, `cells_read` and
   `_cluster_shares` there from `_lkinds:261-355`, with `_FLAT`, the last three unchanged in arithmetic, and add
   `equal_weights(weights, rows)` from `_lkinds:215`. Their arguments become arrays (`design`, `weights`,
   `cluster`, `observation_weights`), because the point and longitudinal containers differ. `_lkinds` keeps a thin
   `cells_read(model, data)` that unpacks the arrays, so the import (`:395`) and the call (`:6974`) in
   `longitudinal/estimator.py` do not change, and other rows edit that function. This is the one shared check of the acceptance criteria.
   - C is rewritten on the singular value decomposition of the centred, scaled terms ([joint.py](evidence/joint.py) is the prototype). It keeps
     directions above 1e-8 of the largest singular value and fires when the least within-cluster share of one is below `_FLAT`. The
     eigenvalues that it reads today lose a direction whose relative variance is below 1e-9, while the fit accepts a condition number of 1e10: `(1, a, W, W + 3e-5 S)` passes today.
     The function takes one matrix. `_lkinds` passes one plan at a time, as now. The point builder passes the terms of both arms side by side.
     An exact copy of a column, such as `aW` in the arm `a = 1`, falls below the 1e-8 and is no direction.
     `LTMLE` can lose an entry only on such a nearly collinear model (test 12).
   - B reads rows with positive observation weight in both estimators. Today `LTMLE` reads all rows, so an
     unequal projection weight on a row that counts for nothing took the model off its entry. It is the only `LTMLE` label
     that can move from 40 to its entry, and test 7 pins it.
2. **`_kinds`.** A frozen record `PointModelScope` and its builder
   `point_model_scope(nuisance, data)` hold, for the fit's one evaluated model: the number of terms, the reason that
   applies to the whole model (or none), and the reason of each term. The builder returns `None` when the fit has
   neither `nuisance.msm` nor `nuisance.effect_modification`.
   - T, then A, `_n_arms(data) == 2`. A runs before B to D, because a dose stores its weights as one row (`(96,)`)
     and, without modifiers, its design too (`msm.py:1196`).
   - B to D use the shared functions. A projection enters as `(n, 1, p)` with weights of one.
   `point_estimand_kind` takes a required keyword `scope` and forwards it in its call of itself for strata (`:285`), so that a caller cannot leave the checks out by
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
   `package_kind` can change, on 1% to 8% of draws of a later run. It is written to the audit rows (`:792`, `:1082`). `kind` is the declared one, and the floor
   reads that. Section 5 records it.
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
| 2 | weights absent and constant keep the entry; weights by row, and by arm, read 40, and `estimate.support.reason` gains the floor's sentence and the status reason. The label is not asserted as a change: it is experimental before. Weights that differ by a relative 1e-13 keep the entry, and by 1e-9 they read 40 | B returns true; the tolerance moves |
| 3 | V by row keeps the entry on every coefficient. With V by site, and with V by site plus W beside a W term, every coefficient reads 40, the intercept and `a` too. The test asserts that the share of the intercept is above .75 at its seed, so that D cannot stand in for C. The site case runs for `msm` and both projections, the combined case for `msm`. Also 40: `(1, a, W, W + 3e-5 S)`, and `(1, a, U, aU)` with `U = W + .1 a S`. Kept: `V = 10,000 + W/1,000`, and the site sign with 1% noise in one site, which records what C does not ask | C returns false; C tests one column, or one arm, at a time; C reads eigenvalues |
| 4 | V an indicator held in 6 of 32 clusters: `msm[V]` and `msm[aV]` read 40, `msm[1]` and `msm[a]` keep the entry. Held in 2 clusters the interval is withheld already, which hides the status. A lognormal V at a seed whose share is below .75 reads 40. On explicit matrices, shares just below .75 lose the entry, and at and above .75 keep it | D returns ones; D is applied to the whole model; `<` becomes `<=` |
| 5 | three arms, for `msm` and for a projection of one pair, read 40. The test asserts that T and B to D pass on the same arrays | A is dropped |
| 6 | a dose reads 40 (`density_bins=4`, GLM). It is a route case: without A it reaches B, so it does not isolate A | the dose raises |
| 7 | an unequal projection weight on a row of observation weight 0 keeps the entry, point and `LTMLE` | B reads all rows |
| 8 | tests 2 to 4 in sample and stacked, and the `cate_projection` cases of 3 and 4 for `DRTMLE` with a declared mechanism and foldwise reduced fits | a family skips the call |
| 9 | the reading holds after `retarget`, after `save` and `load`, with the jackknife on a stacked `msm`, with a missing outcome, with a missing treatment, and on the composite missing-data route (in sample: a missing treatment refuses cross-fitting). An `msm=` fit without clusters, and one with clusters and `repeats=2`, run and read what they read today, and so does a stacked fit with truncation bounds outside the study. With strata, the recursive call runs. A bootstrap of an affected coefficient gives `below_floor` and `cluster_floor` 40, with its draws unchanged. The marginal bound refuses in words, as section 2a says | a route drops the scope, or passes `None` |
| 10 | psi, SE, interval, p-value, `reference_df`, `deciding_df`, the covariance, the bands, the bootstrap draws, one contrast of each builder and a truncation curve equal those of the same fit with the checks patched out, exactly | the label moves a number |
| 11 | on 1,000 draws, with seeds declared before the run, of the study's `equal10` and `unequal_informative` laws at 9, 15, 20, 30 and 39 clusters, at most 10% of each coefficient of the model and of the projection leave their entry (7.8% at most in 1,500 draws; at .85 it is 32% or more). It reads the design and fits nothing | the bound is set too high (test 4 holds the other side) |
| 12 | the shared functions give the arrays of explicit small matrices for a longitudinal model, and a longitudinal fit reads what it read before. C gives the same answer when a column is rescaled or shifted, and drops exact copies. The one nearly collinear longitudinal model loses its entry | the move changes `LTMLE` |

Existing stubs (`:222`, `:232`) pass a small `PointModelScope`, and the helper `kind_of` (`:169`) passes one for every caller. The snapshot test
(`test_estimand_floor_snapshot.py`) uses W1 by row and must pass unchanged. Before the PR, a census runs the
unit files that fit a clustered working model or projection, and lists each status that moves. No
example notebook fits one with clusters.

Shared-test edits to list in the PR body: the stubs above, and `docs_map.py`.

## 5. Studies

None. No number changes, so no registered result is false or needs a rerun
(`docs/development/method-benchmarking.md`, "When a study reruns"). `few-cluster-point-estimands` keeps its
committed rows and its pending rerun. Its gates read the declared `kind`, so no verdict moves. Its audit column `package_kind` would
move on 1% to 8% of draws. The study already has a row in `tests/canonical/reruns-pending.md` (fix 6), and
`test_recorded_before.py:99` forbids a second row in `recorded-before.md`. So the PR adds `package_kind` to the `moved` column of
the pending row and one sentence to its note on the method page. If the rerun lands first, the PR adds a `stands` row in
`recorded-before.md` instead, with its note. The PR body classifies the study as *stands* for this change. `few_cluster_longitudinal_msm` is unaffected: its designs are not nearly collinear, and its
projection weights are equal. The pilots in `evidence/` are plan evidence and are never cited as registered.

## 6. Plots and assessment

No estimator, engine, target, option, result class, estimand or support-key value is added, and no
KINDS entry or plot-matrix entry. Every plot and every refutation, validation and
sensitivity operation reads the status that the fit stamped, and `unmeasured_estimand_plugin` is one that
each of them already handles for other point estimates. Section 2a lists the readers. The support label of a coefficient reads
experimental before and after; its reason changes, and test 2 asserts that.

When every coefficient of a fit leaves its entry, `result.inference_status` reads `unmeasured_estimand_plugin`
instead of `influence_curve` (`results.py:302`). `msm_identity` fits already read a labelled status there. The plan
review traced its readers, and none changes a number on it. Test 10 holds that.

## 7. Docs

- `docs/technical-reference/inference.md`, section "Clusters": a paragraph beside the table of point families
  with the conditions; the list of what puts an estimate at 40 (`:2155-2159`); and "Working-model coefficients" of
  `LTMLE` links to it for B to D.
- `docs/technical-reference/method-evidence/few-cluster-point-estimands.md:412`, the "Measured magnitudes" bullet: rewrite it
  with the conditions, and add what stays unread. The study ran `(1, a, W, aW)` with levels 0 and 1, a normal covariate
  and a binary outcome, and the entry applies to any four-term model that meets the conditions. It says that the share is a screen: above .75 no study shows coverage for every law.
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
   intervals fail.
2. Should B allow weights that are nearly equal? Recommended: no. No study gives a tolerance. The relative 1e-12 is for
   rounding only, as in `LTMLE`.
