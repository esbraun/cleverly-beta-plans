# X332 plan: add the covariance between folds to the learned rule's variance

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `102bf605` (main, with X329). `nuisance` is `src/cleverly/estimators/_nuisance.py`, `influence` is `src/cleverly/inference/influence.py`, `learned` is `src/cleverly/interventions/learned.py`.

**In short.** The learned rule's value is the average, over validation folds, of the value of the rule learned on the other folds. Its standard error treats the folds as independent. They are not: fold u's rows help choose the rule that is scored on fold v, and the reverse. When effects are clear this does not matter. When they are small or zero, the rule depends on which rows it saw, and the reported variance is about a third too small: a `supported` 95% interval covers .89, and .84 for a contrast.
The missing covariance can be estimated without knowing the learner or the law: fit the rule once more without each pair of folds, and see how much each fold's result moves. Adding it (never subtracting) gives coverage of .94, and .93 for contrasts, and leaves the interval 2% longer where rules are settled.
So a repair is possible, which the scope file prefers to a label. The point estimate stays.
**The label is section 2b, alone.** It follows the standard that the owner is asked about in [X331](../X331/plan.md).

## 0. What was checked, and sources

Tables: [summary.csv](evidence/summary.csv) and [optimal_value.csv](evidence/optimal_value.csv), from the scripts beside them. They are numpy copies of the fold-evaluated fit with a known mechanism, built on X331's copy, which equals the package. The copy's interval is on the identity scale; X331's check found that the scale moves coverage by at most .002. Correct logistic model with 2 covariates, 10 folds and n = 2,000 unless stated. "None" and "all" are the contrasts with treating no one and everyone.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The defect is real, and it is variance.** With no effect the mean squared error is 1.54 times the reported variance. The bias against the learned rules' own value is about zero | `need`, 22,656 draws |
| 2 | **The added term estimates what is missing.** Needed against added: .54 and .53 (no effect), .45 and .47 (blip .15 W1), .49 and .50 (constant .05), .41 and .40 (constant .05, none), .02 and .02 (the study's law) | sources `k1` to `k3`, `f3` |
| 3 | **Coverage, value / none / all.** No effect: .887, .842, .845 become .939, .933, .934. Blip .15 W1: .899, .864, .863 become .944, .939, .939. Constant .05: .892, .870, .831 become .940, .933, .937. The study's law: .948, .949, .942 become .953, .953, .949 | the same; about 22,000 draws each, 4,032 for the last |
| 4 | It holds at 5 folds (.942, .944, .941 with no effect), 20 folds (.931, .937, .931), n = 500 (.934, .942, .932), n = 8,000 (.942, .933, .944) and 20 covariates (.947, .946, .948) | `e5`, `f8`, `g6`, `g7`, `f6` |
| 5 | It holds for a blip rule learner (row `T39.blip`), .878 to .935 with no effect, and for boosting, .915 to .954 at n = 1,000 with 5 folds | `b1`, 1,489 draws; `h1`, 563 draws |
| 6 | **The two-fold fits are needed.** The same term read off the ten fold fits by linear extrapolation is as good for logistic regression, but 4 to 5 times too large for boosting (interval 1.5 times too long) | `h1`, `h2`, method `linear` |
| 7 | **It does not repair a learner that selects a model.** BIC, constant effect .2, 10 folds: .869, .892, .810 become .890, .894, .886. The added term is right on average or too large, but it is 0 in most samples and huge in a few | `e3`, 824 draws; `e8` at 5 folds .924, .967, .910 |
| 8 | A contrast with SE 0 is right as it is. Where the rule copies the comparator in every fold, the true contrast of the *learned* rules is exactly 0 in 94% to 100% of such samples, and at most .0001 otherwise | `se0`, `exact` |
| 9 | **It repairs the optimal value as well.** With X331's allowance and this term, the optimal value covers .949, .952 and .947 on the three laws of finding 3, where the allowance alone gives .906, .913 and .905 | `optimal_value.csv` |

**Sources.** The defect is in the library's own text: `T39`'s limits name "the covariance between folds, because each fold's rule is fitted on the other folds' validation rows", and F27 (`docs/roadmap.md:2552`) owns the red cells of `learned-rule-cvtmle-boundary` (.8938 and .8948). The conditions C1 to C6 are cited as `docs/technical-reference/point-treatment-tmle.md:1970-1990` cites them (van der Laan and Luedtke 2015, Theorem 6). No paper was read for this plan and none is cited for the added term, which is the package's own step. Its derivation is in section 2.

**Severity: S2.** `supported` intervals miss where effects are small, and nothing tells the user.

## 1. Scope

**What ships**

1. For every cross-fitted learned-rule fit with at least 3 folds, the rule refitted without each pair of folds, and the added variance of section 2.
2. It enters the SE, interval, p-value, simultaneous band and omitted-variable limits of `ey_learned_rule`, `ate_learned_rule`, `ey_optimal_rule` and `ate_optimal_rule`.
3. `LearnedRule(fold_covariance=True)`, the default. `False` skips the refits, returns today's variance and reads `experimental`.
4. The output prints the two parts of the SE, and a note where the rule copied the comparator in every fold: "The learned rule gave everyone the same treatment as the comparator in every fold, so their difference is 0 in this fit."
5. The labels of section 2b.

**Cost.** V(V - 1)/2 more fits of the outcome model, or of the rule learner with its inner fits: 45 beside today's 10, or 10 beside 5. `DRTMLE` pays the same by default ("**Cost is K(K-1)/2 extra fits**", `nuisance:4408`). The refits use `n_jobs`. A cheaper version was tried and rejected on merits (finding 6).

| fit | after |
| --- | --- |
| fold-evaluated: plug-in, blip, weighted classification, EP; pooled or fold targeting; weights, strata, known regimes, natural course, intermediate levels, clusters, 3 or more arms | corrected |
| stacked report (`cv_evaluation=False`) | corrected, with fold weights n_v/n |
| mean over splits | corrected: the mean of the splits' terms (section 2) |
| 2 folds | not possible: a fit without both folds has no rows. Today's interval, `experimental` |
| in sample | not possible: there are no folds. Today's interval; label in 2b |
| a frozen rule replayed on its folds | no term, and none is due: its rules do not depend on the rows of the refit |
| `ey_known_regime`, `ey_natural_course` | unchanged bit for bit |

**Answers to the scope file.** (1) No label reads U. (2) Yes, a variance that holds the missing part is possible. (3) The [0, 0] contrast is right for the learned rule (finding 8), unlike for the optimal rule. It keeps its interval and gets the note.

**Not claimed.** That the interval is valid at an exceptional law. There the added term does not settle to a constant as n grows, so no limit theorem is at hand, and F27 keeps that request. The text says what was measured.

**Left out.** Learned regimens of `LTMLE` (`G47`) learn fold rules the same way and are `supported`. They were not checked: [X335](../X335/scope.md). The online one-step estimator, which has theory at exceptional laws, is X11 (f2b): another estimator with another target.

**Relation to X331.** Neither reuses the other's estimate. X331 adds a bound on a bias, at one end, and only for the optimal value. This row adds variance, at both ends, for both. Finding 9 shows that the optimal value needs both.

## 2. Theory

Notation: folds v = 1..V of sizes n_v; d_v the rule learned without fold v; D_v(d) the uncentred curve H_d (Y - Q_v) + Q_v(d, W); P_v the mean over fold v's rows.

**The identity.** With g known, given everything outside fold v, D_v(d_v) has mean E Y(d_v). So the error is V^-1 sum_v F_v with F_v = (P_v - P) D_v(d_v), up to the shared fluctuation, and E F_v = 0. The reported variance estimates V^-2 sum_v Var F_v. What it leaves out is V^-2 sum_{u != v} E[F_u F_v].

Let d_uv be the rule learned without folds u and v, F_v^u the error of fold v with d_uv in place of d_v, and T_vu = F_v - F_v^u. Then **E[F_u F_v] = E[T_uv T_vu]**, in any sample size, at any law and for any learner:

- E[F_v^u F_u] = 0, because F_v^u does not read fold u, and F_u has mean zero given all rows outside u.
- E[F_v F_u^v] = 0 for the same reason, with u and v exchanged, and E[F_v^u F_u^v] = 0.

This needs independent rows (or clusters, with whole clusters in a fold) and training that reads no other data. No limit rule is used.

**The estimate.** P is not known, so the shipped term is not centred:

    T_vu = P_v[ D_v(d_v) - D_v(d_uv) ],     C = V^-2 sum_{u != v} T_vu T_uv,     variance = today's + max(0, C).

The outcome model stays Q_v in both parts, because the rule is what does not settle. Refitting it too changes C by at most .01 (`twoq` in `flexible_pilot.py`).
Not centring leaves m_vu = P[b (1{d_v} - 1{d_uv})] in T_vu, with b the true effect. Given the rows outside u and v, m_vu reads only fold u and m_uv only fold v, and at equal fold sizes they have the same law. So E[m_vu m_uv] is a mean of squares and is not negative. The cross terms have no known sign. In the pilots the uncentred term is larger than the one centred with the true effect wherever they differ (.46 against .43 at blip .15 W1; .28 against .20 at constant .2). Centring with the estimated effect runs low (.38 where .54 is needed), so it is rejected.

**What is exact and what is not.** Exact: the identity, for the one-step form with known g. Approximate: the shared fluctuation, weights normalized inside a fold, and an estimated g, whose own dependence between folds is not in T. Those are of the order that C4 already sets aside.

**Where C3 holds, nothing changes in the limit.** If the curves of d_v and d_uv converge to the curve of one rule, n E[T_vu^2] goes to 0, so n C does, and the interval is asymptotically today's. C3 is then needed for rules learned on (V - 2)/V of the rows, which for fixed V is the same condition.
**Containment.** The interval always contains today's on the scale it is formed on, so wherever today's has asymptotic coverage of .95, so has the new one, for any learner. Neither statement needs C to be accurate.
**At an exceptional law** the mean of C is right and C stays random (its spread is as large as its mean with 10 folds). That is why coverage is .93 to .94 and not .95. With the true variance it would be .95 (`covers_true_sd`).

**Contrasts, strata and transforms.** T is linear in the estimate, like the influence curve. A contrast c has T^c = sum_k c_k T^k, with T = 0 for a known regime and the natural course, and C is computed from T^c. A transform multiplies T by its slope. So `ate_learned_rule` has the T of the value, up to sign.
**Mean over R splits.** C is the mean of the splits' C before the clip. Splits share rows, so the covariance between splits is not separated. Measured with 5 splits: needed .52 and .41, added .58 and .51, coverage .942 and .949.
**Stacked report.** The same with n_v/n in place of 1/V.
**SE 0.** Where the curve variance of a contrast is 0 the rule equals the comparator on every row, the learned contrast is 0, and C is set to 0.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index.

## 2a. Early challenge

**1. Can it work at all?** Yes. Coverage with no effect must rise by .063 for the value and .108 for the contrast with none. An SE that knows the truth gives +.063 and +.105. The estimate gives +.052 and +.091.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 in the study, 20 in the pilot, 3 and 4 by unit test; 2 has no term and is `experimental` |
| repeats | section 2; study cell R1; contrasts read the splits' T, unit test |
| clusters | the fold mean over the clusters' mass; study cell M4 |
| weights, strata, levels | the fold's own weighted mean; T per stratum and per level; the marginal takes the shares; cells M1 to M3 |
| fold targeting, stacked | cells M5 and M6 |
| refits (`benchmark`, `simulated_confounding`, `refute`) | those that read only the point pass `fold_covariance=False`; those that read a p-value or interval compute their own term; replays of frozen rules have none |
| retargets | the pair rules are stored with the fold rules, so T is recomputed from the retargeted nuisances |
| stored copies | pickle test |
| contrasts | side by side with known regimes and the natural course, both directions; `result.contrast`, ratios, MOVER, transforms: unit tests |
| empty cells | a pair's complement without an arm or outcome class: checked before any learner. The fit keeps today's interval, `experimental`, with a warning that names the pair |
| unconverged pair fits | the learner's own warnings; a pair model fails as a fold model does |
| random learners | one fit per pair, seeded from the split's seed and the pair, so u, v and v, u read the same rule. The learner's own randomness is then in T, as it is in d_v |
| joint covariance matrix | refused while a selected estimate carries a term, as for the boundary-node variance (`inference/results.py:783`). `contrast()` answers |

**3. Which input would break the rule?**

| input (n = 2,000, 2 covariates, 10 folds unless stated) | needed, added | today: value / none / all | after |
| --- | --- | --- | --- |
| no effect | .54, .53 | .887 / .842 / .845 | .939 / .933 / .934 |
| no effect, 20 folds | .64, .62 | .873 / .828 / .830 | .931 / .937 / .931 |
| very small effect (.05 W1), n = 8,000 | .51, .48 | .894 / .864 / .861 | .942 / .933 / .944 |
| constant .2, contrast with all: the rule nearly copies it | 1.00, 1.22 | .883 | .960; the interval is 2.3 times longer |
| 20 covariates, the study's law | .09, .14 | .935 / .944 / .940 | .956 / .961 / .961 |
| **BIC picks among no, constant and varying effect; constant .2** | .68, 1.06 | .869 / .892 / .810 | **.890 / .894 / .886** |
| the same, 5 folds | .37, .95 | .913 / .952 / .895 | .924 / .967 / .910 |
| boosting, the study's law, n = 1,000, 4 covariates, 5 folds | .19, .38 | .918 | .942 |
| forest and lasso, no effect, n = 1,000 | .08 and .49, .29 and .28 | .938 and .899 | .950 and .935 (80 and 139 draws: size only) |

**4. What ends the row?** If a gated cell at a law without settled rules (B1 to B4) or the primary covers below its floor, the term does not ship. The fallback is today's interval with `experimental` at every fit (2b, second option). If a settled cell (P1, P2) fails its ceiling, the row waits for a diagnosis. The pilots were seen first, so the study uses fresh draws.

## 2b. The label (the owner's decision)

**Recommended: the cross-fitted rows keep `supported`, at every fit, and no label reads the sample.**

- X331's standard is that a label read from the same sample picks the fits that miss. This label reads nothing from it. The numbers above are over all fits.
- X331's reason for `experimental` was that a user cannot see that the effect is small. After this repair the interval covers .93 or more there.
- What is left is a learner that selects a model. The user picks and validates the learner, and the nuisance standard forbids a label that reads it. The limits and the user guide state the numbers.

**These read `experimental` in any case:** 2 folds, `fold_covariance=False`, and a pair complement that cannot be fitted.
**In sample (`T43`) loses its row.** It cannot be repaired, and at laws with small effects its bias is up to +.97 SE and it covers .869 ([X331 check](../X331/independent-plan-review-check.md), "It must not stand alone"). It would send users to the worse interval. This matches X331's `T57.in_sample`.

| what the owner may pick instead | what changes |
| --- | --- |
| `experimental` at every learned-rule fit | all `P11` rows leave the registry and stay as evidence. The repair ships all the same. This follows if `supported` must hold for every learner |
| `T43` keeps its label | its limits get the numbers above |

**For X331.** Its options were weighed without this term. With it the optimal value covers .947 to .952 over all fits at the small-effect laws, so an unconditional `supported` becomes defensible for the learners measured here. A label that reads U stays wrong: fits inside U <= .35 cover .857 with no effect. X331's thread and the owner get this before that card is answered.

## 3. Code

1. **Pair rules.** A new `pair_rules` in `learned`, called by `learned_rule_treat` (`learned:992`) after the fold rules. For the plug-in rule it loops over pairs as the foldwise `DRTMLE` construction does (`nuisance:4470`, `cross_fit_companion` with `fit_mask` and `only`, and `_fit_outcome_by_arm` with `left_out`) but fits the outcome model only and hands back `plug_in_arm` codes for the rows of the two folds. The shared loop is factored out, not copied. For a rule learner it calls `fit_fold_rule` (`_rule_learners.py:320`) on the pair's complement, with a seed from `SeedSequence([seed, u, v])`. With an intermediate it does so at every level.
2. **Storage.** `RegimeSet.pair_rules`, `int8`, one row per observation and one column per other fold: n (V - 1) bytes. `check_fold_rules` gets a sibling check of its shape and codes.
3. **`src/cleverly/inference/fold_covariance.py`** (new, joins an area of `tests/docs_map.py`): `FoldTransfer`, a frozen record of the `(R, V, V)` array T, the fold weights and the curve's variance, with `added` = max(0, mean over splits of sum T * T') and `variance`. A function builds T from the nuisances, the bounds, the pair rules and the fold's weights or cluster mass. T is on the outcome's own scale.
4. **`ParameterEstimate.folds: FoldTransfer | None`**, modelled on `node` (`influence:2064`): `variance` is the sum, and the interval and p-value read it with no change of their own. Every site that reads or rebuilds `node` gets the same treatment: `_reported_stack` and `_split_stack` (`results.py:600-690`), `transform_estimate` (`:1190`), `estimate_covariance` (`:783`), `influence:992`, `:2304`, `:3274` (two columns: the curve's SE and the added SE), `make_estimate` (`:4383`), `_restamped_variance`.
5. **Where it is set.** Both forms of report assemble folds after the target builders, so the record is attached there: the fold average (`tmle.py:12246`), the stacked report, the strata marginal (`_strata.py:930`, shares as gradient), and `mean_over_splits` (`learned:1649`), which stacks the splits' T. A contrast gets the sign that `_learned_column_contrasts` (`targets/builtin.py`) used.
   A test lists every construction site of `ParameterEstimate` in `src/` that can hold a learned value and fails on one that neither carries nor waives the record. X331 plans the same test: whichever merges second extends it.
6. **Components.** A MOVER contrast reads the two means' intervals and the correlation implied by three variances. Both the value and the contrast hold the added term and the known regime does not, so the implied correlation is no longer the curves' one. `implied_correlation` keeps the curve variances, and the limits read the full variance of the value.
7. **Bands.** With a record in the family, the critical value is Sidak's, which is not below the critical value of any normal family of that size, because the multiplier draws do not hold the added part.
8. **Omitted-variable limits.** `_bound_std_error` (`omitted_variable.py:3846`) adds the estimate's `added`. The bias curve's own dependence between folds is not estimated, and the page says so. At zero strength the limit equals the estimate's.
9. **Support.** `fold_covariance=False`, 2 folds and an unfittable pair key the qualifier `no_fold_covariance`, which no row declares.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| the identity | a tiny discrete law, 3 folds of 2 rows, a rule that picks the arm with the larger training mean: all samples enumerated, E[F_u F_v] = E[T_uv T_vu] to 1e-12 with the exact centre, and not 0 | leave out one fold in place of two; pair T_vu with T_vw |
| the term | hand-computed on 6 rows and 3 folds for T, C and the clip, with weights, a stratum and unequal folds | T * T in place of T * T'; V^-1 in place of V^-2; no clip |
| pair rules | equal to a direct fit on the complement, for the plug-in rule pooled and by arm, blip, classification, EP, 3 arms, each level; a pair is fitted once | swap the rows of u and v |
| zero where it should be | a rule learner that returns a constant: C = 0 and the interval is today's bit for bit | |
| scale | outcome and bounds times 10: C times 100 | leave T on the [0, 1] scale |
| linearity | contrast, reverse contrast, two strata, the marginal, ratio, transform, against T by hand | drop the record at each construction site in turn; take the absolute value |
| contains today's | value and contrasts, each scale, clustered `t`, the band and the omitted-variable limits at zero and nonzero strength | subtract C |
| SE 0 | the rule copies the comparator: [0, 0], the note, no term, though a pair rule differs | |
| splits | T of each split, their mean, and a contrast | take the first split's |
| nothing else moves | points, curves, known regimes, natural course, fits with `False` | |
| labels | each row of 1 and 2b; an unfittable pair warns and keeps the fit | |
| refits | `refute` and `benchmark` on a corrected fit; a frozen replay has no record | |

Tests that pin a learned-rule SE or interval change to the new value and pin the curve's part to the old one. No threshold is loosened.

## 5. Study: `learned-rule-fold-covariance`, new, gated

Truth: the fold rules' own value, by quadrature. Package intervals. Known mechanism unless stated. Laws of `_learned_rule_law.py` and X331's constant laws.

| cell | law, n, covariates, folds | reads | gate |
| --- | --- | --- | --- |
| P1 | `non_exceptional`, 2,000, 2, 10 | value, none, all | coverage interval (99% Clopper-Pearson) inside .92 to .98, SE ratio inside .93 to 1.07 |
| P2 | the same with 20 covariates | the same | coverage only |
| B1 | `exceptional`, 2,000, 2, 10 | the same | lower end at or above .92, SE ratio |
| B2 | `weak_blip`, the same | the same | the same |
| B3 | constant .05, the same | the same | the same |
| B4 | `exceptional`, 5 folds | the same | the same |
| B5 | `exceptional`, n = 500 | the same | lower end at or above .92 |
| L1, L2 | `exceptional`, blip and weighted-classification learners of `learned-rule-learners` | value | the same |
| L3 | `exceptional`, boosting, 1,000, 4 covariates, 5 folds | value | the same |
| M1 to M6 | `exceptional`: weights, strata (each and marginal), levels (each), 200 clusters, fold targeting, stacked | value | the same |
| M7 | `exceptional` with an estimated correct mechanism | value | the same |
| R1 | `exceptional`, 5 splits | value | the same |
| E1 | EP rule, size by cross-validation, `exceptional` | value | reported |
| S1, S2 | BIC, constant .2, 10 and 5 folds | value, none, all | reported |
| N1 | B1's draws without the term | value, none, all | control: upper end below .92 |
| N2 | B1's draws with T * T | value | control: SE ratio above 1.07 |

- **Replications.** B1 to B3: 20,000, for the contrasts. B5, L1 and L2: 12,000. The others: 8,000. L3: 8,000. E1, S1, S2: 2,000.
- **Chance to pass** at the pilots' values: .930 at 20,000 draws .997, .933 above .999; .935 at 8,000 draws .995, .939 above .999. The weakest gated reading in the pilots is .9320 (none, constant .05, 22,400 draws gives .9325). M1 to M7 and L2 have no pilot of their own. Before the declaration the design test runs 4,000 fresh package fits of each cell without one, and of L1 and L3, and sizes every cell so that the misses sum to at most .10. A cell whose pilot reads below .927 is diagnosed first; its floor stays.
- **Primary:** its own seeds, `exceptional`, value, 10 folds: coverage floor .90, bias inside .25 SD, SE-ratio screen.
- **Red-cell reading, declared before the run**

  | red cell | what happens |
  | --- | --- |
  | B1 to B4 or the primary, below the floor | the term does not ship; fallback of 2a.4 |
  | P1 or P2, above .98 or below .92 | the row waits for a diagnosis |
  | B5 | the term ships; the limits say that it fails at 500 rows |
  | L1 to L3, M1 to M7, R1 | the term ships; that composition loses its row until diagnosed, with an owner |
  | N1, N2 | the study cannot see the term: void, redesign |

- **Budget:** about .5 s a fit at 10 folds, .1 to .2 s at 5, 1.5 s with a rule learner, 18 s with EP. About 55 CPU-hours, E1 10 of them. The design test measures it.
- **Comparator:** none exists.

**Studies that stand.** Every learned-rule study: the change moves its numbers by 1% to 2% in SE at settled laws and raises coverage. Each gets a row in `tests/canonical/recorded-before.md`. `learned-rule-cvtmle-boundary` keeps its red cells as the record of the old interval, and F27's text points to the new study. Their coverage ceilings are .98 and the largest move in the pilots is +.02, at 20 covariates.

## 6. Plots and assessment

No new estimator, engine, target, estimand or result class. One option, one record, one qualifier, one note.

| reader | after |
| --- | --- |
| forest and estimate plots | supported: they draw `ci`; one test |
| band plots | supported, Sidak critical value |
| omitted-variable bound, contour, robustness value | supported: limits move outward; the point bound does not |
| `benchmark()`, `simulated_confounding` | unchanged: points; refits skip the term |
| `refute` | tests on frozen rules are unchanged. A test that learns the rules again and reads a p-value takes the term |
| `CoverageStudy` | supported: reads `ci`; a fit costs more, and its page says so |
| E-value, missingness | refused already (F27) |

## 7. Docs

- `point-treatment-tmle.md`, "Learned rules": the term, the identity with its proof, what is exact, C3's new reading, the table of the variance row, and the boundary results.
- `inference.md`: the record among the variance rules; the band; the joint covariance refusal. `cv-tmle.md`: the pair fits, their cost, and why 2 folds have no term.
- User guide `learned-rules.md`, `inference.md`, `reading-output.md`: what the longer interval allows for, that a learner that selects a model can still miss, with the numbers, and how to skip the refits. The in-sample paragraph changes with `T43`.
- `validation-methods.md`: the limits. `hard-stop-review.md` and roadmap F27: the request at an exceptional law stays, with the new measurement.
- Method evidence: the new page, the recorded-before notes, `evidence.md`, the grid. `T39`'s limit on the covariance between folds goes.
- `treatment-rules.ipynb` and `conditional-effects.ipynb` run again.

## 8. Order and dependencies

1. This plan's review and the independent challenge.
2. The owner's answer in X331, which section 2b follows.
3. Code. X331 and this row touch the same builders and the same estimate class. Neither needs the other. **This row should merge first:** X331's label and its study cells read the SE that this row changes, and X331's intervals are too short at small effects without it. If X331 merges first, its study stands and gets a recorded-before row.
4. X330 moves `_support_rows.py`: whichever is second rebases.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Refit pairs by default, at 5.5 times the outcome fits with 10 folds? | Yes. Without it `supported` intervals miss, and `DRTMLE` sets the precedent. `False` is there for a costly learner |
| 2. Use the cheap version for parametric learners? | No. The choice would read the learner, and it is only as good, never better |
| 3. Shrink or smooth C to reach .95? | No. A smoothed version ran low (.15 where .54 is needed), and any factor would be fitted to these laws |
| 4. Keep the clip at 0? | Yes. C is negative in 11% of samples with no effect and 41% on the study's law. The clip gives containment and costs under 1% in length there |
