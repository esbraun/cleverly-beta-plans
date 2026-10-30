# X11 plan: learned-policy follow-ups (rev 1)

Row: TRACKER row 37, milestone B5 (later beta releases). Owner: cloud thread 6siw1b
("Deliver learned-policy follow-ups (X11)"). Eric chose to start it on 2026-10-30 14:08Z.
Roadmap text: `docs/roadmap.md`, "X11. Learned-policy follow-ups" (main df13329).

## 0. Where the code stands

`TMLE(learned_rule=LearnedRule())` (typed spelling `LearnedRuleValue`) estimates
$\tilde\psi_{0n} = V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$ with $d_{nv}$ the plug-in rule of the outcome
regression fitted on fold $v$'s training rows (JCI 2015, Section 7 and Appendix B; Montoya et al.
2023b). It reuses the regime fluctuation with one pooled $\varepsilon$ and the fold-evaluated
report (`cv_evaluation=True`). `refuse_learned_rule_composition`
(`src/cleverly/interventions/learned.py`) refuses 14 compositions in a fixed order; 11 of them cite
X11 parts. Evidence: gated study `learned-rule-cvtmle` (laws `non_exceptional`,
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
| strata: refused with `cv_evaluation=True` (X28) | `estimators/tmle.py` line ~1793 |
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
| (m) baseline strata | `strata=` | natural extension after X28 | 1 | E (carries X28) |
| (a) one rule fitted on all rows | `cross_fit=False` / one fold | published support; pending source read (JCI Section 6, Theorem 5) | 2 | F |
| (e) stacked doubly robust score evaluation | `cv_evaluation=False` | published support; pending source read (polle, Algorithm 4) | 2 | G |
| (c) contrast with a known regime or an arm; a learned rule beside another axis | `learned_rule=` beside `interventions=` etc. | source audit (JCI Theorem 6 by linearity; Eligibility step) | 2 | H |
| (d) categorical treatments | more than two arms | source audit (polle Section 3.4) | 2 | I |
| (f) the value of the optimal rule | none | published support; pending source read (Luedtke and van der Laan 2016 AoS; JCI 7.2) | 2 | J |
| (b) learned longitudinal regimens, with (j) controlled intermediate | `DynamicRegimen(rule_kind="estimated")`, `intermediate=` | published support at two time points; pending source read; (j) source audit | 2 | K |

Wave 1 needs no source read and starts now. Wave 2 starts part by part as the source reads come
back (requested from the research session through the coordinator, 2026-10-30). Each wave-2 part
gets its own plan section (rev 2+) written from the read, reviewed, then built.

PR order and conflicts: A, then B (B touches the repeat layer A does not), C, D, E in parallel
where files differ. Each PR adds its own section to the learned-rule docs and its own block of
`refuse_learned_rule_composition` rows; the refusal table is edited row by row, so later PRs
rebase on earlier ones. Each PR deletes the refusal rows it lifts, the X11 part entries it delivers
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
variance is $V^{-2}\sum_v n_v^{-2}\sum_{i\in v} D_i^2$ (Montoya 2023b, 4.2, which states
$(1/V)\sum_v \sigma^2_{n,v}$ at equal folds). Conditions: C1 to C5 unchanged; JCI Appendix B's
pooled $\varepsilon$ is not needed for Theorem 6, which holds fold by fold. Each fold score is
solved exactly, so the pooled-score cross term of Appendix B is absent.

Witnesses:
- W-h1 (exact): on a fixed draw, each fold's targeted score $\sum_{i\in v} H_i(Y_i - \bar Q^*_{nv})$ is below the solver tolerance; the pooled scheme leaves a nonzero per-fold score on the same draw (nonzero witness that the fold path is taken).
- W-h2 (identity): with V = 1 in a hand-built degenerate check (validation = all rows, rule fixed), fold and pooled targeting agree bit for bit.
- W-h3 (mutation): replacing $\varepsilon_v$ by the pooled $\varepsilon$ inside the fold path changes $\psi^*$ on the witness draw by more than a declared amount.

**(k) observation weights.** Known, fixed observation weights $w_i$ (survey or design weights).
Target: the fold-average value in the weighted population,
$\tilde\psi_{0n}^w = V^{-1}\sum_v E_{P_0}[w\,\bar Q_0(d_{nv}(W), W)]/E_{P_0}[w]$. The rule learner
reads the weights: $\bar Q_{nv}$ is the weighted outcome regression on the training rows, so the
rule is the plug-in rule for the weighted population. The contract states this choice (roadmap
asks it to), and `RULE_CLASS` gains the clause. Fold estimate, fluctuation and variance follow the
shipped weighted fold-evaluated fit: weights normalised inside each validation fold,
curve $D_i^w = (w_i/\bar w_v)\{H_i(Y_i - \bar Q^*) + \bar Q^*(d_i, W_i) - \psi^*_{nv}\}$. Condition
C6 becomes: iid rows with a known bounded weight that does not depend on $Y$ given $(A, W)$.

Witnesses:
- W-k1 (nonzero): a law where the weight is correlated with the sign of the blip, so the weighted and the unweighted plug-in rules differ on a declared share of rows; the fit's rule equals the weighted refit rule.
- W-k2 (identity): all weights equal to a constant c gives the unweighted fit bit for bit (point, SE, record).
- W-k3 (Gateaux): the weighted curve matches a numerical Gateaux derivative of the frozen-rule weighted functional on a discrete law (the shipped `tests/unit/test_influence_gateaux.py` pattern).
- W-k4 (mutation): fitting the rule without weights but the fluctuation with weights moves the treated share and the estimate on W-k1's law.

**(l) clusters.** `id=` makes the cluster the unit. Folds move whole clusters
(`random_partition(cluster=...)`, shipped), so each fold's rule is learned on training clusters
only. The fold variance is the shipped centred cluster-total rule, and below 40 clusters the
$t$ reference with $\min(J-2, J-V)$ df applies (F28). Target unchanged (the value is a row-level
mean; with equal cluster sizes, also the cluster-level mean). The contract repeats the shipped
warning that `cv_evaluation=True` has a ratio bias of order $V/J$ when cluster sizes depend on the
outcome, and admits only equal or outcome-independent cluster sizes in the supported label; other
cluster designs carry the experimental label. C6 becomes: iid clusters, a fixed number of folds,
at least 2 clusters in every validation fold (shipped refusal).

Witnesses:
- W-l1 (nonzero): a cluster random effect with intra-cluster correlation 0.2; the cluster variance exceeds the row variance on the witness draw by a declared factor.
- W-l2 (identity): clusters of size 1 reproduce the unclustered fit's point and SE (the centred rule's $J_v/(J_v-1)$ factor stated and checked).
- W-l3 (fold locality): no training cluster of fold $v$ appears in fold $v$'s validation rows.
- W-l4 (mutation): row-level variance under clusters under-covers in the study's necessity cell.

Refusal-table edits: rows 7, 8 and 12 go. The `id=` row-1-cluster refusal stays (shipped). A
weighted fit with clusters is admitted; its row in the support table is experimental unless the
study has a cell for it (it does not in rev 1).

### 2.2 PR B: mean over splits (i)

`repeats=R > 1` on a learned-rule fit reports the mean, never the median (roadmap: the median of
split estimates targets no defined parameter). Each split $r$ has its own target
$\tilde\psi^{(r)}_{0n}$; the reported target is $\bar\psi_{0n} = R^{-1}\sum_r \tilde\psi^{(r)}_{0n}$.

Estimator: $\hat\psi = R^{-1}\sum_r \hat\psi_r$. Each split satisfies
$\hat\psi_r - \tilde\psi^{(r)}_{0n} = n^{-1}\sum_i \phi_{r,i} + o_P(n^{-1/2})$ with
$\phi_{r,i} = (n/(V n_{v_r(i)}))D_{r,i}$ (Theorem 6 per split). By linearity over the fixed $R$,
$\hat\psi - \bar\psi_{0n} = n^{-1}\sum_i \bar\phi_i + o_P(n^{-1/2})$, $\bar\phi_i = R^{-1}\sum_r\phi_{r,i}$.
Variance: $n^{-2}\sum_i \bar\phi_i^2$ (row-level average curve, not the median rule and not the
average of per-split variances). Under C3 all $\phi_r$ share one limit, so this equals the
single-split variance in the limit; in finite samples it is smaller, because the fold
assignments differ. With `id=`, cluster totals of $\bar\phi$ with the centred per-fold rule do not
apply (folds differ across splits); the variance is the centred variance of cluster totals of
$\bar\phi$ over all clusters with divisor $J-1$. Contract states this, and few-cluster $t$ with
$J-2$ df.

New code: a `repeat_rule="mean"` path internal to the learned-rule fit only (the shipped median
rule stays for every other target; no public `mean` option for them). `LearnedRuleRecord` gains
one record per split. `freeze_learned_rule` and every replay that reads one row rule refuse a
multi-split fit with a named remedy (repeat=0 replay is a different target), unless the replay
holds R frozen rules; rev 1 refuses and says so.

Witnesses:
- W-i1 (identity): the reported point equals the mean of R independent single-split fits at the same split seeds, bit for bit; the reported variance equals $n^{-2}\sum\bar\phi_i^2$ rebuilt from those fits.
- W-i2 (nonzero): on a draw, the mean and the median of R = 4 split estimates differ by more than a declared amount (so a mutation to the median is visible).
- W-i3 (mutation): the per-split-variance-average variance exceeds the declared variance on the witness draw; the study's calibration cell shows the average-variance rule over-covers (reporting row).

### 2.3 PR C: rule learners (g)

`LearnedRule(learner=..., loss="plug_in" | "blip" | "weighted_classification")`. Default
`"plug_in"` is the shipped rule, bit-identical. Inside each training fold $T_v$:
- `"blip"`: regress the doubly robust blip pseudo-outcome
  $\tilde D_i = \frac{2A_i - 1}{g(A_i\mid W_i)}(Y_i - \bar Q(A_i, W_i)) + \bar Q(1, W_i) - \bar Q(0, W_i)$
  on $W$ with the declared learner; rule $1\{\hat b_v(w) > 0\}$ (Luedtke and van der Laan 2016 IJB, 4.1 to 4.2).
- `"weighted_classification"`: classify $\mathrm{sign}(\tilde D)$ with weights $|\tilde D|$ (4.3).

The pseudo-outcome nuisances inside $T_v$ must not be in-sample predictions of the same rows.
Construction: an inner cross-fit inside $T_v$ (inner folds, shipped `learners` inner split
machinery), so $\bar Q$ and $g$ at a row of $T_v$ come from fits that did not see it. This keeps
the rule a function of $T_v$ only (fold locality of the outer split is untouched). The outer
fluctuation, estimate and variance do not change: C3 to C5 are conditions on the rule's limit,
not on how it is learned. Rule learners whose training needs more than the outer training rows
are refused.

Witnesses:
- W-g1 (nonzero): a law where the plug-in rule from a misspecified $\bar Q$ (main-terms logistic) differs from the blip-learner rule with a correct blip basis on a declared share of rows, and the blip rule's value is higher.
- W-g2 (identity): with an oracle constant pseudo-outcome sign, weighted classification and blip rules agree.
- W-g3 (fold locality): the learned rule at a validation row is unchanged when that row's $Y$ is perturbed (rule reads only training rows); mutation: using outer in-sample pseudo-outcomes makes W-g3 fail.
- W-g4 (inner leakage): the pseudo-outcome at a training row is unchanged when that row is dropped from the inner nuisance fit that produced it (inner cross-fit witness).

### 2.4 PR D: omitted-variable bound (n)

Bound the frozen fold rules. With rules frozen, the target is the linear functional
$\theta(\bar Q) = E[V^{-1}\sum_v \bar Q(d_v(W), W)]$ of the long outcome regression, a stochastic
regime with density $g^\star(a\mid w) = V^{-1}\sum_v 1\{a = d_v(w)\}$ and Riesz representer
$\alpha(a, w) = g^\star(a\mid w)/g(a\mid w)$. The shipped regime bound (X82 part G) covers a regime
given by a density array; the bound reuses it with that density. This needs every fold rule
evaluated at every row, not just its own validation rows, so the bound refits each training-fold
rule from the saved folds, templates and seeds (the replay the record already supports) and keeps
the $n\times V$ rule matrix.

Point bound: ships when $\sigma^2$ and $\nu^2$ are estimated by the shipped regime estimators.
Interval for the bound limits: ships only if the X82 part G regime argument covers a
fold-average of frozen regimes under C3 (each $d_v$ converges to $d_0$, so $g^\star \to 1\{a=d_0\}$
and the limits are the known-regime limits). Plan review should check this argument; if it does
not hold, PR D ships the point bound only, as the roadmap allows.

Witnesses: W-n1 identity with the known-regime bound when all $V$ rules coincide (force one rule);
W-n2 nonzero: rules that differ across folds give a representer different from any single fold's;
W-n3 mutation: using own-fold rules only (diagonal) changes $\nu^2$.

Study: the bound is covered by X82 part G's calibration logic; PR D adds one registered short
study cell (coverage of the true bias by the bound at a declared confounding strength, as SG did)
unless the review finds SG's cells already cover a stochastic regime density; then a reduction
test to SG suffices. Decided at study design review.

### 2.5 PR E: strata (m), carrying X28

X28 (fold-evaluated CV-TMLE with baseline strata) is the prerequisite and is a natural extension
with its own acceptance list (`docs/roadmap.md` X28). PR E delivers X28 for arm targets first,
then the learned-rule strata: per stratum $s$, the fold-average value inside the stratum, with
curve $1\{S=s\}D_s/P_n(S=s)$; the rule is learned on the training rows of all strata (one rule per
fold, as now), unless the contract chooses per-stratum rules. Rev 1 choice: one rule per fold,
read stratum by stratum, because a per-stratum rule is a different learner (a rule learner that
reads $S$ as a covariate already exists when $S \subset W$). Plan review to confirm.

X28 acceptance (from the roadmap) is part of PR E: fold average of per-fold stratum plug-ins
equals the reported stratum estimates; exact-law test of each stratum curve; a registered
calibration cell.

## 3. Wave 1 studies

One registered study per PR (A, B, C, E), and a short study or reduction for D. All reuse the
law family of `_learned_rule_law.py` and its per-replication refit truth (rule L4), extended:

| study | laws and cells | gated reads |
| --- | --- | --- |
| `learned-rule-compositions` (PR A) | `non_exceptional` law with: fold targeting; known weights $w = 1 + 1.5\cdot 1\{W1 > 0\}$ (W-k1 style: weighted rule differs); clusters J = 200 of size 10 with outcome random effect (ICC about 0.2), equal sizes; plus J = 30 few-cluster cell | coverage, bias, SE ratio at n = 2,000 per cell; necessity cells: row variance under clusters (expected red), rule without weights (target mismatch, expected red) |
| `learned-rule-split-mean` (PR B) | `non_exceptional` and `misspecified_limit`, R = 5 splits | coverage of the mean target; SE ratio; necessity: median aggregate (expected red on the mean target), average-of-variances (reported) |
| `learned-rule-learners` (PR C) | W-g1 law (misspecified $\bar Q$ learner, correct blip basis), blip and weighted-classification learners | coverage of each learner's own fold-average target; a reported value-gain row vs plug-in; necessity: in-sample pseudo-outcomes |
| X28 + strata (PR E) | arm targets with 3 strata; learned rule with 3 strata | per-stratum coverage; the X28 calibration cell |

Truth for weights: integrate the weighted value with the known weight function on the grid.
Truth for clusters: the outcome random effect integrates out of $\bar Q_0$ by a declared
quadrature, so $\bar Q_0$ is known in closed form or by 1-D Gauss-Hermite with 64 nodes (declared).
Budgets: sized by the arm-pooled predictive rule (smallest multiple of 400 with family-wise pass
probability at least 0.95), read from pilots at declared size before queuing; primary n at least
1,000 (project rule). Distinct named seed streams per study. Each study's design goes through
the Opus medium design review before any run (law, controls able to fail, sizes, replication
counts, pass probability, a measure for every check).

## 4. Docs

Per PR: `docs/technical-reference/point-treatment-tmle.md` "Learned rules" (the contract, the
refusal table rows, the conditions table C6), `cv-tmle.md` refusal rows, `docs/roadmap.md` X11
part entries removed as delivered, `_support_rows.py` rows for the new studies, method-evidence
pages for each new study, `technical-reference/index.md` row 27. The treatment-rules example
notebook is not edited in X11 (X69 owns doc review); if a PR changes printed output there, refit
the notebook cell and run the slow test for that stem. Prose ledger per CLAUDE.md.

## 5. Risks and open questions for the review

1. (k): should the rule learner read the weights? Rev 1 says yes (rule optimal for the weighted population). The alternative (unweighted rule, weighted evaluation) is also a valid target; the contract must pick one and the witness must show which.
2. (l): is the fold-evaluated ratio bias acceptable for the supported label at equal sizes? Rev 1 restricts the supported label to equal or outcome-independent sizes.
3. (i): the mean-of-splits variance with clusters crosses fold boundaries; check the argument.
4. (g): inner cross-fit cost (V × inner folds fits per rule); check the study budget.
5. (n): does the X82 G limit argument carry to a fold-average of frozen regimes under C3?
6. (m): one rule per fold vs per-stratum rules.
7. Wave 2 ordering once reads return: (a) and (e) first (they lift two of the commonest refusals), then (c), (d), (f), (b)+(j).
