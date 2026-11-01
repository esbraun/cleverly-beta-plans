# X11 wave 2 plan review (rev 1)

Reviewer: plan review, cloud thread 6siw1b. Checked against main d2a7fe7 of `cleverly-tmle`
(`git show origin/main:...`), `reviews/x11/X11-source-reads.md` (SR), `X11-plan.md` rev 2.1
section 5 decision 7, `CLAUDE.md` and `docs/development/method-benchmarking.md`.

## Verdict: REQUEST CHANGES

The part order, the PR grouping and most source attributions are right. The (a), (d) and (j)
estimands are correct, and (b) fits the shipped cross-fitted LTMLE better than the plan says,
because each fold already runs its own untargeted backward recursion on its training rows
(`longitudinal/sequential.py`, `_fit_regimen_crossfit`). Nine problems need a rev 2. The first
four block PR F. The others must be fixed before their own PR starts.

- (e): the variance algebra is wrong. Pooled centring is not conservative at finite n, and W-e1
  as written fails on a correct implementation (finding 1).
- (a) and (e): the learned-rule record and the public truth helper need a fold-evaluated report
  that neither scheme produces (finding 2).
- (e): the cluster cell cannot test its stated motivation, so it cannot license the key change
  that depends on it (finding 3).
- (a): Q4 option A would label "supported" the very configuration that the study's own control
  shows failing (finding 4, and Q4 below).
- (c): the claim the plan blocks follows from a linear projection. The study also has no
  deliberately invalid inference control, and the support key cannot tell a contrast fit from a
  learned-rule fit (finding 5).
- (f): the control that must fail cannot be powered on `misspecified_limit`. The value gap there
  is about 0.006, which is 0.38 SE at n = 2,000 (finding 6).
- (j): rule learners are admitted, but their pseudo-outcome does not read $Z$, so they would
  silently learn the total-effect rule (finding 7).
- (b): the refusal list leaves out `repeats > 1`, and on LTMLE that setting reports the median
  (finding 8).
- (d): the margin is declared for $\bar Q_0$, but C3 needs it at the learner's limit in each cell
  (finding 9).

## Findings

### 1. MAJOR (PR F): the stacked variance has a cross term, so "conservative" and W-e1 are wrong

**Location:** §3 "Source and licence" ("Pooled centring adds the between-fold term ... conservative
at finite n"), W-e1.

**Problem:** On main, one pooled $\varepsilon$ serves both reports (`tmle.py`, the targeting loop
around line 4700). It solves $\sum_i H_i(Y_i-\bar Q^*_i)=0$ over all rows, but not fold by fold.
Write $Z_i = H_i(Y_i-\bar Q^*_i)+\bar Q^*_i$, $\psi_v$ for fold $v$'s plug-in mean, and
$s_v = n_v^{-1}\sum_{i\in v}H_i(Y_i-\bar Q^*_i)$. The fold-evaluated curve is
$D_i = Z_i-\psi_{v(i)}$, used uncentred (SR (b), `_second_moment_over_n_squared`). Then

$$\sum_i (Z_i-\hat\psi)^2 = \sum_i D_i^2 + 2\sum_v n_v(\psi_v-\hat\psi)s_v + \sum_v n_v(\psi_v-\hat\psi)^2 .$$

The middle term is not zero, because only $\sum_v n_v s_v = 0$ holds. It can be negative and
larger than the last term. So the stacked variance is not conservative at finite n. Both extra
terms are $o_P(1)$ under C3, so the asymptotic statement survives. W-e1 says the variance
difference "equals the between-fold term", so a correct implementation fails it whenever
$s_v \ne 0$, which is every draw.

**Fix:** Drop "conservative at finite n" and state the identity above. Under C3 both extra terms
vanish. W-e1 rebuilds both terms and asserts the difference to solver tolerance. Keep the
nonzero requirement on both: a draw whose fold rules differ ($\psi_v$ spread) and whose per-fold
scores $s_v$ are not zero (already true under one pooled $\varepsilon$). Add a mutation that
drops the cross term and fails.

### 2. MAJOR (PR F): the record, the summary and `learned_rule_truth` assume the fold-evaluated report

**Location:** §2 "Code", §3 "Code".

**Problem:**
- `TMLE._fit_single` builds `result.extra["learned_rule"]` only under
  `if self.learned_rule is not None and cv_detail is not None` (`tmle.py:2153`). Its fold
  estimates come from `detail.fold_estimates`. Under `cross_fit=False`, and under
  `cv_evaluation=False` without fold targeting, `group_indices` is empty and `detail` is `None`
  (`tmle.py`, `group_indices = ... else (validation_indices if self.cv_evaluation else [])`).
  So the record, `describe()` and every reader of `LearnedRuleSplit.fold_estimates` and
  `.estimate` ("the split's fold-evaluated value") get nothing. The plan's
  "`LearnedRuleSplit` records one fold" and "`fold_weights` returns $n_v/n$" assume a record
  that would never be built.
- `cleverly.datasets.learned_rule_truth` is public and averages the fold values with
  `np.mean`, a $1/V$ weighting. On a stacked fit with unequal folds it returns the wrong target
  without any error. Its docstring describes fold rules only. The plan does not mention it.
- Under `weights=` the stacked point is $\sum_v (W_v/W)\psi^*_{nv}$, with $W_v$ the weight mass
  of fold $v$, not $n_v/n$. The plan's `fold_weights` $= n_v/n$ is right only for unweighted
  rows.

**Fix:** In §2 and §3 "Code", build the record from the nuisances and the targeted fit for every
scheme, not from `cv_detail`. Under the stacked scheme, compute each fold's mean of
$\bar Q^*$ over its validation rows for the record and say that it is descriptive. Under the
in-sample scheme, record one pseudo-fold. Make `fold_weights` read $W_v/W$ (which is $n_v/n$
without weights), and add a weighted case to W-e2. Generalize `learned_rule_truth` to the scheme
weights, or refuse non-fold-evaluated fits by name, and test either choice. Also state that
`_combine_repeats` already takes the mean for any learned-rule fit (`tmle.py:2363`, `:4963`). The
remaining work is the variance rule of the averaged stacked curve, $n^{-2}\sum_i\bar\phi_i^2$ with
each split's curve centred at its own pooled estimate. Say that, rather than "must use
`aggregate="mean"`".

### 3. MAJOR (PR F): the (e) cluster cell does not draw outcome-dependent sizes

**Location:** §3 "Study", and "If the cluster cell shows the stacked fit supported at unequal
sizes, the key drops `unequal_clusters`".

**Problem:** The plan motivates the stacked report by the ratio bias of the fold-evaluated point.
The shipped contract places that bias only where cluster sizes depend on the outcome
(`cv-tmle.md`, "Use the stacked report ... when cluster sizes depend on the outcome"; at 200
clusters in 5 folds the fold-evaluated bias is 0.13 SD, the stacked 0.02). The cell draws sizes 5
to 15 with an outcome random effect but does not tie the size to the random effect. It therefore
measures non-informative unequal sizes. A pass there cannot justify dropping `unequal_clusters`
for outcome-dependent sizes. The rule "if it passes, change the key" is also a post-run code
decision, so it must be declared before the run.

**Fix:** Draw the cluster size from the random effect, for example size increasing in $b_j$, with
the dependence declared on the curve scale and the fold-evaluated ratio bias at the declared J
and V rebuilt by `test_fold_evaluated_ratio_bias.py`'s method before the run. Declare in the
design that the stacked scheme keys `unequal_clusters` unless this gated cell passes. Add the
fold-evaluated fit of the same draws as a reporting row, so the bias difference that motivates
the scheme is published. Also decide the stacked fold-targeted composition explicitly (admitted
experimental, with its estimand stated) rather than "whatever the shared rules allow".

### 4. MAJOR (PR F): (a) conditions, remedies and the in-sample label

**Location:** §2 "Source and licence", "Code", "Witnesses", Q4.

**Problem:**
- The licence states $R_1 = 0$ with known $g$ and Cor 2 for an MLE $g$, but it gives no
  condition for the default case, an adaptive $g$ fitted in sample. Thm 5's $R_1$ is then the
  product remainder, and it needs the C4 first branch (a product rate), with $g_n$ inside the
  Donsker class too.
- Removing "no in-sample fit" from `LEARNED_RULE_REMEDY`, `_LEARNED_RULE_METHOD_CLAUSE`
  (`crossfit.py:113`) and `_in_sample_offer` would restore the shared remedy "fit in sample with
  cross_fit=False". On a learned-rule fit that remedy changes the estimand from the fold average
  to $\Psi_{d_n}$. A remedy that silently switches the target conflicts with `CLAUDE.md`
  ("do not silently return a convenient approximation to a different estimand").
- W-a4 cannot fail. The shipped curve never carries a $g$ term, with or without
  `treatment_probabilities=` ($D^* = H(Y-\bar Q^*)+\bar Q^*(d,W)-\psi$). "Has no $g$ term" holds
  for every fit, and an exact-law variance match at the truth is blind to $H$.
- W-a3 checks a value floor between $\Psi_{d_n}$ and the fold average. Both rules converge to
  $d_1$, so that value gap is of order $1/n$ on most draws. Rule L4 compares rules, not values.
- Control (i): a fully grown tree on a binary $Y$ predicts 0 or 1. The logistic fluctuation then
  meets clipped boundary predictions, and replicates may error or warn rather than under-cover.
  A control that fails by crashing is not a calibration control.
- The omitted-variable bound: the (n) reason for withholding limits ($V-1$ rules read their
  training rows) does not apply at $V = 1$. The in-sample limit needs C5a, which (a) already
  assumes.

**Fix:** Add the $R_1$ condition (C4 first branch, Donsker for $g_n$) to the (a) condition table.
Every remedy that offers an in-sample fit to a learned-rule caller names the target change: "fit
the value of the full-sample rule with cross_fit=False, a different target". Replace W-a4 with a
witness that the supplied probabilities enter $H$: a mutation that substitutes the estimated $g$
moves the point by a declared amount on a fixed draw. Replace W-a3's value floor with a rule
witness: on a fixed draw, the full-sample rule and at least one fold rule disagree on a declared
share of grid points, and the fold-rule harness is refused by rule L4. For control (i), declare an
interpolating learner with probabilities clipped inside $(0,1)$ (for example a tree with
`min_samples_leaf=1` and the fit's `q_bounds`, or 1-NN probabilities clipped at 0.01), and
count errors in the pilot. Either publish the in-sample bound's limits under C5a, or state why
they are withheld. For the label, see Q4.

### 5. MAJOR (PR G): the (c) blocked claim, the control and the support key

**Location:** §4 "Source and licence", "Study", "Code".

**Problem:**
- The plan blocks the Cor 3 route for contrasts because "the variance of a difference need not
  be" conservative (SR (c), the session's inference). For $g$ an MLE in a correct model, each
  estimator's curve is $D_j - \Pi(D_j\mid T_g)$, the projection argument behind Cor 2 and the
  shipped known-mechanism table (`point-treatment-tmle.md`, "maximum likelihood in a parametric
  model that contains $g_0$"). The projection is linear, so the contrast's curve is
  $(D_L-D_K)-\Pi(D_L-D_K\mid T_g)$, and
  $\mathrm{Var}(D_L-D_K)\ge\mathrm{Var}$ of that curve. The reported contrast variance is
  therefore conservative on the same route. The claim does not lack theory. It needs one
  paragraph, plus a check that Cor 3's $D_g$ has that projection form.
- The study has no deliberately invalid inference control. The untargeted plug-in is a bias
  control. The independent SE $\sqrt{se_L^2+se_K^2}$ over-covers when the two curves are
  positively correlated (they share the rows the rule treats), so it cannot be the control that
  must fail.
- `point_key` reads one axis. `TMLE._axis` returns `"learned_rule"` whenever `learned_rule=` is
  set (`tmle.py:3617`), so `_point_families` gives `{P11}` for a fit that also reports known
  regimes and contrasts. Until G registers rows, the wave-1 rows `T24`, `T37.*` and `T38` would
  label those contrasts "supported" with no contrast evidence. The plan's "contrasts with weights,
  clusters ... read experimental" also depends on a key difference that does not exist.
- The plan says nothing about simultaneous bands. After G, a band over a learned value, known
  regimes and contrasts is reached without strata (the comment at `tmle.py:2214` says several
  estimates reach there only with strata).

**Fix:** Either write the projection step and gate the `misspecified_limit` contrast cell (check
Cor 3's $D_g$ in the PR, and keep the cell reporting if the form differs), or keep it reporting
and change the stated reason to "Cor 3's $D_g$ form not read". Add a must-fail inference control,
for example $|se_L-se_K|$ (correlation 1), pilot-checked for under-coverage power. Add a key
qualifier such as `known_regimes`, or the P5 or P6 family beside P11, so wave-1 rows never cover
a contrast fit. Admit the band by the same joint-normality argument with a witness, or refuse it
by name. Say what `reference=` naming the learned rule itself does. Write down that a known regime
in a learned-rule fit with `repeats > 1` reports the mean, while the same regime fitted alone
reports the median.

### 6. MAJOR (PR I): the (f) control cannot be powered on `misspecified_limit`, and (f) has no invalid-inference control

**Location:** §6 "Study" ("the n is chosen so the gap is at least 3 SE, from W-f2").

**Problem:** I computed the gap on the shipped law (`_learned_rule_law.py`: blip
$0.8W_1+W_1^2-0.3$, `outcome_learner()` limit fitted on $10^6$ rows, 4,001-point grid). The rules
$d_1$ and $d_0$ disagree on 14% of $W$, but $\Psi_{d_0}-\Psi_{d_1}=0.0057$. The value is
first-order flat at the optimum, so a large disagreement costs little. The influence-curve SE at
n = 2,000 is 0.0148, so the gap is 0.38 SE, and 3 SE needs n ≈ 123,000 with a refit per
replication. Lesson R1 of the wave-1 re-review (the 0.1 SE weights gap) recurs. Separately, the
coverage claim has no deliberately invalid inference control (method-benchmarking: "coverage ...
includes deliberately invalid inference"). The target-mismatch cell is not one.

**Fix:** Before declaring, build a dedicated wrong-limit law where $d_1$ and $d_0$ differ on a
large-blip region. One example is an even blip such as $W_1^2-0.5$ with a scaled amplitude, where
the main-terms limit treats nobody. Size it from W-f2 at n ≤ 5,000, and disclose the margin.
Add the shrunken-SE (or `noise_control`) invalid-inference control. Also: the per-replication
regret $\Psi_{d_0}-\tilde\psi_{0n}$ needs the refit truth, so "no refit truth" is wrong for that
column. State the margin exponent of `non_exceptional` (the blip density at 0), which the R2 rate
of Lemma 1 needs. The `exceptional` law has $b\equiv 0$, so every rule has the optimal value and
the cell repeats the boundary study's exceptional row. A partially exceptional law (blip zero on a
set of positive mass) is the informative reporting cell. Tie the Sec 5.1 swapped-split warning to
the `repeats > 1` admission in the contract.

### 7. MAJOR (PR J): rule learners under `intermediate=` would learn the wrong blip; nuisance work is missing

**Location:** §7 "Refusals" ("Weights, clusters, rule learners read experimental"), "Code".

**Problem:**
- The shipped pseudo-outcome is $(2A-1)/g\,(Y-\bar Q(A,W))+\bar Q(1,W)-\bar Q(0,W)$
  (`learned.py`, `LearnedRule` docstring). The A-blip at $Z=z$ needs
  $1\{Z=z\}(2A-1)/\{g(A\mid W)q(z\mid A,W)\}\,(Y-\bar Q(A,z,W))+\bar Q(1,z,W)-\bar Q(0,z,W)$.
  Admitting `loss="blip"` or `"weighted_classification"` as built would return a convenient
  approximation to a different estimand without saying so.
- `fit_nuisances(fold_plug_in_rules=True)` raises when `data.has_intermediate`
  (`_nuisance.py:2088`). `_fit_outcome_by_arm` also refuses companion queries with plug-in rules.
  The CDE fit shares nuisances across levels (`nuisance.at_level`, `tmle.py:2084`) and returns
  a `TMLEResultSet` with one result per level of $Z$, not one declared $z$. The plan's "a declared
  $z$" does not match that API. Each level needs its own fold rules, record and rule L4.
- The plan defers "check first that the CDE runs on the fold-evaluated engine". I found no
  refusal of a complete-outcome, cross-fitted, fold-evaluated CDE in `tmle.py` or `composite.py`.
  The path runs, but its only support row (`T30`, `cde-tmle`) and both CDE studies are in sample
  with missing outcomes (`cde_tmle_properties.py`, `cross_fit=False`). W-j1 therefore reduces to a
  path with no study.

**Fix:** Refuse rule learners with `intermediate=` (a new residual), or define the CDE
pseudo-outcome with its own W-g4-style exact witness and a mutation that drops $1\{Z=z\}/q$. Add
the per-level fold-rule work to "Code". State the per-level API and record. Resolve the
fold-evaluated question in the plan now: it runs, so (j) does not depend on (e). Either add a
known-rule fold-evaluated CDE cell to J's study, or state that the learned cells are the first
evidence for that path. For the must-fail control, use an inference control such as the curve
without the $1\{Z=z\}/q$ factor, beside the untargeted plug-in. List the X28 refusal that a
learned-rule CDE with `strata=` meets under `cv_evaluation=True`. Say whether the omitted-variable
bound runs on a CDE learned rule.

### 8. MAJOR (PR K): missing (b) refusals, the variance sentence and the n_folds = 1 reason

**Location:** §8 "Code", "Source and licence".

**Problem:**
- LTMLE combines repeats by the median (`longitudinal/estimator.py`, `median_estimates`, "With two
  or more, `estimates` holds their median"). A learned regimen with `repeats > 1` would report the
  median over splits, which estimates no defined parameter (wave-1 (i)). It is not in the refusal
  list. Weights, `id=`, simultaneous bands, `ratio_trim`, declared node bounds, the one-step
  targeting option, and the truncation and refit surfaces are not listed either way.
- "Variance: the uncentred mean of squared fold curves (pooled mean exactly 0)" mixes two
  constructions. JCI App B centres each fold curve at its fold estimate and averages uncentred.
  LTMLE's pooled report, whose target the plan adopts, centres at the pooled estimate, as in
  (e).
- "`n_folds=1` (no source read for the in-sample two-node value)": JCI is natively two-time-point
  (SR (b)), so Thm 5 covers the in-sample two-node value. The refusal is fine, but its reason is
  "not built", not "no source".
- IJB 2.2 and 3.2 ask for $d_{A(1)}$ nested inside each training fold of the cross-validated
  selector that learns $f_1$. W-b2 tests outer-fold locality only. That suffices for plug-in
  Q-learning with a fixed regression. It does not suffice when `pseudo_learner` is a
  `SuperLearner`, whose internal CV risk would then read $d_{A(1)}$ trained on its own
  validation rows.

**Fix:** Add `repeats > 1` to the refusals (or the mean rule with a W-i1-style witness), and
decide each listed composition explicitly. State the variance as the stacked curve centred at the
pooled estimate, and add a W-b5 identity for it. Reword the `n_folds=1` reason. Either refuse a
`SuperLearner` pseudo-learner for node 0, or nest $d_{A(1)}$ in its inner folds with a locality
witness. Note that `plan.masks(data)` is built once per regimen from one arm assignment, while a
learned regimen's arms come from each row's fold. Put that in "Code".

### 9. MAJOR (PR H): the (d) margin must be declared at each cell's limit

**Location:** §5 "Study".

**Problem:** C3 is a no-tie condition on the limit $\bar Q_1$ of the learner, not on
$\bar Q_0$. The gated cell "a learner missing a quadratic term, $g$ correct" has a different
limit, whose argmax can lose an arm entirely or tie on a set of positive mass. Declaring "each arm
optimal on a declared share with a declared top-two margin" from $\bar Q_0$ does not establish C3
for that cell. W-d2 also reads the shares from population quadrature of the true law only.

**Fix:** Compute the population limit of each cell's learner (as wave-1 W-k1 did) and declare
the per-arm shares and the top-two gap distribution of that limit. Disclose the weak-margin
diagnostic for both cells. Confirm that W-d4's `Rule(..., rule_kind="known")` on three arms runs
on the fold-evaluated regime path, and that the declared categorical treatment learner is a
correct multinomial model, since the cell's licence needs "$g$ correct".

### 10. MINOR: (e) re-checks and the stratified stacked target

**Location:** §3 "Refusals".

**Problem:** "Stacked with strata: the shipped stacked stratified fit, admitted experimental"
names no stratum target. Under the stacked scheme, stratum $s$ estimates
$\sum_v (n_{v,s}/n_s)\Psi_{s,d_{nv}}$, a different weighting from E2's $1/V$.

**Fix:** State the stacked stratum target and check that the shipped stratified fluctuation
solves each stratum score under it.

### 11. MINOR: PR F scope and routing

**Location:** §9 item 1.

**Problem:** PR F carries two schemes, the record rewrite (finding 2), three re-check compositions
for each scheme, and one study with four kinds of cells. Under "no PR opens before its Python
study passes", one red (a) cell (the Donsker control is the riskiest) holds (e).

**Fix:** Declare per-scheme routing in the design. If an (a) cell needs a re-run under a fresh
declaration, (e) may land as PR F1 with the stacked cells alone, and (a) follows as F2. The
shared remedy texts move in F1.

### 12. MINOR: PR K size

**Location:** §8, §9 item 6.

**Problem:** PR K is the largest build of wave 2: a new declaration, per-fold rule learning inside
`untargeted_fold_recursions`, per-row plan masks, a record, refusals, a study and docs.

**Fix:** Land a result-neutral PR K0 first. It makes the fold recursions return each fold's node
predictions at both arms and accepts per-row arm assignments. Its existing study hashes stay valid,
declared in `provenance-revisions.md` if any module hash moves. PR K then adds the learned regimen
on top.

### 13. NIT: (f) declaration shape

`LearnedRule(target="optimal")` puts an estimand choice on the rule declaration. A typed estimand
beside `LearnedRuleValue` with its own parameter name (for example `ey_optimal_rule`) would keep
the name honest in every report, and the support family would differ by construction rather than
by a qualifier.

### 14. NIT: docs lists

§4 to §8 "Docs" omit `_support_rows.py`, the method-evidence page, `index.md` row 27 and the
prose ledger, which §9 says every PR edits. Name them in each section so the brief for each runner
is complete.

## What I checked and found correct

- Section 0 facts: 13 rows in `refuse_learned_rule_composition`. Row 8 cites X28, not X11. The
  cited lines `tmle.py:461`, `:3388`, `:3928`, `crossfit.py:113`, `_strata.py:557` and
  `interventions/base.py:675` say what the plan says. The support key carries the scheme and
  `arms{K}`.
- (a) target $\Psi_{d_n}(P_0)$ and the Thm 5 conditions, including the $\to 0$ correction of (12).
- (e) point and target: under one pooled $\varepsilon$ the plug-in equals the one-step, and the
  point is $\sum_v(n_v/n)\psi^*_{nv}$ (unweighted), as polle Alg 4.
- Decision 7 re-checks: (a) one fold with weights, clusters or strata (admitted experimental;
  strata with `id=` stays refused); (e) the mean rule for repeats (W-e3) and row 11 kept with
  `id=`; (c) a contrast beside `repeats > 1` (mean on both sides, W-c3). Each is handled. Findings
  2 and 5 add the code and key consequences.
- (d) argmax with ties to the lowest code reduces to the binary $1\{\text{blip}>0\}$ rule (W-d1).
  Refusing rule learners at $K>2$ follows SR (d).
- (f) deferring the AoS online estimator is right. It is another estimator, and its theory is
  for exceptional laws.
- (j) estimand, identification (no intermediate confounders), clever covariate and positivity at
  $z$ match SR (j) and the shipped CDE.
- (b) the shipped cross-fitted LTMLE (Díaz et al. 2023, Sec 5.2) runs a full untargeted
  recursion per fold on its training rows, so per-fold backward Q-learning fits without leakage.
  Pooled targeting per node matches JCI App B.
- PR order: F, G, H, I, J, K is consistent. J does not need (e) (finding 7). K's dependence on J
  is wording only.

## Decisions for Eric

**Q1, scope of (c): agree.** Ship the learned rule beside known regimes, spell a static arm
`Static(a)`, and move another axis to (c2). One fluctuation cannot solve two axes' scores, and no
source gives that. Take finding 5 with it. The contrast's conservative variance on the MLE-$g$
route follows by linearity of the projection, so that claim need not stay blocked.

**Q2, scope of (f): agree to defer the online estimator to (f2), but reconsider the estimated-$g$
refusal.** The decomposition
$\hat\psi-\Psi_{d_0}=(\hat\psi-\tilde\psi_{0n})+(\tilde\psi_{0n}-\Psi_{d_0})$ splits the error into
the shipped learned-rule claim (C4, including Cor 3 with estimated $g$) and the regret. The regret
is a property of the rules alone, at most 0, and $o_P(n^{-1/2})$ under the margin and rate
conditions of Lemma 1, none of which involves $g$. So estimated $g$ is a short package step, not
missing theory. Either admit it as experimental with that step written in the contract, or keep
the refusal with the reason "not yet reviewed" and track it as its own residual (f2a), apart from
the online estimator (f2b). Either way, finding 6 must be fixed before the study is designed.

**Q3, split (j) from (b): agree.** (j) runs on the point-treatment engine, and its fold-evaluated
path already runs (finding 7), so it can land right after G to I and does not wait on (e).

**Q4, label for in-sample (a) fits: neither A nor B as written; prefer option C.** Option A labels
an in-sample fit "supported" whatever its learner. The study's own control (i) is an
interpolating learner fitted in sample that must fail, so A would label "supported" the
configuration the study shows failing. B is consistent but discards evidence for the parametric
case that the study measures. Option C: key the in-sample learned-rule fit by
`learner_family(outcome_learner)` (and the rule learner's family), as `_adaptive_iptw_learners`
already does in `_support.py`. The study row then covers parametric learners, where C5a holds.
An adaptive in-sample learner reads experimental, with a warning that names cross-fitting.
"The support key does not see the learner" is true of classes, but the key already carries a
learner family where a theorem needs one.

## Rev 2 re-review

Checked rev 2 (568 lines) against findings 1 to 14 and Q2 and Q4, and read the new text for
problems it introduces. Main is still d2a7fe7.

### Verdict: APPROVE WITH CHANGES

Rev 2 resolves every finding. Section 11 maps each one to a fix, and each fix is in the body
where the table says. Splitting F into F1 (e) and F2 (a) with separate studies is better than
the fix I asked for. Refusing the (c) band instead of admitting it is acceptable: it is explicit
and carries a residual. I checked the new (f) control law on the shipped base law. With
$b = c(W_1^2-0.5)$ and the main-terms `outcome_learner()` limit, the gap $\Psi_{d_0}-\Psi_{d_1}$
is 0.016, 0.031 and 0.045 at $c = 1, 2, 3$. A gap of 3 SE then needs n ≈ 16,900, 4,400 and
2,100. So $c \ge 2$ meets the "n at most 5,000" rule. Four small items remain. None blocks
F1. R1 must be fixed before the F2 design is declared.

### R1. MINOR (F2): the clipped-tree control names `q_bounds`, which a binary outcome refuses

**Location:** §3 Study, first control that must fail.

**Problem:** `TMLE._scaler` raises `ValueError("q_bounds does not apply to a binary outcome")`,
and the shipped law has a binary $Y$. The control as written cannot run.

**Fix:** Clip inside a wrapper learner whose `predict_proba` returns values in [0.01, 0.99], or
use the fit's `nuisance_bound=0.01`. Declare which one, and have the pilot count errors as
planned.

### R2. MINOR (F2): scope the learner-family key to the in-sample scheme

**Location:** §3 "Label (option C)".

**Problem:** "The key gains `outcome_learner_family` ..." does not say which scheme. Every wave-1
learned-rule study fits `outcome_learner()`, a `Pipeline`, which `learner_family` reads as
adaptive. If the new options key every learned-rule fit, then `T24`, `T37.*`, `T38` and the
(g) and (m) rows (declared with default options) stop matching their own studies' fits. Those
fits would read experimental without any evidence changing.

**Fix:** Add the family options only when the scheme is `in_sample`. A unit test should show that
a wave-1 study's fit keeps its row. Alternatively, mark the studies' shared `outcome_learner()`
class parametric and re-declare those rows' options, but that is a provenance change and is not
needed.

### R3. MINOR (I): the (f) refusals cite a residual that holds something else

**Location:** §6 Refusals, "Refused with (f2b): `weights=`, strata, and contrasts".

**Problem:** (f2b) is defined in §1 as the AoS online estimator. The tilted-law optimum, strata
and optimal-value contrasts are not part of it, so a reader who follows the roadmap link finds
the wrong work.

**Fix:** Either define (f2b) in §1 as "the online estimator, and the optimal value with weights,
strata or contrasts", or open a separate residual (f3) for the three compositions.

### R4. NIT: wording in (f) and (b)

- §6: under $c(W_1^2-0.5)$ the main-terms limit treats nobody ($d_1$ treated share 0.000 at every
  $c$ I checked), not "one side only". Its limit blip is a nonzero constant, so C3 holds at the
  limit. State that and the declared $c$.
- §8: the licence says to nest $d_{A(1)}$ inside "each inner fold of any cross-validated
  selector", but the refusal table refuses those selectors. Keep the refusal, and change the
  licence sentence to say the selector is refused for that reason.
- §8: `ratio_trim` and declared node bounds are "admit". Say "admit, experimental", because no
  learned-regimen cell measures them, and a trimmed ratio changes the estimator even when the
  target stays the same.
- §2: with `weights=` the stacked variance is the weighted form of
  $n^{-2}\sum_i (Z_i-\hat\psi)^2$. Write it that way, since W-e2's weighted case reads it.

### Decisions E1 and E2

**E1:** agree. Keep (b) in X11 as K0 then K, last. K0 is result-neutral, and the source covers
two nodes.

**E2:** agree with admitting estimated $g$ as experimental on the regret decomposition. The
gated cells keep known $g$. The contract must state that the first term rests on the shipped C4
or Cor 3 claim, and that the regret term needs the Lemma 1 margin and rate conditions.
