# X380: a leverage correction that cannot inflate a standard error

Rev 1, 2026-12-30

> **Do not build this rule, nor the second one.** This rule failed its declared test ([confirmation.md](confirmation.md)). A second one, which puts the capped variance back and withholds over 10%, failed
> its own test on other designs ([confirmation-2.md](confirmation-2.md)). What follows is kept as the record of the two causes and of what was tried. A fresh planner writes the next plan.

Code is cited at cleverly-tmle `3447345d`. `pl:` is `src/cleverly/inference/_projection_leverage.py`.
The prototype of the whole rule is [proto.py](probes/proto.py). Numbers come from [probes/](probes/README.md).

## 0. Sources read

- The code, tests and documentation of X319, X336 and X337, and the closed rows' logs.
- No paper is cited. The rule needs one matrix fact, which section 2 proves in full.

## 1. Scope

**The defect has two causes, and the scope names only the second.**

1. **The root.** The correction is `A = (V W^-1)^(1/2)`. That matrix is not symmetric, so it can be hundreds of times
   larger than its own eigenvalues. In draw 3532 of `k2_l3_none_survival` the worst cluster holds a tenth of its direction and
   the largest eigenvalue of `A` is 1.05, yet its norm is 494. In draw 5193 of `k2_l2_none_survival` they are 1.98 and 275.
   No unit sets a direction alone there, so a higher cut on the share of a unit, the first repair of the scope, changes neither draw.
2. **A unit with almost all the leverage.** In draws 598 and 4485 one cluster has a leverage of almost 1 in a direction, and
   the eigenvalue itself is 468 and 256. Its fitted score there is what the other clusters leave, and the working variance of those is far
   too small: a prediction near 1e-5 whose row has the event.

**What ships**

- **R1.** The root becomes the symmetric matrix that solves `A W A = V` in the basis where the pull is the identity.
- **R2.** The eigenvalues of `A` are held at 5: a unit's fitted score counts for at least 4% of its true variance in every direction.
  What the cap leaves out is recorded as a direction that the unit sets alone, and the existing 1% rule withholds the interval.
- **R3.** On a replicate-weight design, the form no longer puts back what the cap took out.
- They apply to every caller of `correct`: `TMLE(msm=)`, effect-modification projections, calibration coefficients of a score
  assessment, `LTMLE(msm=)` on means and hazards, `SDR(msm=)`, `IPSI(msm=)` and `BlipProjection`, on rows and on clusters.

No estimate changes, and no refusal, option or status is new.

**Out of scope**

- `StructuralNestedMean` keeps its own root. Its working covariance is one matrix for all rows, so no working variance is tiny where a
  residual is not. In 360 fits on 8 to 25 unequal weighted clusters the largest norm was 4.5, and at most 2.8 times the eigenvalue
  ([snmm.py](probes/snmm.py)).
- X337's limit stays. It is right for the estimates, and it only exposed this defect: the scope counts jumps at the old limit too.
- Large standard errors that the first-order curve has as well. A log or logit link at 9 clusters gives some (section 2a).

**Rejected**

| repair | why |
| --- | --- |
| a higher cut or a cap on `W` against `V` with today's root | leaves draws 5193 and 3532 at 1.97 and 1.56 |
| `(I - P)^(-1/2)` from the pull `P` alone | no jump, but biased with unequal weights, which `test_another_root_is_biased_with_weights` pins |
| a floor on the working variances (`1/m` for `m` scored rows) | repairs four of the five draws. Draw 1755 stays at .63 against a median of .024. With R1 and R2 it changes almost nothing |
| R1 without R2 | draw 598 stays at .65, and 10 of 47,000 errors stay over 10 times the median |
| dropping a capped direction whole | a jump at the threshold. Holding the factor is continuous |

## 2. Theory

Notation of `inference.md`, "Leverage of a projection coefficient". For one piece and one block, work in the basis where the summed pull is
the identity (`_Solved.white`, `pl:1305`). It is unique up to a rotation.

**R1.** Let `V` be the working variance of the unit's true score, and `W` that of its fitted score. Write `V = R R'` and

    A = R (R' W R)^(-1/2) R'.

- *It keeps X319's property.* `A` is symmetric and `A W A = R M^(-1/2) M M^(-1/2) R' = V` with `M = R'WR`. So the expected sum of squares of
  the corrected scores is `V` under the working covariance, for every combination at once, with unequal weights and units.
- *It is unique.* If `A` is symmetric, positive definite and `A W A = V`, then `(W^(1/2) A W^(1/2))^2 = W^(1/2) V W^(1/2)`, whose positive
  root is unique. So the choice of `R` does not matter.
- *It does not read the coding.* A recoding turns the basis by a rotation `Q`, and `Q A Q'` solves the turned equation. The symmetric root that the
  documentation rejects was taken in the user's own basis. In this basis the objection falls, and the test of recoding passes.
- *It is bounded.* If `W >= c V` in the order of symmetric matrices, then `|A| <= c^(-1/2)`. Proof: `M = R'WR >= c (R'R)^2`, and the
  square root keeps the order, so `M^(1/2) >= c^(1/2) R'R`. For `V` of full rank take `R = V^(1/2)`. Then
  `A^(-1) = V^(-1/2) M^(1/2) V^(-1/2) >= c^(1/2) I`. Today's root has no such bound.
- *It equals today's root* where `V`, `P` and the summed variance commute: one term, equal weights with a canonical pull, or one residual a row. So the row-level
  route (`pl:1657`) keeps its formula.

**R2.** Let `t` be the eigenvalues of `A` and `S = min(1, 5/t)` on its eigenvectors. The unit takes `S A`. The expected variance falls from `V`
to `S V S`. The two forms that exist today for a dropped direction record the loss: `(I-S)V(I-S)` and `V - S V S` (`own` and `taken`,
`pl:1534`). An estimate with more than 1% of its working variance in either is withheld (`UNESTIMABLE_SHARE`). So an interval that is shown has
an expected standard error of at least `sqrt(.99)` of the uncapped one: the cap costs a shown interval at most .5% under the working covariance.
A unit that sets a direction alone has `t` infinite and `S = 0`, so that case is the limit of the rule and not a branch.

**R3.** `ReplicateForm` (`pl:488`) multiplies the curve by a matrix that takes the expectation `E1` of the form on the corrected totals to its target
`V_A`, the sum of `A_gg V_g`. After a cap, `E1` is short in that direction, and the form multiplies the direction up again: on a JK1 design
the standard error is .517 with the old target, .169 with the new one and .520 without a cap ([repl.py](probes/repl.py)). The target becomes the sum of
`A_gg A_g W_g A_g`, the variance of the capped units. It equals `V_A` where nothing is capped.

**Remainder and estimand.** Neither changes. The curve is multiplied by unit matrices that tend to the identity as the largest leverage tends to
0, for `A` as for today's root, so the first-order limit is the same. No nuisance is fitted on an estimated index: no linear remainder.

## 2a. Early challenge

**1. Can it work at all?** The five draws of the scope, standard error of `t` (its median is .030 and .024):

| draw | main | no correction | R1 | R1 and R2 | share recorded as lost |
| --- | --- | --- | --- | --- | --- |
| 5193 | 1.967 | .018 | .023 | .023 | 0 |
| 598 | 1.933 | .018 | .651 | .027 | .105 |
| 4485 | .759 | .010 | .326 | .013 | .079 |
| 1755 | 1.586 | .025 | .174 | .089 | .600 |
| 3532 | 1.556 | .007 | .010 | .010 | 0 |

The last three columns of draws 598, 4485 and 1755 are withheld for `t`. On main, 1755 is withheld already, because 1.2 clusters decide it.

Six designs, 2,000 draws each unless stated ([sweep.sh](probes/sweep.sh), [table.py](probes/table.py)), all coefficients together, over the intervals that main shows. A jump is a standard error over 5, 10 or 30 times its
median. The ratio is the root mean square standard error over the standard deviation of the estimates, the largest of the coefficients.

| design, clusters, fit | rule | jumps over 5 / 10 / 30 | coverage over the coefficients | largest ratio | newly withheld |
| --- | --- | --- | --- | --- | --- |
| `k2_l2_none_survival`, 11, cross-fitted identity (8,000 draws) | main | 47 / 27 / 7 | .943 to .956 | 1.55 | |
| | no correction | 0 / 0 / 0 | .926 to .943 | .98 | |
| | R1 | 23 / 10 / 0 | .942 to .957 | 1.13 | 0 |
| | R1 and R2 | 0 / 0 / 0 | .942 to .957 | 1.08 | .24% |
| `k2_l3_none_survival`, 20, cross-fitted identity | main | 9 / 4 / 2 | .949 to .963 | 1.40 | |
| | R1 and R2 | 4 / 0 / 0 | .949 to .963 | 1.09 | .38% |
| `k3_l2_censored_end`, 9, cross-fitted log | main | 45 / 4 / 1 | .967 to .975 | 2.20 | |
| | no correction | 25 / 0 / 0 | .953 to .961 | 1.04 | |
| | R1 and R2 | 39 / 0 / 0 | .966 to .975 | 1.22 | .26% |
| `k2_l3_none_end`, 19, known mechanism, log | both | 0 / 0 / 0 | .938 to .957 | 1.04 | 0 |
| `k2_l3_censored_end`, 15, known mechanism, logit | both | 0 / 0 / 0 | .948 to .961 | 1.04 | 0 |
| `k2_l2_none_survival`, 11, in sample | both | 0 / 0 / 0 | .919 to .953 | .99 | 0 |

- The correction is still needed: without it the coverage of a coefficient falls by up to .011 to .017 in each design.
- The new rule moves the coverage of a coefficient by at most .0015.
- It can also raise a standard error, because today's root can shrink a score as well. Of about 100,000 shown intervals, 5 grew by over half, to between .9 and 2.5 times the median.

**The cap.** 5 was chosen on these designs. A cap of 10 leaves four errors over 5 times the median in the first design, where 5 leaves none, and one of 3.2 withholds two to
four times as many intervals (up to 1.0%) for the same coverage. Its test on fresh designs was declared before the draws were read:
[confirmation.md](confirmation.md).

**It failed.** In `k2_l3_censored_survival` at 10 clusters the coverage of one coefficient falls by .0058 (limit .005), and 4.93% of the shown intervals
are newly withheld (limit 1%). Two more designs withhold 2.18% and 1.97%. Clauses 3 and 4 pass in every design. So the numbers of the table above, .0015 and
.38% at most, were too favourable: the six designs that chose the rule are milder than the fresh ones. A cap of 10 fails clause 2 as well.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| rows, one residual a row | R2 alone, T4 |
| rows, several residuals (regimens, visits, causes) | covered, T1, T5 |
| clusters, unequal, weighted, `strata=`, folds inside a cluster | covered by the cases of `test_projection_leverage.py`, T1 |
| canonical pull (`pull=None`, the hazard walk) | covered, T5 |
| competing causes in one piece | covered, T5 and the confirmation design |
| replicate weights, linearized | R3, T6 |
| `replicate_variance="refit"`, `cluster_variance="jackknife"` | the curve is not corrected. The withholding reads the record, so an interval can be withheld: T6 |
| repeated splits | each split has its own record. The reader of the splits is untouched |
| contrasts, curve points, joint tests | read `DecidingDesign.lost` through `unestimable_shares`: T3 |
| a unit without variance in a direction | keeps its score there (factor 1, today 0). It matters only for `ScorePiece.offset` |
| empty cells, silent rows (X343) | untouched. They read the design, not the root. The share of silent rows divides by the reported variance, which is now smaller where it jumped, so it can rise: section 5 counts it |
| `StructuralNestedMean` | keeps the old root, moved to its own module |
| estimates stored in a saved result | untouched |

**3. Which input would break the rule?**

- A unit that holds all of a direction: the limit case, checked by the existing tests of a lone unit. All 192 tests of the correction pass on the
  prototype, unchanged, and so do 61 more in the files next to them.
- A unit with almost no variance in a direction (1e-12 of the average): directions under 1e-8 of the average keep their score. The five draws give the same standard
  errors to three digits for any limit from 1e-6 to 1e-12 ([tol.py](probes/tol.py)). An additive floor on both matrices was tried and fails the exact tests at 1e-10.
- A working covariance that is badly wrong: the corrected score is at most 5 times the fitted one in the pull's metric. An error of that size
  can remain. Four errors of 5 to 10 times the median remain in one survival design.
- Yes/no outcomes at 12 and 25 unequal clusters in point fits, both links, both scales, in sample and out of fold, `LTMLE`, `SDR` and blips
  ([point.py](probes/point.py), 60 draws each): no error over 2.8 times the first-order one on main or on the new rule. But the registered draws
  of the few-cluster point study do show the second cause at full size: with `msm_identity` and stacked folds, one draw at 10 clusters has a standard error of 18.3 on main,
  .116 with the new rule and .027 without a correction ([fcp1.py](probes/fcp1.py)). So main has the defect in point fits too, rarely.

**4. What ends the row?** The row stops with no change if the test of fresh designs fails clause 1 or 2. If only clause 3 or 4 fails, the cap is
planned again. In the build, a gated study that changes a verdict (section 5) stops it.

## 3. Code

| | file | change |
| --- | --- | --- |
| C1 | `pl:1508` `_unit_roots` | becomes `_unit_maps(variance, pull, total)`, as `transport` in the prototype. New constants `LEAST_SHARE = 0.04` and `_NO_UNIT_VARIANCE = 1e-8`, each with its reason. `M` can be singular: clip its eigenvalues at a tiny positive number before the power, as the prototype does |
| C2 | `pl:1657` to `pl:1700`, the row route | `fitted` under `LEAST_SHARE` takes the factor `LEAST_SHARE**-0.5` in place of 0. With `s = (fitted / LEAST_SHARE)**0.5` it adds `(1-s)^2 z'z` to `own_lost` and `(1-s^2) z'z` to `taken_lost`. The prototype does **not** hold this change |
| C3 | `pl:530` `ReplicateForm.__init__` | the target of `matched` in the prototype. `dfs` (`pl:677`) must still give 0 for a combination that the totals do not show: `whole` no longer holds a lost direction, so read it from `unseen_shares` ([dfs.py](probes/dfs.py) gives 38 in place of 0 on the prototype) |
| C4 | `src/cleverly/longitudinal/_structural_leverage.py:51` | holds the old `_unit_roots` itself, with a line on why its root differs |
| C5 | `src/cleverly/estimators/_memory.py:157` `_root_storage` | count the live matrices of C1 again |
| C6 | the module text of `pl` and of `ZERO_VARIANCE`, `lost`, `unestimable_shares` | "one unit alone sets" becomes "one unit sets almost alone" with the 4% |

`ZERO_VARIANCE` stays for the rank decisions of `_solve` and for the structural module.

## 4. Tests

| | test | fails when |
| --- | --- | --- |
| T1 | every case of `test_projection_leverage.py` as it is: unbiased to 1e-10, recoding, equal weights | the new root loses X319's property |
| T2 | a constructed unit with `V`, `W` close and both nearly singular along slightly turned directions: the norm of the new map is at most the bound of section 2, and that of the old root is over 50 | the old root comes back (mutation: the principal root) |
| T3 | a unit with a leverage of .9, .97 and .999 in a direction that holds .5%, 5% and 60% of an estimate: factor, both lost forms and the status by hand, and a standard error that is continuous across the cap | the cap is missing, drops the direction, or records nothing (three mutations) |
| T4 | the same on single rows against the matrix route with a cluster a row | C2 differs from C1 |
| T5 | the draws 5193, 598, 3532 and one competing-risks draw, refitted: no standard error over 3 times that of the first-order curve, unless it is withheld | either cause returns |
| T6 | the design of `repl.py`, linearized, refit and jackknife: the capped direction stays capped, the share is recorded, the degrees of freedom of a lost combination are 0. The expectation tests of `test_replicate_projection_leverage.py` as they are | the form undoes the cap (mutation: the old target) |
| T7 | `test_structural_leverage.py` as it is, to the bit | C4 moved a structural fit |

T5 reads a few seconds. The memory guard tests that count root matrices follow C5.

## 5. Studies

**No study is new.** S-l3 of X54 (`few-cluster-longitudinal-msm`) is the study of these intervals at few clusters. It waits for this row and reads the fixed
code at every count that the fix can move, with its own gates. A second study of the same intervals would add nothing.

**The registered studies of the correction keep their verdicts.** On 100 draws of each of the twelve cells that can move most ([reg2.py](probes/reg2.py)) the root mean
square standard error of a coefficient moves by at most .03%, one standard error by at most .9%, and nothing is capped. On six draws of each of the 51 cells
([reg.py](probes/reg.py)) nothing is capped either, at any cap up to a share of .1. No reason to rerun: `projection-thin-cells` and `replicate-thin-projections` each get a
"Recorded before" row.

**Point fits at few clusters** ([fcp.py](probes/fcp.py), 12 draws of each cell up to 10 clusters): at most 1.25% of the shown standard errors of a group move by over 1%. The new rule newly
withholds up to .24% in `msm_identity` and .13% in `msm_logit`, and nothing elsewhere. The largest increase of an error is 1.28 times.

**The screen, in the build, before the PR.** For every registered study whose fits reach `correct` (find them by running each study's first two draws with a counter in
`correct`, not by a text search), refit the first 50 draws of each such cell on both rules, and list per cell: the largest and the mean change of a standard error, each
interval newly withheld, each one newly shown, and each changed label. A study whose root mean square standard error moves by under .5% in every gated cell, with no more
than .1% of intervals withheld, stands with a "Recorded before" row. For any other cell, refit all its registered draws and read its gate again. A gate that turns stops the build
and comes back to this plan.

The confirmation designs are run again on the built code, with the same clauses. It takes about 20 minutes on 4 cores.

## 6. Plots and assessment

Unchanged. There is no new estimator, engine, target, option, status or result class. Every plot and operation reads the standard error, the interval and the status of an
estimate, and each already draws a withheld coefficient.

## 7. Docs

- `inference.md`, "Leverage of a projection coefficient": the root, its uniqueness and its bound, the cap and what it costs, the replicate target, and why the symmetric root
  is now right (the text calls it dependent on the coding). The paragraph "A direction that one unit alone sets" and the `few_deciding_units_plugin` row of the status table state the 4%.
  Say plainly that a rare standard error of several times the usual one can remain at few clusters.
- `structural-dynamic-effects.md`: one sentence that its root is another one, and why.
- "Recorded before" notes of the two study pages and of whatever the screen adds. The release notes.
- No roadmap item exists for this row.

## 8. Order of work and other rows

1. C1, C4, T1, T2, T7. 2. C2, T3, T4. 3. C3, T6. 4. C5, C6, T5. 5. The confirmation run and the screen. 6. Docs. 7. Independent review of the finished change, then the PR.

- **X54** waits: the registration of S-l3 starts when this row has merged. Section 9 says what it reads again.
- **X334** (`codex/x334`) changes neither `_projection_leverage.py` nor a caller's use of it. It edits other parts of `influence.py`, `hazard.py`, `estimator.py` and `inference.md`.
  Whoever merges second takes the other's text.
- **X345** sets a status in `_msm_estimates` and `_parameter_status` of the longitudinal estimator, before the interval is read. This row edits neither. An interval that both rules
  withhold carries X345's status, as its plan orders.
- X319's, X336's and X343's code is on main. No other open row edits the correction.

## 9. For S-l3 of X54

- **In sample**: nothing is capped and the standard errors move by over 10% in 2 of 11,928 shown intervals. The counts stand unless its first-draw comparison says otherwise.
- **Cross-fitted, survival and competing risks**: rerun every count. The jumps of X337 go, so 11 clusters of `k2_l2_none_survival` should pass again. About .1% to .4%
  of the intervals of a coefficient are newly withheld and count as refused fits, so a count that passed narrowly can still fail.
- **Cross-fitted, end of study**: rerun the cells where the first draws differ by over 1% or lose an interval, `k3_l2_censored_end` for certain.
- The pass rule of the study does not change, and this plan predicts no count.

## 10. Open questions

None for Eric. The one visible cost is that a few tenths of a percent of intervals at under 20 clusters are now withheld that used to be shown, many of them absurdly wide. That applies the existing 1% rule.
