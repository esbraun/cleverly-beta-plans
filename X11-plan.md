# X11 plan: learned-policy follow-ups (rev 2.1)

Rev 2 applies every finding of `reviews/x11/X11-plan-review.md` (REVISE: 1 blocker, 7 majors, 7 minors, 2 nits). Section 6 maps each finding to its fix. Rev 2.1 applies the rev 2 re-review (APPROVE WITH CHANGES, R1 to R9; section 7).

Row: TRACKER row 37, milestone B5 (later beta releases). Owner: cloud thread 6siw1b
("Deliver learned-policy follow-ups (X11)"). Eric chose to start it on 2026-10-30 14:08Z.
Roadmap text: `docs/roadmap.md`, "X11. Learned-policy follow-ups" (main df13329).

## 0. Where the code stands

`TMLE(learned_rule=LearnedRule())` (typed spelling `LearnedRuleValue`) estimates
$\tilde\psi_{0n} = V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$ with $d_{nv}$ the plug-in rule of the outcome
regression fitted on fold $v$'s training rows (JCI 2015, Section 7 and Appendix B; Montoya et al.
2023b). It reuses the regime fluctuation with one pooled $\varepsilon$ and the fold-evaluated
report (`cv_evaluation=True`). `refuse_learned_rule_composition`
(`src/cleverly/interventions/learned.py`) refuses 14 compositions in a fixed order; 10 of them cite
X11 parts (rows 2, 4, 6 to 13; F27 holds rows 1, 3, 5 and 14). Evidence: gated study `learned-rule-cvtmle` (laws `non_exceptional`,
`misspecified_limit`, 6,000 replications at n = 2,000, coverage 0.9465 / 0.9413) and reporting
study `learned-rule-cvtmle-boundary`. Shared law and truth harness: `tests/studies/_learned_rule_law.py`
(per-replication data-adaptive truth by refitting each fold's learner and integrating on a
4,001-point grid; rule L4 refuses a replication whose refit rule differs from the fit's).

What the fold-evaluated engine already ships for other targets, and so what each wave-1 part
reuses:

| shipped on the fold-evaluated engine | where |
| --- | --- |
| observation weights normalised inside each validation fold | `estimators/tmle.py` (`cv_evaluation=True` branch), `cv-tmle.md` "The algorithm as implemented" |
| `id=`: whole-cluster folds, centred cluster-total fold variance, $t$ reference below 40 clusters with $\min(J-2, J-V)$ df, refusal of a fold with 1 cluster | `cv-tmle.md`, `tests/unit/test_fold_evaluated_cluster_variance.py` |
| `targeting_scheme="fold"`: one fluctuation per validation fold | `cv-tmle.md` Variations |
| `repeats`: median rule only, no mean option | `cv-tmle.md` "The repeat rule is median-only" |
| strata: refused with `cv_evaluation=True` (X28) | `TMLE` preflight, the "baseline strata are not implemented with cv_evaluation=True" refusal |
| omitted-variable bound on the regime axis (X82 part G) | `sensitivity/omitted_variable.py` |

## 1. Readiness of each part, and the waves

| part | refused request | readiness | wave | PR |
| --- | --- | --- | --- | --- |
| (h) fold-specific targeting | `targeting_scheme="fold"` | published support, read first-hand (Montoya 2023b, 3.2 Step 2(c), 4.2) | 1 | A |
| (k) observation weights | `weights=` | natural extension (chain rule with a known weight) | 1 | A |
| (l) clusters | `id=` | natural extension (cluster as unit; F28 few-cluster rules) | 1 | A |
| (i) mean over a fixed number of splits | `repeats` > 1 | natural extension (linearity over a common limit, C3) | 1 | B |
| (g) blip and weighted-classification rule learners | no request reaches it | published support, read first-hand (Luedtke and van der Laan 2016 IJB, 4.1-4.3) | 1 | C |
| (n) omitted-variable bound | the bound on a learned-rule fit | natural extension after X82 part G (shipped) | 1 | D |
| (m) baseline strata | `strata=` | natural extension after X28 | 1 | E1 (X28), E2 ((m)) |
| (a) one rule fitted on all rows | `cross_fit=False` / one fold | published support; pending source read (JCI Section 6, Theorem 5) | 2 | F |
| (e) stacked doubly robust score evaluation | `cv_evaluation=False` | published support; pending source read (polle, Algorithm 4) | 2 | G |
| (c) contrast with a known regime or an arm; a learned rule beside another axis | `learned_rule=` beside `interventions=` etc. | source audit (JCI Theorem 6 by linearity; Eligibility step) | 2 | H |
| (d) categorical treatments | more than two arms | source audit (polle Section 3.4) | 2 | I |
| (f) the value of the optimal rule | none | published support; pending source read (Luedtke and van der Laan 2016 AoS; JCI 7.2) | 2 | J |
| (b) learned longitudinal regimens, with (j) controlled intermediate | `DynamicRegimen(rule_kind="estimated")`, `intermediate=` | published support at two time points; pending source read; (j) source audit | 2 | K |

Wave 1 needs no source read and starts now. Wave 2 starts part by part as the source reads come
back (requested from the research session through the coordinator, 2026-10-30). Each wave-2 part
gets its own plan section (rev 2+) written from the read, reviewed, then built.

PR order: serial, A -> B -> C -> D -> E1 -> E2. Every PR edits `interventions/learned.py`, the
"Learned rules" section of `point-treatment-tmle.md`, the X11 table of `docs/roadmap.md`,
`_support_rows.py`, `technical-reference/index.md` row 27 and the prose ledger, so no two can merge
in parallel without conflicts. D follows C because its rule matrix must cover C's learners. PR A
removes every numeric refusal-row reference in prose (`learned.py` docstrings, `tmle.py:1284`,
`test_learned_rule_refusals.py`, the doc's "rows 10 to 14"), keeping only the table order, so
later PRs do not renumber prose. `LEARNED_RULE_CONFIGURATION` is updated in PR A (fold targeting)
and PR B (repeats). Each PR deletes the refusal rows it lifts, the X11 part entries it delivers
in `docs/roadmap.md`, and the `_X11.format(part=...)` text that named them.

Every PR follows the project cycle: implementation, implementation review (Opus medium),
remediation, study design review (Opus medium), run in a Sonnet runner thread from a mechanical
brief, post-run reading, registration, PR, green CI, admin merge. No PR opens before its Python
study passes and is committed.

## 2. Wave 1 contracts

### 2.1 PR A: fold targeting (h), weights (k), clusters (l)

These three lift refusals onto constructions the fold-evaluated engine already runs for arm and
regime targets. The learned-rule path differs only in that the regime density is the fold-local
one-hot rule.

**(h) fold targeting.** Each validation fold $v$ fits its own $\varepsilon_v$ on its own rows with
clever covariate $H_i = 1\{A_i = d_{nv}(W_i)\}/g_{nv}(A_i\mid W_i)$; $\psi^*_{nv}$ is the mean of
$\bar Q^*_{nv}(d_{nv}(W_i), W_i)$ over fold $v$; the report is $V^{-1}\sum_v \psi^*_{nv}$, and the
variance is $V^{-2}\sum_v n_v^{-2}\sum_{i\in v} D_i^2$. Sources: Montoya 2023b, Section 3.2 Step
2(c) (update "on persons in the validation set") and Section 4.2 (variance
$(1/V)\sum_v \sigma^2_{n,v}$ at equal folds), as `references.md` records. The step from JCI
Theorem 6 (stated with Appendix B's pooled $\varepsilon$) to a per-fold $\varepsilon_v$ is the
package's own: each fold's score is solved exactly, so each fold's remainder is the fold's own
second-order term under C3 to C4, and the pooled-score cross term is absent. Conditions C1 to C5
unchanged.

Witnesses:
- W-h1 (exact, nonzero): on a fixed draw, each fold's targeted score $\sum_{i\in v} H_i(Y_i - \bar Q^*_{nv})$ is below the solver tolerance; on the same draw the pooled scheme leaves a per-fold score above a declared floor in at least one fold. This also serves as the mutation: forcing the pooled $\varepsilon$ into the fold path fails W-h1.
- W-h2 (reduction): a stub outcome learner whose blip sign is exactly $\mathrm{sign}(W1)$ in every fold, so every fold learns $d(w) = 1\{W1 > 0\}$ (not "treat all", so a row-misalignment bug shows). `TMLE(learned_rule=..., targeting_scheme="fold", cv_evaluation=True)` equals `TMLE(interventions=[Rule(d, rule_kind="known")], targeting_scheme="fold", cv_evaluation=True)` in point and SE on the same `split_plan`.

**(k) observation weights.** Known, fixed observation weights $w_i$. Target: the fold-average
value in the tilted law $P_{0,w}$ that the shipped weighted contract defines
(`point-treatment-tmle.md`, "Weights, strata, and clusters"):
$\tilde\psi^w_{0n} = V^{-1}\sum_v \Psi_{d_{nv}}(P_{0,w})$ with $\bar Q_{0,w}$. The rule learner
reads the weights: $d_{nv}$ is the plug-in of the fit's own weighted $\bar Q_{nv}$, which the
shipped weighted fit already fits, so no second outcome fit enters. The contract says this choice
matters only when $\bar Q$ is misspecified or $w$ depends on $Y$; otherwise weighted and
unweighted blips share a limit. `RULE_CLASS` gains the clause. Fold estimate, fluctuation and
variance follow the shipped weighted fold-evaluated fit (weights normalised inside each validation
fold, `_validation_weights`). C6 becomes: iid rows with known bounded weights (no condition on
$w$ given $(A, W)$). Estimated weights (`CausalData.weight_spec.estimated`) are refused with a new
data row citing X11 (k).

Witnesses:
- W-k1 (nonzero): law `misspecified_limit` fitted with `outcome_learner()` (which lacks $W1^2$) and weight $w = 1 + 1.5\cdot 1\{W1 > 0\}$. The weighted and unweighted population projections of the blip give limiting rules that disagree on a share declared from the projections before any run (computed in the witness module by population quadrature). The fit's rule equals the weighted refit rule.
- W-k2 (smoke): constant weights reproduce the unweighted fit (normalisation removes the constant; kept as a smoke test only).
- W-k3 (fold-local normalisation, nonzero): frozen rule and the same nuisances injected into the fold-evaluated step, weights constant within each fold and different across folds. Fold-local normalisation gives the unweighted point and SE; the global-normalisation mutation changes the SE.
- W-k4 (Gateaux): the weighted curve matches a numerical Gateaux derivative of the frozen-rule weighted functional on a discrete law (pattern of `tests/unit/test_influence_gateaux.py`).
- W-k5 (mutation): fitting the rule unweighted with a weighted fluctuation moves the treated share by more than the declared disagreement share minus a tolerance, on a fixed draw of 400,000 rows (or at the population level). The re-review measured the disagreement at 1.7% of rows (2.5% in the weighted law) and the value gap at 0.0017, about 0.1 SE at n = 2,000, so the choice is shown at unit level only, not by a coverage control.

**(l) clusters.** `id=` makes the cluster the unit. Folds move whole clusters
(`random_partition(cluster=...)`, shipped), so each fold's rule is learned on training clusters
only. The fold variance is the shipped centred cluster-total rule, and below 40 clusters the
$t$ reference with $\min(J-2, J-V)$ df applies (F28). Target unchanged (row-level mean). Labels:
equal cluster sizes carry the supported label (the fold-evaluated ratio bias vanishes there,
`test_fold_evaluated_ratio_bias.py`); unequal sizes carry the experimental label with the shipped
ratio-bias warning. C6 becomes: iid clusters, $J \to \infty$ with bounded cluster sizes, a fixed
number of folds, at least 2 clusters in every validation fold (shipped refusal). The contract
notes that a cluster random effect marginalised out makes a main-terms learner misspecified for
$\bar Q_0$; inference then rests on the C4 Corollary 3 route with $g$ correct.

Witnesses:
- W-l1 (nonzero): cluster random effect; on the witness draw the clustered variance exceeds the row variance by a declared factor. The intra-cluster correlation is declared on the influence-curve scale (computed from the law by quadrature), not on the latent scale.
- W-l2 (identity): clusters of size 1 with the same `split_plan` as the row fit. The point equals the row point; the SE equals the row SE after the stated $J_v/(J_v-1)$ factor and per-fold centring, rebuilt in the test.
- W-l3 (fold locality): no training cluster of fold $v$ appears in fold $v$'s validation rows.
- W-l4 (mutation): row-level variance under clusters under-covers in the study's necessity cell.

Refusal-table edits: rows 7 (weights), 8 (id), 12 (fold targeting) go. New data row: estimated
weights, citing a residual roadmap part X11 (k2) "estimated observation weights" that PR A adds
when it deletes part (k). `strata=` with `targeting_scheme="fold"` keeps its X61 (b) refusal
(the `TMLE` preflight's strata-with-fold-targeting refusal), tested in PR A. A weighted clustered fit is admitted with the experimental label
(no study cell). Prose row numbers are removed (section 1).

### 2.2 PR B: mean over splits (i)

`repeats=R > 1` on a learned-rule fit reports the mean, never the median. The median is refused
because it targets no defined parameter (definitional refusal, kept), not because it would
under-cover: under C3 the median and the mean differ by $o_P(n^{-1/2})$. Each split $r$ has its own
target $\tilde\psi^{(r)}_{0n}$; the reported target is
$\bar\psi_{0n} = R^{-1}\sum_r \tilde\psi^{(r)}_{0n}$.

Estimator: $\hat\psi = R^{-1}\sum_r \hat\psi_r$. Each split satisfies
$\hat\psi_r - \tilde\psi^{(r)}_{0n} = n^{-1}\sum_i \phi_{r,i} + o_P(n^{-1/2})$ with
$\phi_{r,i} = (n/(V n_{v_r(i)}))D_{r,i}$ (Theorem 6 per split). By linearity over the fixed $R$,
$\hat\psi - \bar\psi_{0n} = n^{-1}\sum_i \bar\phi_i + o_P(n^{-1/2})$, $\bar\phi_i = R^{-1}\sum_r\phi_{r,i}$.
Variance: $n^{-2}\sum_i \bar\phi_i^2$. By Jensen's inequality this estimate is at most the average
of the per-split variance estimates on every draw; that is a statement about the two estimates,
and the SE-ratio cell measures the true variance. With rows, the degrees-of-freedom loss from
averaging curves centred on different partitions is about $(2V - V/R - 1)/n$ and is ignored.

Clusters: `repeats > 1` with `id=` stays refused in wave 1 (new scheme row citing a residual
roadmap part X11 (i2) "the mean over splits with clusters", which PR B adds when it deletes
part (i); remedy `repeats=1`, placed after the data rows). The averaged curve loses about
$2V - V/R - 1$ cluster degrees of freedom (review finding 2), and no finite correction is derived
here.

New code: a mean rule internal to the learned-rule fit only (the shipped median rule stays for
every other target; `cv-tmle.md` "There is no mean option" gains the learned-rule exception).
`LearnedRuleRecord` gains one record per split. Surfaces with no single per-row rule under
$R > 1$ refuse with a named remedy: `freeze_learned_rule` and every frozen-rule replay
(`simulated_confounding`, the refit `refute` tests), `describe()` prints the range over splits,
the support report and `truncation_curve` refuse (remedy `repeats=1`). The omitted-variable bound
refuses $R > 1$ (it takes the median over draws, `omitted_variable.py:1111-1130`).

Witnesses:
- W-i1 (identity): the reported point equals the mean of R single-split fits at the same split seeds, bit for bit; the variance equals $n^{-2}\sum\bar\phi_i^2$ rebuilt from those fits.
- W-i2 (nonzero): on a draw, the mean and the median of R = 4 split estimates differ by more than a declared amount, so a median mutation is visible at unit level.

### 2.3 PR C: rule learners (g)

`LearnedRule(learner=..., loss="plug_in" | "blip" | "weighted_classification")`. Default
`"plug_in"` is the shipped rule, bit-identical; `learner=` with `loss="plug_in"` is refused.
Luedtke and van der Laan (2016 IJB), Sections 4.1 to 4.3 (as recorded), give the blip and
weighted-classification losses. The doubly robust pseudo-outcome below is the package's choice,
to be confirmed against the source in the PR (or kept as the package's choice and labelled so):

$\tilde D_i = \frac{2A_i - 1}{g(A_i\mid W_i)}(Y_i - \bar Q(A_i, W_i)) + \bar Q(1, W_i) - \bar Q(0, W_i)$,
with $g$ truncated by the fit's `g_bounds`, and $Y$ and $\bar Q$ on the fit's scaled $[0, 1]$ outcome
(`nuisance.scaler`).

- `"blip"`: regress $\tilde D$ on $W$ with the declared learner; rule $1\{\hat b_v(w) > 0\}$.
- `"weighted_classification"`: classify $\mathrm{sign}(\tilde D)$ with sample weights $|\tilde D|$. A learner without `sample_weight` support is refused (`supports_sample_weight`), not passed to the shipped warn-and-fit path.

Construction inside each outer training fold $T_v$: the pseudo-outcome nuisances come from an
inner cross-fit inside $T_v$ (new routine: inner partition of $T_v$ into 5 folds, random, grouped by
cluster under `id=`, weighted fits under `weights=`, with a recorded seed so rule-L4 refits
reproduce it). The inner nuisances use the fit's own outcome and treatment learner templates.
This is a rule-quality choice, not a validity condition: Theorem 6 holds for any rule that is a
function of $T_v$ with a limit. The validity hazard is reusing the outer out-of-fold predictions
(`nuisance.outcome.arms`) as pseudo-outcome nuisances, because at a row of $T_v$ those come from a
model trained on rows that include fold $v$'s validation rows. The outer fluctuation, estimate and
variance do not change.

Compositions: `loss="blip"` or `"weighted_classification"` with `weights=` (weighted inner fits
and weighted blip fit), with `id=` (grouped inner folds) and with fold targeting are admitted with
the experimental label (no study cell); with `repeats > 1` they follow PR B.

Witnesses:
- W-g1 (nonzero): on `misspecified_limit` with the main-terms `outcome_learner()`, the plug-in rule and the blip-learner rule with a basis containing $W1^2$ differ on a declared share of rows (declared from population projections); the blip rule's value is higher.
- W-g2 (exact identity): discrete $W$ with saturated learners; in each cell the blip rule is $\mathrm{sign}(\mathrm{mean}\,\tilde D)$ and the weighted-classification rule is $\mathrm{sign}(\sum|\tilde D|\mathrm{sign}\tilde D) = \mathrm{sign}(\sum\tilde D)$; they agree exactly. Mutation: unweighted classification (majority sign) differs on a declared cell.
- W-g3 (fold locality, mutation): the learned rule at fold $v$'s validation rows is unchanged when any fold-$v$ validation $Y$ is perturbed. Mutation: pseudo-outcomes from the outer cross-fitted predictions; then perturbing a fold-$v$ validation $Y$ changes $d_{nv}$.
- W-g4 (inner leakage, exact): perturbing $Y_i$ by $\Delta Y_i$ at a training row changes its pseudo-outcome by exactly $(2A_i - 1)\Delta Y_i/g_i$ (its own inner nuisances did not see it).

### 2.4 PR D: omitted-variable bound (n), point bound only

With rules frozen, the target is the linear functional
$\theta(\bar Q) = E[V^{-1}\sum_v \bar Q(d_v(W), W)]$, a stochastic regime with density
$g^\star(a\mid w) = V^{-1}\sum_v 1\{a = d_v(w)\}$ and Riesz representer $\alpha = g^\star/g$. The
fold-evaluated estimator's confounding bias is $V^{-1}\sum_v E[\Delta\bar Q\,\Delta\alpha_v] =
E[\Delta\bar Q\,\Delta\alpha]$. PR D ships the point bound with this combined representer and
withholds the limits, as the roadmap allows: $\hat\nu^2$ evaluates $V-1$ rules on rows they were
trained on (needs a Donsker-type condition C5 excludes), and targeting the limit needs a margin
rate C3 does not give. A conservative cross-fittable option,
$\nu^2_{\rm diag} = V^{-1}\sum_v E[1\{A = d_v\}/g^2] \ge \nu^2$ on validation rows only, is recorded
for later, not built.

The fit stores the $n\times V$ boolean rule matrix at fit time (each fold's rule, from the outcome
model or from PR C's rule learner, predicts every row while it is in memory), so the bound reads
stored rules and never refits; its diagonal is the realized rule (checked). Booleans, not float64
blips, to bound memory. The bound also refuses a learned-rule fit with `weights=`, `id=`, strata or
fold targeting unless X82 part G's regime bound already covers that configuration (checked in the
PR). The benchmark stays refused (its short-model refits would need the
$n\times V$ rules frozen, which `FrozenLearnedRule` does not hold). The bound refuses $R > 1$.

Evidence: no study cell (SG's regime cell O3 is licensed only without cross-fitting,
`validation/_interpretation.py:1180-1220`). Instead:
- W-n1 (identity): all $V$ rules forced equal; the bound equals the known-regime bound.
- W-n2 (exact law, nonzero): a discrete law with an omitted binary $U$ and frozen, different fold rules; the long-minus-short bias equals $E[\Delta\bar Q\,\Delta\alpha]$ for the combined $\alpha$, and the stated inequality $\sum_a g^{\star2}/g < V^{-1}\sum_v 1/g(d_v)$ holds strictly.
- W-n3 (mutation): the diagonal (own-fold rules only) representer gives a strictly larger $\nu^2$ on W-n2's law.

### 2.5 PR E1: X28, then PR E2: strata (m)

**E1 (X28).** Lifts the `cv_evaluation=True` strata refusal by a whitelist of target groups: counterfactual means and
linear arm contrasts (`ey`, `ate`) and the regime means. Every other group of the fold-evaluated
engine (nonlinear aggregates already refused under `cv_evaluation=True`, natural course, MSM,
policies, IPSI, missing outcomes) keeps a refusal citing X28. Per stratum $s$ and fold $v$:
$\psi_{s,v}$ is the mean over the fold-$v$ validation rows with $S = s$; the report is
$V^{-1}\sum_v\psi_{s,v}$; the curve normalises by the fold-local share $P_{n,v}(S=s)$; the pooled
stratified update uses fluctuation weights $1/(V n_{v,s})$ so each reported stratum score is solved
exactly. The weighted form: weights $w_i/(V \sum_{j\in v, S_j=s} w_j)$. The marginal estimate is
reported as $\sum_s \hat P_n(S=s)\hat\psi_s$ with its curve from the stratum curves; its own score
is not solved exactly under fold-local stratum weights, and the contract says so. New data refusal: a validation fold with no rows of stratum $s$ (or no row of an arm the
target reads in that stratum). `strata=` with fold targeting keeps X61 (b), tested. X28 acceptance
(roadmap): fold average of per-fold stratum plug-ins equals the reported stratum estimates; an
exact-law test of each stratum curve; a registered calibration cell. Nonzero witness: with unequal
stratum shares across folds, the global-share mutation leaves a nonzero curve mean.

**E2 ((m)).** One rule per fold, read stratum by stratum ($S \subset W$, so the plug-in rule reads
$S$; a per-stratum rule would be a different learner). The learned-rule stratified fit reuses E1's
construction with the fold-local one-hot rule density.

## 3. Wave 1 studies

One registered study per PR for A, B, C, E1 and E2 (E2 may be a cell of E1's study if both land
together; decided at design review); PR D has exact-law tests only. All reuse the law family of
`_learned_rule_law.py` and its per-replication refit truth (rule L4). Every primary cell has
n >= 1,000. Every calibration claim has a deliberately invalid inference control that must
under-cover (`method-benchmarking.md`).

| study | cells | controls that must fail |
| --- | --- | --- |
| `learned-rule-compositions` (PR A) | fold targeting on `non_exceptional`; weights on `misspecified_limit` with `outcome_learner()` and $w = 1 + 1.5\cdot1\{W1>0\}$; clusters J = 200 of size 10 with an outcome random effect (ICC declared on the curve scale), equal sizes; few-cluster property cell J = 30 of size 34 (n = 1,020) | fold targeting: untargeted fold plug-in with the misspecified `drop_w1_learner()` (the `targeting_necessity` pattern on the fold path); clusters: row-level variance (expected to under-cover). Weights: no coverage control (value gap too small, R1); W-k1 and W-k5 carry the choice |
| `learned-rule-split-mean` (PR B) | `non_exceptional` and `misspecified_limit`, R = 5 splits, rows only | invalid inference: SE = single-split SE / $\sqrt R$ (treats splits as independent; must under-cover); median aggregate is descriptive only |
| `learned-rule-learners` (PR C) | `misspecified_limit`, main-terms $\bar Q$ learner, blip learner with a $W1^2$ basis, and weighted classification | fold locality: the blip learner fitted on fold $v$'s validation rows (the `ValidationRowRule` pattern; must under-cover); a reported value-gain row versus plug-in |
| X28 / strata (PR E1, E2) | arm targets with 3 strata; learned rule with 3 strata | untargeted stratum plug-in with `drop_w1_learner()`; invalid inference: the stratum curve without the $1/P_{n,v}(S=s)$ normalisation. The global-share mutation is a unit witness only (moves the curve mean by about 1/n) |

Truth: weights integrate the tilted-law value with the known weight function on the grid; clusters
integrate the random effect out of $\bar Q_0$ by Gauss-Hermite quadrature with 64 nodes (declared).
Budgets: sized by the arm-pooled predictive rule (smallest multiple of 400 with family-wise pass
probability at least 0.95), read from pilots at declared size before queuing. Pilots measure the
rule-L4 refusal rate, which compounds with R x V refits in PR B and inner fits in PR C. Distinct
named seed streams per study. Each design goes through the Opus medium design review before any
run.

## 4. Docs

Per PR: `docs/technical-reference/point-treatment-tmle.md` "Learned rules" (the contract, the
refusal table rows, the conditions table C6), `cv-tmle.md` refusal rows, `docs/roadmap.md` X11
part entries removed as delivered, `_support_rows.py` rows for the new studies, method-evidence
pages for each new study, `technical-reference/index.md` row 27. The treatment-rules example
notebook is not edited in X11 (X69 owns doc review); if a PR changes printed output there, refit
the notebook cell and run the slow test for that stem. Prose ledger per CLAUDE.md.

## 5. Decisions taken from the review

1. (k): the rule reads the weights; the target is the tilted-law value; estimated weights refused.
2. (l): equal cluster sizes supported; unequal sizes experimental with the ratio-bias warning.
3. (i): `repeats > 1` with `id=` refused in wave 1.
4. (g): inner cross-fit kept as a rule-quality choice; cost about 5 to 6 times the existing study per replication, sized from a pilot.
5. (n): point bound only; limits withheld.
6. (m): one rule per fold; X28 and (m) are separate PRs.
7. Wave 2 order: (a) and (e), then (c), (d), (f), (b) with (j). Each wave-2 rev re-checks wave 1's new refusals: (a) one fold with weights, clusters or strata; (e) `cv_evaluation=False` with the mean rule; (c) a contrast beside `repeats > 1`.

## 6. Review findings and their fixes

| finding | fix in rev 2 |
| --- | --- |
| 1 BLOCKER (k) checks cannot fail | 2.1 (k): tilted-law target, C6 clause dropped, witnesses and necessity cell on `misspecified_limit`, estimated weights refused |
| 2 MAJOR (i) cluster variance | 2.2: `repeats > 1` with `id=` refused |
| 3 MAJOR (i) controls | 2.2: median definitional; W-i3 dropped; Jensen wording; invalid-inference control SE/sqrt(R) in section 3 |
| 4 MAJOR (g) inner cross-fit | 2.3: design choice; W-g3 mutation = outer predictions; `ValidationRowRule`-pattern control; inner routine named |
| 5 MAJOR (g) W-g2 | 2.3: discrete exact identity plus unweighted-classification mutation; `sample_weight` refusal |
| 6 MAJOR (n) limits | 2.4: point bound only; stored n x V blip matrix; benchmark refused; R > 1 refused; exact-law tests replace the study cell |
| 7 MAJOR (h) W-h2 | 2.1 (h): reduction to fold-targeted known `Rule`; W-h3 merged into W-h1 |
| 8 MAJOR (m) | 2.5: fold-local shares, solving weights, empty-stratum refusal, X61 (b) test, admitted groups listed, split E1/E2 |
| 9 MINOR W-l2 | 2.1 (l) W-l2 with same `split_plan` and the stated factor |
| 10 MINOR (l) labels | 2.1 (l) labels, C6, ICC on curve scale, few-cluster cell n = 1,020 as a property cell, misspecification note |
| 11 MINOR W-k2 | 2.1 (k) W-k2 smoke; W-k3 fold-local normalisation witness |
| 12 MINOR (i) surfaces | 2.2 surfaces list |
| 13 MINOR order | section 1: serial order, prose row numbers removed in PR A, `LEARNED_RULE_CONFIGURATION` updates |
| 14 MINOR attributions | 2.1 (h) and 2.3 attributions corrected; g and scale stated |
| 15 MINOR (g) compositions | 2.3 compositions; `learner=` with `plug_in` refused; vague row dropped |
| 16 NIT facts | section 0 corrected |
| 17 NIT (h) control | section 3 untargeted fold plug-in control |

## 7. Rev 2 re-review findings and their fixes

| finding | fix in rev 2.1 |
| --- | --- |
| R1 MAJOR weights coverage control cannot fail | section 3: dropped; W-k5 on 400,000 rows or population level |
| R2 MAJOR E1/E2 controls | section 3: misspecified untargeted control, unnormalised-curve invalid control, global-share as unit witness; PR A control names `drop_w1_learner()` |
| R3 MINOR W-k3 | injected nuisances |
| R4 MINOR W-h2 | stub with blip sign = sign(W1) vs `Rule(1{W1 > 0})` |
| R5 MINOR residual parts | X11 (k2) and (i2) added by PRs A and B |
| R6 MINOR (g) details | scaled outcome, 5 inner folds, fit's templates, exact W-g4; study control uses the outer cross-fitted nuisances of the fit plus `ValidationRowRule`-pattern blip fit |
| R7 MINOR (n) matrix | boolean rule matrix from the rule learner; refusals for weights, id, strata, fold targeting unless part G covers |
| R8 MINOR E1 | whitelist, marginal reporting, weighted solving weight |
| R9 NIT line numbers | refusals named by function and message |
