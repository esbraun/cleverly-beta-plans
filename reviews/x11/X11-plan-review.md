# X11 plan review (rev 1)

Reviewer: plan review, cloud thread 6siw1b. Checked against main df13329 of `cleverly-tmle`.

## Verdict: REVISE

The wave split, the readiness labels and the target of each wave-1 part match the roadmap. Four
problems need a rev 2 before any build:

- The (k) witness, the study cell and the mutation that decide "does the rule read the weights"
  cannot fail on the declared law.
- The (i) cluster variance is wrong. It does not reduce to the shipped rule at R = 1.
- Three declared necessity controls, for (i) median, (g) in-sample pseudo-outcomes and (k)
  unweighted rule, cannot show their failure.
- C3 does not license limits for the (n) bound.

The (h) and (l) contracts are sound apart from witness fixes. Wave 2 ordering and labels are fine.

## Findings

### 1. BLOCKER: (k) weighted and unweighted rules share a limit on the declared law

**Location:** §2.1 (k), W-k1, W-k4; §3 `learned-rule-compositions` weights cell and the "rule
without weights" necessity cell; §5 Q1.

**Problem:** The plan's C6 says that w does not depend on Y given (A, W). Under that condition,
Q̄_w(a, W) = E[wY | A, W]/E[w | A, W] = Q̄_0(a, W), so the weighted and unweighted blips are equal.
A consistent outcome learner then gives one limiting rule either way. The study weight
w = 1 + 1.5·1{W1 > 0} depends on W only. The `non_exceptional` law is fitted by
`outcome_learner()`, which is correctly specified: it has every pairwise product of (A, W1, W2),
and the logit blip is 0.1 + W1 (`tests/studies/_learned_rule_law.py:66-72, 132-139`). So the
weighted and unweighted rules differ only by noise. The following checks cannot do their job:

- W-k1 ("differ on a declared share of rows") has nothing to measure.
- W-k4 is not a deliberate mutation that must fail.
- The "target mismatch, expected red" cell will be green.

None of them can show which choice the contract made, which §5 Q1 requires.

**Fix:**
- (a) Restate the target as the value in the tilted law that the shipped weighted contract
  defines (`point-treatment-tmle.md:500`): Ψ_{d_nv}(P_{0,w}) with Q̄_{0,w}. Drop the "not
  depending on Y" clause from C6, because the shipped weighted fit does not need it.
- (b) Build W-k1, W-k4 and the necessity cell on a law where the two rules have different limits.
  Use `misspecified_limit` with `outcome_learner()`: the blip has W1², which the learner lacks, so
  the weighted projection moves with a W1-dependent weight. Alternatively, use a weight that
  depends on Y. Declare the limiting disagreement share from the population projections before
  any run.
- (c) Answer to Q1: the rule reads the weights. The rule is the plug-in of the fit's own Q̄_nv,
  which the shipped weighted fit already fits with weights (`learned-weighted` study), so this
  choice needs no second outcome fit. Say in the contract that the choice matters only when Q̄ is
  misspecified or w depends on Y.
- (d) Refuse estimated weights (`CausalData.weight_spec.estimated`). The contract covers known
  weights only.

### 2. MAJOR: (i) cluster variance is anti-conservative and fails the R = 1 reduction

**Location:** §2.2, "With `id=` … centred variance of cluster totals of φ̄ over all clusters with
divisor J−1 … t with J−2 df"; §5 Q3.

**Problem:** Under pooled targeting, Σ_i φ_{r,i} = 0 exactly: each fold's plug-in part sums to
zero, and the pooled ε solves the weighted residual score. So the grand mean of the cluster totals
T_j of φ̄ is 0, and the plan's rule equals (J/(J−1)) n⁻² Σ_j T_j².

At R = 1 this is the uncentred-per-fold sum, which keeps only about (J−V)/J of the plug-in part's
variance. The shipped rule exists to repair that loss (`cv-tmle.md:69-75`). An R = 1 identity
check against the shipped clustered fit would fail.

For R > 1, write P_r for the projection onto split r's fold indicators in cluster space. The
averaged curve carries the plug-in part through M = I − R⁻¹ Σ_r P_r. For i.i.d. cluster totals,
E‖M x‖² = σ² tr(M²), and tr(M²) ≈ J − 2V + V/R + (R−1)/R, because independent partitions give
tr(P_r P_s) ≈ 1. So averaging over splits loses about 2V − V/R − 1 degrees of freedom, more than
one split loses. At J = 30, V = 10, R = 5, the retained share is about 0.43 for the plan's rule
and 0.67 for one split before the shipped correction. The J − 2 df claim has no derivation. With
rows instead of clusters, the same loss is about 17/n and can be ignored.

**Fix:** In wave 1, keep `repeats > 1` with `id=` refused. Add a new scheme row citing X11 (i)
and (l); its remedy is `repeats=1`, so it goes after the data rows. If the composition is wanted,
derive an exact finite correction from tr(M²) on the realized partitions, add an R = 1 identity
witness against the shipped clustered variance, and add a few-cluster study cell. PR B's study
has no cluster cell as written.

### 3. MAJOR: (i) median necessity cannot fail under C3; the study lacks an invalid-inference control

**Location:** §2.2 W-i3; §3 `learned-rule-split-mean`, "necessity: median aggregate (expected red
on the mean target)", "average-of-variances (reported)".

**Problem:**
- Under C3, every φ_r has the same L2 limit, and every split target ψ̃^{(r)} has the same limit.
  So the median and the mean differ by o_P(n^{-1/2}), and the median cell will cover the mean
  target at n = 2,000. The roadmap refuses the median because it has no defined target, not
  because it under-covers.
- n⁻² Σ φ̄² ≤ R⁻¹ Σ_r σ̂²_r holds on every draw by Jensen's inequality. So W-i3 is a guaranteed
  inequality, not a falsifiable check. The average-of-variances rule converges to the same
  variance, so its "over-covers" reading will be within noise.
- `method-benchmarking.md:411-416` requires a deliberately invalid inference control for
  calibration claims, and this study has none.

**Fix:**
- Keep the median refusal as a definitional refusal, with W-i2 as the unit-level nonzero witness.
  Drop "expected red" from the median cell, or make it descriptive.
- Add an invalid-inference control that must under-cover. One option treats the R splits as
  independent: SE = (single-split SE)/√R. Splits reuse the same rows, so this under-covers by
  about √R.
- Reword "in finite samples it is smaller" as the Jensen inequality between the two variance
  estimates. It is not a statement about the true variance. Leave it to the SE-ratio cell to
  measure.

### 4. MAJOR: (g) inner cross-fit is a rule-quality choice; the leakage control targets the wrong thing

**Location:** §2.3 construction paragraph, W-g3, W-g4; §3 `learned-rule-learners` necessity
"in-sample pseudo-outcomes"; §5 Q4.

**Problem:**
- Theorem 6 holds for any rule that is a function of T_v and has a limit (C3). In-sample
  pseudo-outcomes, from nuisances fitted on all of T_v, still give a T_v-measurable rule, so its
  own-target coverage stays nominal. The declared necessity cell cannot go red. The inner
  cross-fit improves the rule; it is not needed for validity.
- The real leakage hazard is different. It is reusing the shipped outer out-of-fold predictions
  (`nuisance.outcome.arms`) as pseudo-outcome nuisances. At a row i ∈ T_v, those predictions come
  from the model trained on T_{v(i)}, which contains fold v's validation rows. The rule d_nv would
  then read the rows that evaluate it.
- W-g4 tests the inner split, not validity.
- No shipped inner cross-fit prediction routine exists. `learners/` has only the Super Learner
  inner split (`cv-tmle.md:491-499`). That split stratifies on the classification target, serves
  model selection, and does not exist for a plain learner.

**Fix:**
- Say that the inner cross-fit is a design choice for rule quality, not a condition.
- Make the W-g3 mutation "pseudo-outcomes from the outer cross-fitted predictions". With that
  mutation, perturbing any fold-v validation Y changes d_nv.
- For the study's necessity cell, reuse the `ValidationRowRule` pattern
  (`_learned_rule_law.py:162-189`) for the blip learner: fit the blip learner on fold v's
  validation rows. That control can show under-coverage.
- Name the new inner-partition routine: random, grouped by cluster under `id=`, weighted under
  `weights=`, with a recorded seed so rule L4 refits reproduce it.
- Answer to Q4: the cost is V·K fits each for Q̄ and g, plus V blip fits, for each fit and again
  in each truth refit, so about 5 to 6 times the existing study per replication with logistic
  learners. That is affordable. Size it from a pilot. A rule-L4 refusal rate above zero is the
  real budget risk.

### 5. MAJOR: (g) W-g2 is blind to the classification weights, and may raise an error

**Location:** §2.3 W-g2.

**Problem:** When every pseudo-outcome has the same sign, the |D̃| weights cannot change a
classification, so the identity passes with the weights dropped. A scikit-learn classifier given
one class raises `ValueError`.

**Fix:** Use an exact identity on a discrete W with saturated learners. In each cell, the blip
rule is sign(mean D̃), and the weighted-classification rule is sign(Σ |D̃| sign D̃) = sign(Σ D̃),
so the two agree exactly. Add a mutation, unweighted classification, which takes the majority sign
and must differ on a declared cell. Also refuse a weighted-classification learner without
`sample_weight` support (`supports_sample_weight`), rather than taking the shipped warn-and-fit
path of `fit_learner`.

### 6. MAJOR: (n) C3 does not license the interval for the bound limits; ship the point bound only

**Location:** §2.4; §5 Q5.

**Problem:**
- The representer α = g*/g, with g* = V⁻¹ Σ_v 1{a = d_v(w)}, is correct. The bias of the
  fold-evaluated estimator is V⁻¹ Σ_v E[ΔQ̄ Δα_v] = E[ΔQ̄ Δα].
- ν̂² needs all V rules at every row. Each row lies in the training set of V − 1 of those rules,
  so ν̂² evaluates them in sample. The term (P_n − P_0) of a function learned on the same rows is
  o_P(n^{-1/2}) only under a Donsker-type condition, which C5 explicitly does not assume.
- Targeting the limit instead needs ν²_n − ν²_0 = o_P(n^{-1/2}). That requires P(d_v ≠ d_0) to
  shrink faster than n^{-1/2}, a margin-rate condition. C3 asks for convergence "at any rate"
  (Montoya 2023b, 4.1.3, as `references.md` records). So the X82 G argument does not carry over.
- A reduction to SG is not available either. SG's stochastic-regime cell O3 is licensed only for
  `cross_fitting={"off"}`, in-sample TMLE with saturated learners
  (`validation/_interpretation.py:1180-1220`), and a learned-rule fit is always cross-fitted.

**Fix:**
- PR D ships the point bound with the combined representer, and withholds the limits, as the
  roadmap allows. A conservative, cross-fittable alternative for later is
  ν²_diag = V⁻¹ Σ_v E[1{A = d_v}/g²] ≥ ν², estimated on validation rows only. Record it as an
  option, not wave 1.
- Replace the study cell with an exact-law test. On a discrete law with an omitted binary U and
  frozen, different fold rules, the long-minus-short bias equals E[ΔQ̄ Δα] for the combined α.
  The diagonal mutation (W-n3) gives a strictly larger ν². Make the inequality
  Σ_a g*²/g < V⁻¹ Σ_v 1/g(d_v) the stated nonzero witness for W-n2.
- Do not rebuild the n×V rule matrix by refitting. Rule L4 exists because a refit can differ.
  Have the fit predict every fold's rule at every row at fit time and store it, either the n×V
  booleans or the blip matrix. If a refit is kept, check that its diagonal equals the realized
  rule and refuse on a mismatch.
- Say what the benchmark does. Its short-model refits must hold the n×V rules fixed, which
  `FrozenLearnedRule` (diagonal only) cannot do. Either keep the benchmark refused, or extend the
  frozen rule.
- State the bound's rule under `repeats > 1` after PR B. The shipped part G rule takes the median
  over draws (`omitted_variable.py:1111-1130`), which conflicts with the mean rule, so refuse it.

### 7. MAJOR: (h) W-h2 is vacuous; give an identity that exercises the fold indexing

**Location:** §2.1 W-h2.

**Problem:** At V = 1, fold and pooled targeting are the same computation by construction, so the
check passes whether or not the per-fold indexing is right. The configuration is also unreachable,
because a learned-rule fit refuses one fold.

**Fix:** Add a reduction to the shipped regime engine. Use an outcome learner whose blip sign is
fixed by design, so every fold learns the same rule d. Then
`TMLE(learned_rule=…, targeting_scheme="fold", cv_evaluation=True)` must equal
`TMLE(interventions=[Rule(d, rule_kind="known")], targeting_scheme="fold", cv_evaluation=True)`
in point and SE, on the same `split_plan`. Keep W-h1. W-h3 duplicates W-h1, so merge them.

### 8. MAJOR: (m) the fold-evaluated stratum curve needs fold-local shares, a refusal and the X61 (b) interaction

**Location:** §2.5.

**Problem:**
- Under fold evaluation, ψ_{s,v} is the mean over the rows of fold v with S = s. Its curve
  normalises by the fold-local share P_{n,v}(S = s), as weights are normalised inside folds. The
  plan writes the global P_n(S = s).
- The pooled stratified update solves blocks weighted by P_n(S = s). Unless its weights become
  1/(V n_{v,s}), each reported stratum curve keeps a nonzero mean of order n⁻¹. That is negligible
  asymptotically, but the exact-law curve test will see it.
- The plan has no refusal for a validation fold with no rows of stratum s, or with no rows of the
  rule's arm in a stratum.
- After PR A, `strata=` with `targeting_scheme="fold"` on a learned-rule fit must still refuse
  with X61 (b). The general refusal at `tmle.py:1802` does this today, and the plan should say so
  and test it.
- X28 scope: lifting `tmle.py:1810` affects every target group of the fold-evaluated engine. The
  plan says "arm targets first" but lists no refusal for the other groups.

**Fix:**
- Write the curve with P_{n,v}(S = s) and the fluctuation weights that solve each reported
  stratum score exactly. Add a nonzero witness: with unequal stratum shares across folds, the
  global-share mutation leaves a nonzero curve mean.
- Add the empty-stratum-in-fold refusal (a data row) and the X61 (b) pair test.
- List which target groups X28 admits, and keep the rest refused with X28 cited.
- Answer to Q6: one rule per fold, read stratum by stratum, is right. S is part of W, so the
  plug-in rule already reads S, and a per-stratum rule is a different learner. Make PR E two
  commits or two PRs (X28, then (m)), so the X28 row and its tracker entry close on their own
  evidence.

### 9. MINOR: (l) W-l2 as written fails

**Location:** §2.1 W-l2.

**Problem:** With clusters of size 1, the clustered fold rule is (J_v/(J_v−1)) times the
fold-centred sum. Under pooled targeting the fold mean of the residual part is not zero, so the
row SE is not reproduced. A grouped fold draw also need not give the row draw's folds.

**Fix:** Pass the same `split_plan`. Assert that the point is equal, and that the SE equals the
row SE after the stated factor and centring.

### 10. MINOR: (l) labels, conditions and the few-cluster cell

**Location:** §2.1 (l); §3 `learned-rule-compositions`; §5 Q2.

- Answer to Q2: equal sizes are acceptable for the supported label. The ratio bias vanishes there
  (`cv-tmle.md:85-98`, `test_fold_evaluated_ratio_bias.py`). "Outcome-independent sizes" cannot be
  checked from data or expressed as a registry scope, so give unequal sizes the experimental label
  with the shipped ratio-bias warning.
- Add to C6 that J → ∞ with bounded cluster sizes.
- J = 30 clusters of size 10 gives n = 300, below the project's n ≥ 1,000 floor for a primary
  cell. Make it a property cell, or use size ≥ 34.
- Declare the ICC on the scale of the influence curve. The design effect, and so the power of
  W-l4, depends on that scale, not on the latent 0.2.
- Note that marginalising the random effect makes `outcome_learner()` misspecified for Q̄_0. That
  is acceptable under the C4 Corollary 3 route with g correct, but state it.

### 11. MINOR: (k) W-k2 tests nothing about fold-local normalisation

**Location:** §2.1 W-k2.

**Problem:** `CausalData` normalises weights to mean 1 (`causal_data.py:233`), so a constant c is
removed before the fit.

**Fix:** Keep W-k2 as a smoke test. Add a frozen-rule witness whose weights are constant within
each fold and differ across folds. Fold-local normalisation gives the unweighted point and SE, and
global normalisation changes the SE.

### 12. MINOR: (i) knock-on surfaces

**Location:** §2.2.

The plan does not list these:

- `cv-tmle.md:148` says "There is no mean option". Amend it for the learned-rule exception.
- The rule of each row (`nuisance.regimes.values[:, 1, 0]`) has no single value for R > 1.
  `describe()`, the support report and `truncation_curve` need a rule for that case or a refusal.
- The truth harness needs R × V rule-L4 refits per replication, so the refusal rate compounds.
  Measure it in the pilot.

### 13. MINOR: the refusal table renumbers in every PR, and the parallel claim is wrong

**Location:** §1, "C, D, E in parallel where files differ".

**Problem:** Every PR edits these files:

- `interventions/learned.py`: refusal functions, `LEARNED_RULE_CONFIGURATION`, `RULE_CLASS`.
- The "Learned rules" section of `point-treatment-tmle.md`, including the table and "The fit
  needs … one repeat, pooled targeting".
- The X11 table in `docs/roadmap.md`, `_support_rows.py`, `technical-reference/index.md` row 27,
  and the prose ledger.

PR A and PR B both touch `tmle.py`. Row numbers are quoted in prose: `learned.py` docstrings,
`tmle.py:1284`, `test_learned_rule_refusals.py:335, 496`, and the doc ("rows 10 to 14").

**Fix:** Merge serially, A → B → C → D → E. PR D must follow C, because the rule matrix must cover
C's learners. Either remove the numeric row references in PR A, keeping only the table order, or
renumber all of them in each PR. Update `LEARNED_RULE_CONFIGURATION` in PR A and PR B, since it
names `targeting_scheme='pooled'` and `repeats=1`.

### 14. MINOR: attributions go beyond what `references.md` records

**Location:** §2.1 (h), §2.3.

- (h): "JCI Appendix B's pooled ε is not needed for Theorem 6, which holds fold by fold" is this
  project's step. The record places Theorem 6 with the pooled-ε CV-TMLE of Appendix B. Cite
  Montoya 2023b 3.2 Step 2(c) and 4.2 for the construction and variance, and label the per-fold
  remainder argument as the package's own.
- (g): the record says Sections 4.1 to 4.3 give the blip and weighted-classification losses. It
  does not split them into "4.1 to 4.2 blip / 4.3 classification", and it does not record the
  specific doubly robust pseudo-outcome formula. Either confirm both at the source in the
  implementation PR, or present the pseudo-outcome as the package's choice.
- State which g, truncated by `g_bounds`, and which Q̄ scale the pseudo-outcome uses.

### 15. MINOR: compositions of (g) with (h), (k) and (l) are unstated

**Location:** §2.3.

Say whether each of these is admitted, experimental or refused:

- `loss="blip"` with `weights=`, which needs weighted inner nuisances and a weighted blip fit.
- `loss="blip"` with `id=`, which needs grouped inner folds.
- `loss="blip"` with fold targeting.

Refuse `learner=` with `loss="plug_in"`. The phrase "rule learners whose training needs more than
the outer training rows are refused" names no request. Make it a concrete row, or drop it.

### 16. NIT: facts in §0

- 10 rows of the refusal table cite X11 parts, not 11: rows 2, 4, 6 to 13. F27 holds rows 1, 3, 5
  and 14.
- The `cv_evaluation=True` strata refusal is at `tmle.py:1810`, not "~1793".

### 17. NIT: (h) needs a necessity control in the PR A study

**Location:** §3 `learned-rule-compositions`.

The fold-targeting cell has no control that can fail. Add the untargeted fold plug-in, the
existing `targeting_necessity` pattern on the fold path.

## Wave 2

The readiness labels match the roadmap X11 tables. Ordering (a) and (e) first, then (c), (d),
(f), and (b) with (j), is reasonable.

Each wave-2 rev must re-check the refusals that wave 1 adds:

- (a): one fold with weights, clusters or strata.
- (e): `cv_evaluation=False` with the (i) mean rule. The stacked report has no fold-average target
  per split.
- (c): a contrast beside `repeats > 1`.

## Rev 2 re-review

### Verdict: APPROVE WITH CHANGES

Rev 2 applies findings 1 to 17 correctly in substance. These hold and need no further change:

- the (i) cluster refusal and the SE/√R control. At R = 5 the control covers about
  P(|Z| < 0.877) ≈ 0.62, so it must fail;
- the (n) point-only bound;
- the (g) leakage mutation;
- the E1 fluctuation weights 1/(V n_{v,s}). They make Σ_v (V n_{v,s})⁻¹ Σ_{i∈v, S=s} H(Y − Q*) = 0,
  which is the score term of the reported stratum estimate;
- serial order.

Two new MAJOR findings concern study controls that cannot fail. Both are fixable at design review
without another plan revision, provided the fixes below go into the design.

### R1. MAJOR: the (k) "rule learned unweighted" study control cannot fail on `misspecified_limit`

**Location:** §3 `learned-rule-compositions`, weights control.

**Problem:** The rules now disagree in the limit, as needed. But the value gap between the two
rules is second order in that disagreement, because it integrates |blip| over a strip next to the
crossing. I computed it by Monte Carlo on n = 400,000 from the population law, fitting
`outcome_learner()` with and without w = 1 + 1.5·1{W1 > 0}:

| quantity | value |
| --- | --- |
| disagreement share, P_0 | 0.017 |
| disagreement share, P_{0,w} | 0.025 |
| tilted-law value gap | 0.0017 |

The SE at n = 2,000 is about 0.011 to 0.016, so the gap is about 0.1 to 0.15 SE. Coverage of the
weighted target by the unweighted-rule fit stays about 0.95, so the control will pass.

**Fix:** Do one of the following.

- (a) Drop the coverage control. The contract choice is checked exactly at unit level by W-k1
  ("the fit's rule equals the weighted refit rule") and by W-k5, which is the mutation.
- (b) Design a law and weight whose tilted-law value gap is declared by quadrature at 1.5 SE or
  more. This needs a weight that depends on Y, or a much stronger misspecification.

Also state that W-k5 runs on a large fixed draw (n ≥ 10⁵) or at the population projections. At
n = 2,000 the noise in the fitted crossing is comparable to a 1.7% disagreement share.

### R2. MAJOR: the E1/E2 study controls cannot fail as written

**Location:** §3 X28 / strata row.

**Problem:**
- The global-share mutation changes the curve mean by O_P(n⁻¹). It is a unit witness, as §2.5
  already uses it, not a coverage control.
- "Untargeted stratum plug-in" fails only if the outcome learner is misspecified. The
  `targeting_necessity` pattern uses `drop_w1_learner()`, but this row does not say so.
- There is no deliberately invalid inference control (`method-benchmarking.md:411-416`).

**Fix:**
- Move the global-share mutation to the unit witnesses.
- Declare the untargeted control with a misspecified Q̄, for example `drop_w1_learner()` restricted
  to a stratum, with its declared bias.
- Add an invalid-inference control that must under-cover, for example the stratum curve without
  the 1/P_{n,v}(S = s) normalisation. That SE is smaller by about √P(S = s).
- The PR A fold-targeting control should also name `drop_w1_learner()` explicitly.

### R3. MINOR: (k) W-k3 fails as written

**Location:** §2.1 W-k3.

**Problem:** Weights that are constant within each fold still vary inside each training set,
because a training set spans V − 1 folds. So the weighted Q̄_nv and g_nv differ from the
unweighted ones, and the point will not equal the unweighted fit's. A frozen rule fixes only the
rule.

**Fix:** Test at the level of the fold-evaluated step with injected nuisances: the same Q̄, g and
rule, with fold-constant weights against unit weights. Alternatively, compare the weighted fit
with an unweighted fit that is handed the weighted fit's nuisances.

### R4. MINOR: (h) W-h2 stub is feasible but too degenerate

**Location:** §2.1 W-h2.

**Problem:** "Treat all" is feasible. The fold path of `_solve_by_fold` (`tmle.py:4896-4913`) is
generic over the submodel, so the regime target with `targeting_scheme="fold"` runs. But with
d ≡ 1, a row-misalignment bug in the rule density cannot show. Adding a large constant to arm 1
also pushes Q̄(1, ·) towards the bounds.

**Fix:** Use the stub Q̄(a, W) = expit(f(W) + a·c·s(W)), with f fitted ignoring A, a small c > 0
and s(W) = sign(W1). Its blip sign is exactly s(W) on any data, so every fold learns
d = 1{W1 > 0}. Compare it with `Rule(lambda W: W1 > 0, rule_kind="known")`.

### R5. MINOR: refusals cite X11 parts that the same PRs delete from the roadmap

**Location:** §2.1 (estimated-weights row "citing X11 (k)"); §2.2 (`repeats > 1` with `id=`
"citing X11 (i) and (l)").

**Problem:** PRs A and B delete parts (k), (i) and (l) from `docs/roadmap.md`, so these refusals
would cite parts that no longer exist.

**Fix:** Add residual X11 parts in the same PRs, for example (o) "estimated observation weights"
and (p) "the mean over splits with clusters", each with its step and readiness. The refusals cite
them.

### R6. MINOR: (g) scale, inner routine and the C study control are underspecified

**Location:** §2.3 and §3.

**Problems:**
- "Q̄ on the outcome's own (probability) scale" does not settle continuous outcomes. Positive
  rescaling leaves the sign of D̃ unchanged but scales |D̃| and b̂, so penalized learners change.
- The inner fold count K and the learners used for the inner Q̄ and g are not named.
- W-g4 is confused as written. A row is never in its own inner nuisance fit, so "perturbed in its
  own inner fold's nuisance fit" names nothing.
- The C study control does not say which nuisances produce the validation-row pseudo-outcomes.
- W-g1's "value is higher" is not tied to a population computation.

**Fix:**
- Declare D̃ on the fit's scaled [0, 1] outcome, the `nuisance.scaler` scale.
- Name K and state that the inner fits use the declared outcome and treatment learners.
- Restate W-g4 as: perturbing Y_i leaves every inner nuisance prediction at row i unchanged, and
  changes D̃_i by exactly (2A_i − 1)ΔY_i/g_i.
- State the nuisances for the C control's validation-row pseudo-outcomes.
- Declare W-g1's value comparison by population quadrature.

### R7. MINOR: the (n) stored matrix must be the rule learner's score, and its size declared

**Location:** §2.4.

**Problems:**
- "Each fold's outcome model predicts every row" is right only for `loss="plug_in"`. After PR C,
  the stored matrix must be the rule learner's output: b̂_v, or the classifier's decision.
- n × V float64 values on the result grow every saved learned-rule fit, to 80 MB at n = 10⁶.
  Predicting V models on all n rows costs V times the prediction of a flexible learner.
- The plan does not say whether the bound covers learned-rule fits with weights, `id=`, strata or
  fold targeting. Part G's `bound_features` has no weights feature
  (`omitted_variable.py:1255-1265`).

**Fix:**
- Store the n × V boolean rule matrix, or float32 scores, from the rule learner.
- State the prediction cost.
- Refuse the bound on each composition that part G does not cover.

### R8. MINOR: E1 admitted groups need a whitelist and a marginal-estimate rule

**Location:** §2.5 E1.

**Problems:**
- The refused list omits ATT/ATC, conditional-population effects, regime contrasts and PAR/PAF,
  all of which are stratum groups of the shipped table (`point-treatment-tmle.md:513-521`).
- With fold-local stratum weights, the marginal fold-evaluated score is not solved exactly. Each
  stratum's fold means vanish only on V-average, so the mixture Σ_s Σ_v (n_{v,s}/(V n_v)) m_{v,s}
  is generally nonzero.

**Fix:**
- Implement admission as a whitelist, `ey`, `ate`, `ey_regime` and `ate_regime` if intended, with
  every other group refused citing X28.
- State how the marginal estimate is reported in a stratified fold-evaluated fit, for example the
  P_n(S = s) mixture of the stratum estimates with the matching curve, and add an exact test.
- With observation weights, write the solving weight as w_i / Σ_{j∈v, S_j=s} w_j.

### R9. NIT: line numbers (correcting finding 16 of this review)

Finding 16 of this review was wrong, and rev 2 copied it. At df13329:

- `cv_evaluation=True` with strata refuses at `tmle.py:1793`, as rev 1 had it, not 1810.
- Strata with fold targeting (X61) refuses at `tmle.py:1784`, not 1802.

Fix §0, §2.1 and §2.5. Better still, cite the functions or messages rather than line numbers.
