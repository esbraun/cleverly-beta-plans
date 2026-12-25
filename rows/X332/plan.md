# X332 plan: add the covariance between folds to the learned rule's variance

Rev 6, 2026-12-25

Code is cited at cleverly-tmle `102bf605` (main, with X329). `nuisance` is `src/cleverly/estimators/_nuisance.py`, `influence` is `src/cleverly/inference/influence.py`, `learned` is `src/cleverly/interventions/learned.py`.

**In short.** The learned rule's value is the average, over validation folds, of the value of the rule learned on the other folds. Its standard error treats the folds as independent. They are not: fold u's rows help choose the rule that is scored on fold v, and the reverse. When effects are clear this does not matter. When they are small or zero, the rule depends on which rows it saw, and the reported variance is about a third too small: a `supported` 95% interval covers .89, and .84 for a contrast.
The missing covariance can be estimated without knowing the learner or the law: fit the rule once more without each pair of folds, and see how much each fold's result moves. Adding it (never subtracting) gives coverage of about .94, and .93 to .94 for contrasts, for an outcome model with treatment-by-covariate terms. It leaves the interval 2% longer where rules are settled (7% to 8% with 20 covariates). It helps less where the rule has few coefficients: a main-terms model covers .88 to .94 for the value and .85 to .92 for the contrast with treating no one.
So a repair is possible, which the scope file prefers to a label. The point estimate stays.
**The label is section 2b, alone.** The owner is asked for it on its own, because his answer in [X331](../X331/plan.md) covers the optimal rule's value only.

## 0. What was checked, and sources

Every number is for the shipped form of the term (method `two folds out`) unless it says "cheap". Tables: [summary.csv](evidence/summary.csv) and [optimal_value.csv](evidence/optimal_value.csv), from the scripts beside them. They are numpy copies of the fold-evaluated fit with a known mechanism, built on X331's copy, which equals the package. The copy's interval is on the identity scale; X331's check found that the scale moves coverage by at most .002. Correct logistic model with treatment-by-covariate terms, 2 covariates, 10 folds and n = 2,000 unless stated. `added` is the mean before the clip; the clip adds .01 to .04 of the variance for the logistic models with interactions, and .10 to .16 for boosting, forest and lasso (`added_clipped`). The rows from `two_fold_pilot.py` (`a`, `e1` to `e8`) refit the outcome model too, and agree with the shipped form. "None" and "all" are the contrasts with treating no one and everyone.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The defect is real, and it is variance.** With no effect the mean squared error is 1.53 times the reported variance. The bias against the learned rules' own value is about zero | `need`, `s_B1`, 40,560 draws |
| 2 | **The added term matches what is missing at these laws.** Needed against added, for the value: .53 and .53 (no effect), .44 and .47 (blip .15 W1), .48 and .50 (constant .05), -.02 and .02 (the study's law). For the contrast with none at constant .05: .41 and .41 | `s_B1`, `s_B2`, `s_B3`, `s_P1` |
| 3 | **Coverage, value / none / all.** No effect: .885, .845, .849 become .937, .933, .936. Blip .15 W1: .898, .863, .863 become .942, .940, .938. Constant .05: .892, .870, .837 become .939, .932, .942. The study's law: .955, .943, .949 become .958, .948, .953 | the same: 40,560, 42,088, 64,448 and 6,640 draws |
| 4 | It holds at 5 folds with no effect (.942, .944, .941), at n = 500 (.936, .932, .935) and on the study's law with 20 covariates (.953, .958, .944). The cheap version of finding 6 also holds at 20 folds (.931, .937, .931), at n = 8,000 with blip .05 W1 (.942, .933, .944) and with no effect and 20 covariates (.947, .946, .948) | `e5`, `s_B5`, `s_P2`; `f8`, `g7`, `f6` |
| 5 | It holds for a blip rule learner (row `T39.blip`), .878 to .935 with no effect, and for boosting, .915 to .954 at n = 1,000 with 5 folds | `b1`, 1,489 draws; `h1`, 563 draws |
| 6 | **The two-fold fits are needed.** The cheap version, the same term read off the ten fold fits by linear extrapolation (method `linear`), is as good for logistic regression, but 4 to 5 times too large for boosting (interval 1.5 times too long) | `h1`, `h2`, method `linear` |
| 7 | **It does not fully repair a learner that selects a model.** BIC, constant effect .2, 10 folds: .869, .892, .810 become .890, .894, .886. For the value and the contrast with none the added term is right on average or too large, and for the contrast with all it is too small (.41 needed, .25 added; .23 and .11 at 5 folds). Its median is near 0 (.0001 of the variance, read from the draws and not in the table): it is near 0 in most samples and huge in a few | `e3`, 824 draws; `e8` at 5 folds .924, .967, .910. The shipped form over 3,313 draws: .898, .911, .898 ([check](independent-plan-review-check.md)) |
| 8 | A contrast with SE 0 is right as it is. Where the rule copies the comparator in every fold, the true contrast of the *learned* rules is exactly 0 in 93% to 100% of such samples, and at most .0002 otherwise (read from the draws, not in the table) | `se0`, `exact` |
| 9 | **It helps the optimal value as well.** With X331's allowance and this term, the optimal value covers .947, .950 and .948 on the three laws of finding 3 with small or no effect, where the allowance alone gives .906, .910 and .907 | `optimal_value.csv` |
| 10 | **It does not fully repair a rule with few coefficients.** Main-terms model `y ~ a + w1 + w2`, correct for constant effects, value / none / all. No effect: .869, .856, .855 become .881, .886, .885. Constant .05: .873, .827, .894 become .888, .855, .920. Constant .1: .898, .852, .938 become .914, .867, .961. At 5 folds and constant .1, .923, .892, .957 become .929, .894, .967. All rows of a fold switch together, so when most folds do not treat the products T_uv T_vu are 0, and those samples miss. Real fits agree with today's column (8,571) and read `supported` | [check](independent-plan-review-check.md), finding 1; 3,000 to 18,000 draws a cell |

**Sources.** The defect is in the library's own text: `T39`'s limits name "the covariance between folds, because each fold's rule is fitted on the other folds' validation rows", and F27 (`docs/roadmap.md:2552`) owns the red cells of `learned-rule-cvtmle-boundary` (.8938 and .8948). The conditions C1 to C6 are cited as `docs/technical-reference/point-treatment-tmle.md:1970-1990` cites them (van der Laan and Luedtke 2015, Theorem 6). No paper was read for this plan and none is cited for the added term, which is the package's own step. Its derivation is in section 2.

**Severity: S2.** `supported` intervals miss where effects are small, and nothing tells the user.

## 1. Scope

**What ships**

1. For every cross-fitted learned-rule fit with at least 3 folds, the rule refitted without each pair of folds, and the added variance of section 2.
2. It enters the SE, interval, p-value, simultaneous band and omitted-variable limits of `ey_learned_rule`, `ate_learned_rule`, `ey_optimal_rule` and `ate_optimal_rule`.
3. `LearnedRule(fold_covariance=True)`, the default. `False` skips the refits, returns today's variance and reads `experimental`.
4. The output prints the two parts of the SE, and a note where the rule copied the comparator in every fold: "The learned rule gave the same treatment as the comparator on every row of this fit, so their difference is 0 in this fit."
5. The labels of section 2b.

**Cost.** V(V - 1)/2 more fits of the outcome model, or of the rule learner with its inner fits: 45 beside today's 10, or 10 beside 5. `DRTMLE` pays the same by default (`nuisance:4395`, "Cost is K(K-1)/2 extra fits", under `reduced_crossfit="foldwise"`, its default at `drtmle.py:582`). The refits use `n_jobs`. A cheaper version was tried and rejected on merits (finding 6).

| fit | after |
| --- | --- |
| fold-evaluated: plug-in, blip, weighted classification, EP; pooled or fold targeting; weights, strata, known regimes, natural course, intermediate levels, clusters, 3 or more arms | corrected |
| stacked report (`cv_evaluation=False`) | corrected, with the fold weights of section 2 |
| mean over splits | corrected by a measured rule, not by the identity: the mean of the splits' terms (section 2) |
| 2 folds | not possible: a fit without both folds has no rows. Today's interval, `experimental` |
| in sample | not possible: there are no folds. Today's interval; label in 2b |
| a frozen rule (`freeze_learned_rule`) replayed on the fit's own data and folds | corrected like its fit: the rules were learned on these rows, so the frozen object carries the pair rules and the folds they belong to |
| a default freeze replayed on other folds (another seed or fold count) or in sample. A freeze with `fold_rules=True` keeps today's refusal there | today's interval, `experimental`: a fold mean of the replay is not the error of one rule, so T has no meaning there. The fix that a warning names is to replay with the fit's seed and folds |
| a frozen rule replayed on a changed outcome or treatment, or on a subset (`frozen_rules_in_place` and `_in_place_replay`, in `refute`) | no term: the rules did not read the new values, or the question holds the rules fixed |
| `benchmark` and `simulated_confounding` (`frozen_rules_in_place`), and `benchmark` of an optimal value and the `drift` check of `learner_assessment`, which learn the rule again | no term: only the point is read. The two that learn again pass `fold_covariance=False`. The `swaps` check compares SEs and keeps the term |
| `ey_known_regime`, `ey_natural_course` | unchanged bit for bit |

**Answers to the scope file.** (1) No label reads U. (2) Yes, a variance that holds the missing part is possible. (3) The contrast with SE 0 is right for the learned rule (finding 8), unlike for the optimal rule. It keeps today's interval, [0, 0] for `ate_learned_rule`, and gets the note. In a sample where a rule and its comparator differ only on unseen covariates the truth is not exactly 0, by at most .0002 in the pilots.

**Not claimed.** That the interval is valid at an exceptional law. There the added term does not settle to a constant as n grows, so no limit theorem is at hand, and F27 keeps that request. The text says what was measured.

**Left out.** Learned regimens of `LTMLE` (`G47`) learn fold rules the same way and are `supported`. They were not checked: [X335](../X335/scope.md). The online one-step estimator, which has theory at exceptional laws, is X11 (f2b): another estimator with another target.

**Relation to X331.** Neither reuses the other's estimate. X331 adds a bound on a bias, at one end, and only for the optimal value. This row adds variance, at both ends, for both. Finding 9 shows that the optimal value needs both.

## 2. Theory

Notation: folds v = 1..V of sizes n_v; d_v the rule learned without fold v; D_v(d) the uncentred curve H_d (Y - Q_v) + Q_v(d, W); P_v the mean over fold v's rows.

**The identity.** The error is V^-1 sum_v F_v with F_v = (P_v - P) D_v(d_v), up to the shared fluctuation and a drift. Given everything outside fold v, F_v has mean 0 for any mechanism and outcome model fitted outside fold v, truncated or not. A known mechanism is needed only for E D_v(d_v) = E Y(d_v). Otherwise the difference is the drift that C4 sets aside, and C does not cover it. The reported variance estimates V^-2 sum_v Var F_v. What it leaves out is V^-2 sum_{u != v} E[F_u F_v].

Let d_uv be the rule learned without folds u and v, F_v^u the error of fold v with the fit without u and v in place of the fit without v, and T_vu = F_v - F_v^u. Then **E[F_u F_v] = E[T_uv T_vu]**, in any sample size, at any law and for any learner:

- Here F_v^u takes every fitted part, the rule, the outcome model and an estimated mechanism, from the fit without u and v.
- E[F_v^u F_u] = 0, because F_v^u does not read fold u, and F_u has mean zero given all rows outside u.
- E[F_v F_u^v] = 0 for the same reason, with u and v exchanged, and E[F_v^u F_u^v] = 0.

This needs independent rows (or clusters, with whole clusters in a fold), folds drawn without reading the data, and learner randomness that does not depend on the data. No limit rule is used.

**The estimate.** P is not known, so the shipped term is not centred:

    T_vu = P_v[ D_v(d_v) - D_v(d_uv) ],     C = V^-2 sum_{u != v} T_vu T_uv,     variance = today's + max(0, C).

**Q_v is kept in both parts, so the shipped term is not the exact form.** The identity is exact when F_v^u takes the outcome model of the pair as well: by enumeration of a law with 3 folds of 2 rows, E[F_u F_v] is .051077, the exact form gives .051077 and the kept form .045475 ([plan-review.md](plan-review.md), finding 2). The difference is E[F_v^u F_u] and its like. With g held fixed, known or not, a change from Q_uv to Q_v moves a fold's error by a mean-zero average of terms of size |Q_v - Q_uv|, so the difference is o(1/n) as soon as Q_v and Q_uv converge in mean square to one limit, right or wrong. That holds also where the rule does not settle. At study sizes the two forms agree (coverage within .001 in every cell, C within .001: method `two folds out, outcome model too`).
Q_v is kept because the known regimes then have a term of exactly 0. With the exact form each of them has one of its own from the outcome model, which the library leaves out for every CV-TMLE, and a contrast would have to carry a term that its own comparator does not report.
Not centring leaves m_vu = P[b (1{d_v} - 1{d_uv})] in T_vu, with b the true effect. Given the rows outside u and v, m_vu reads only fold u and m_uv only fold v, and at equal fold sizes they have the same law. So E[m_vu m_uv] is a mean of squares and is not negative. The cross terms have no known sign. In the pilots the uncentred term is larger than the one centred with the true effect wherever they differ (.46 against .43 at blip .15 W1; .28 against .20 at constant .2). Centring with the estimated effect runs low (.38 where .56 is needed), so it is rejected. `two_fold_pilot.py` prints all three; they are not in the table.

**What is exact and what is not.** Exact: the identity, for the refitted one-step form. Approximate: the kept Q_v, the shared fluctuation, weights normalized inside a fold, and an estimated g, whose own dependence between folds is not in T. Those are of the order that C4 already sets aside.

**The size of C under small effects.** The mean of C equals the missing covariance, up to o(1/n), when the rule settles at a limit with m_vu = o(n^-1/2), and when no unit has an effect. For effects of the size of a fold's SE it is larger: 1.1, 1.9 and 6.8 times the pair covariance at .2, .5 and 1 fold SE. There the term is a measured allowance, not an estimate.

**Where C3 holds the interval is today's in the limit only under one more condition.** C3, for rules learned on (V - 1)/V and (V - 2)/V of the rows, sends the centred part of n T_vu T_uv to 0. The other part, m_vu, must be o(n^-1/2) as well. It is when the limiting rule is optimal and the regret of the fold rules falls faster than n^-1/2, which needs both few units with an effect near 0 and a learner that is fast enough. It is not when a rule settles at a boundary where the effect is not 0, as under a wrong outcome model: there n C can stay above 0 for ever and the interval stays longer than it needs to be. So the text claims containment, and no more. At `misspecified_limit` the cost is small: needed .04, added .08, coverage .944 to .954 (review, 3,470 draws).
**Containment.** The variance is never below today's. So the interval contains today's on every symmetric scale, and under MOVER for one learned value beside a known regime with means in .1 to .9 and curves that correlate at 0 or more, as they do when both read the outcomes of the rows that the two regimes treat alike. (With a correlation of -.5 an end can move inward: means .12 and .12, SEs .05 and .10.) With a rare outcome and a large SE one side can be shorter, by at most .6% of the length in 40,000 random inputs with a mean below .1. So where today's interval covers at least .95 in the limit, the new one does too, for any learner. This does not need C to be accurate.
For a difference of two learned values under MOVER (two strata, two levels) each variance is clipped on its own and the logit limits are uneven, so one side can be shorter than today's: in 21% of 30,000 random inputs, by less than 1% to 2% of the length in 99% of those and by 12% at most. The variance of the difference does not fall, and the unevenness goes to 0 with the SE, so the asymptotic statement holds there too.
**At an exceptional law** the mean of C is right and C stays random (its spread is as large as its mean with 10 folds). That is why coverage is .93 to .94 and not .95, and lower where the rule has few coefficients (finding 10). The `t` reference and the skew are those of the curve. With the true variance it would be .95 (`covers_true_sd`).

**Contrasts, strata and transforms.** T is linear in the estimate, like the influence curve. A contrast c has T^c = sum_k c_k T^k, with T = 0 for a known regime and the natural course, and C is computed from T^c. A transform multiplies T by its slope. So `ate_learned_rule` has the T of the value, up to sign.
**Mean over R splits.** C is the mean of the splits' C before the clip. Splits share rows, so the covariance between splits is not separated. Measured with 5 splits: needed .52 and .41, added .58 and .51, coverage .942 and .949 (cheap version, no effect and blip .15 W1).
**Stacked report.** The fold weight is the fold's share of the weight mass of the rows that the estimate reads (W_v/W, and the stratum's own share for a stratum), not n_v/n. The record stores T already multiplied by its fold weight, for every report, so C is the sum of the stored products and the strata marginal stays linear.
**SE 0.** Where the curve variance of a contrast is 0 up to rounding (section 3.6), the rule equals the comparator on every row, the learned contrast is 0, and C is set to 0. The result is today's interval and p-value.

**Linear remainder.** The form does not arise. No regression is fitted on an estimated index.

## 2a. Early challenge

**1. Can it work at all?** Yes. Coverage with no effect must rise by .065 for the value and .105 for the contrast with none. An SE that knows the true mean squared error gives +.063 and +.102. The estimate gives +.051 and +.088.

**2. Which routes reach the code?**

| route | state |
| --- | --- |
| folds | 5 and 10 in the study, 20 in the pilot, 3 and 4 by unit test; 2 has no term and is `experimental` |
| repeats | section 2; study cell R1; contrasts read the splits' T, unit test |
| clusters | the fold mean over the clusters' mass; study cell M4 |
| weights, strata, levels | the fold's own weighted mean; T per stratum and per level; the marginal takes the shares; cells M1 to M3 |
| fold targeting, stacked | cells M5 and M6 |
| refits (`benchmark`, `simulated_confounding`, `refute`) | those that read only the point pass `fold_covariance=False`; those that read a p-value or interval compute their own term; frozen replays as in section 1 |
| the arm leverage correction | it gives a learned-rule fit the sparse-arm label only, no multiplier (`tmle.py:5342-5378`, `_composition_labelled`), so no multiplier meets the added part. A test pins that |
| retargets | the pair rules are stored with the fold rules, so T is recomputed from the retargeted nuisances |
| stored copies | pickle test |
| `result.contrast()` on a binary outcome | MOVER with three full variances (section 3.6); study cells B1 to B4 read it |
| contrasts | side by side with known regimes and the natural course, both directions; `result.contrast`, ratios, MOVER, transforms: unit tests |
| empty cells | a pair's complement, or an inner complement of a rule learner inside it, without an arm or outcome class: checked before any learner. The fit keeps today's interval, `experimental`, with a warning that names the pair. **The fallback is for the whole result**: if one pair of one split cannot be fitted (an arm or outcome class is missing, or a `ValueError`, which `DataError` and `CapabilityError` are, is raised at any stage), no estimate of that result, in any split, stratum, contrast or stored report, gets a term, and all read `no_fold_covariance` |
| unconverged pair fits | the learner's own warnings. A `ValueError` from a pair fit is an unfittable pair (section 3.1) |
| random learners | one fit per pair, so u, v and v, u read the same rule. Rule learners take the seed of (split, u, v) with u < v. The outcome learner keeps the split's seed, as in the fold fits. The learner's own randomness is then in T, as it is in d_v |
| joint covariance matrix | today's plus the positive part (negative eigenvalues set to 0) of the matrix C_kl = sum_{u != v} T^k_vu T^l_uv of the stored T, which hold their fold weights (so V^-2 is already in it for the fold average). It is symmetric as it stands. With R splits the splits' matrices are averaged first. For one estimate, also beside known regimes, that is max(0, C). For several, a variance read from the matrix is never below the one that `contrast()` reports, unless a selected difference was dropped because the rule copied its comparator (the matrix holds 0 for it, and a contrast that adds the comparator back reports the learned value's own variance). With two learned values (strata, levels) the diagonal can exceed the reported variance and depends on the selection: `std_error` is the number to report, and the docs say so (section 7). Estimates whose terms come from different folds are refused |

**3. Which input would break the rule?**

| input (n = 2,000, 2 covariates, 10 folds unless stated) | needed, added | today: value / none / all | after |
| --- | --- | --- | --- |
| no effect | .53, .53 | .885 / .845 / .849 | .937 / .933 / .936 |
| no effect, 20 folds (cheap) | .64, .62 | .873 / .828 / .830 | .931 / .937 / .931 |
| very small effect (.05 W1), n = 8,000 (cheap) | .51, .48 | .894 / .864 / .861 | .942 / .933 / .944 |
| constant .2, contrast with all: the rule nearly copies it | .92, 1.23 | .889 | .964; the interval is about 2.3 times longer on average |
| 20 covariates, the study's law (1,383 draws) | .03, .15 | .937 / .937 / .920 | .953 / .958 / .944 |
| rare arm, g near .1, no effect (review, 1,515 draws) | .57, .51 | .863 / .824 / .858 | .925 / .923 / .938 |
| rare outcome, 3 folds, unequal folds, weights, 200 clusters (review) | [plan-review.md](plan-review.md) | .87 to .92 | .932 to .952 |
| **BIC picks among no, constant and varying effect; constant .2** | .68, 1.06 | .869 / .892 / .810 | **.890 / .894 / .886** |
| the same, 5 folds | .37, .95 | .913 / .952 / .895 | .924 / .967 / .910 |
| boosting, the study's law, n = 1,000, 4 covariates, 5 folds | .19, .38 | .918 | .942 |
| **main-terms model, 10 folds: no effect; constant .05; constant .1** ([check](independent-plan-review-check.md)) | .69, .68 (no effect) | .869 / .856 / .855; .873 / .827 / .894; .898 / .852 / .938 | **.881 / .886 / .885; .888 / .855 / .920; .914 / .867 / .961** |
| **main-terms model, 5 folds: no effect; constant .1** | | .897 / .916 / .915; .923 / .892 / .957 | **.909 / .919 / .920; .929 / .894 / .967** |
| main-terms model, 10 folds, the study's law, where it is wrong | | .903 / .845 / .929 | .916 / .865 / .949 |
| no effect for 60% of units, correct model with one hinge term | | | .920 / .933 / .913 |
| mechanism from .006 to .93, truncated at .025, no effect; a known regime alone covers .861 | | .830 / .804 / .797 | .886 / .877 / .869 |
| forest and lasso, no effect, n = 1,000 | .08 and .49, .29 and .28 | .938 and .899 | .950 and .935 (80 and 139 draws: size only) |

**4. What ends the row?** If a reported estimate of a gated cell at a law without settled rules (B1 to B4), or the primary, does not meet its coverage gate (the lower end of the interval at or above the floor), the term does not ship. The fallback is today's interval, without the term, and `experimental` at every fit, whichever option of 2b the owner picked. The learners of findings 7 and 10 do not end the row: the term helps there too, and their cells are reported. If a settled cell (P1, P2) fails its coverage gate, the row waits for a diagnosis. The pilots were seen first, so the study uses fresh draws.

## 2b. The label (the owner's decision)

**Decided by the owner on 2026-12-25: `experimental` at every learned-rule fit, in sample included** (option (a)). The repair ships. Options (b) and (c) are closed.

The owner decided on these facts, after the independent challenge had shown that rev 4's reason for `supported` was false (finding 10):

- With an outcome model that has treatment-by-covariate terms, the corrected interval covers about .93 to .94 at small effects. One case is lower: with no effect for 60% of units and one hinge term it covers .91 to .93.
- A learner whose rule has few coefficients still misses. With `y ~ a + w`, 2,000 rows, 5 or 10 folds and effects from 0 to .15 on the logit scale, it covers .88 to .94 for the value (today .87 to .93) and .85 to .92 for the contrast with treating no one (today .83 to .92). That model is correct there, and it is the commonest outcome model. The user guide asks for treatment-by-covariate terms because the rule needs them. It does not say that the interval fails without them.
- A learner that selects a model by BIC gives about .90.
- The user cannot see that the effect is small. That was the owner's reason for `experimental` in X331. The nuisance standard forbids a label that reads the learner, and a label that reads the sample picks the fits that miss.

| option | what changes |
| --- | --- |
| **(a) `experimental` at every fit** (chosen) | all `P11` rows leave the registry and stay as evidence. The repair ships all the same |
| (b) the cross-fitted rows keep `supported` | the numbers above go into the limits of every row and the user guide. `T43` (in sample) loses its row: it cannot be repaired, its bias at small effects is up to +.97 SE and it covers .869, measured for `T57.in_sample` with no effect, where every rule has the same value ([X331 check](../X331/independent-plan-review-check.md)) |
| (c) `supported`, with V^-2 sum T_vu^2 in place of the products | it covered .95 or more in every case tried, main terms and BIC included. The interval is 20% longer on the study's law, 49% with 20 covariates and 65% with boosting. It changes the method, so sections 2 to 5 are planned and challenged again |

**These read `experimental` in any case:** 2 folds, `fold_covariance=False`, and a result with a pair that cannot be fitted. Under (a) the qualifier `no_fold_covariance` still names the reason.

**For X331.** The owner chose `experimental` at every fit of the optimal value on 2026-12-25, before these numbers existed. This plan does not reopen that. For the record: with this term the optimal value covers about .95 over all fits at the small-effect laws, and a label that reads U stays wrong (with no effect, the fits inside its earlier screen, U at most .35 and allowance at most .8 SE, cover .799 with the allowance and .846 with this term too).

## 3. Code

1. **Pair rules.** A new `pair_rules` in `learned`, called by `learned_rule_treat` (`learned:992`) after the fold rules. For the plug-in rule it loops over pairs as the foldwise `DRTMLE` construction does (from `nuisance:4455` on, `cross_fit_companion` with `fit_mask` and `only`, and `_fit_outcome_by_arm` with `left_out`) but fits the outcome model only and hands back `plug_in_arm` codes for the rows of the two folds. The shared loop is factored out, not copied. For a rule learner it calls `fit_fold_rule` (`_rule_learners.py:322`) on the pair's complement, with a seed from `SeedSequence([seed, u, v])`, u < v (the reverse order can repeat a fold rule's stream, because a sequence is padded with zeros). With an intermediate it does so at every level.
   A `ValueError` raised by a pair's subset, split, fit or prediction is caught (`DataError` and `CapabilityError` are both one, and so is what a split, a Super Learner or scikit-learn raises on too few rows, clusters or cases) and is an unfittable pair: the fallback of 2a.2, with a warning that gives the pair and the message. The preflight cannot foresee every one: an EP curve fit with a rare level fails with all arms and classes present. Any other exception propagates.
2. **Storage.** `RegimeSet.pair_rules`, `int8`, one row per observation and one column per other fold: n (V - 1) bytes. `check_fold_rules` gets a sibling check of its shape and codes.
3. **`src/cleverly/inference/fold_covariance.py`** (new, joins an area of `tests/docs_map.py`): `FoldTransfer`, a frozen record of the `(R, V, V)` array T, the fold weights and the curve's variance, with `added` = max(0, mean over splits of sum T * T') and `variance`. T holds its fold weights already. The record also holds each split's fold assignment, the same arrays as `pair_folds`. The joint covariance and every contrast compare them and refuse on a difference. A function builds T from the nuisances, the bounds, the pair rules and the fold's weights or cluster mass. T is on the outcome's own scale.
4. **`ParameterEstimate.folds: FoldTransfer | None`**, modelled on the field `node`: `variance` is the sum, and the interval and p-value read it with no change of their own. Every site that reads or rebuilds `node` gets the same treatment: `_reported_stack` and `_split_stack` (`results.py:600-690`), `transform_estimate` (`:1190`), `estimate_covariance` (`:783`), `influence:992`, `:2304`, `:3274` (two columns: the curve's SE and the added SE), `make_estimate` (`:4383`), `_restamped_variance`.
5. **Where it is set.** Both forms of report assemble folds after the target builders, so the record is attached there: the fold average (`tmle.py:12246`), the stacked report, the stratum embedding (`tmle.py:11312`, carried unchanged), the strata marginal (`_strata.py:930`, shares as gradient), the pooled report and the `CVTargeting` record beside the reported one (`tmle.py:6419`, `:9846`), and `mean_over_splits` (`learned:1649`), which stacks the splits' T. A contrast gets the sign that `_learned_column_contrasts` (`targets/builtin.py`) used.
   A test lists every construction site of `ParameterEstimate` in `src/` that can hold a learned value and fails on one that neither carries nor waives the record. X331 plans the same test: whichever merges second extends it.
6. **MOVER.** `result.contrast()` on a binary outcome reads the two means' intervals and the correlation implied by three variances. All three stay the full variances, as the code does when `variance` holds the sum (`influence:2557`, `:2661`). The added term then cancels in the implied covariance, and the symmetric case has variance today's + C. The curves' correlation would lose most of the term where the rule nearly copies the comparator (constant .05 against all: .896 in place of .943; no effect against none: .896 in place of .933; `contrast_call`).
   With two learned values the implied correlation can leave [-1, 1] and the clip then binds (.2% to .5% of random inputs). The comment in `implied_correlation` (`delta.py:572`), which says that it binds at round-off only, changes.
   **SE 0 is decided once, where a contrast is built** (`smooth_contrast`, `results.py:904`, and the ratio builder): the term is dropped when the contrast's curve variance is at most 1e-12 times the sum over its inputs of slope squared times the input's curve variance. A test for exactly 0 would never pass: the gradient is a central difference and leaves 1e-36 to 1e-23, where one row that differs gives far more than the bound. The record stores that the term was dropped. `_mover_interval` and `_grid_limits` then read both means' curve variances, as the pilot does, so every scale gives today's interval and p-value. The same test runs where `_learned_column_contrasts` output gets its record (the fold average and the stacked report), because `ate_learned_rule` passes neither builder. The note is printed only when the stored arm codes of the rule and the comparator are equal on every row the estimate reads. Without this the value would have variance s^2 + C beside a difference of 0, and a contrast that is exactly 0 would get an interval of up to -.019 to .016.
7. **Bands.** With a record in the family, the critical value is Sidak's, which is not below the critical value of any normal family of that size, because the multiplier draws do not hold the added part. That branch comes first in all three paths (one draw and replicates in `simultaneous_bands`, `multiplier.py:1048-1062`; repeats in `median_bands`, `:1779-1816`). Sidak's value is exact for a normal limit only. Where rules do not settle the band is an approximation: about .91 to .92 jointly for two and five independent values with no effect and a rule with 4 cells, and .86 and .83 for a rule with one coefficient (simulation, 10 folds).
8. **Omitted-variable limits.** `_clamped_limit` (`omitted_variable.py:4008`) reads three standard errors: of the end, of the estimate, and of the bias curve alone. The term goes into the first two and never into the third, so `_bound_std_error` (`:3846`) takes it as an argument. The bias curve's own dependence between folds is not estimated, and the page says so. At zero strength the limit equals the estimate's, and it is continuous there.
9. **Numerical tolerances read the curve's SE.** `score_check` and `residual_se` (`validation/score.py:629`, `:631`, `:639`, `:789`, `:797`, `:935`, `:1081`, `fluctuation/_score.py:591`) scale by `plugin_std_error`, and a longer interval must not loosen them. They read the curve's part. The summary's stopping note (`_point_summary.py:947`) calls `residual_se` in place of its own division, so the summary and `score_check` print one number. The two refutation bootstraps hold the rules and need no change.
   **So does every test that compares a scatter under fixed rules with an SE.** Fixed rules carry no covariance between folds, so with the full SE the subset test would call a correct SE too large: its p-value is below .05 in .22 to .28 of samples with no effect ([review of rev 2](plan-review-rev2.md), finding 2). The estimate gets one accessor for the curve's SE. In `refute.py` a second value beside `std_error` (`:7107`) holds it and goes to `_subset_scatter`, for the record and its ladder (`:7492-7560`), and to the placebo's numerical floor. `:7107` itself stays the full SE. It is the unit in which the noise test (`random_common_cause`) prints its shift. That test holds the rules fixed too, but it compares paired refits and has no verdict, so its unit is the reported SE.
   The placebo refits learn the rules again, so they compute their own term and `:7185` reads their full SE. Its estimates, t and p-value stay; its printed SEs and their ratio to the scatter change. The records that describe the fit itself (`:6954`, `:7025`) and a negative control's own Wald test (`:7609`) read the full SE too.
10. **Counts and memory.** `_plan_rule` and `plan_nuisances` (`tmle.py:3527-3600`) count the pair fits and their arrays, also in each placebo draw of the refit plan, so the announced number of fits and the memory guard are right.
11. **`FrozenLearnedRule`** gets two fields, `pair_rules` and `pair_folds`, one entry per split, set together or not at all. They do not use `fold_rules` and `folds`, which a default freeze leaves empty (`learned:798`, `:903-924`). Only `freeze_learned_rule` fills them, never `frozen_rules_in_place`. `rows` (`:749`) and `_in_place_replay` (`refute.py:5592`), which copy the rule with `replace`, set both to `None`, and a helper `unbound()` does it in one place. A replay computes the term only when its folds equal `pair_folds` row by row. Otherwise it reads `no_fold_covariance`, warns, and stores no pair rules, so that freezing it again carries none.
    The internal refits of `refute` hold a rule without pair rules by design. They produce readings, not a report, so they do not warn.
12. **Support.** `fold_covariance=False`, 2 folds and an unfittable pair (for the whole result, 2a.2) key the qualifier `no_fold_covariance`, which no row declares.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| the identity | a tiny discrete law, 3 folds of 2 rows, a rule that picks the arm with the larger training mean: all samples enumerated: E[F_u F_v] is .051077, and the refitted form equals it to 1e-12. The shipped form is pinned at its own value, .045475 | leave out one fold in place of two; pair T_vu with T_vw |
| the term | hand-computed on 6 rows and 3 folds for T, C and the clip, with weights, a stratum and unequal folds; a stacked weighted fit with unequal fold masses, and a stratum with unequal counts by fold | n_v/n as the stacked weight; T * T in place of T * T'; V^-1 in place of V^-2; no clip |
| pair rules | equal to a direct fit on the complement, for the plug-in rule pooled and by arm, blip, classification, EP, 3 arms, each level; a pair is fitted once | swap the rows of u and v |
| zero where it should be | a rule learner that returns a constant: C = 0 and the interval is today's bit for bit | T without its first or second part |
| scale | outcome and bounds times 10: C times 100 | leave T on the [0, 1] scale |
| linearity | contrast, reverse contrast, two strata, the marginal, ratio, transform, against T by hand | drop the record at each construction site in turn; take the absolute value |
| contains today's | value and contrasts with a known regime, each scale (under MOVER the limits for means in .1 to .9, and the variance always; the challenge's rare-outcome example is pinned), clustered `t`, the band and the omitted-variable limits at zero and nonzero strength; for two learned values under MOVER, the variance is not below today's and the limits are finite when the implied correlation is clipped | subtract C |
| SE 0 | the rule copies the comparator though a pair rule differs: interval and p-value equal today's bit for bit, with the note and no term, for `ate_learned_rule` (fold-evaluated and stacked) and for `result.contrast()` as difference and ratio, in both directions, at a binary and a continuous outcome. A rule that differs in one row keeps its term | keep the term; compare the variance with exactly 0; let MOVER read the full variances |
| splits | T of each split, their mean, and a contrast; two complementary rules, whose known excess is pinned; three splits, one with an unfittable pair: the whole result falls back | take the first split's; clip each split |
| MOVER | the symmetric case has variance today's + C; `contrast()` at a law whose rule nearly copies the comparator | the curves' correlation |
| omitted-variable limits | equal the estimate's at strength 0 and continuous as the strength goes to 0 | the term in every call |
| tolerances | `score_check` gives the same verdict and numbers with and without the term, also under a declared stopping rule, with the summary's note; the refutation bootstraps' SEs carry no term | read the full SE |
| joint covariance | two strata and the value with a known regime by hand; the matrix has no negative eigenvalue; one estimate gives the reported variance; a contrast read from it is not below `contrast()`; for two strata the diagonal is at least the reported variance; two split matrices are averaged before the positive part; two fits with equal fold sizes and different seeds refuse, here and in a contrast | drop the positive part; take it per split |
| frozen rule | a default freeze replayed with the fit's seed has the fit's SE; with another seed it has today's SE and `experimental`; `rows` on a subset, and a placebo refit of a frozen replay, hold no pair rules | drop the pair rules; skip the comparison of folds; keep the pair rules in `rows` and in `_in_place_replay`, each in turn |
| random learner | a pair is fitted once, so (u, v) and (v, u) read one rule | a new seed for (v, u) |
| fit plan | the announced number of fits equals the number counted | |
| nothing else moves | points, curves, known regimes, natural course, fits with `False` | |
| labels | each row of 1 and 2b; an unfittable pair warns and keeps the fit; an EP rule with a rare level, whose pair fit raises inside the curve fit, keeps the fit; another exception propagates | let the pair's error through |
| workers | equal pair rules with one and two workers | |
| refits | the subset record and its ladder are equal with and without the term; the placebo's estimates, t and p-value are equal and its SEs are the refits' full ones; the noise shift is the raw shift over `std_error`; `benchmark` runs on a corrected fit | the full SE in the subset reading; the curve's SE at `:7185` |

Tests that pin a learned-rule SE or interval change to the new value and pin the curve's part to the old one. The comparison of `variance` with the curve's second moment in `test_learned_rule_split_mean.py` compares the curve's part. No threshold is loosened.

## 5. Study: `learned-rule-fold-covariance`, new, gated

Truth: the fold rules' own value, by quadrature. Package intervals. Known mechanism unless stated. Laws of `_learned_rule_law.py` and `_learned_rule_optimal_law.py`, and X331's constant laws.

| cell | law, n, covariates, folds | reads | gate |
| --- | --- | --- | --- |
| P1 | `non_exceptional`, 2,000, 2, 10 | value, none, all | coverage interval (99% Clopper-Pearson) inside .92 to .98, SE ratio inside .93 to 1.07 |
| P2 | the same with 20 covariates | the same | coverage, SE ratio for the value |
| B1 | `exceptional`, 2,000, 2, 10 | the same, and `contrast()` for none and all | lower end at or above .92, SE ratio |
| B2 | `weak_blip`, the same | the same | the same |
| B3 | constant .05, the same | the same | the same |
| B4 | `exceptional`, 5 folds | the same | the same |
| B5 | `exceptional`, n = 500 | the same | lower end at or above .92, SE ratio for the value |
| L1, L2, E1 | `exceptional`, blip and weighted-classification learners of `learned-rule-learners`; the EP rule of `learned-rule-ep` | value | the same |
| M1 to M6 | `exceptional`: weights, strata (each and marginal), levels (each), 200 clusters, fold targeting, stacked | value; none and all reported where the row takes known regimes | the same |
| M7 | `exceptional` with an estimated correct mechanism | value; none and all reported, by the rule below | the same |
| R1 | `exceptional`, 5 splits | value; none and all reported, by the rule below | lower end at or above .92, SE ratio for the value |
| M8 | M4 with 30 clusters | value | reported |
| S1, S2 | BIC, constant .2, 10 and 5 folds | value, none, all | reported |
| S4 to S7 | main-terms model, constant .05 and .1, 2,000, 2, 10 and 5 folds | value, none, all | reported, 8,000 draws |
| S8 | `partially_exceptional`, 2,000, 2, 10, correct model | value, none, all | reported |
| S3 | boosting, `exceptional`, 1,000 rows, 4 covariates, 5 folds | value | reported |
| N1 | B1's draws without the term | value, none, all | control: upper end below .92 |
| N2 | B1's draws with T * T | value | control: SE ratio above 1.07 |

- **Replications.** B1 to B3 and B5: 20,000. L1 and L2: 12,000. P1, P2, B4, E1, M1 to M7 and R1: 8,000. S1 to S3 and S8: 2,000. S4 to S7 and M8: 8,000.
- **SE ratio.** The harness's: the mean SE over the SD of the error, with SEs of 0 kept, band .93 to 1.07. Every gated cell reads it for the value. P1 and B1 to B4 read it for the contrasts with none and all too. `contrast()` has a coverage gate only. The pilots read .96 to 1.03 in B1 to B5 and P1 in that form (`se_ratio_study`). P2, the value: 1.06 in this row's pilot (1,383 draws) and 1.03 in the check's (1,425), each with an error of .02. So P2 may need the conservative reading below, or more draws, and the design test settles that before the declaration. The design test computes it, and its chance to pass, for every gated cell. Reported cells where an SE of 0 is common print it with and without them.
- **Contrasts in M1 to M7 and R1.** A contrast with none or all whose 99% coverage interval lies wholly below .92 takes the composition's row. M2 and M3 report joint coverage of the band.
- **Fixed in the declaration, before the design test:** the laws, learners and settings of M1 to M7, L2 and E1.
- **S1 to S8** gate nothing. Their numbers go into the limits of every learned-rule row that keeps its label, and into the evidence page.
- **Chance to pass** (exact binomial sums, floor .92): the weakest reading of B1 to B3 is the contrast with none at constant .05, .9322 with standard error .0010 over 64,448 draws: above .999 at 20,000 draws, also with that error averaged in. B5, contrast with none, .9319 with error .0026: .987 at 20,000 draws with that error averaged in. .935 at 8,000 draws passes with .995 and .939 with more than .999. M1 to M7, L2 and E1 have no pilot of their own; the review's copies read .935 (weights) and .942 (clusters). Before the declaration the design test runs 4,000 fresh package fits of every gated cell (1,500 of E1), B1 to B5 included, averages the pilot's error in, and sizes every cell so that the misses sum to at most .10. The .10 covers every gated reading, coverage and SE ratio, each with its pilot error averaged in, and the declaration lists them. A cell whose pilot cannot reach its share gets more pilot fits. If that is too dear, it is reported and its row waits. E1 is the likely case: read at .935 on 1,500 fits it would miss with chance .15 at 8,000 draws. A cell whose pilot reads below .927 is diagnosed first; its floor stays.
- **Primary:** its own seeds, `exceptional`, value, 10 folds: coverage floor .90, bias inside .25 SD, SE-ratio screen.
- **Red-cell reading, declared before the run.** A coverage leg is red when its interval does not meet the gate of the table above, so a cell whose estimate is above .92 and whose lower end is below it is red. The chances to pass are computed for that reading.

  | red cell | what happens |
  | --- | --- |
  | B1 to B4 or the primary, coverage of a reported estimate (value, none, all) | the term does not ship; fallback of 2a.4 |
  | `contrast()` in B1 to B4, coverage | the term ships for the reported estimates; `contrast()` on a learned value stays `experimental`, as today, and its limits give the number |
  | P1 or P2, coverage | the row waits for a diagnosis |
  | any gated SE ratio wholly below the band, or the primary's bias leg | the row waits for a diagnosis: neither is seen in the pilots |
  | any gated SE ratio wholly above the band, coverage at the floor | the row waits for a diagnosis. The declaration may give a cell the conservative reading of [studies](../../guide/studies.md) only if the design test's own pilot shows and explains the departure |
  | a gated SE-ratio interval that only straddles an edge of the band | inconclusive: more draws by the declared rule, not a red |
  | B5, coverage | the term ships; the limits say that it fails at 500 rows |
  | L1, L2, E1, M1 to M7, R1: coverage of the value, or a contrast under the rule above | the term ships; that composition loses its row until diagnosed, with an owner |
  | N1, N2 | the study cannot see the term: void, redesign |

- **Budget:** about .5 s a fit at 10 folds, .1 to .2 s at 5, 1.5 s with a rule learner, 18 s with EP. About 90 CPU-hours, E1 40 of them. The design test measures it.
- **Comparator:** none exists.

**Studies that stand.** Every learned-rule study: the change moves its numbers by 1% to 2% in SE at settled laws with 2 covariates, which the registered laws use, and raises coverage. Each gets a row in `tests/canonical/recorded-before.md`. `learned-rule-cvtmle-boundary` keeps its red cells as the record of the old interval, and F27's text points to the new study. Their coverage ceilings are .98 and the largest move in the pilots is +.02, at 20 covariates.

## 6. Plots and assessment

No new estimator, engine, target, estimand or result class. One option (`fold_covariance`), one record (`FoldTransfer`), one qualifier (`no_fold_covariance`), one note, one warning.

| reader | after |
| --- | --- |
| forest and estimate plots | supported: they draw `ci`; one test |
| band plots | supported, Sidak critical value. Reached over strata and levels only: known regimes and clusters have no band |
| influence plot | supported: the note for a variance that is not the curve's gets a sentence of its own (`_variance_gap`, `plotting/_diagnostics.py:1807`) |
| score checks | unchanged: they read the curve's SE (section 3.9) |
| `CVTargeting`, the pooled report | each report has its own record |
| `repeat_spread`, and shifts that `refute` prints in SE units | they read the full SE, so the same shift reads smaller. The page says so |
| omitted-variable bound, contour, robustness value | supported: limits move outward; the point bound does not |
| `benchmark()`, `simulated_confounding` | unchanged: points; refits skip the term |
| `refute` | the subset test and its ladder hold the rules fixed, read the curve's SE and give the numbers of today. The placebo and a negative control learn the rules again and take the term. The noise shift is in units of the reported SE (section 3.9) |
| `CoverageStudy` | supported: reads `ci`; a fit costs more, and its page says so |
| E-value, missingness | refused already (F27) |

## 7. Docs

- `point-treatment-tmle.md`, "Learned rules": the term, the identity with its proof, what is exact, C3's new reading, the table of the variance row, and the boundary results.
- `inference.md`: the record among the variance rules, the band, the joint covariance. Its table of covariance rules (`:1016-1024`) and the docstrings of `estimate_covariance` (`results.py:735`) and `leverage_scaled` say that the diagonal is the stored variance and does not depend on the selection. With two learned values neither holds, and all three say so. `cv-tmle.md`: the pair fits, their cost, and why 2 folds have no term.
- User guide `learned-rules.md`, `inference.md`, `reading-output.md`: what the longer interval allows for, that a main-terms model and a learner that selects a model can still miss, with the numbers and with the advice to add treatment-by-covariate terms, and how to skip the refits. The in-sample paragraph changes with `T43`.
- `scope-and-refusals.md`, `run-time-and-memory.md`, `sensitivity.md`, `architecture-invariants.md` (the seeds at line 120, the record).
- `validation-methods.md`: the limits. `hard-stop-review.md` and roadmap F27: the request at an exceptional law stays, with the new measurement.
- Method evidence: the new page, the recorded-before notes, `evidence.md`, the grid. The limits of `T24` ("The exceptional and weak-blip laws are red"), `T38.split_mean` and `T39` change.
- `treatment-rules.ipynb` and `conditional-effects.ipynb` run again.

## 8. Order and dependencies

1. This plan's review and the independent challenge.
2. The owner's answer on section 2b: given on 2026-12-25, (a). Under (a) or (b) only that section and the registry edits wait for it. Under (c) the term, its tests and the study wait for a new plan and challenge; the pair fits, storage and readers do not change.
3. Code. X331's code started on 2026-12-25 and touches the same builders and the same estimate class. **This row merges first**, agreed with X331's threads: X331's study reads the SE that this row changes, so that study waits for it. Each side tells the other before it pushes to a shared construction site, and whichever merges second extends the shared site test.
4. X330 moves `_support_rows.py`: whichever is second rebases.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Refit pairs by default, at 5.5 times the outcome fits with 10 folds? | Yes. Without it the interval covers .84 to .89 with no effect, and with it .93 to .94 (.88 to .89 for a main-terms model). `DRTMLE` sets the precedent. `False` is there for a costly learner |
| 2. Use the cheap version for parametric learners? | No. The choice would read the learner, and it is only as good, never better |
| 3. Shrink or smooth C to reach .95? | No. A smoothed version ran low (.15 where .54 is needed; column `smooth` of `linear_pilot.py`), and any factor would be fitted to these laws |
| 4. Keep the clip at 0? | Yes. C is negative in 11% of samples with no effect and 41% on the study's law (`shipped_pilot.py`). The clip gives containment and costs under 1% in length there |

## 10. The plan review, answered

[plan-review.md](plan-review.md) read rev 1: 1 blocker, 8 majors, 6 minors, 1 nit. All are adopted, two in another form.

| finding | answer | where |
| --- | --- | --- |
| 1 MOVER loses the term | full variances; `contrast()` is gated in the study | 3.6, 4, 5 |
| 2 the identity is not exact for the shipped term | said so. The kept outcome model stays, for the reason given | 2, 4 |
| 3 n C need not vanish under C3 | the claim is containment | 2 |
| 4 a frozen replay | it carries the pair rules | 1, 3.11, 4 |
| 5 the numbers came from the cheap version | new pilot of the shipped term, 40,000 to 64,000 draws at B1 to B3. It puts the weakest cell at .932, not .927 | 0, 2a, 5 |
| 6 omitted-variable limits | the term is not in the bias curve's SE | 3.8, 4 |
| 7 legs without an outcome | one outcome each | 5 |
| 8 a learner gates, the EP row does not | boosting is reported, EP is gated | 5 |
| 9 readers of the variance | tolerances read the curve's SE; the rest listed | 3.9, 3.10, 6 |
| 10 joint covariance | built, not refused | 2a.2, 4 |
| 11 contrasts in the composition cells | reported | 5 |
| 12 inner complements | checked first | 2a.2 |
| 13 to 16 | adopted | 0, 2b, 4, 7 |

The [review of rev 2](plan-review-rev2.md) read those fixes: 14 of 16 closed, findings 4 and 9 open, and 3 majors, 4 minors and 1 nit, all in how other parts of the package read the new standard error. The method did not change. All are adopted.

| finding | answer | where |
| --- | --- | --- |
| 1 a frozen rule holds no folds | pair rules and their folds in fields of their own; no term on other folds; cleared on every unbinding | 1, 3.11, 4 |
| 2 the subset refutation | tests under fixed rules read the curve's SE | 3.9, 4, 6 |
| 3 `contrast()` at SE 0 | the term is dropped where the contrast is built | 2, 3.6, 4 |
| 4 the joint matrix | its diagonal can exceed the reported variance; the docs say so | 2a.2, 4, 7 |
| 5 containment | claimed for symmetric scales and one learned value | 2, 3.6, 4 |
| 6 the red-cell table | `contrast()` in B4 has an outcome; red means that the interval misses the gate | 2a.4, 5 |
| 7 the condition for m_vu | the regret's rate | 2 |
| 8 numbers | corrected, or named as not in a table | 0, 2, 2b |

The [read of rev 3's fixes](plan-review-rev3.md) found 1 major, 3 minors and 1 nit in them. All are adopted: the test for SE 0 has a tolerance and is made once, where a contrast is built; MOVER then gives today's interval and not a point; the placebo learns its rules again; the noise test keeps the reported SE; two more tolerances are listed (3.6, 3.9, 3.11, 4, 6). The major is closed by the corrected text and by the SE 0 test, which fails without it.

The [independent challenge](independent-plan-review.md) of rev 4 and its [check](independent-plan-review-check.md): 1 blocker, 4 majors, 11 minors confirmed. The repair stands. All are adopted.

| finding | answer | where |
| --- | --- | --- |
| 1 a main-terms model still misses (blocker) | stated; reported cells S4 to S8; the label question is asked again | 0, 2a.3, 2a.4, 2b, 5 |
| 4 weights of the stacked report (major) | the fold's share of the weight mass, stored inside T | 2, 3.3, 4 |
| 7 gates that pass a far too large SE (major) | SE-ratio band in every gated cell; a rule for the reported contrasts | 5 |
| 10 and 14 pairs that cannot be fitted (majors) | one fallback for the whole result, also for an error raised inside a pair fit | 2a.2, 3.1, 3.12, 4 |
| 2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 16 (minors) | the check's sentences | 0 to 5 |

The [read of rev 5's fixes](plan-review-rev5.md) found 1 major (the study's table and its new rules disagreed), 6 minors and 4 nits, all in the text. All are adopted.
