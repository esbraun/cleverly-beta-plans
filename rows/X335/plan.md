# X335 plan: add the covariance between folds to the learned regimen's variance

Rev 1, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b` (main). `X332:` marks a path on X332's branch `claude/project-thread-pzqu72` at `8fead5c7`, which this row needs on main first. `learned` is `src/cleverly/longitudinal/learned.py`, `sequential` is `src/cleverly/longitudinal/sequential.py`, `estimator` is `src/cleverly/longitudinal/estimator.py`.

**In short.** `LTMLE(regimens=LearnedRegimen())` learns a sequence of treatment rules without each fold and scores it on that fold. Its standard error treats the folds as independent. They are not, because each fold's rows help choose the rules that the other folds score. Where effects are zero or small, the variance is about .6 of what it should be, and a `supported` 95% interval covers .86 to .88.
[X332](../X332/plan.md) repaired the same defect for a point treatment: learn the rule once more without each pair of folds, see how much each fold's result moves, and add the product. That repair carries over to any number of nodes, and its identity is exact there too. It gives coverage of .947 with no effect at two nodes and .948 at three. The interval gets 30% to 32% longer where there is no effect, and 4% to 6% longer on the laws of the committed studies.
A learner with one coefficient per arm still misses a little (.915 to .933). The label is section 2b: `experimental` at every fit, the coordinator's choice for now.

## 0. What was checked, and sources

Every number is from [evidence/](evidence): `regimen_copy.py` and `run_copy.py` (two nodes), `three_node.py`, `package_prototype.py` (the package's own regressions, any learner) and `enumerate_identity.py`. Table: [summary.csv](evidence/summary.csv). The copies are the committed studies' laws, learners and folds in numpy. With a tight solver they give the package's estimate to 1e-9 at two nodes and to 1e-5 at three, and its SE up to the factor n against n - 1. The added term agrees with the package prototype up to the solver's tolerance. Unless stated: n = 2,000, 10 folds, the study's declared learners (logistic regression in each arm stratum at the last node, a cubic at node 1), estimated and correct treatment and censoring models. "Needed" is the mean squared error over the mean reported variance, less 1. "Added" is the mean of C over the same, before the clip.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The defect is variance, not bias.** No effect: needed .64, bias .03 of an SD, coverage today .878 (7,680 draws). With the true variance it would cover .95 | cell `null_v10` |
| 2 | **It appears with small effects, and with no effect at one node only.** Today: .879 (blips of .15 times a covariate), .875 (.05 everywhere), .890 (.2 everywhere), .913 (effect at node 1 only), .916 (effect at node 2 only) | `weak`, `const05`, `const2`, `only1`, `only2` |
| 3 | **The added term matches what is missing.** Needed and added: .64 and .69 (no effect), .61 and .66 (.15), .64 and .68 (.05), .45 and .57 (.2), .31 and .34 (node 1 only), .29 and .33 (node 2 only) | the same |
| 4 | **Coverage after**: .947, .947, .946, .953, .950, .950, in that order | the same |
| 5 | It holds at 5 folds (.891 to .949), 20 folds (.858 to .947, 704 draws), 500 rows (.905 to .962) and 8,000 rows (.880 to .944) | `null_v5`, `null_v20`, `null_n500`, `null_n8000` |
| 6 | **Three nodes**, n = 3,200: no effect .877 to .948, effects of .05 .862 to .943 | `null3`, `const05_3` |
| 7 | **Where rules settle it costs little.** The two-node study's law: .942 to .951, 5.6% longer. The three-node study's law: .953 to .960, 3.5% longer. At 500 rows and 5 folds the two-node law gets 20% longer (.938 to .966) | `study`, `study3`, `study_n500` |
| 8 | **It does not fully repair a rule with one or two coefficients.** Intercept-only learners at both nodes, so each rule treats everyone or no one: .888 to .915 with no effect, .901 to .921 at .05. At .1: .912 to .927, and .923 to .933 at 5 folds. One binary covariate at both nodes: .879 to .930 (no effect), .881 to .936 (.05), .882 to .930 (.1). An intercept at node 1 alone: .894 to .937 | `*_mean`, `*_binary`, `null_mean1` |
| 9 | Learners that pick a model by BIC: with no effect .885 to .949 and at .2 .910 to .956; at 5 folds .914 to .965 and .918 to .960. Unlike a point rule, this learner is repaired | `*_bic` |
| 10 | Boosted trees and forests, no effect, 1,000 rows, 5 folds: boosting .899 to .957 (207 draws), forest .83 to .93 (108 draws). Size only, a few hundred draws | `package_prototype.py` |
| 11 | **Which pair fit to use does not matter.** The recursion refitted without both folds, the same with the mechanism refitted too, and the recursion on the fold's own training rows give coverage within .003 of each other in every cell | columns `exact`, `exactg`, `kept` |
| 12 | The sum of squares T^2 in place of the products covers .97 to .998: too long, as in X332 | `exact_sq` |

**Sources.** The target, the stacked weights and the interval's conditions are cited as `docs/technical-reference/longitudinal-tmle.md:2184-2215` cites them (van der Laan and Luedtke 2015, Theorem 6 and Corollary 3). No paper was read for this plan. The added term is the package's own step. Its proof is in section 2.

**Severity: S1.** The interval misses and reads `supported`.

## 1. Scope

**What ships**

1. For every `LearnedRegimen` fit with at least 3 folds: the rules, and the outcome recursion under them, fitted once more without each pair of folds, and the added variance of section 2. It enters the SE, the interval, the p-value and everything derived from them.
2. `LearnedRegimen(fold_covariance=True)`, keyword-only, the default. `False` skips those fits, returns today's variance and reads `experimental`.
3. The summary note of X332 with both parts of the SE.
4. The label of section 2b.

**Cost.** V(V - 1)/2 more Q-learnings and recursions. At K nodes one is 2^(K+1) - 2 rule regressions and K recursion regressions. With 10 folds that is 360 more beside today's 80 at two nodes, and 765 beside 170 at three. The study's fit takes .6 s today and about 1.7 s after (one core). The pairs use `n_jobs`. The treatment and censoring models are not refitted.

| fit | after |
| --- | --- |
| two, three or more nodes; censored or uncensored; binary outcome, or continuous with `q_bounds=`; known or estimated mechanism; `node_bounds=`, `ratio_trim=`, a stopping rule, `step_bound=`, `iterate=` | corrected |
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

**The shipped term.** P is not known, so T is not centred, and the mechanism stays that of the fold:

    T_vu = P_v[ D(d_v; Q_v, g_v) - D(d_uv; Q_uv, g_v) ],   C = sum_{u != v} w_v w_u T_vu T_uv,   variance = today's + max(0, C),

with untargeted regressions in both parts. d_uv and Q_uv are fitted without u and v.

- **Why Q_uv, where X332 keeps Q_v.** X332 has one outcome model for every rule, and keeping it leaves known regimes beside the learned one a term of 0. Here each rule sequence has regressions of its own: Q_2 averages over the followers of d_uv, and Q_1 regresses Q_2 at d_uv. So D(d_uv; ...) needs a recursion under d_uv in any case. Fitted without both folds it is the exact form, and one recursion serves (u, v) and (v, u). Fitted on fold v's own rows it needs two and is not exact. No known regime can stand beside a learned regimen, so X332's reason does not arise. The two agree in every pilot (finding 11).
- **Why the mechanism stays.** It does not depend on the rule. Replacing g_uv by g_v moves F_v^u by a mean-zero average of terms of size |g_v - g_uv|, so the effect on E[T_uv T_vu] is o(1/n) as soon as g converges, whatever the rules do. Refitting it changes nothing measurable (`exactg`). With a known mechanism nothing is set aside.
- **Why not centred.** The part left in is m_vu = P[D(d_v; Q_v, g_v) - D(d_uv; Q_uv, g_v)], close to Psi(d_v) - Psi(d_uv). Given the rows outside u and v, m_vu reads only fold u and m_uv only fold v, and at equal fold sizes both have one law, so E[m_vu m_uv] is a mean of squares and not negative. The term is therefore a little too large at effects of the size of a fold's SE (finding 3: .57 added where .45 is needed at .2), which is the safe side. Centring with estimated effects runs low (X332, section 2).
- **Containment.** The variance is never below today's, and the reported interval is symmetric on the logit scale (on the identity scale for a continuous outcome), so it contains today's. Where today's interval covers in the limit, so does the new one.
- **Where C goes to 0.** Under the study's margin condition at every node, the centred part of n T_vu T_uv goes to 0. The rest does if the value of the fold rules settles faster than n^-1/2. Otherwise the interval stays longer than it needs to be. So the text claims containment and no more.
- **At a law where rules do not settle** the mean of C is right and C stays random. That is why coverage is .94 and not .95, and lower where a rule has one coefficient, because all rows of a fold then switch together.

**What is not in the term.** The shared fluctuation, and the drift P D(d_v; Q_v, g_v) - Psi(d_v), which is 0 with a known mechanism (sequential double robustness) and otherwise the remainder that Theorem 6 sets aside. The mechanism's own first-order term (Corollary 3) is omitted today as well, which is conservative with a correct maximum-likelihood mechanism.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index.

## 2a. Early challenge

**1. Can it work at all?** Yes. Coverage with no effect must rise by .072. An SE that knows the true mean squared error covers .950. The estimate covers .947.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 in the study, 20 in the pilot, 3 and unequal folds by unit test. 2 has no term |
| nodes | 2 and 3 in the study, 4 by unit test against a longhand |
| repeats, weights, clusters, replicate weights, bootstrap, refits, contrasts, bands | refused today for a learned regimen; one test that each still refuses |
| the mechanism of a pair | **`Mechanism.cumulative` looks a plan up by its label (`sequential`, `_cumulative_with_unbounded`), and a pair's plan has the fit's label. It would return the probabilities of the wrong rules without an error** (C .00156 against .00123 on one sample). The term reads `treatment_observed` and `censoring_observed` at the observed arms, which a follower of the pair's rules took. Test with a mutation |
| `ratio_trim=` | the trim is per plan too. The pair's ratios are capped at the fit's threshold, which is held as the mechanism is. Unit test |
| `g_bounds` | the fit's cumulative bounds, applied to the pair's product |
| `node_bounds=` | the same bounds go to the pair's Q-learning and recursion |
| a boundary node supplement (`ParameterEstimate.node`) | the term is added to the variance that holds the supplement. Unit test |
| continuous outcome | T is on the unit scale and is multiplied by the outcome's range once. Unit test |
| a pair that cannot be fitted | an arm prefix without followers in the pair's complement, a stratum with one outcome class, or any `ValueError` of a subset, fit or prediction (`DataError` and `CapabilityError` are both one). The whole result then falls back. Any other exception propagates |
| unconverged pair fits | the learner's own warnings, once per kind |
| random learners | one fit per pair, so (u, v) and (v, u) read one rule. The learners keep the split's seed, as the fold fits do |
| stored copies | the record is on the estimate. Pickle test. The pair rules are not stored: no replay or retarget of a learned regimen exists |
| the summary, `score_check`, `estimate_covariance` for one estimate | X332's readers; one test each on a regimen |

**3. Which input would break the rule?**

| input | needed, added | today | after |
| --- | --- | --- | --- |
| no effect, 20 folds | .78, .84 | .858 | .947 |
| no effect, 500 rows, 5 folds | .41, .53 | .905 | .962 |
| the study's law, 500 rows, 5 folds: strata of about 60 rows | .13, .38 | .938 | .966, SE ratio 1.13 |
| **intercept-only learners, no effect; .05; .1; .2** | .55, .66 (no effect) | .888; .901; .912; .946 | **.915; .921; .927; .958** |
| **BIC picks an intercept or the full model, no effect and .2** | .52, .56; .40, .48 | .885; .910 | **.949; .956** |
| boosting; forest (1,000 rows, 5 folds) | .46, .40; .60, .56 | .899; .833 | .957; .926 (207 and 108 draws) |
| three nodes, no effect: strata of about 300 rows | .63, .72 | .877 | .948 |

**4. What ends the row?**

- If a coverage gate of U1 to U7 (section 5) fails, the term does not ship. The fallback is today's interval, `experimental` at every fit, whatever 2b says.
- If X332's study fails its own gates at unsettled laws and its term does not ship, this row stops and plans again: the two share the term. If X332 fails only in a composition (weights, clusters, `contrast()`, a rule learner), nothing here changes, because none of these reaches a learned regimen. If X332 changes the formula (another clip, or squares), section 2 and the pilots are redone with it before any code.

## 2b. The label

X332's owner decision of 2026-12-25 is `experimental` at every fit of a point learned rule. Its reason has two parts: some common learners still miss at small effects, and the user cannot see that effects are small. The nuisance standard forbids a label that reads the learner, and a label that reads the sample would pick the fits that miss.

**The second part holds here unchanged. The first holds in a weaker form.** The common learner that fails for a point rule, a main-terms model, does not fail here: the regressions are fitted in each arm stratum, so every model has treatment-by-covariate terms. What still misses is a learner with one coefficient per arm (.915 to .933) and one with two coefficients per arm (.93). Both are rare choices for an individual rule, but the fit cannot tell the user which side they are on.

| option | what changes |
| --- | --- |
| **(a) `experimental` at every fit** (recommended) | rows `G47` and `G47.three_node` leave the registry (`_ltmle.py:440-600`), and their three studies are exempt with the reason, as X332 did with `P11`. The repair ships all the same. One rule for every value of a learned rule |
| (b) the two rows stay `supported` with the term | the numbers above go into the limits and the user guide. A learned regimen would read better than the simpler point rule, whose interval covers the same with the same models |

The recommendation is (a): a user who meets `supported` on the harder problem and `experimental` on the easier one is misled about both. **State of the decision:** the coordinator chose (a) on 2026-12-28, following the owner's answers for the optimal rule and the point learned rule. The owner has not decided it himself, and it can change until the code merges.

These read `experimental` in any case, with the qualifier `no_fold_covariance`: 2 folds, `fold_covariance=False`, and a result with a pair that cannot be fitted.

## 3. Code

1. **`pair_fold_transfer`** (new, in `learned`). Input: the panel, the learned plan, the mechanism, `LearnedRules`, the untargeted stitched steps, the learners, scaler, bounds, node bounds, trim and `n_jobs`. For each u < v, one job: `_learn_in_fold` (`learned`, from line 722) with `train` = rows outside u and v and `fold=None`; `plan.with_assignment(codes)`; `untargeted_recursion(..., fit_rows=train)` (`sequential:5868`); the curve of section 2 at the rows of u and v. It returns those rows' curves, so memory holds one n-vector per worker and an (n, V) array of moves. Phase name `fold_pairs`, and `not_kept("learned rule's inner cross-fit")`, as the fold fits use.
   The curve is one function that also computes the fold's own part from the untargeted `steps[].initial`. A test pins it to the package: with the targeted predictions it equals `influence_curve_scaled + psi_scaled`.
2. **The mechanism at the observed arms**: a method on `Mechanism` that forms the cumulative product from `treatment_observed` and `censoring_observed`, bounded as `_cumulative_with_unbounded` does and capped under a trim. Its docstring says why the label lookup must not be used. On the fit's own followers it equals `cumulative`.
3. **`fold_transfer`** (`X332:src/cleverly/inference/fold_covariance.py`) splits in two: the part that turns arm blocks and codes into moves, and `transfer_from_moves(moves, weights, assignment, rows=None)`, which the regimen calls. No second record class.
4. **`RegimenFit.folds: FoldTransfer | None`** (`sequential:1186`), on the unit scale, set by `fit_learned_regimen` (`learned:962`). The level's `make_estimate` call (`estimator:6176`) passes `folds=fit.folds.scaled(scaler.range)`; `X332:influence.py` (`make_estimate(folds=)`) does the rest. The contrast call beside it needs nothing, because a learned regimen has no contrast.
5. **Declaration.** `LearnedRegimen.fold_covariance`, validated as X332 validates its own, in the plan's fingerprint and the config's repr.
6. **Failures.** X332's `PairFitError` and `pair_errors` move to a module both paths import. The warning names the folds and the message.
7. **Label.** `_declines_fold_covariance` and `resolved_fold_covariance` (`X332:_support.py:5869-5910`) read the point estimator. The longitudinal classification (`estimator:8497`) gets the same qualifier from the declaration, and again after the fit when a pair failed. Under (a), `LEARNED_RULE_REASON` is the reason of family `learned` as well.
8. **Counts and memory.** `learned_nodes` in `_memory_guard.py:2499` gets the (n, V) moves and one recursion per worker. `planned_fits` refuses a learned regimen today and still does. The run-time page gives the count.
9. **Readers.** `result.refit()`-style readings refuse. `estimator:11348` reads the curve's SE for a frequency refit that a learned regimen refuses; it takes `curve_std_error` so that no path mixes the two. `_summary.py` prints X332's `fold_covariance` note for longitudinal fits. `learned_regimen.describe()` does not change.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| the identity | the enumeration of `enumerate_identity.py` with the package's curve function: 1e-12 | leave out one fold in place of two; take the regressions of node 2 from the fold's fit |
| the term | the shipped C against a scikit-learn-only longhand (`tests/studies/_learned_regimen_k.py` learns the rules) at 2, 3 and 4 nodes, censored, with unequal folds, 3 folds | T * T; V^-2 at unequal folds; no clip |
| the mechanism of a pair | C on a law whose pair rules differ from the fold rules, against the longhand | `mechanism.cumulative(data, pair_plan)`, the label lookup |
| the pair's rules and regressions | equal to a direct fit on the complement; a changed outcome in fold u or v moves neither | train on the rows outside v only |
| nodes | an effect at node 1 only, and at node 2 only: each node's part of T by hand | drop one node's residual from the curve |
| zero where it should be | known rules in place of learned ones (the stub of `test_longitudinal_learned_regimen.py`) and constant regressions: C = 0 | T without its second part |
| scale | a continuous outcome with range 10: C times 100 | leave T on the unit scale |
| options | `node_bounds=`, `ratio_trim=`, a known mechanism, an uncensored panel, a boundary supplement: C against the longhand, or variance = part + C | ignore the bound or the cap |
| contains today's | `fold_covariance=False` gives today's numbers bit for bit; the default's interval contains it | subtract C |
| fallback | a panel where one pair's complement lacks a prefix, and one whose stratum has one class: estimate unchanged, today's SE, warning, qualifier. A `RuntimeError` in a learner propagates | let the error through; drop only that pair |
| workers, seeds | equal with 1 and 2 workers; one fit per pair with a random learner | a new seed for (v, u) |
| nothing else moves | static, dynamic and stochastic `LTMLE` fits, and the learned fit's estimate, curve and scores | |
| readers | `score_check` gives the same verdict and numbers with and without the term; the summary note; pickle; `estimate_covariance` | read the full SE |
| labels | each row of 1 and 2b | |

Tests that pin a learned regimen's SE or interval take the new value and pin the curve's part to the old one. No threshold is loosened.

## 5. Study: `learned-regimen-fold-covariance`, new, gated

Truth: the value of the fit's own fold rules, by the quadratures of `_learned_regimen_law.py` and `_learned_regimen_k3_law.py`. The harness reads each row's rules by refit, as those studies do. Package intervals, estimated and correct mechanism unless stated, the studies' declared learners.

| cell | law, n, folds | gate |
| --- | --- | --- |
| P1 | the two-node study's law, 2,000, 10 | coverage (99% Clopper-Pearson) inside .92 to .98, SE ratio inside .93 to 1.07 |
| P2 | the three-node study's law, 3,200, 10 | the same |
| U1 | two nodes, no effect, 2,000, 10 | lower end of coverage at or above .92, SE ratio |
| U2 | blips .15 L2 and .15 W1 | the same |
| U3 | constant .05 at both nodes | the same |
| U4, U5 | the study's effect at node 1 only; at node 2 only | the same |
| U6 | three nodes, no effect, 3,200, 10 | the same |
| U7 | no effect, 5 folds | the same |
| U8 | no effect, 500 rows, 5 folds | lower end at or above .92. The SE ratio is reported: the pilot reads 1.06 |
| O1, O2, O3 | no effect: a continuous outcome with `q_bounds=`; a known mechanism; no censoring | lower end at or above .92, SE ratio |
| S1, S2, S3 | intercept-only learners, constant .05 at 10 and 5 folds; one binary covariate, no effect at 10 | reported |
| S4, S5 | BIC between the intercept and the full model, no effect and constant .2 | reported |
| S6 | boosting, no effect, 1,000 rows, 5 folds | reported |
| N1 | U1's draws without the term | control: upper end below .92 |
| N2 | U1's draws with T * T | control: SE ratio above 1.07 |

- **Primary:** its own seeds, U1's cell, 2,000 draws: coverage floor .90, bias inside .25 SD, SE sanity band.
- **Replications, provisional:** 8,000 in every gated cell, 16,000 in P2. S1 to S5: 4,000. S6: 1,000.
- **Chance to pass.** The weakest reading in the pilots is .946 at two nodes (constant .05, 7,744 draws, error .0026) and .943 at three (constant .05, 1,904 draws, error .005). At 8,000 draws both pass the .92 floor with a chance above .99, that error averaged in. Before the declaration a sizing pilot of the shipped code (4,000 draws a gated cell) averages its own error in and sizes every cell, so that the misses of all gated readings sum to at most .10. A cell whose pilot reads below .927 is diagnosed first; its floor stays. The likeliest to need more draws is P2's SE ratio, 1.042 in 4,800 draws (error .010) against a ceiling of 1.07. The cause is the clip: C averages .026 of the variance there and max(0, C) .075. If 16,000 draws do not give P2 its share, the declaration uses the conservative reading of [studies](../../guide/studies.md) for its ceiling, with this diagnosis. The coverage ceiling of .98 stays.
- **Red-cell reading, declared before the run.** A leg is red when its interval does not meet the gate.

  | red cell | what happens |
  | --- | --- |
  | U1 to U7 or the primary, coverage | the term does not ship; the fallback of 2a.4 |
  | P1 or P2, coverage; any gated SE ratio wholly outside its band; the primary's bias leg | the row waits for a diagnosis |
  | a gated SE-ratio interval that straddles an edge | inconclusive, and the term waits. No draws are added to a finished run |
  | U8, coverage | the term ships; the docs say that it fails at 500 rows |
  | O1, O2, O3, coverage | the term ships; the docs name that option with its number until it is diagnosed, with an owner |
  | N1, N2 | the study cannot see the term: void, redesign |

- **Budget:** about 1.7 s a fit at two nodes and 10 folds, about 5 s at three, .5 s at 5 folds, plus the harness. About 90 CPU-hours for the study and 32 for the sizing pilot. Python only, on cloud runners (`guide/studies.md`, placement).
- **Comparator:** none computes this variance. That blocks nothing.

**Studies that stand.** `learned-regimen-ltmle`, `learned-regimen-ltmle-three-node` and its adaptive companion. Their SEs grow by about 4% to 6%. Read with an SE that much longer, the calibration positives go from .979, 1.000 and .966 to about 1.03, 1.04 and 1.00, inside the band, and the shrunken-SE controls from .78, .80 and .77 to about .83, still outside it. The implementation refits a sample of their committed draws, as `X332:tests/diagnostics/x332_fold_covariance` does, and gives each a row in `tests/canonical/recorded-before.md`. A forecast that turns a gated verdict is raised with the owner before the PR.

## 6. Plots and assessment

No new estimator, engine, target, estimand or result class. One option on `LearnedRegimen`, one field on `RegimenFit`. X332's record, qualifier, note and warning are reused. The sweep kinds `learned_regimen` and `learned_regimen_three_node` exist (`_capability_sweep_support.py:4186`).

| reader | after |
| --- | --- |
| estimate and forest plots | supported: they draw `ci`; one test |
| influence plot | supported, with X332's sentence for a variance that is not the curve's |
| weights, positivity, balance and nuisance checks | unchanged: they read the mechanism and the curve |
| `score_equations` | unchanged: reads the curve's SE |
| `refute`, the truncation curve, `refit()`, `benchmark` | refused today (F27, X11 (b2)) and still |
| `CoverageStudy` | supported: reads `ci`; a fit takes about 3 times as long |
| bands, contrasts | none exist for a learned regimen |

## 7. Docs

- `longitudinal-tmle.md`, "Learned regimens": the variance row, the term, the identity with its proof at K nodes, what is not in it, the table of requests with the new label, and the cost.
- `inference.md`: the `fold_covariance` rule also covers a learned regimen. `cv-tmle.md`: its pair fits.
- User guide `longitudinal-plans.md`: the paragraph that says no study measures an indifferent rule gets the numbers, how to skip the fits, and the label. `longitudinal.md`, `capabilities.md`, `run-time-and-memory.md`, `reading-output.md`.
- `scope-and-refusals.md`, `evidence.md`, `index.md`, the grid, the three method-evidence pages (their recorded-before notes and limits), and the new page.
- `two-decision-rules.ipynb` runs again: its interval, its `supported` sentences (cells 0, 20 to 22, 29, 30) and its account of the study change.
- Roadmap: F27's text names the new measurement. X335 has no roadmap section to delete.
- `docs/api` follows from the docstrings of `LearnedRegimen` and `RegimenFit`.

## 8. Order and dependencies

1. This plan's review, then the independent challenge.
2. The label is (a) unless the owner changes it before the merge. Only the registry edits and the label's text depend on it, so they go in a commit of their own.
3. X332 on main. Its record, readers, warning and label code are used here, so no library code starts before. If X330 (`_support_rows.py`) merges first, rebase the registry edits.
4. Code and tests, implementation review and independent review, sizing pilot, study, docs, PR.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Refit the pairs by default at 5.5 times the outcome regressions? | Yes, as in X332. Without it the interval covers .86 to .88 with no effect. `False` is there for a costly learner |
| 2. The label | (a), the coordinator's choice, open to the owner until the merge (section 2b) |
| 3. One study or an extension of X332's? | One of its own: another engine, other laws and another harness. X332's is running and its declaration is closed |
