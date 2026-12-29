# X335 plan: add the covariance between folds to the learned regimen's variance

Rev 5, 2026-12-28, final. Rev 5 takes the four minor findings of the [repeat](independent-plan-review-repeat-check.md). Rev 4 answers the [checked independent challenge](independent-plan-review-check.md): the study diagnoses every red cell, floors a tolerated miss, and counts the fits without an interval; the rare arm with a known mechanism gets the bound that the package needs. Rev 3 takes the four minor findings of the review's repeat. Rev 2 answers the [plan review](plan-review.md); its table at the end says where. The main changes: the mechanism is refitted for each pair of folds, a pair without followers falls back, and the study has two more gated cells, larger sizes and no open outcome.

Code is cited at cleverly-tmle `0c2e4d0b` (main). `X332:` marks a path on X332's branch `claude/project-thread-pzqu72` at `8fead5c7`, which this row needs on main first. `learned` is `src/cleverly/longitudinal/learned.py`, `sequential` is `src/cleverly/longitudinal/sequential.py`, `estimator` is `src/cleverly/longitudinal/estimator.py`.

**In short.** `LTMLE(regimens=LearnedRegimen())` learns a sequence of treatment rules without each fold and scores it on that fold. Its standard error treats the folds as independent. They are not, because each fold's rows help choose the rules that the other folds score. Where effects are zero or small, the variance is about .6 of what it should be, and a `supported` 95% interval covers .86 to .88.
[X332](../../archive/closed/2026-12-28-X332.md) repaired the same defect for a point treatment: learn the rule once more without each pair of folds, see how much each fold's result moves, and add the product. That repair carries over to any number of nodes, and its identity is exact there too. It gives coverage of .949 with no effect at two nodes and .953 at three. The SE gets about 30% larger, and the interval about as much longer, where there is no effect, and 4% to 6% longer on the laws of the committed studies.
Two cases still miss a little: a learner with one coefficient per arm (.917 to .936), and an arm that few people take at both nodes (.935, from .863). The label is section 2b: `experimental` at every fit, the coordinator's choice for now.

## 0. What was checked, and sources

Every number is from [evidence/](evidence): `regimen_copy.py` and `run_copy.py` (two nodes), `three_node.py`, `package_prototype.py` (the package's own regressions, any learner) and `enumerate_identity.py`. Table: [summary.csv](evidence/summary.csv). The copies are the committed studies' laws, learners and folds in numpy. With a tight solver they give the package's estimate to 1e-9 at two nodes and to 1e-5 at three, and its SE up to the factor n against n - 1. The added term, with the mechanism refitted, agrees with the package prototype to 7 digits on three samples (no effect, rare arm, the study's law). Unless stated: n = 2,000, 10 folds, the study's declared learners (logistic regression in each arm stratum at the last node, a cubic at node 1), estimated and correct treatment and censoring models. "Needed" is the mean squared error over the mean reported variance, less 1. "Added" is the mean of C over the same, before the clip. Both are for the shipped form, which refits the mechanism too (`exactg` in the table), except in finding 10.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The defect is variance, not bias.** No effect: needed .64, bias .03 of an SD, coverage today .878 (7,680 draws). Today's SE rescaled to the right mean covers .95, and one constant SE .956 | cell `null_v10` |
| 2 | **It appears with small effects, and with no effect at one node only.** Today: .879 (blips of .15 times a covariate), .875 (.05 everywhere), .890 (.2 everywhere), .913 (effect at node 1 only), .916 (effect at node 2 only) | `weak`, `const05`, `const2`, `only1`, `only2` |
| 3 | **The added term matches what is missing.** Needed and added: .64 and .70 (no effect), .61 and .67 (.15), .64 and .69 (.05), .45 and .58 (.2), .31 and .35 (node 1 only), .29 and .34 (node 2 only) | the same |
| 4 | **Coverage after**: .949, .947, .946, .953, .950, .950, in that order | the same |
| 5 | It holds at 5 folds (.891 to .950), 20 folds (.858 to .947, 704 draws), 500 rows (.905 to .965) and 8,000 rows (.880 to .944) | `null_v5`, `null_v20`, `null_n500`, `null_n8000` |
| 6 | **Three nodes**, n = 3,200: no effect .876 to .953, effects of .05 .873 to .951 | `null3`, `const05_3` |
| 7 | **Where rules settle it costs little.** The two-node study's law: .942 to .951, 6% longer. The three-node study's law: .952 to .958, 4% longer. At 500 rows and 5 folds the two-node law gets 23% longer (.938 to .969) | `study`, `study3`, `study_n500` |
| 8 | **It does not fully repair a rule with one or two coefficients.** Intercept-only learners at both nodes, so each rule treats everyone or no one: .888 to .917 with no effect, .901 to .923 at .05. At .1: .912 to .926, and .923 to .936 at 5 folds. One binary covariate at both nodes: .879 to .932 (no effect), .881 to .938 (.05), .882 to .931 (.1). An intercept at node 1 alone: .894 to .935 | `*_mean`, `*_binary`, `null_mean1` |
| 9 | Learners that pick a model by BIC: with no effect .885 to .947 and at .2 .910 to .957; at 5 folds .914 to .965 and .918 to .960. Unlike a point rule, this learner is repaired | `*_bic` |
| 10 | Boosted trees and forests, no effect, 1,000 rows, 5 folds: boosting .899 to .957 (207 draws), forest .83 to .93 (108 draws). Size only, a few hundred draws, with the fold's own mechanism | `package_prototype.py` |
| 11 | **Refitting the mechanism for each pair helps where an arm is rare.** Coverage .932 without and .935 with it on the same 4,480 draws at 10 folds, .938 and .944 on 4,864 at 5 folds, where it adds .56 of the .62 needed and the fold's own mechanism adds .47. Under strong confounding .946 and .949. Elsewhere the forms differ by at most .005, and the refitted one never covers more than .003 less | `rare`, `rare_v5`, `confounded`; columns `exact`, `exactg`, `kept` |
| 12 | **A rare arm at both nodes is the hardest input for the study's learners**: .863 to .935, SE ratio .96, needed .69 (error .04), added .66. The misses come from an SE that varies with the error: one constant SE of the right size would cover .958, and today's SE rescaled to the right mean covers .940. With 8,000 rows .861 to .938. With a known mechanism and `g_bounds=(.00001, 1)` .849 to .930 (5,000 draws of the check). The default bound of .01 refuses that design in about 19 of 20 samples (`CapabilityError`), so the row `rare_known` of the table, clipped at .01, is no fit of the package. At 8,000 rows the copy keeps the bound at .01, where the package's default is .00622 and withholds about half of the intervals. After the term it covers .946 where the interval is shown and .932 where it is withheld (error .009 each) | `rare`, `rare_n8000`, `rare_known` |
| 13 | The sum of squares T^2 in place of the products covers .97 to .998: too long, as in X332 | `exact_sq` |

**Sources.** The target, the stacked weights and the interval's conditions are cited as `docs/technical-reference/longitudinal-tmle.md:2184-2215` cites them (van der Laan and Luedtke 2015, Theorem 6 and Corollary 3). No paper was read for this plan. The added term is the package's own step. Its proof is in section 2.

**Severity: S1.** The interval misses and reads `supported`.

## 1. Scope

**What ships**

1. For every `LearnedRegimen` fit with at least 3 folds: the rules, the outcome recursion under them and the mechanism, fitted once more without each pair of folds, and the added variance of section 2. It enters the SE, the interval, the p-value and everything derived from them.
2. `LearnedRegimen(fold_covariance=True)`, keyword-only, the default. `False` skips those fits, returns today's variance and reads `experimental`.
3. The summary note of X332 with both parts of the SE.
4. The label of section 2b.

**Cost.** V(V - 1)/2 more Q-learnings and recursions. At K nodes one is 2^(K+1) - 2 rule regressions and K recursion regressions. With 10 folds that is 360 more beside today's 80 at two nodes, and 765 beside 170 at three. The treatment and censoring models add up to 2K fits a pair: 180 at two nodes and 270 at three, each on every row still in the study. A node declared known adds none. The study's fit takes about .45 s today and 2.3 s after (one core, with .75 s of that for the mechanism). The pairs use `n_jobs`.

| fit | after |
| --- | --- |
| two, three or more nodes; censored or uncensored; binary outcome, or continuous with `q_bounds=`; known or estimated mechanism; `node_bounds=`, a stopping rule, `step_bound=`, `iterate=` | corrected |
| `ratio_trim=` | no interval when the trim moves a ratio (`trimmed_ratio_plugin`), today and after; `plugin_std_error` then holds the term. Otherwise corrected. The trim's threshold is a quantile over all rows, so the identity is not exact there |
| 2 folds | not possible: a fit without both folds has no rows. Today's interval, `experimental` |
| a pair without which some regression cannot be fitted | today's interval for the whole result, `experimental`, with a warning that names the pair |
| every other plan of `LTMLE`, and `DynamicRegimen` beside or without a learned one | unchanged bit for bit |

**Answers to the scope file.** (1) Yes, for no effect and for small effects, at one node or at every node (findings 1, 2, 6). (2) Yes, and the scope file is too careful: the error of a fold has mean zero given the other folds exactly, at any number of nodes (section 2). (3) Section 2b.

**Not claimed.** That the interval is valid where rules do not settle. No limit theorem is at hand there, as in X332, and F27 (`docs/roadmap.md`) keeps that request. The text says what was measured.

**Left out, still refused.** Repeats, weights, clusters, a Markov order, replicate weights, a bootstrap, refits and a second regimen beside the learned one (`learned:375-554`). So no contrast, band, repeat mean, stratum or cluster form of the term is needed here. Whoever opens one of them (X11 (b2)) adds its term. The refusal texts do not change.

## 2. Theory

Folds v = 1..V hold n_v rows; w_v = n_v/n. d_v is the rule sequence learned without fold v. For a sequence d, the mechanism g and the regressions Q_1..Q_K of the recursion under d, the uncentred curve is

    D(d; Q, g) = Q_1 + sum_{t=1}^{K} H_t(d; g) (Q_{t+1} - Q_t),   Q_{K+1} = Y,

with H_t the follower indicator through node t over the cumulative mechanism. This is the package's curve (`sequential:5271-5328`) before centring. The estimate is sum_v w_v P_v D(d_v; Q_v, g_v), up to the shared fluctuation.

**The identity, exact at any K.** Let F_v = (P_v - P) D(d_v; Q_v, g_v). The rules, all K regressions and the mechanism of fold v are fitted outside fold v. So given the rows outside fold v, D is a fixed function and F_v has mean 0. That needs no model to be right and no node count: the regressions of the earlier nodes read the later ones, but all of them read only rows outside v. Let F_v^u be F_v with every fitted part taken from the fit without u and v, and T_vu = F_v - F_v^u. Then

    E[F_u F_v] = E[T_uv T_vu],

because E[F_v^u F_u] = E[F_v F_u^v] = E[F_v^u F_u^v] = 0, each by the same conditioning. It holds in any sample size, at any law and for any learner, with independent rows, folds drawn without reading the data, and learner randomness that does not depend on the data. Enumeration of a two-node law with 3 folds of one row (all 4,096 samples): E[F_u F_v] = .190265067412, and the refitted form equals it to 1e-15 (`enumerate_identity.py`).

**The shipped term.** P is not known, so T is not centred. Everything else is the identity's:

    T_vu = P_v[ D(d_v; Q_v, g_v) - D(d_uv; Q_uv, g_uv) ],   C = sum_{u != v} w_v w_u T_vu T_uv,   variance = today's + max(0, C),

with untargeted regressions in both parts. d_uv, Q_uv and g_uv are fitted without u and v.

- **Why Q_uv, where X332 keeps Q_v.** X332 has one outcome model for every rule, and keeping it leaves known regimes beside the learned one a term of 0. Here each rule sequence has regressions of its own: Q_2 averages over the followers of d_uv, and Q_1 regresses Q_2 at d_uv. So D(d_uv; ...) needs a recursion under d_uv in any case. Fitted without both folds it is the exact form, and one recursion serves (u, v) and (v, u). Fitted on fold v's own rows it needs two and is not exact. No known regime can stand beside a learned regimen, so X332's reason does not arise. The two agree in every pilot (finding 11).
- **Why the mechanism is refitted, where X332 keeps g_v.** With g_uv the only step away from the identity is the centring. Keeping g_v moves F_v^u by a mean-zero average of terms of size |g_v - g_uv|. That is o(1/n) in E[T_uv T_vu] once g converges, but it is not small at 2,000 rows when an arm is rare: the kept form adds .61 against .66 at 10 folds and .47 against .56 at 5 (finding 11). The refit costs four regressions a pair at two nodes and never measurably lowers coverage, so it ships. With a known mechanism the two forms are the same.
- **Why not centred.** The part left in is m_vu = P[D(d_v; Q_v, g_v) - D(d_uv; Q_uv, g_uv)], close to Psi(d_v) - Psi(d_uv). Given the rows outside u and v, m_vu reads only fold u and m_uv only fold v, and, at equal fold sizes and with learner randomness that is independent over folds, both are independent with one law, so E[m_vu m_uv] is a mean of squares and not negative. The cross terms, such as E[m_vu (F_u - F_u^v)], have no known sign, because both factors read fold u. So theory does not say which way the uncentred term errs. In the pilots it is too large by up to .13 of the variance at effects of the size of a fold's SE (.58 added where .45 is needed at .2), and within the error of the draws at the rare arm with an estimated mechanism. Centring with estimated effects runs low (X332, section 2).
- **Containment.** The variance is never below today's, and the reported interval is symmetric on the logit scale (on the identity scale for a continuous outcome), so it contains today's. Where today's interval covers in the limit, so does the new one.
- **Where C goes to 0.** Under the study's margin condition at every node, the centred part of n T_vu T_uv goes to 0. The rest does if the value of the fold rules settles faster than n^-1/2. Otherwise the interval stays longer than it needs to be. So the text claims containment and no more.
- **At a law where rules do not settle** C stays random. Where no unit has an effect every rule has one value, so with a known, unclipped mechanism the mean of C is exactly the missing covariance of the one-step form. Elsewhere the uncentred term is an approximation. It is usually too large, and theory does not bound it. Because C is random, coverage can stay a little under .95, and lower still where a rule has one coefficient, because all rows of a fold then switch together, or where an arm is rare, because a few heavy rows then carry the regressions.

**What is not in the term.** The threshold of `ratio_trim=`, which reads all rows. The shared fluctuation, and the drift P D(d_v; Q_v, g_v) - Psi(d_v), which is 0 with a known mechanism (sequential double robustness) and otherwise the remainder that Theorem 6 sets aside. The mechanism's own first-order term (Corollary 3) is omitted today as well, which is conservative with a correct maximum-likelihood mechanism.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index.

## 2a. Early challenge

**1. Can it work at all?** Yes. Coverage with no effect must rise by .072. Today's SE rescaled to the true mean squared error covers .950, and one constant SE of that size .956. The estimate covers .949.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 in the study, 20 in the pilot, 3 and unequal folds by unit test. 2 has no term |
| nodes | 2 and 3 in the study, 4 by unit test against a longhand |
| repeats, weights, clusters, replicate weights, bootstrap, refits, contrasts, bands | refused today for a learned regimen; one test that each still refuses |
| the mechanism of a pair | **The probabilities are looked up by the plan's label (`Mechanism._cumulative_with_unbounded`), and a pair's plan has the fit's label. The fit's mechanism would return the probabilities of the wrong rules without an error** (C .00156 against .00123 on one sample). The pair's mechanism is fitted with the pair's plan (`fit_mechanism(fit_rows=)`), so its own entry under that label is the right one. Test with a mutation |
| known treatment or retention probabilities | `fit_mechanism` handles them under `fit_rows=`: a known node fits nothing. Unit test |
| `hazard_pooling="pooled"` | refused today with treatment at more than one node (`pooled_hazards.py:69`), and still |
| `ratio_trim=` | the pair's ratios are capped at the fit's threshold. Two unit tests: a trim that moves a ratio (`plugin_std_error`), and one that moves none (a declared mechanism of .5 and .9 at .99, which shows its interval) |
| `g_bounds` | the fit's cumulative bounds, applied to the pair's product |
| `node_bounds=` | the same bounds go to the pair's Q-learning and recursion |
| a constant node | its status is withheld today (`_boundary_reach`, key `learned_rule`) and stays so, and its supplement never meets the term. Unit test |
| continuous outcome | T is on the unit scale and is multiplied by the outcome's range once. Unit test |
| a pair that cannot be fitted | the whole result falls back. Three ways there: an arm prefix without followers in the pair's complement, found for every pair before any learner runs; a pair whose own learned rules have no follower at a node, found after its rules are learned, which raises `LongitudinalError`; and a `ValueError` of a subset, fit or prediction (`DataError` and `CapabilityError` are both one). `LongitudinalError` is not a `ValueError`, so X332's `pair_errors` alone would let it through and stop a fit that runs today. The wrapper holds only the pair's fits and predictions: the moves and C are computed outside it. Any other exception that leaves the learner propagates |
| a stratum of a pair with one outcome class | not a failure: the package fits that constant (`constant_target`, `sequential:5255`), and the pair has its term. Unit test |
| unconverged pair fits | the learner's own warnings, once per kind |
| random learners | one fit per pair, so (u, v) and (v, u) read one rule. The learners keep the split's seed, as the fold fits do |
| stored copies | the record is on the estimate. Pickle test. The pair rules are not stored: no replay or retarget of a learned regimen exists |
| the summary, `score_check`, `estimate_covariance` for one estimate | X332's readers; one test each on a regimen |

**3. Which input would break the rule?**

| input | needed, added | today | after |
| --- | --- | --- | --- |
| no effect, 20 folds | .78, .86 | .858 | .947 |
| no effect, 500 rows, 5 folds | .41, .67 | .905 | .965, SE ratio 1.09 |
| the study's law, 500 rows, 5 folds: strata of about 60 rows | .13, .48 | .938 | .969, SE ratio 1.15 |
| **intercept-only learners, no effect; .05; .1; .2** | .55, .68 (no effect) | .888; .901; .912; .946 | **.917; .923; .926; .958** |
| **BIC picks an intercept or the full model, no effect and .2** | .52, .57; .40, .49 | .885; .910 | **.947; .957** |
| boosting; forest (1,000 rows, 5 folds) | .46, .40; .60, .56 | .899; .833 | .957; .926 (207 and 108 draws) |
| three nodes, no effect: strata of about 300 rows | .62, .73 | .876 | .953 |
| three nodes, .05 everywhere | .62, .73 | .873 | .951 |
| **a rare arm at both nodes, no effect**: logit P(A1 = 1) = .8 W1 - 2.5 W2, logit P(A2 = 1) = -2 + .3 L2 + .4 A1 | .69, .66 | .863 | **.935**, SE ratio .96 |
| the same, 5 folds; 8,000 rows (bound .01) | .62, .56; .66, .61 | .878; .861 | .944; .938 |
| the same, known mechanism, `g_bounds=(.00001, 1)` (the check's draws) | | .849 | **.930**, SE ratio .94 |
| strong confounding, no effect, weights at the bound | .41, .36 | .889 | .949 |
| from the plan review, with the fold's own mechanism: a rare outcome; A1 moves L2; opposite effects; 3 folds | .63, .62; .51, .60; .54, .62; .38, .39 | .873; .894; .885; .906 | .942; .949; .943; .960 |

**4. What ends the row?**

- If a coverage gate of U1 to U7 or U9 (section 5) fails, the term does not ship. The fallback is today's interval, `experimental` at every fit, whatever 2b says.
- If X332's study fails its own gates at unsettled laws and its term does not ship, this row stops and plans again: the two share the term. If X332 fails only in a composition (weights, clusters, `contrast()`, a rule learner), nothing here changes, because none of these reaches a learned regimen. If X332 changes the formula (another clip, or squares), section 2 and the pilots are redone with it before any code.

## 2b. The label

X332's owner decision of 2026-12-25 is `experimental` at every fit of a point learned rule. Its reason has two parts: some common learners still miss at small effects, and the user cannot see that effects are small. The nuisance standard forbids a label that reads the learner, and a label that reads the sample would pick the fits that miss.

**The second part holds here unchanged. The first holds in a weaker form.** The common learner that fails for a point rule, a main-terms model, does not fail here: the regressions are fitted in each arm stratum, so every model has treatment-by-covariate terms. What still misses is a learner with one coefficient per arm (.917 to .936), one with two (.93), and a rare arm at both nodes (.930 to .935). The first two are rare choices for an individual rule, but the fit cannot tell the user which side they are on.

| option | what changes |
| --- | --- |
| **(a) `experimental` at every fit** (recommended) | rows `G47` and `G47.three_node` leave the registry (`_ltmle.py:440-600`), and their three studies are exempt with the reason, as X332 did with `P11`. The repair ships all the same. One rule for every value of a learned rule |
| (b) the two rows stay `supported` with the term | the numbers above go into the limits and the user guide. A learned regimen would read better than the simpler point rule, whose interval covers the same with the same models |

The recommendation is (a): a user who meets `supported` on the harder problem and `experimental` on the easier one is misled about both. **State of the decision:** the coordinator chose (a) on 2026-12-28, following the owner's answers for the optimal rule and the point learned rule. The owner has not decided it himself, and it can change until the code merges.

These read `experimental` in any case, with the qualifier `no_fold_covariance`: 2 folds, `fold_covariance=False`, and a result with a pair that cannot be fitted.

## 3. Code

1. **`pair_fold_transfer`** (new, in `learned`). Input: the panel, the learned plan, the mechanism, `LearnedRules`, the untargeted stitched steps, the learners (the mechanism's included), scaler, bounds, node bounds, trim and `n_jobs`. For each u < v, one job: `_learn_in_fold` (`learned`, from line 722) with `train` = rows outside u and v and `fold=None`; `plan.with_assignment(codes)`; `fit_mechanism(data, [pair plan], folds=Folds.single(n), fit_rows=train)` with the fit's learners and known factors; `untargeted_recursion(..., fit_rows=train)` (`sequential:5868`); the curve of section 2 at the rows of u and v. Each job returns the two weighted sums T_vu and T_uv, not rows, so no (n, V) array is kept. Phase name `fold_pairs`, and `not_kept("learned rule's inner cross-fit")`, as the fold fits use.
   The curve is one function that also computes the fold's own part from the untargeted `steps[].initial`. A test pins it to the package: with the targeted predictions it equals `influence_curve_scaled + psi_scaled`.
2. **The pair's cumulative probabilities** come from the pair's own `Mechanism`, whose entry under the label is the pair's plan. The function takes a plan and a mechanism as one object, so that a pair's plan cannot be read against the fit's mechanism. It calls the trim-aware `Mechanism.cumulative`.
3. **`fold_transfer`** (`X332:src/cleverly/inference/fold_covariance.py`) splits in two: the part that turns arm blocks and codes into moves, and `transfer_from_moves(moves, weights, assignment, rows=None)`, which the regimen calls. No second record class.
4. **`RegimenFit.folds: FoldTransfer | None`** (`sequential:1186`), on the unit scale, set by `fit_learned_regimen` (`learned:962`). The level's `make_estimate` call (`estimator:6176`) passes `folds=fit.folds.scaled(scaler.range)`; `X332:influence.py` (`make_estimate(folds=)`) does the rest. The contrast call beside it needs nothing, because a learned regimen has no contrast.
5. **Declaration.** `LearnedRegimen.fold_covariance`, validated as X332 validates its own, in the config and its repr. `_plan_fingerprint` (`estimator:1760`) digests the assigned arms only, so the option is recorded with the plan's declaration in the result's config and provenance, and a test checks that `True` and `False` differ there.
6. **Failures.** X332's `PairFitError` and `pair_errors` move to a module both paths import. Before any learner, the follower check of `branch_plans` runs on every pair's complement and raises `PairFitError`. The longitudinal pair loop also turns `LongitudinalError` into `PairFitError`. The warning names the folds and the message.
7. **Label.** `_declines_fold_covariance` and `resolved_fold_covariance` (`X332:_support.py:5869-5910`) read the point estimator. The longitudinal classification (`estimator:8497`) gets the same qualifier from the declaration, and again after the fit when a pair failed. Under (a), `LEARNED_RULE_REASON` is the reason of family `learned` as well. The registry commit also moves what pins the two rows: `_support_rows.py:614`, `tests/end_of_study_targets.py:190` and `:616`, `tests/unit/test_measured_target_inventory.py:1009`, `tests/unit/test_measured_targets.py:183` and `:1065`, `tests/unit/test_support_rows.py:196`, `tests/studies/support_cases.py:2995-3018`, `test_longitudinal_learned_regimen.py:732`, `test_longitudinal_learned_regimen_k.py:1035`, and the design tests of the three studies.
8. **Counts and memory.** `learned_nodes` enters `_memory_guard.py` at `:411` and `:2916`; both get one Q-learning, one recursion and one mechanism per worker of this phase, with min(`n_jobs`, pairs) workers, and nothing for 2 folds or `fold_covariance=False`. `planned_fits` refuses a learned regimen today and still does. The run-time page gives the count.
9. **Readers.** The study harnesses compare the curve's variance with the reported one to 1e-8 (`_learned_regimen_law.py:792`, `_learned_regimen_k3_law.py:876`) and would stop at the first positive C. Both read `curve_std_error`, and both also check that the reported variance is the curve's plus max(0, C). The three standing studies use them too. `result.refit()`-style readings refuse. `estimator:11348` reads the curve's SE for a frequency refit that a learned regimen refuses; it takes `curve_std_error` so that no path mixes the two. `_summary.py` prints X332's `fold_covariance` note for longitudinal fits. `learned_regimen.describe()` does not change.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| the identity | the enumeration of `enumerate_identity.py` with the package's curve function: 1e-12 for the centred form, and the uncentred value .209375362 pinned | leave out one fold in place of two; take the regressions of node 2 from the fold's fit |
| the term | the shipped C against a scikit-learn-only longhand (`tests/studies/_learned_regimen_k.py` learns the rules) at 2, 3 and 4 nodes, censored, with unequal folds, 3 folds | T * T; V^-2 at unequal folds; no clip. The clip's witness is a sample with C below 0 and one above, their seeds named in the test (503 rows and 3 folds, seed 10: C = -.00253) |
| the mechanism of a pair | C on the rare-arm law, where the pair rules and the pair mechanisms both differ from the fold's, against the longhand; a known node fits nothing | the fit's mechanism at the pair's plan (the label lookup); the fold's mechanism at the observed arms |
| the pair's rules and regressions | equal to a direct fit on the complement; a changed outcome in fold u or v moves neither | train on the rows outside v only |
| nodes | an effect at node 1 only, and at node 2 only: each node's part of T by hand | drop one node's residual from the curve |
| zero where it should be | known rules in place of learned ones (the stub of `test_longitudinal_learned_regimen.py`), constant regressions and a known mechanism: C = 0 exactly. With a refitted mechanism C is small and not 0 | T without its second part |
| scale | a continuous outcome with range 10: C times 100 | leave T on the unit scale |
| options | `node_bounds=`, a known mechanism, an uncensored panel, and `ratio_trim=` for `plugin_std_error`: C against the longhand. A constant node: status withheld as before | ignore the bound or the cap |
| contains today's | `fold_covariance=False` gives today's numbers bit for bit; the default's interval contains it | subtract C |
| fallback | (a) a panel whose stratum (1, 1) is empty in one pair's complement, with no learner called for any pair; (b) a pair whose own rules have no follower at node 2, forced by a stub learner: estimate unchanged, today's SE, warning, qualifier. A `RuntimeError` in a learner propagates, and a `ValueError` raised while the moves are summed stops the fit | catch `ValueError` only; drop only that pair |
| one outcome class | a pair stratum that holds only 1: no fallback, C against the longhand | treat it as a failure |
| workers, seeds | equal with 1 and 2 workers; one fit per pair with a random learner | a new seed for (v, u) |
| nothing else moves | static, dynamic and stochastic `LTMLE` fits, and the learned fit's estimate, curve and scores | |
| readers | `score_check` gives the same verdict and numbers with and without the term; the summary note; pickle; `estimate_covariance`, `covariance()`, `wald_test()`; `result.contrast(logit, ...)` scales C by the squared slope, and `1 - value` leaves it | read the full SE; scale C by the slope |
| labels | each row of 1 and 2b | |

Tests that pin a learned regimen's SE or interval take the new value and pin the curve's part to the old one. No threshold is loosened.

## 5. Study: `learned-regimen-fold-covariance`, new, gated

Truth: the value of the fit's own fold rules, by the quadratures of `_learned_regimen_law.py` and `_learned_regimen_k3_law.py`. The harness reads each row's rules by refit, as those studies do. Package intervals, estimated and correct mechanism unless stated, the studies' declared learners.

| cell | law, n, folds | gate |
| --- | --- | --- |
| P1 | the two-node study's law, 2,000, 10 | coverage (99% Clopper-Pearson) inside .92 to .98, SE ratio inside .93 to 1.07, or the conservative reading below |
| P2 | the three-node study's law, 3,200, 10 | the same |
| U1 | two nodes, no effect, 2,000, 10 | lower end of coverage at or above .92, SE ratio |
| U2 | blips .15 L2 and .15 W1 | the same |
| U3 | constant .05 at both nodes | the same |
| U4, U5 | the study's effect at node 1 only; at node 2 only | the same |
| U6 | three nodes, no effect, 3,200, 10 | the same |
| U7 | no effect, 5 folds | the same |
| U8 | no effect, 500 rows, 5 folds | lower end at or above .92. The SE ratio is reported and gates nothing at any value: the pilot reads 1.09 |
| U9 | three nodes, constant .05, 3,200, 10 | as U1 |
| R1 | the rare arm of 2a.3, 2,000, 10 | as U1 |
| O1, O2, O3 | no effect: a continuous outcome with `q_bounds=(0, 10)`; a known mechanism; no censoring | lower end at or above .92, SE ratio |
| S1, S2, S3 | intercept-only learners, constant .05 at 10 and 5 folds; one binary covariate, no effect at 10 | reported |
| S4, S5 | BIC between the intercept and the full model, no effect and constant .2 | reported |
| S7 | the rare arm of 2a.3 with a known mechanism and `g_bounds=(.00001, 1)`, 2,000, 10 | reported; its number goes into the limits (pilot .930). The default bound refuses this design |
| S6 | boosting, no effect, 1,000 rows, 5 folds | reported |
| N1 | U1's cell, own seeds, `fold_covariance=False` | control: upper end below .92 |
| N2 | U1's cell, own seeds, T * T in place of T_vu T_uv | control: SE ratio above 1.07 |

- **Primary:** its own seeds, U1's cell, 2,000 draws: coverage floor .90, bias inside .25 SD, SE sanity band.
- **O1's law:** U1's, with Y = 10 B, B from Beta(4q, 4(1 - q)) and q the law's mean of the binary Y. So the truth is one constant, 10 times the binary law's value: with no effect, and L2 not moved by A1, every rule has the same value. The one-threshold quadrature does not fit a quadratic rule and is not used, and `oracle_se` is not reported for O1. Node 2: least squares on a quadratic polynomial of (W1, W2, L2) in each stratum, clipped to the bounds by the package. It is close to q and not equal to it; the mechanism models are correct. O1 has no pilot of its own.
- **Replications, provisional:** 8,000 in U1, U2, U3, U8 and O1 to O3; 16,000 in P1, P2, U4 to U7 and U9; 64,000 in R1. S1 to S5 and S7: 4,000. S6: 1,000. N1 and N2: 2,000.
- **Sizing pilot** of the shipped code before the declaration, on its own seeds: half the study's draws in every gated cell. It averages its own error in and sizes every cell again, with the spread of the SE ratio that it measures, divided by the ratio, in place of .707. A cell that cannot reach its share gets more pilot fits, up to 64,000. After that it is declared with the chance it has, or the gate is raised with the owner before the declaration. No limit moves. A cell whose pilot reads below .927 is diagnosed first; its floor stays.
- **Chance to pass** (`chances.py`: the pilots' readings, the error of the sizing draws averaged in, coverage and SE ratio of all fifteen gated cells): the misses sum to .064. The least likely to pass are U9 .985, U6 .988, R1 .992, U2 .993. The limit is .10. R1 is read at .933 and an SE ratio of .952 over 17,673 draws in three sets, with a relative spread of .872 in place of .707. It stays the least certain cell: its margin to the band is .022, and the sizing pilot may ask for more draws. No floor moves.
- **Fits without an ordinary interval.** For every cell the harness counts attempts, corrected intervals, fallbacks of a pair, withheld intervals and refusals by cause, and it does not stop on one. The gate reads the intervals that the package shows, fallbacks included. A cell with more than 2% of its attempts without an interval is red, whatever its coverage. A gated cell in which a pair fell back in more than 2% of the intervals waits for a diagnosis, whatever its coverage. Beside it stands the coverage of all fits through `plugin_interval`, refusals apart. In the copy .65% of R1's samples have a withheld interval, because more than 5% of a node's scored rows sit at the bound. No pair fell back in 400 samples of R1, nor in 400 at 500 rows without effects.
- **What R1 cannot see.** It passes with the fold's own mechanism too (.932). The longhand test of section 4 guards the refit, not the study.
- **The conservative reading** of [studies](../../guide/studies.md) is declared for P1 and P2 alike, the two calibration cells. The diagnosis, from the pilots: at settled laws C averages .036 of the variance in P2 and max(0, C) .081, so the clip makes the SE a little too long, and no defect is found. A cell reads conservative when the 99% interval of its SE ratio lies wholly above 1 with its lower end at or below 1.07, and its coverage floor is met. It is then published as "conservative, by up to about 10%", with a shortfall row and an owner, and is no green calibration row. The chances of each reading: P1 calibrated .998, conservative only .002; P2 .962 and .038. A true ratio of 1.10 reads conservative with chance .010 at 16,000 draws. The coverage ceiling of .98 stays.
- **Red-cell reading, declared before the run.** A leg is red when its interval does not meet the gate. Three rules come before the table:
  1. Every red gated cell is diagnosed first. A defect is fixed and the cell runs again under a fresh declaration. "Ships" below applies only when the diagnosis finds no defect.
  2. When several rows apply, the strictest holds: the fallback, then the wait, then shipping with a limit.
  3. A tolerated miss has a floor. In R1, U8 and O1 to O3 the lower end of the coverage interval must be at or above .90, and in R1 and O1 to O3 the SE-ratio interval must lie inside .90 to 1.07. Below that the row waits, and the term does not ship for that case until the miss is explained. No term, half of C, twice C and squares in place of products all fail this rule at R1 (the check's `r1.py`).

  | red cell | what happens |
  | --- | --- |
  | U1 to U7, U9 or the primary, coverage | the term does not ship; the fallback of 2a.4 |
  | P1 or P2, coverage; any gated SE ratio but those of R1 and O1 to O3 wholly outside its band (P1 and P2: and not conservative); the primary's bias leg or SE band | the row waits for a diagnosis. A defect is fixed and the cell runs again under a fresh declaration. With no defect found, the fallback of 2a.4 |
  | a gated SE-ratio interval, but those of R1 and O1 to O3, that straddles an edge | no draws are added. A diagnosis, then one fresh declaration of that cell alone, on new seeds, sized from both runs. If it straddles again at the lower edge: the fallback of 2a.4. At the upper edge, with the coverage floor met: the term ships, and the docs give the ratio as longer than needed, with an owner |
  | U8, coverage | under rule 3 the term ships; the docs say that it fails at 500 rows. Its SE ratio gates nothing |
  | R1, coverage or SE ratio | under rule 3 the term ships; the docs name a rare arm with the number, with an owner. A straddle reads the same way, with no second run |
  | O1, O2, O3, coverage or SE ratio | under rule 3 the term ships; the docs name that option with its number, with an owner. A straddle reads the same way |
  | more than 2% of a gated cell's fits without an interval, or more than 2% of its intervals on the fallback | the row waits for a diagnosis |
  | N1, N2 | the study cannot see the term: void, redesign |

- **Dated note, 2026-12-29: the declaration (cleverly-tmle `5638348d`) replaces the sizes and chances above.** No gate or band moved.
  - Sizes from the pilot: P2 32,000, U6 20,000, U9 26,000, O2 12,000, O3 11,000, N1 8,000. The others stay.
  - New cell U10: the law and adaptive learners of `learned-regimen-ltmle-three-node-adaptive`, 4,000 draws, gated as U1.
  - Two reds are declared. R1 loses 11% of its intervals to the omission reach, past the 2% limit. U10's SE ratio reads about 1.10. Either ends as a published limit with an owner when that leg alone is red, for that reason. So the study publishes under `reporting`.
  - Chances: P1 calibrated .96, P2 .90; a true ratio of 1.10 reads conservative with chance .011 in P1 and about .00001 in P2. The chance of any action that is not declared is at most .055, over the primary, the 16 gated cells and the controls.
- **Budget:** about 2.6 s a fit at two nodes and 10 folds, 6.5 s at three, .8 s at 5 folds, harness included. About 207 CPU-hours for the gated cells, 28 for the rest, and 104 for the sizing pilot. Python only, on cloud runners (`guide/studies.md`, placement).
- **Comparator:** none computes this variance. That blocks nothing.

**Studies that stand.** `learned-regimen-ltmle`, `learned-regimen-ltmle-three-node` and its adaptive companion. Their SEs grow by about 4% to 6%. Read with an SE that much longer, the calibration positives go from .979, 1.000 and .966 to about 1.03, 1.04 and 1.00, inside the band, and the shrunken-SE controls from .78, .80 and .77 to about .83, still outside it. The implementation refits a sample of their committed draws, as `X332:tests/diagnostics/x332_fold_covariance` does, and gives each a row in `tests/canonical/recorded-before.md`. A forecast that turns a gated verdict is raised with the owner before the PR. Measured in the review: the adaptive companion's SE grows by 10%, not 4% to 6%, and two of its verdicts would turn ([implementation-review.md](implementation-review.md), The older studies).

## 6. Plots and assessment

No new estimator, engine, target, estimand or result class. One option on `LearnedRegimen`, one field on `RegimenFit`. X332's record, qualifier, note and warning are reused. The sweep kinds `learned_regimen` and `learned_regimen_three_node` exist (`_capability_sweep_support.py:4186`).

| reader | after |
| --- | --- |
| estimate and forest plots | supported: they draw `ci`; one test |
| influence plot | supported, with X332's sentence for a variance that is not the curve's |
| weights, positivity, balance and nuisance checks | unchanged: they read the mechanism and the curve |
| `score_equations` | unchanged: reads the curve's SE |
| `refute`, the truncation curve, `refit()`, `benchmark` | refused today (F27, X11 (b2)) and still |
| `CoverageStudy` | supported: reads `ci`; a fit takes about 5 times as long with the study's learners (section 1) |
| `result.contrast(logit, ...)` and `1 - value` | supported: the variance and its added part pass through the slope (X332 combines the records in `smooth_contrast`); one test |
| `diagnostics.learners()` | its header prints the reported SE (`_learner_assessment.py:3272`), so the longer one |
| `wald_test()`, `covariance()` | supported: they read the reported variance; one test |
| bands, reported contrasts between regimens | none exist for a learned regimen |

## 7. Docs

- `longitudinal-tmle.md`, "Learned regimens": the variance row, the term, the identity with its proof at K nodes, what is not in it, the table of requests with the new label, and the cost.
- `inference.md`: the `fold_covariance` rule also covers a learned regimen. `cv-tmle.md`: its pair fits.
- User guide `longitudinal-plans.md`: the paragraph that says no study measures an indifferent rule gets the numbers, how to skip the fits, and the label. `longitudinal.md`, `capabilities.md`, `run-time-and-memory.md`, `reading-output.md`.
- `scope-and-refusals.md`, `evidence.md`, `index.md`, the grid, the three method-evidence pages (their recorded-before notes and limits), and the new page.
- `two-decision-rules.ipynb` runs again: its interval, its `supported` sentences (cells 0, 20 to 22, 29, 30) and its account of the study change.
- Roadmap: F27's text names the new measurement, and X11 part (b) (`docs/roadmap.md:941-957`) no longer says that both fits read `supported`. X335 has no roadmap section to delete.
- `nuisance-learners.md:399-401`: the pair fits join the fits that are not kept. `docs/development/example-notebooks.md`: the notebook's description.
- `docs/api` follows from the docstrings of `LearnedRegimen` and `RegimenFit`.

## 8. Order and dependencies

1. This plan's review, then the independent challenge.
2. The label is (a) unless the owner changes it before the merge. Only the registry edits and the label's text depend on it, so they go in a commit of their own.
3. X332 on main. Its record, readers, warning and label code are used here, so no library code starts before. If X330 (`_support_rows.py`) merges first, rebase the registry edits.
4. Code and tests, implementation review and independent review, sizing pilot, study, docs, PR.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Refit the pairs by default at 5.5 times the outcome regressions and 180 mechanism fits? | Yes, as in X332. Without it the interval covers .86 to .88 with no effect. `False` is there for a costly learner |
| 2. The label | (a), the coordinator's choice, open to the owner until the merge (section 2b) |
| 3. One study or an extension of X332's? | One of its own: another engine, other laws and another harness. X332's is running and its declaration is closed |
