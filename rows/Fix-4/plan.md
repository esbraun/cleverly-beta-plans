# Fix-4 plan: clustered intervals (X54 parts (d), (f), (g); owner F28)

Rev 2, 2026-11-12. Code read at cleverly-tmle `1136744` (branch `claude/project-thread-91h5zs`,
equal to `origin/main`). Every `file:line` below is at that commit. The diagnostic scripts this
plan cites are in `rows/Fix-4/diag/`; section 2.4 gives their commands and outputs. The review of
rev 1 is `rows/Fix-4/plan-review.md` (verdict: amend then implement).

## Rev 2

Each review finding, what this revision does with it, and where. The review's findings are
called R1 to R9 here; "Finding 1" and "Finding 2" stay the names of this plan's own diagnoses in
section 2.3.

| finding | verdict | what changed | sections |
| --- | --- | --- | --- |
| R1 (blocker) the paired IID control passes when the cluster SE is too wide | adopted | the control verdict is conjunctive: paired-ratio upper endpoint below 0.80 **and** the paired positive arm's SE-ratio upper endpoint at most `se_ratio_sanity[1]` (1.20). Both clauses published in `_few_cluster_rule`. The 2.3 sentence now states the condition under which the paired ratio detects a missing cluster effect. New mutation control (cluster SE times 2). The S2 pilot computes the second clause's pass probability for the DR-TMLE cells | 2.3, 3.3, 4.3, 5.2, 5.4 |
| R2 (major) S5 cannot be re-summarized | adopted | S5 is a full regeneration on the local queue under the same declaration as S2, seeds and R unchanged. Budget measured from a 2-replicate smoke (below). The `provenance-revisions.md` step and the fallback are gone. Q3 is answered | Summary, 5.4, 5.5, 7, Q3 |
| R3 (major) the (f) trigger must be the bias condition, per estimand | adopted | the refusal reads, for each requested estimand, the per-cluster mass of that estimand's fold denominator: total weight mass for the arm-mean family, arm-`a` mass for `att[a]`, reference-arm mass for `atc`. It refuses when that mass is unequal across clusters with positive total mass. The text names the mass it read. 2.2 gives the non-informative case as a reason, not an accident, and states the row-level boundary as a decision. Q2 is answered "yes". New Q10 on the default estimand set | 1.1, 1.3, 2.2, 3.2, 4.2, 6, Q2, Q10 |
| R4 (minor) bound on Finding 1 | adopted | 2.3 records the reviewer's bound: typical replicates move too, the change is on the `foldwise` path (the `pooled` path at 0.1.2 reproduces), and the few-cluster study is the only stale foldwise artifact | 2.3, Q4 |
| R5 (minor) R for the covariate pair | adopted | the "smallest multiple of 400" claim was wrong and is removed. R = 4,000 stays, justified without the red cell's reading: normal-theory Jensen gives a planning ratio of 0.9917 (2,800 suffices there). 4,000 keeps the pass probability at 0.95 or more down to an effective variance df of 12.5 (ratio 0.98), which covers the kurtosis of binary cluster totals. The design test computes the law's own ratio. The table now includes the coverage clause | 4.4, 5.1, Q5 |
| R6 (minor) implementation points | adopted | `_payloads` gets the pair's own R and stream; `T10.fold_evaluated` moves to the measured configuration; the unit tests that break are listed; the paired clause is named as a two-arm `pf` clause with lost-replicate fills on both arms | 3.2, 3.3, 3.4, 4.1, 4.2 |
| R7 (minor) loss of the simultaneous band at 40 or more clusters | adopted | stated as a consequence in 1.1 and on `inference.md`'s band row; tests pin the band refusal, and that a derived contrast and an omitted-variable quantile read $t_{J-V}$ | 1.1, 4.1, 6 |
| R8 (minor) pages missing from section 6 | adopted | four pages added, among them the reader page `data-design.md`; `"normal reference"` and `"40 clusters"` added to the grep checklist | 6 |
| R9 (minor) the identity witness is algebra | adopted | 4.2 says the witness pins the stacked point's form and is not evidence for the refusal; the refusal rests on the law-only ratio-bias tests and the refusal pins | 2.2, 4.2 |

Measured for rev 2 (one process each, under 1 minute): `few-cluster-cross-fitted-ltmle` refits
reproduce their committed rows at the shipped code (`equal40` J = 20 rep 0: 0.346267, SE
0.066875, both sides; `unequal40` J = 30 rep 1: 0.244518, SE 0.050344, both sides). A
2-replicate smoke of its 4 draw cells takes about 0.07 s per fit after import.

**Q1 is with Eric** on a decision card: refuse `cv_evaluation=True` at unequal cluster masses.
This plan keeps the refusal as the working option and follows his answer. If he declines, (f)
ships no refusal. The configuration keeps its experimental label, and the 12 informative cells
and the 200-cluster pair stay in their grids under F28 and are regenerated as they stand. The
ATT and ATC trigger of R3 then falls away with it. (d) and (g) are unaffected.

## Summary

| part | what ships | registered evidence | red cells it closes |
| --- | --- | --- | --- |
| (d) | every fold-evaluated estimate takes a Student $t$ reference with $J-V$ degrees of freedom at **every** cluster count, not only below 40 | `clustered-unequal-cvtmle` regenerated; the fold-evaluated covariate pair (40 clusters, 10 folds) re-run on a fresh stream, R = 4,000 | the two `clustered-unequal-cvtmle` F28 keys |
| (f) | no new point: the only fold aggregation without the ratio bias is algebraically the stacked point (2.2). `cv_evaluation=True` on a clustered fit is refused before any learner, with an API redirection to the stacked report, when a requested estimand's fold-denominator mass differs across clusters (total mass; treated mass for ATT; control mass for ATC) | refusal tests; the stacked cells of both clustered studies, which already pass | the three `tmle_cv_evaluation__unequal_informative__j*__t_reference` keys, by refusal of the configuration (Q1, with Eric) |
| (g) | no variance change. The committed DR-TMLE cells do not reproduce under the shipped code (stale evidence, a defect found here); they are regenerated. The `few_cluster_reference` IID control reads the paired IID-to-cluster SE ratio **and** requires the paired positive arm's cluster SE not to be too wide | `clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle` both regenerated under one declaration | the four `drtmle_crossfit__*__iid_t_control` keys |

Moved by (d) and regenerated here: `learned-rule-compositions` and `learned-rule-stacked` (their
200-cluster fold-evaluated fits move from the normal reference to $t_{190}$).

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code and tests | the `file:line` anchors in section 3 | current behaviour | read here |
| `docs/technical-reference/inference.md` | lines 322 to 380, "Few clusters" | the shipped reference table and its measured fold rule ($t_{J-2}$ 0.935 against $t_{J-V}$ 0.955 at $J=10$, $V=5$, 1,500 draws, an implementation-review measurement) | read here |
| `docs/technical-reference/cv-tmle.md` | lines 55 to 95 | fold evaluation as implemented: $1/V$ average, fold-normalised validation risks, centred cluster variance per fold, the stated ratio-bias mechanism | read here |
| `docs/technical-reference/dr-tmle/theorem.md` and `src/cleverly/estimators/drtmle.py:1-145`, `src/cleverly/inference/influence.py:1854-1934` | module docstrings | the reported DR-TMLE curve $D = D^* - D^*_Q - D^*_g$ and that both corrections vanish row by row at the true nuisances | read here (package statement only) |
| committed study artifacts | `tests/canonical/ltmle_few_cluster/`, `tests/canonical/clustered_unequal_cvtmle/`, `tests/canonical/learned_rule_compositions/`, `tests/canonical/learned_rule_stacked/`, `tests/canonical/few_cluster_crossfit_ltmle/`, `tests/canonical/canonical_drtmle/` (`properties.csv`, `property-replicates.parquet`, `manifest.json`, `run.log`) | every measured number in this plan | read here |
| `rows/Fix-4/plan-review.md` | checks 1 to 5 | the Finding 1 bound, the re-scores, the pass-probability model | read here |
| Nugent, Marquez, Charlebois, Abbott and Balzer (2024), *Biostatistics* 25(3):599-616, Section 2.2 | quoted in `src/cleverly/_inference_status.py:73-84` | the $J-2$ rule below 40 clusters, which this plan leaves unchanged | **not read here**; the plan relies on it only through the unchanged stacked rule |
| Zheng and van der Laan (2010, WP 273; 2011, *Targeted Learning*, ch. 27) | none | the original fold-evaluated CV-TMLE with weight $1/V$ | **not read here**. The plan uses only the package's own statement (`cv-tmle.md`). Q7 routes a read |
| Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika*, Theorem 1 | none | the DR-TMLE curve | **not read here**. This plan changes no DR-TMLE construction |
| Satterthwaite (1946) | none | an effective-df alternative for (d) | **not read**; the alternative is rejected on other grounds (1.2) |

No external source is cited for a claim this plan makes. The results the plan rests on (the
$t_{J-V}$ reference under the normal one-way model, the ratio-of-sums identity, the first-order
ratio bias and its zero under non-informative sizes, and the Jensen factor of a $t$-df standard
error) are derived in section 2 and 5.1 from standard steps: a finite partition, pooled
within-group variance, a second-order expansion of a ratio, and algebra on empirical means.

## 1. Scope

### 1.1 What ships

1. **(d)** `ClusterReference.reference_df` gives every name in `fold_evaluated` the value
   $J-V$, with $J$ the positive-mass cluster count of the rows the estimate reads and $V$ the
   validation-fold count, at every $J$. Stacked, in-sample and stratum estimates keep the shipped
   rule ($J-2$ below 40, normal from 40). Since $V \ge 2$ on every fold-evaluated report
   (`tmle.py:2239-2244` refuses fewer than two realised folds), $J - V \le J - 2$, so the rule
   equals the shipped $\min(J-2, J-V)$ below 40 and extends it above.
   **Consequence (R7):** every clustered fold-evaluated fit now carries a df, so at 40 or more
   clusters it loses its default simultaneous band (skipped, `multiplier.py:691`) and
   `simultaneous_bands()` refuses with `T_REFERENCE_BAND_REFUSAL` (`multiplier.py:193-201`,
   roadmap id `F28`). No registered study measures a band on such a fit
   (`default_band_properties.py:197-207` uses the unclustered fold-evaluated fit and the
   clustered stacked fit), so no cell moves, but users of 200-cluster fold-evaluated fits lose
   the feature; the stacked report keeps its band. A derived contrast (`results.py:267`, `:893`)
   and the omitted-variable quantile (`omitted_variable.py:2689`) of such a fit inherit
   $t_{J-V}$, which is consistent.
2. **(f)** `TMLE(cv_evaluation=True)` (and `CrossFitting(fold_evaluation=True)` on the method
   layer) refuses before any learner when the fit declares `id=`, has no learned rule, and, for
   at least one requested estimand, the per-cluster mass of that estimand's fold denominator is
   unequal across the clusters with positive total weight mass (2.2(6)):
   - `ate`, `ey`, `ey1`, `ey0`, `ey_obs`, `par`, `paf`, and the regime, `ipsi`, policy and
     `rr_tilt` levels and contrasts: total weight mass $\sum_i w_{ij}$ (row count when
     unweighted);
   - `att[a]` (bare `att` on a binary treatment): arm-`a` mass $\sum_i w_{ij}\,1\{A_{ij}=a\}$;
   - `atc`: reference-arm mass $\sum_i w_{ij}\,1\{A_{ij}=r\}$, $r$ the fit's reference arm.

   Clusters whose arm mass is zero count, with mass 0: a cluster-randomized trial of equal
   sizes has treated masses $\{0, m\}$, its fold treated mass is random, and `att` refuses. Code
   `api_redirection`. The refusal also runs in `_retarget_detailed`, so a sweep that changes the
   weights or estimands cannot reach the configuration. Text in 1.3. Unclustered fits keep the
   equal average (2.2(7)).
3. **(g)** No change to `DRTMLE`. The study harness changes: the `few_cluster_reference` control
   verdict needs both (i) the paired ratio $\overline{SE}_{\text{IID}} / \overline{SE}_{\text{cluster}}$
   of the same fits below 0.80, and (ii) the paired positive arm's SE-ratio upper endpoint at
   most `margins.se_ratio_sanity[1]` = 1.20 (`registry.py:45`; both studies use the default
   `Margins()`, `clustered_few_cluster_tmle.py:157`, `few_cluster_crossfit_ltmle.py:129`).
   Both studies that read the rule are regenerated (2.3, 5.2, 5.4).
4. Evidence: the regenerations in section 5, the F28 red-cell keys removed as their cells pass or
   leave, the F28 row of the Red-cell owners table removed when no F28 key remains, and X54 parts
   (d), (f) and (g) leave the roadmap.

### 1.2 Refused in this plan (design forks not taken), with the reason

| option | reason it is not taken |
| --- | --- |
| a cluster-count cutoff for (d) (the $J-V$ rule only from 40 up to some bound) | it adds a discontinuity in the quantile at an arbitrary count. $t_{J-V} \to N(0,1)$ as $J \to \infty$ with $V$ fixed, so the rule needs no cutoff (2.1) |
| a data-driven Satterthwaite df for the fold-evaluated variance | source not read; at 1 to 5 within-fold df per fold the plug-in effective df is itself very noisy and biased low; the classical $J-V$ count is exact under the normal one-way model and is measured calibrated at equal sizes |
| a row-weighted fold average $\sum_v (W_v/W)\hat\psi_v$ as a new "fold-evaluated" point | at the matching (unnormalised) fluctuation it **is** the stacked point, exactly (2.2). Shipping it under `cv_evaluation=True` would make the flag a silent alias of the default |
| the row-weighted average at the shipped fold-normalised fluctuation | it is the `pooled` plug-in that `result.cv_targeting` already reports. Its fluctuation solves the $1/V$ score, not its own, leaving $\sum_v (W_v/W - 1/V) P_{n,v} D_v$ unsolved (2.2). Asymptotically negligible, but it is neither the original construction nor a TMLE of its own aggregate |
| a size-balanced cluster partition | cannot balance 2 to 6 clusters per fold, and a partition chosen from the sizes, which carry the outcome on the informative law, is outside the split-independence argument the package states for its folds |
| a second-order (delta-method or jackknife) ratio-bias correction of each fold estimate | a non-TMLE adjustment of a TMLE point with no read source; to first order it reproduces the pooled ratio anyway (2.2) |
| refusing only at informative unequal sizes | informativeness is a dependence between the cluster contrast and the cluster mass; at 2 to 40 clusters per fold no test of it has power, and the stacked report is never worse (2.2(1)) |
| a trigger on unequal row counts (`unequal_cluster_sizes`) | it flags unequal row counts at equal weight mass and misses unequal treated mass at equal sizes; neither is the bias condition (2.2(6)) |
| a DR-TMLE variance that drops, shrinks or tests the correction terms when they look small | a pretest or shrinkage of $D^*_Q, D^*_g$ is data-adaptive selection and needs a new limit theorem for the one-wrong branch (`guide/science.md`, "Natural extensions") |
| a cross-product variance from two independently fitted reduced regressions | no read source and no limit result; halving the reduced-regression training rows also adds noise |
| a control redesign without regenerating the DR-TMLE cells | the committed DR-TMLE rows do not reproduce under the shipped code (2.3); no reading of them describes the shipped estimator |
| the paired ratio alone as the control verdict | it passes when a defect inflates the cluster SE on a law with no cluster effect (R1, 2.3) |

### 1.3 User-facing refusal (part f)

Raised from a new `fold_evaluated_cluster_refusal(data, estimator, estimands, reference)`
(3.2) as `CapabilityError.from_refusal(...)`.

```text
reason: RefusalReason.API_REDIRECTION
message:
  cv_evaluation=True averages the validation-fold estimates of {estimand} with equal weight
  1/V. Its denominator in each fold is the {mass_noun} of the fold's clusters, and these {J}
  clusters differ in it ({low} to {high}). Each fold estimate is then a ratio of two cluster
  sums over the few clusters of one fold, and the equal average carries a ratio bias about V
  times that of the pooled estimate. Relative to the standard error it shrinks only as
  V/sqrt(J). It vanishes to first order only when the cluster effect is unrelated to that
  mass, which these data cannot confirm. The only fold aggregation without that bias is the
  ratio of the pooled sums, which is the stacked report.
alternative:
  Use the stacked report (cv_evaluation=False, CrossFitting(fold_evaluation=False)). It
  estimates the same parameter, with one pooled fluctuation and the cluster-sum variance.
```

- `{estimand}` names the first requested estimand that triggers, in report order.
- `{mass_noun}` is one of these, chosen from the estimand and from whether the fit is weighted:
  `size` (unweighted total; `{low}` and `{high}` in rows), `weight mass` (weighted total),
  `number of rows in arm {a}` or `weight mass in arm {a}` (ATT), and the same with the
  reference arm's label (ATC).
- Masses are printed to 3 significant digits. `{J}` counts clusters with positive total weight
  mass.

No roadmap id: an `api_redirection` names a working call, not a gap.

### 1.4 Out of scope

- **Learned-rule fits** with `cv_evaluation=True` at unequal sizes. Their target is defined by
  the $1/V$ aggregation, $V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$ (`interventions/learned.py:1-30`), so
  the stacked report is a different data-adaptive target and not a redirection. They keep the
  shipped `unequal_clusters` qualifier and the experimental label (`_support.py:730-735`). They do
  take the (d) reference.
- **Unclustered fits** under `cv_evaluation=True` (weighted rows, ATT and ATC on rows): the same
  mechanism at $O(V/\sqrt n)$; kept by decision (2.2(7)).
- The `cv_targeting.fold_evaluated` diagnostic report of a fold-targeted fit with
  `cv_evaluation=False` at unequal sizes (its headline is the pooled value). It takes $J-V$ under
  (d) and keeps the equal average; cv-tmle.md says so. Q6.
- The DR-TMLE linear-remainder exposure (`guide/linear-remainder-audit.md`): this row ships no
  new DR-TMLE interval and changes no DR-TMLE status. The registered DR-TMLE cells hand the
  estimator the exact propensity (H2), so they cannot see the term; that remedy belongs to the
  DR-TMLE contract work, not here.
- X54 parts (a), (b), (c), (e), (h), (i); the stacked $J-2$/normal rule; Fix-2's
  `clustered_regimens` cells of `clustered-cross-fitted-ltmle` (a different study from
  `few-cluster-cross-fitted-ltmle`); F28's future-investigation section (below 4 clusters).

## 2. Theory

Common setting. Clusters $j = 1, \dots, J$ are i.i.d. units $O_j = (N_j, (W_{ij}, A_{ij}, Y_{ij})_{i \le N_j})$
with row weights $w_{ij}$ (1 when unweighted). A row-weighted target such as the ATE is the
ratio of cluster means
$\psi_0 = E[\sum_i w_{ij}\{\bar Q_0(1, W_{ij}) - \bar Q_0(0, W_{ij})\}] / E[\sum_i w_{ij}]$,
identified under the shipped consistency, exchangeability and positivity conditions
(`inference.md:300-310`; `cluster.py:589-592`). Its cluster-level influence curve is
$S_j/E[M_j]$ with $S_j = \sum_i w_{ij}(D_{ij})$ and $M_j = \sum_i w_{ij}$, where the row curve
already carries $-\psi$ on every row; the shipped cluster variance is
$J\,\widehat{\mathrm{var}}(S_j)/n^2$ (`cluster.py:129-159`). The CV-TMLE remainder is the
fold-average product of the outcome and propensity errors (`cv-tmle.md:29`); no regression is
fitted on an estimated index, so **TMLE fold evaluation and the stacked report do not have the
linear-remainder form** (audit row "CV-TMLE", `guide/linear-remainder-audit.md`).

### 2.1 Part (d): the fold-evaluated reference

Estimator. Folds partition clusters, $J_v$ in fold $v$, $n_v$ rows. The fold-evaluated point is
$\hat\psi = V^{-1}\sum_v \hat\psi_v$ (`tmle.py:6505-6512`); its variance estimate is
$\hat\sigma^2 = V^{-2}\sum_v J_v s_v^2 / n_v^2$, $s_v^2$ the divisor-$(J_v-1)$ sample variance of
the fold's cluster totals $S_{vj}$ (`cluster.py:259-281`).

Reference. Take the normal one-way model: $S_{vj} = \mu_v + e_{vj}$, $e_{vj}$ i.i.d.
$N(0, \tau^2)$, equal $J_v = J/V$ and $n_v = n/V$. Then $\hat\psi - \psi \approx n^{-1}\sum_{v,j} e_{vj}$
is a function of the fold means $\bar e_v$; each $(J_v - 1)s_v^2/\tau^2 \sim \chi^2_{J_v-1}$,
independent of $\bar e_v$ and across folds, so $\sum_v (J_v-1)s_v^2/\tau^2 \sim \chi^2_{J-V}$ and
$(\hat\psi - \psi)/\hat\sigma \sim t_{J-V}$ exactly (at equal sizes $\hat\sigma^2 = J s^2_{\text{pooled}}/n^2$).
That is the classical pooled within-group count, built from a finite partition and a pooled
variance only. Unequal $n_v$, $J_v$ or $\tau_v$ make it an approximation, as the shipped
docstring says (`influence.py:475-480`). Under the shipped cluster-as-unit asymptotics
($J \to \infty$, $V$ fixed) $t_{J-V} \to N(0,1)$, so the rule changes no limit and needs no new
theorem; it is the same reference at 40 clusters as at 39. The shipped rule switches from
$t_{J-V}$ at 39 clusters to the normal at 40: at $V=10$ that is $t_{29}$ (2.045) to 1.960, a 4%
jump in the half-width at no change in the variance's df. (d) removes the jump.

Reach. $J - V \le 0$ cannot occur: the preflight needs 2 positive-mass clusters in every
validation fold of every draw (`tmle.py:4152-4190`), so $J \ge 2V$ and $J - V \ge V \ge 2$;
strata with clusters are refused under `cv_evaluation=True` (`_strata.py:517`); repeats run the
same preflight over every draw. The other `reference_df` readers: the Hotelling test in
`effect_curves.py:178-201` is unreachable (projection stems are refused under `cv_evaluation`,
`tmle.py:518`, `:1915-1935`); MSM is refused; derived contrasts and the omitted-variable
quantile inherit $J-V$; the default band is skipped and `simultaneous_bands()` refuses (1.1).

Evidence it is needed. On the committed draws of the covariate pair (40 clusters, 10 folds,
R = 2,400), re-scoring the committed estimates and SEs with $t_{30}$ instead of the normal
quantile gives coverage 0.9425, 99% interval 0.9291 to 0.9541, against 0.9325 (0.9182 to 0.9450)
recorded (`tests/canonical/clustered_unequal_cvtmle/property-replicates.parquet`; confirmed by
the review's check 3). That re-score is a pre-declaration reading only; the registered evidence
is a fresh stream (5.1).

Linear remainder: no (above). Intervals ship wherever the fold-evaluated report ships today.

### 2.2 Part (f): no fold-evaluated point without the ratio bias, other than the stacked point

Write $A_{vj}$ for cluster $j$'s weighted sum of the targeted contribution in fold $v$ and
$M_{vj}$ for its denominator mass: for the arm-mean family $A_{vj} = \sum_i w_{ij}\{\bar Q^*_v(1,W_{ij}) - \bar Q^*_v(0,W_{ij})\}$
(for the ATE) and $M_{vj} = \sum_i w_{ij}$; for `att[a]`, $M_{vj} = \sum_i w_{ij} 1\{A_{ij}=a\}$
and $A_{vj}$ the matching sum over arm-`a` rows; for `atc` the same with the reference arm
(`influence.py:2870-2900`, `targets/builtin.py:862-904`). Put $A_v = \sum_j A_{vj}$,
$M_v = \sum_j M_{vj}$, $M = \sum_v M_v$. The fold plug-in is the ratio $\hat\psi_v = A_v / M_v$
(weights renormalised inside the fold, `tmle.py:5958-5962`).

1. **The bias.** $E[A_v/M_v] - \psi_0 \approx \{\psi_0 \mathrm{Var}(M_v) - \mathrm{Cov}(A_v, M_v)\}/E[M_v]^2 = O(1/J_v) = O(V/J)$,
   so $V^{-1}\sum_v \hat\psi_v$ carries $O(V/J)$ while the pooled ratio $A/M$ carries $O(1/J)$.
   Relative to the $O(J^{-1/2})$ standard error that is $O(V/\sqrt J)$. Two cases make it vanish
   to first order. (i) $M_{vj}$ is the same for every cluster, so $M_v$ is fixed given the
   partition and both terms are zero. (ii) Non-informative masses: if $A_{vj} = \theta_j M_{vj}$
   with $\theta_j$ independent of $M_{vj}$, then $\mathrm{Cov}(A_{vj}, M_{vj}) = E[\theta]\mathrm{Var}(M_{vj})$
   and $\psi_0 = E[\theta]$, so the numerator is zero. The refusal covers case (ii) too, by
   choice. Informativeness is a dependence between the cluster contrast and the cluster mass. It
   cannot be tested with power from 2 to 40 clusters per fold, and the stacked report is never
   worse: it has the same influence curve, carries $O(1/J)$ bias in every case, and has a
   reference with at least as many df. `tests/unit/test_fold_evaluated_ratio_bias.py`
   rebuilds the measured 0.61, 0.43, 0.32 SD from the law with no fit and finds none at equal
   sizes. A fit of the measured biases gives about $0.38\,V/\sqrt J$ SD on this law (0.386, 0.385,
   0.35 at $J$ = 10, 20, 30 and 0.376 at $J = 200$, unequal study).
2. **The identity.** Any aggregation $\sum_v c_v \hat\psi_v$ with $c_v = M_v/M$ equals
   $\sum_v A_v / M$, the plug-in over all validation rows. When the fluctuation uses the
   unnormalised weights (`tmle.py:5476-5477` returns `data.weights` for the stacked report),
   that is exactly the stacked point. So the "cluster-size-weighted fold average" the roadmap
   names is the stacked point, with the stacked fluctuation. This is algebra on the same
   predictions; it identifies the redirect target and is not evidence of bias (R9).
3. **Mixed form.** At the shipped fold-normalised fluctuation (`tmle.py:5482-5490`, weight
   $n/(V W_v)$ per fold) the common $\epsilon$ solves $\sum_v V^{-1} P_{n,v} D_v = 0$. The
   row-weighted point then leaves $\sum_v (W_v/W - V^{-1}) P_{n,v} D_v$; each factor is
   $O_P(J^{-1/2})$, so the product is $o_P(J^{-1/2})$. It is asymptotically equivalent and it is
   the `pooled` report `result.cv_targeting` already carries (`tmle.py:5110-5122`), not a new
   construction.
4. **Matching variance.** $\sum_v (n_v/n)^2 \widehat{\mathrm{Var}}_v = n^{-2}\sum_v J_v s_v^2$ is a
   cluster variance centred at fold means. For the stacked point, whose curve is centred at the
   pooled $\hat\psi$, it discards $V-1$ degrees of freedom for nothing.
5. **Asymptotics.** With $V$ fixed, $M_v/M \to 1/V$ almost surely, and all three points share the
   influence curve. The equal average differs only by its $O(V/J)$ bias, so it is dominated in
   finite samples and equivalent in the limit.
6. **The trigger, per estimand.** The bias needs a random fold denominator, so the refusal reads
   the per-cluster $M_{j}$ of each requested estimand over the clusters with positive total
   weight mass (the clusters $J$ counts), arm masses of zero included. The fold partition is
   fixed before any outcome is read, and $J_v$ is fixed given it. $M_v$ is then non-random
   exactly when those $M_j$ are all equal, which is case (i). The test is `ptp > WEIGHT_MASS_RTOL * max`
   (`cluster.py:411`, `1e-9`), which is well defined for weighted fits. The trigger by estimand:
   - Arm-mean family (every admitted stem except `att` and `atc`): $M_j$ is the total mass.
     Observation weights enter through it. `unequal_cluster_sizes` (`cluster.py:436-475`) is
     the wrong test: it flags unequal row counts even at equal mass.
   - `att` and `atc`: $M_j$ is the treated (or reference-arm) mass. In clustered observational
     data it almost always differs between clusters, even at equal sizes, and a
     cluster-randomized trial has treated masses $\{0, m\}$. The T03 support cases fit `att`
     and `atc` under `cv_evaluation=True` (`support_cases.py:455-462`). They are unclustered,
     so they do not move.

   The other inputs. Strata: `cv_evaluation=True` with strata is rows-only (`tmle.py:752-757`;
   `_strata.py:517`), so no clustered case arises. Missing outcomes are refused for
   `cv_evaluation=True` (`tmle.py:690-705`). `rr`, `or`, MSM and projections are refused
   (`tmle.py:1915-1935`).
7. **The row-level boundary (a decision).** The mechanism applies to any random fold
   denominator. On unclustered rows that means weighted rows, or ATT and ATC, whose fold mass is
   a sum over $n/V$ independent rows. There the equal average keeps its documented ratio term,
   $O(V/\sqrt n)$ SD (cv-tmle.md). The refusal covers clusters only, because each fold then
   holds few independent units (2 to 40 in the registered cells), where $V/\sqrt J$ is large: about
   0.60 SD at $J = 10$ and 0.13 SD at $J = 200$, both with $V = 5$, on the study law. This is a decision about
   where the term matters, not a consequence of the theory: the theory says the equal average is
   dominated wherever the denominator is random. Q2 records it for Eric.

Conclusion. For a fixed target, the equal-weight fold average is dominated by the stacked report
at every $J$ whenever a clustered fit's fold denominator is random. The only bias-free fold
aggregation is the stacked point. The best option on statistical merit is to refuse the
configuration and redirect (1.3). That is not an approximation to a different estimand: the
alternative estimates the same $\psi_0$. Linear remainder: no.

### 2.3 Part (g): what the DR-TMLE cells measure

Estimator and curve: cross-fitted `DRTMLE`, `reduced_crossfit="foldwise"`, reported curve
$D = D^* - D^*_Q - D^*_g$ (`influence.py:1864-1888`), cluster variance of $D$. Fold $k$'s reduced
regressions train on fold $k$'s **training** rows, about $0.8n$ (`reduced.py:1089-1092`,
`:1123-1135`), not on 20-row slabs: at $J = 10$, $V = 5$ that is 8 clusters, about 80 rows.

**Finding 1: the committed DR-TMLE rows are stale.** `clustered-few-cluster-tmle` ran at cleverly
0.1.2 (`tests/canonical/ltmle_few_cluster/run.log`, commit `6b704f5`). Refitting its replicates
under the shipped code with the study's own seeds reproduces the stacked `TMLE` bit for bit and
does **not** reproduce `DRTMLE`. The table pools this plan's tail draws and the review's
ordinary draws (check 1):

| draw | fit | shipped code: $\hat\psi$, SE | committed: $\hat\psi$, SE |
| --- | --- | --- | --- |
| equal10, J = 10, rep 0 | `tmle_crossfit` | 0.320630, 0.198328 | 0.320630, 0.198328 |
| | `drtmle_crossfit` | 0.272102, 0.157781 | 0.239954, 0.179049 |
| equal10, J = 10, rep 1 | `drtmle_crossfit` | -0.059455, 0.192158 | -0.076777, 0.220834 |
| equal10, J = 10, rep 149 | `tmle_crossfit` | -0.063962, 0.179937 | -0.063962, 0.179937 |
| | `drtmle_crossfit` | -0.009396, 0.282155 | -0.106847, **8.899822** |
| equal10, J = 30, rep 5 | `drtmle_crossfit` | 0.038621, 0.083096 | 0.064622, 0.081416 |
| equal10, J = 30, rep 2387 | `tmle_crossfit` | -0.12742, 0.069972 | -0.12742, 0.069972 |
| | `drtmle_crossfit` | -0.125239, 0.064096 | -0.117888, **1.626013** |

**Bound (review checks 1 and 2).** These facts bound the defect:
- Ordinary replicates move as well as tail draws, so this is a code change, not numerical
  fragility in the tail. The committed run was on Windows.
- `canonical-drtmle` (cleverly 0.1.2, `reduced_crossfit="pooled"`) reproduces exactly, so the
  change is on the `foldwise` path.
- The `foldwise` users are `drtmle_foldwise` (0.1.6), `drtmle_one_wrong` (0.1.5),
  `clustered_unequal_cvtmle` (0.1.5, which reproduces: replicates 0 and 1 of its DR-TMLE pair)
  and the few-cluster study (0.1.2). `canonical_stratified_drtmle.py` is pooled by default (line
  198).
- So the few-cluster study is the **only stale foldwise artifact** (manifest `cleverly_version`
  over `tests/canonical/*/`).

The committed few-cluster SE distribution is heavy-tailed. The mean SE ratio is 1.19, 1.14 and
1.12 at equal $J$ = 10, 20 and 30, but the median is 1.00, 1.03 and 1.02. The largest SE is 62, 33
and 19 empirical SDs, and about 2% of draws have an SE above twice the median. A DR-TMLE change
between 0.1.2 and 0.1.5 moved this registered study without a regeneration. The science rules
make the regeneration this row's job ("Defects found along the way"). Q4 sends the general
harness check to the coordinator.

**Finding 2: under the shipped code the excess is correction noise, mostly row-level.** Fresh
draws (seeds 7,700,000 + 1000 J + r, not the study's streams) at the study's settings,
`diag/g_diag.py`:

| quantity (mean SE / the study's empirical SD of the DR-TMLE point) | J = 10, 369 draws | J = 30, 70 draws |
| --- | --- | --- |
| reported DR-TMLE cluster SE | 1.098 (median 1.054, max 4.22) | 1.022 |
| cluster SE of $D^*$ alone (reported curve plus the subtracted corrections) | 0.970 | 1.000 |
| stacked `TMLE` cluster SE (its own empirical SD) | 1.001 | 1.016 |
| DR-TMLE IID SE | 0.834 | 0.744 |
| paired IID / cluster, ratio of means | 0.761 | 0.728 |
| IID / cluster of $D^*$ alone; of the corrections alone | 0.743; 0.843 | n/a; 0.808 |

The empirical SD of the DR-TMLE point equals the `TMLE`'s on the same draws (0.145 against 0.150
at $J=10$), so the point is not more variable; the corrections add variance to the *estimate* of
the variance (mean cluster variance of the corrections 0.0077 against 0.0203 for $D^*$, with a
small negative covariance). They vanish at the truth, so this is finite-sample noise in the
reduced fits, and it shrinks with $n$ (1.10 to 1.02 from $J$ = 10 to 30; 0.995 at 200 clusters in
the unequal study). It errs wide. `reduced_crossfit="pooled"` is worse (max SE 5.04 in 260
draws). No code defect in the curve was found; the reported curve is the documented one.

**Consequence for the control.** The `iid_t_control` ceiling compares the IID SE with the
empirical SD (`property_verdicts.py:1951-1952`). Row-level correction noise inflates the IID and
the cluster variance by about the same absolute amount, so it moves IID/empirical (0.72 for `TMLE`
to about 0.79 to 0.83 for DR-TMLE at $J=10$) far more than IID/cluster (0.735 to 0.761). Under
the shipped code the old statistic would likely still read red at $J=10$ (upper endpoint about
0.82 at R = 4,000), and it would be red for a reason that is not clustering.

**The redesigned control (R1).** The control exists to show that the law is clustered strongly
enough that coverage depends on aggregating by cluster (`clustered_few_cluster_properties.py:30-36`;
`property_verdicts.py:1720-1723`). Write $c = \overline{SE}_{\text{cluster}}/\mathrm{SD}_{\text{emp}}$
for the positive arm's SE ratio and $\iota = \overline{SE}_{\text{IID}}/\mathrm{SD}_{\text{emp}}$
for the old statistic. The paired ratio is $\iota/c$. It reads the cluster effect only when $c$
is near 1. When $c \approx 1$, a law with no cluster effect gives $\iota \approx 1$ and a paired
ratio near 1, which fails. An inert cluster aggregation gives a ratio of exactly 1, which also
fails. Noise that is not correlated within clusters pushes the ratio toward 1. When a defect
inflates the cluster SE, so that $c \gg 1$, the paired ratio reads about $1/c$ even with no
cluster effect, and it would pass. The positive arm's coverage near 1 would pass its own gates
(coverage floor and bias only, `property_verdicts.py:1946-1950`). The control therefore has two
clauses, and passes only when both hold:

1. the paired-ratio 99% upper endpoint is below `FEW_CLUSTER_IID_CONTROL_CEILING` (0.80,
   unchanged);
2. the paired positive arm's SE-ratio 99% upper endpoint is at most `margins.se_ratio_sanity[1]`
   (1.20, the study's own screen).

Under clause 2, $c \le 1.20$, and a paired ratio below 0.80 then implies
$\iota < 0.96$ at the upper endpoints. The cluster aggregation must widen the SE by more than
the largest overstatement the screen admits. The extra clause makes the test harder to pass, so
the red-cell rule allows it. For any fit whose cluster SE is calibrated the two statistics
agree (committed rows: `TMLE` 0.734 against 0.721, LTMLE 0.714 against 0.708). The old
IID/empirical ratio stays published on the control row (`se_ratio`, `coverage`), unread by the
verdict. Clause 2 is what keeps the measured DR-TMLE wideness (1.10 at $J=10$) from silently
helping the control.

Clause 2 pass probability. The committed positive SE-ratio upper endpoints are at most 1.04 for
every `TMLE`, LTMLE and cross-fitted LTMLE cell (review check 5), so those cells pass clause 2
with probability essentially 1. The committed DR-TMLE endpoints (old code) are 1.293, 1.197 and
1.169 at equal $J$ = 10, 20 and 30, and 1.128 at unequal $J$ = 20. They describe the stale
estimator and are not a forecast. Under the shipped code the $J=10$ mean ratio is 1.098 with a
tail, and a rough model puts the R = 4,000 upper endpoint near 1.13. That is an estimate only:
the S2 pilot computes the pass probability for each DR-TMLE cell (5.2).

Linear remainder: DR-TMLE **has** the linear-remainder form in its one-wrong branches (audit).
This row ships no DR-TMLE interval change. The cells use the exact propensity, which is H2, so the
term is identically zero there; the non-H1 witness cells belong to the DR-TMLE contract remedy,
not to this row.

### 2.4 Diagnostic commands and outputs

Run from `/home/user/cleverly-tmle` with `PYTHONPATH=.`, `OMP_NUM_THREADS=1`, at most two
processes, each under 5 minutes. `OUT` sets where the arrays go (default `.`).

```console
# finding 2: J = 10 equal, 2 x 130 draws (242 s and 254 s), then 110 draws; J = 30, 70 draws (62 s)
python rows/Fix-4/diag/g_diag.py equal10 10 130 0
python rows/Fix-4/diag/g_diag.py equal10 10 130 1000
python rows/Fix-4/diag/g_diag.py equal10 10 110 5000     # extends the record with IID SEs per term
python rows/Fix-4/diag/g_diag.py equal10 30 70 5000
# finding 2, decomposition on the committed largest-SE draws (one fit each)
python rows/Fix-4/diag/g_tail.py
# paired control from committed rows of both few-cluster studies
python rows/Fix-4/diag/paired.py tests/canonical/ltmle_few_cluster/property-replicates.parquet \
    tests/canonical/few_cluster_crossfit_ltmle/property-replicates.parquet
```

Key outputs (pooled over runs):

```text
J10 (369 draws)  dr_se mean/emp 1.098 median 1.054 max 4.22 | dstar 0.970 | dr_iid 0.834 | tmle 1.001
                 paired iid/cluster 0.761 (bootstrap SE 0.0102 at 370; R=4000 upper 0.769)
J30 (70 draws)   dr_se 1.022 | dstar 1.000 | dr_iid 0.744 | tmle 1.016 | paired 0.728
g_tail rep 2387 (J30): shipped SE 0.0641, max|d_Q| 0.61; rep 149 (J10): shipped SE 0.2822,
                 g_r2 range -7.3 to 21.5, max|d_Q| 8.11 (the residual tail sits in D*_Q)
paired.py (committed rows, old code): drtmle equal j10 0.771 [0.745, 0.799], j20 0.749,
                 j30 0.745, unequal j10 0.720; every TMLE, LTMLE and cv_evaluation cell 0.59 to
                 0.76; few-cluster-cross-fitted-ltmle 0.62 to 0.66: all below 0.80
covariate pair re-score: normal 0.9325 [0.9182, 0.9450]; t30 0.9425 [0.9291, 0.9541]
learned-rule re-score (t190): compositions clustered__declared 0.9451 -> 0.9461;
                 stacked clustered__fold_evaluated 0.9433 -> 0.9451
S5 reproduction (rev 2): equal40 J20 rep 0 and unequal40 J30 rep 1 reproduce their committed
                 estimate and SE; about 0.07 s per fit
```

The re-score commands are short pandas snippets over the named parquet files (estimate, truth and
std_error per replicate, coverage at the named quantile, exact Clopper-Pearson 99% interval). The
implementer re-runs them inside the design test (4.4) rather than trusting these numbers.

## 3. Code

### 3.1 Part (d)

- `src/cleverly/inference/cluster.py`: add `fold_evaluated_reference_df(cluster, validation_folds, weights=None, rows=None) -> int`
  next to `cluster_reference_df` (`:639-694`). It counts positive-mass clusters among `rows`
  exactly as `cluster_reference_df` does (`:681-685`) and returns `count - validation_folds`.
  It raises `ValueError` when `validation_folds < 2` or the result is below 1 (unreachable after
  the one-cluster-fold preflight, `tmle.py:4152-4190`, which keeps $J \ge 2V$). Numpydoc with an
  `Examples` block: `(40 clusters, V=10) -> 30`, `(12, 3) -> 9`, zero-weight clusters not counted.
  Add it to `__all__`.
- `src/cleverly/inference/influence.py:467-547` (`ClusterReference`): `reference_df` returns
  `fold_evaluated_reference_df(...)` for a name in `fold_evaluated` (with the stratum rows when
  the name is in `stratum_of`), and `cluster_reference_df(...)` otherwise. Delete the
  `min(df, df + 2 - V)` arithmetic at `:544-547`. Rewrite the class docstring (`:470-480`) and
  `with_fold_evaluated` (`:505-522`): "takes $J - V$ at every cluster count".
- `src/cleverly/estimators/tmle.py:5101-5106`: comment only ("$J - V$ at every count"). `base.py:367-405`
  (`CVTargeting.stamped`) needs no change.
- Texts that say a $t$ reference means fewer than 40 clusters:
  `src/cleverly/_inference_status.py:108-121` (`T_REFERENCE_NOTE`: "an estimate averaged over V
  cross-fitting folds takes J - V at every cluster count"), `:138-143` (`NO_T_REFERENCE_BANDS`:
  "an estimate of this fit uses a t reference, because it reads fewer than 40 clusters with
  positive weight mass or because it is averaged over cross-fitting folds"),
  `src/cleverly/_summary/vocabulary.py:592-597` (`NOTE_TEXTS["t_reference"]`, same two cases),
  `src/cleverly/inference/multiplier.py:193-201` (`T_REFERENCE_BAND_REFUSAL`, same two cases;
  roadmap id stays `F28`). The summary note is printed whenever any estimate has a df
  (`_summary/_estimates.py:157`), so a 200-cluster fold-evaluated fit now prints it, and its
  `{clusters}` clause must read correctly at $J \ge 40$.
- Behaviour that follows and must be pinned (4.1): a clustered fold-evaluated fit at
  $J \ge 40$ now skips its default simultaneous band (`multiplier.py:691`;
  `_summary/_estimates.py`), `simultaneous_bands()` refuses, and its support kind becomes
  `wald_t` (`_support.py:1289-1290`).
- `src/cleverly/_support_rows.py`: every row whose `splitting` holds `fold_evaluated` or
  `fold_targeted_evaluated` at `dependence="clustered"` adds `wald_t` to `kinds`. At `1136744`
  that is `T10` fold-evaluated (`:514-526`) and the learned-rule rows that cover the clustered
  200-cluster cells of `learned-rule-compositions` and the fold-evaluated report of
  `learned-rule-stacked`; grep for them.

### 3.2 Part (f)

- `src/cleverly/inference/cluster.py`: add
  `unequal_positive_cluster_mass(cluster, mass, total) -> bool`. `mass` and `total` are per-row
  arrays: `total` is the row weights, or ones when unweighted, and `mass` is `total` masked by
  the estimand's arm. It sums both per cluster, keeps the clusters with positive total sum (arm
  sums of zero kept), and reports unequal when `ptp > WEIGHT_MASS_RTOL * max` (`:411`). Also add
  `denominator_mass(estimand_stem, arm, reference, treatment, weights) -> (mass, noun)`. It
  returns the per-row mass of 2.2(6) and the `{mass_noun}` of 1.3. Do not reuse
  `unequal_cluster_sizes` (`:436-475`), for the reason in 2.2(6).
- `src/cleverly/estimators/tmle.py`: a module-level
  `fold_evaluated_cluster_refusal(data, estimator, estimands, reference) -> CapabilityError | None`.
  It returns the 1.3 refusal for the first triggering estimand in report order when all of these
  hold: `estimator.cv_evaluation and estimator.cross_fit`, `data.cluster is not None`,
  `estimator.learned_rule is None`, and `unequal_positive_cluster_mass(...)` for that
  estimand's `denominator_mass`. For `att` it reads each non-reference arm's mass. The bare name
  on a binary treatment is arm 1. Call it in `_preflight_fit_configuration`, beside
  `fold_evaluated_strata_refusal` (`:1937`), but after the reference arm is resolved.
  `self._reference_arm(data)` runs at `:1993`, so either move the call below it or call
  `_reference_arm` (`:4007`) first. Both are before any learner. Call it again in
  `_retarget_detailed` (`:4845-4850`) with the re-requested estimands and weights.
- `estimands="all"` (Q10): `tmle.py:1955-1968` drops `ey_obs`, `par` and `paf` from an `all`
  request when they cannot be fitted. Follow that precedent: an `all` request drops the
  triggering `att`/`atc` names before the check. A default (`None`) or explicit request
  refuses.
- `tmle.py:741-772` (`cv_evaluation` parameter): one sentence on the refusal. `tmle.py:6468-6485`
  (`_average_over_folds` docstring): say that a random clustered fold denominator never reaches it.
- `src/cleverly/_support_rows.py:500-545`: `T10` fold-evaluated cells become the covariate pair;
  `T11` fold-evaluated limits drop the informative-size sentence (`:536`).
- `tests/studies/evidence/support_dispositions.py:315-355`: delete the four F28 dispositions
  (the covariate cell turns green; the three informative cells leave); `:85` delete `F28` from
  `FLAGGED_EXPERIMENTAL` when F28 has no red row.

### 3.3 Part (g)

- `tests/studies/evidence/property_verdicts.py:1915-1957` (`few_cluster_reference_verdicts`):
  the control branch reads two clauses and passes only when both hold.
  - Clause 1: a new `paired_se_ratio_interval(control_rows, positive_rows, ...)`, the ratio of
    mean IID SE to mean cluster SE. Replicates are paired on `replicate`, with a percentile
    bootstrap using `margins.bootstrap_replicates` and the cell's existing seed. It passes when
    the upper endpoint is below `FEW_CLUSTER_IID_CONTROL_CEILING` (0.80, unchanged, `:1916`).
  - Clause 2: the paired positive cell's existing `se_ratio_ci_upper` at most
    `margins.se_ratio_sanity[1]`.

  Publish `paired_se_ratio`, `paired_se_ratio_ci_lower`, `paired_se_ratio_ci_upper` and
  `paired_positive_se_ratio_ci_upper` on the control row. Keep `se_ratio` and its interval there.
  The few-cluster family has no declared positive/control pairing today. Declare it: the
  `t_reference` and `iid_t_control` cells of one fit, size law and count form one group. That is
  the group `_pair_arms` (`property_failures.py:1367-1379`) needs.
- `_few_cluster_rule` (`property_verdicts.py:2561-2582`): replace the control clause
  `"iid se ratio under its ceiling"` with two clauses on `pf.roles("control")`.
  - `"paired iid/cluster se ratio under its ceiling"`: a two-arm clause built on the S9 pattern
    of `pf.spread_ratio_clause` (`property_failures.py:1493-1600`). It reads both arms through
    `_pair_arms`, completes lost replicates by replicate on both arms, and pushes the ratio up
    (the IID arm's lost values at their worst, the cluster arm's at the survivor mean). Judge
    `pf.below_judge(0.80)`. Its statistic is `paired_se_ratio_interval`, so the worst case and
    the verdict use one function.
  - `"paired positive se ratio at most the sanity ceiling"`: `pf.se_interval_clause` on the
    positive arm's rows, judge `pf.ceiling_judge(lambda ctx: ctx.margins.se_ratio_sanity[1])`
    (at most, `property_failures.py:664-666`), seed `_cell_seed(FEW_CLUSTER_FAMILY)` of the
    positive cell.

  Follow the schema and verdict-registry tests wherever new summary columns are declared.
- Docstrings: `few_cluster_reference_verdicts` (`:1923-1931`), `clustered_few_cluster_properties.py:30-36`,
  `few_cluster_crossfit_properties.py` (module docstring and `IID_CONTROL_CEILING`),
  `few_cluster_crossfit_ltmle.py:21-24`, `clustered_few_cluster_tmle.py:20-24`.
- No change under `src/cleverly/estimators/`.

### 3.4 Study modules

- `tests/studies/clustered_few_cluster_tmle.py:78-144`: the grid omits `("tmle_cv_evaluation", "unequal_informative")`
  (both `PUBLISHED_CELLS` and `fits_at`-style selection need a size-law argument); the docstring
  (`:1-24`) records the refusal, the regeneration and its reason (Finding 1 and its bound), and
  the two-clause control. `clustered_few_cluster_properties.py:156-175`, `:321-344`: the same
  omission in `declared_cells` and `generate_property_rows`. The retained `tmle_cv_evaluation`
  cells request `("ate",)` at equal sizes (`:202`), so the per-estimand trigger leaves them alone.
- `tests/studies/clustered_unequal_properties.py`:
  - Remove the `("cluster_robust_fold_evaluated", "iid_control_fold_evaluated", "fold_evaluated")`
    pair from `PAIRS` (`:79-90`) and its `kind` branch (`:192-193`).
  - Give the covariate pair its own R and stream. `_payloads` (`:313-329`) uses one
    `replicates` and `_seed(CLUSTERED, kind, r)` for every pair today. Make it read a per-pair R
    (`COVARIATE_REPLICATES = 4_000` for `kind == "covariate"`, `PROPERTY_REPLICATES` otherwise)
    and a per-pair stream label (`_seed(CLUSTERED, "covariate_fold_evaluated_t_reference", r)`
    for the covariate pair). Set `replicates=4_000` on its two `PropertyCell`s, so the declaration
    and the payloads agree.
  - Assert `estimate.reference_df == COVARIATE_CLUSTERS - COVARIATE_FOLDS` in `_pair_rows` for
    that kind, as `clustered_few_cluster_properties.py:256-259` does. The covariate fit requests
    `(COVARIATE_TARGET,)` = `ey1` at equal sizes (`:166-182`), so (f) does not refuse it.
  - Update `clustered_unequal_cvtmle.py:21-37` (docstring) and `PROPERTY_CELLS` (`:76-94`).
- `tests/studies/support_cases.py:563-572` (`T10.fold_evaluated`) cites
  `clustered_unequal_properties.py:168` and the cell `fold_evaluated_property`, which leaves.
  Move the case to the measured configuration. The cell becomes
  `cluster_robust_fold_evaluated_cluster_covariate`, the source line the covariate fit, the
  settings `_tmle(cross_fit=True, n_folds=10, cv_evaluation=True)`, the data
  `{"clusters": 40, "n": 1200}` and the estimand `("ey1",)`. The case then names a configuration
  its cell measured. It no longer claims 40-cluster evidence for a 200-cluster case. The T10 row's
  reach above 40 clusters rests on 2.1 ($t_{J-V} \to N(0,1)$, so larger $J$ is the easier
  regime) and on the 200-cluster fold-evaluated cells of S3 and S4.
- `tests/studies/evidence/red_cells.py:589-611`: remove each F28 key whose cell passes or leaves;
  remove the `"F28"` entry when empty.

## 4. Tests (fast tier)

### 4.1 Part (d)

- `tests/unit/test_few_cluster_reference.py:482-527`: replace
  `test_forty_clusters_keep_the_normal_reference` by `test_forty_clusters_take_j_minus_v`
  (`(40, 5) -> 35`) and add `(200, 10) -> 190`; keep `(10,5)`, `(12,3)`, `(20,4)`, `(30,10)` and
  the two-fold case. The stacked `pooled` report at 40 stays `None`.
- **Nonzero quantile witness**: on the 40-cluster fit, `(ci_upper - psi) / std_error` equals
  `t.ppf(0.975, 35)` to 1e-12 and differs from `norm.ppf(0.975)` by more than 0.02. A df stamped
  but not used fails here.
- **Mutation control**: monkeypatch `fold_evaluated_reference_df` to return `None` at
  $J \ge 40$; the 40- and 200-cluster cases must fail. The existing
  `test_dropping_the_fold_rule_fails` stays.
- Positive-mass witness: 44 clusters, 4 with zero weight, `V=5` -> 35; a version that counts all
  clusters gives 39 and fails.
- Unit tests of `fold_evaluated_reference_df` for the guards (`V < 2`, result below 1).
- Summary and band (R7): a 40-cluster fold-evaluated fit with two estimands prints the rewritten
  `T_REFERENCE_NOTE` and `NO_T_REFERENCE_BANDS` and builds no default band;
  `simultaneous_bands()` raises with the rewritten refusal text. A 40-cluster stacked fit builds
  its band and prints neither.
- Inherited df (R7): on the 40-cluster fold-evaluated fit, `result.contrast(...)` reports
  `reference_df == 35` and its interval uses `t.ppf(0.975, 35)`; the omitted-variable report's
  quantile (`omitted_variable.py:2689`) reads $t_{35}$.
- Support: `support_cases` `T10.fold_evaluated` (moved, 3.4) classifies `supported` with kind
  `wald_t`; a mutation that removes `wald_t` from the row's kinds turns it experimental.
- Existing tests that (d) breaks, to rewrite in this change:
  `tests/unit/test_cluster_ratio_variance.py:254-284`. Its `cv_evaluation` parameter fits sixty
  unequal clusters and asserts `reference_df is None`. (f) now refuses it: move that parameter
  to a refusal assertion, and keep the other three parameters.

### 4.2 Part (f)

- Pre-fit refusal pin (Definition of done): an unequal-size clustered fit with
  `cv_evaluation=True`, `estimands=("ate",)` raises `CapabilityError` with
  `reason == API_REDIRECTION` and the 1.3 message and alternative, **before any learner**. The
  learners are stubs whose `fit` raises.
- Total-mass witnesses, each a nonzero witness for one branch of the mask:
  - Equal sizes, `ate`: not refused.
  - Equal row counts with unequal weight mass: refused, with the `weight mass` text.
  - Unequal row counts with equal weight mass: not refused.
  - A cluster of zero total weight mass does not make masses unequal.
- **Per-estimand witnesses (R3):** these use equal cluster sizes, unweighted, binary treatment.
  - Clusters with unequal treated counts: `estimands=("att",)` refuses and names
    `number of rows in arm 1`; `("ate",)` on the same data is not refused.
  - Equal treated counts in every cluster: `("att",)` is not refused.
  - A cluster-randomized frame (treated counts $\{0, m\}$): `("att",)` and `("atc",)` refuse,
    while `("ate",)` does not.
  - Unequal control counts with equal treated counts: `("atc",)` refuses and names the
    reference arm; `("att",)` does not.
  - A three-arm frame: `att[2 vs 0]` refuses on unequal arm-2 mass when arm-1 mass is equal.
- Default and `all` requests (Q10): on the unequal-treated-count frame, `TMLE(cv_evaluation=True)`
  with default estimands refuses, naming `att`. `estimands="all"` fits, and its report has no
  `att` or `atc`.
- The method layer: `CrossFitting(fold_evaluation=True)` with `id=` at unequal sizes refuses with
  the same refusal.
- `retarget`: weights that make the masses unequal refuse, and so does re-requesting `att`.
- A learned-rule fit at unequal sizes is **not** refused and keeps the experimental label.
- An unclustered weighted fit and an unclustered `att` fit under `cv_evaluation=True` are not
  refused (the 2.2(7) boundary).
- **Identity check (R9):** take an unequal-size clustered stacked fit, where the equal average
  differs from the stacked point by more than 1e-3. Recompute the per-fold plug-ins from the
  targeted predictions. Check that $\sum_v (M_v/M)\hat\psi_v$ equals the stacked `psi` to 1e-12,
  and that $V^{-1}\sum_v \hat\psi_v$ does not. This pins that the redirect target is the stacked
  point. It is algebra and cannot fail unless the stacked point stops being that weighted mean.
  It is **not** evidence for the refusal. The refusal rests on the law-only ratio-bias tests and
  the refusal pins above.
- `tests/unit/test_refusal_codes.py` and the refusal registry pick up the new refusal; the
  scope-and-refusals row (6) is checked by its own test.
- `tests/unit/test_fold_evaluated_ratio_bias.py`: keep the two law-only tests (about $V$ times the
  pooled bias; none at equal sizes), which back the refusal text. Add a law-only case for the
  treated-mass denominator at equal sizes: the bias is about $V$ times the pooled bias, and none
  when treated counts are equal. Delete the test that compares the oracle with the measured
  cells, which leave the grid.
- Existing tests that (f) breaks or masks (R6), to rewrite in this change:
  - `tests/unit/test_cluster_status.py:616-619` (`test_a_cv_evaluation_fit_keeps_its_interval`)
    fits `cv_evaluation=True` on `unequal_frame` (40 clusters of 2 to 10 rows). Fit an
    equal-size frame, or assert the refusal.
  - `tests/unit/test_fold_evaluated_cluster_variance.py` builds unequal sizes
    (`1 + arange % 3`, `:55-56`) for its `cv_evaluation` fits. The centred-variance tests need an
    equal-mass frame. The one-cluster-fold refusal tests (`:154-197`) must still reach their own
    text, which the new refusal would otherwise pre-empt.
  - `tests/unit/test_support_label.py:539-542` accepts any `CapabilityError`. The default
    estimands include `att`, so the new refusal could satisfy it for the wrong reason. Match the
    one-cluster-fold text.
  - `tests/unit/test_inference_status_reach.py` fits 40 equal clusters with `("ate",)`
    (`:76`). It is unaffected by (f) and moves only through (d), because it now carries
    $t_{35}$: check its assertions.
  - The other files that fit `cv_evaluation=True` with `id=` (grep of `tests/unit`):
    `test_cv_targeting.py`, `test_few_cluster_reference.py`, `test_refusals_before_the_nuisance_fit.py`,
    `test_fold_evaluated_strata_refusals.py`, `test_post_fit_assessment_battery.py`,
    `test_split_plan.py` and `test_plotting_diagnostics.py`. Read each for default estimands or
    unequal sizes. The fast suite is the final check.

### 4.3 Part (g)

- `paired_se_ratio_interval` on synthetic rows: equals `mean(iid) / mean(cluster)`; resampling is
  joint on `replicate` (a version that resamples the two arms independently gives a wider
  interval on positively correlated rows and fails a fixed-seed check).
- **Mutation control 1** (kept): replace each cell's cluster SE with its IID SE in the committed
  rows. Every control must fail on clause 1 (ratio 1).
- **Mutation control 2 (R1):** build synthetic rows where the IID SE equals the empirical SD (no
  cluster effect, calibrated IID), then multiply the cluster SE by 2. The paired ratio reads
  0.5 and clause 1 passes, so the control must fail on clause 2 (positive SE ratio about 2). A
  verdict built from clause 1 alone passes this case, so the test catches it.
- Clause 2 at its boundary: a positive SE-ratio upper endpoint of exactly 1.20 passes, and
  1.2001 fails (`ceiling_judge` is "at most").
- Lost replicates: with one replicate dropped from each arm, the worst case of clause 1 reads
  both arms (the fill moves the IID arm up and the cluster arm to its survivor mean). A version
  that fills only the control arm gives a different bound and fails.
- Verdict recomputation tests of both studies read the regenerated `properties.csv`.

### 4.4 Design tests (each study's own)

- `clustered-unequal-cvtmle`:
  - The published set equals the declaration.
  - The covariate pair's pass probability is computed in the test (5.1): the SE-ratio clause
    and the exact coverage clause, with their product.
  - It is at least 0.95 at the normal-theory planning ratio $\rho_J = E\sqrt{\chi^2_{30}/30} = 0.9917$
    and at $\rho = 0.98$.
  - The test also computes the law's own ratio. Draw cluster totals of the covariate law (no
    fit; at least 20,000 clusters) and take their excess kurtosis $\kappa$. With fold-centred
    totals, $\rho_\kappa \approx 1 - (2/30 + \kappa/40)/8$. Assert pass probability at least 0.95
    at $\rho_\kappa$. If it falls short, stop and report before the declaration; R is not
    changed after a result is seen.
  - The pre-declaration re-score of the committed rows (normal 0.9325, $t_{30}$ 0.9425) is
    recomputed from the parquet and recorded as a constant with its tolerance.
- `clustered-few-cluster-tmle`: the unequal fold-evaluated cells are absent and the configuration
  refuses; both control clauses' pass probabilities (5.2) are computed from the pilot rows and
  recorded.
- `few-cluster-cross-fitted-ltmle`: the control row publishes both clauses; the design test
  records the committed reading of both (paired ratio 0.62 to 0.66; positive SE-ratio upper
  endpoints at most 1.04).

## 5. Studies

All runs on the local 16-core queue after the Opus design review, headed "PRIORITY: fix study",
thread variables set to 1. Each study keeps its declared policy (declared before any run; Q8): S1, S2 and S5
`reporting`; S3 and S4 keep `gated` (`learned_rule_compositions.py:104`, `learned_rule_stacked.py:164`;
corrected after the design review, finding 1).
Budgets use each study's last recorded wall time scaled to 16 cores, plus margin, or a measured
smoke where no wall time is recorded.

### 5.1 S1: `clustered-unequal-cvtmle`, regenerated (parts d and f)

- Law: unchanged (`clustered_unequal_laws.py`; informative and non-informative at 200 clusters;
  the cluster-level covariate law at 40 clusters of 30 rows).
- Cells: every retained cell keeps its seeds and reproduces deterministically (verified for the
  stacked and DR-TMLE pairs, replicates 0 and 1). Removed: the informative fold-evaluated pair
  (configuration refused; Q1). Re-measured on a **fresh stream**: the covariate pair
  `cluster_robust_fold_evaluated_cluster_covariate` (positive) and
  `iid_control_fold_evaluated_cluster_covariate` (control), `TMLE(cv_evaluation=True)`, 10 folds,
  `ey1`, reference $t_{30}$.
- Controls: the IID control targets "a cluster-level covariate makes row independence badly
  wrong"; committed SE ratio 0.345, so power is essentially 1. The paired coverage-gain clause
  (`_paired_cell_verdicts`) also passes with probability about 1.
- Replications and pass probability (positive rule: SE-ratio 99% interval in [0.93, 1.07] and
  exact coverage 99% interval in [0.92, 0.98], `property_verdicts.py:1658-1669`). Model: SE ratio
  sampling SD $0.707/\sqrt R$ (matches the committed interval); coverage $p = 0.945$, a
  conservative value under $t_{30}$, scored with the exact CP rule. Joint pass probability (the
  coverage clause alone is in the last column):

  | R | $\rho=1.00$ | $\rho_J = 0.9917$ | 0.98 | coverage clause |
  | --- | --- | --- | --- | --- |
  | 2,400 | 0.967 | 0.943 | 0.804 | 0.9897 |
  | 2,800 | 0.989 | 0.976 | 0.875 | 0.9966 |
  | 3,200 | 0.996 | 0.990 | 0.922 | 0.9988 |
  | 3,600 | 0.999 | 0.996 | 0.952 | 0.9997 |
  | 4,000 | 1.000 | 0.998 | 0.971 | 0.9999 |

  The planning ratio is chosen without the red cell's reading (R5). Under perfect calibration
  the statistic $\overline{SE}/\mathrm{SD}$ still reads below 1: an SE from a $k$-df variance
  has $E[\hat\sigma]/\sigma = E\sqrt{\chi^2_k/k}$, which is 0.9917 at $k = J - V = 30$. That is
  normal theory, and 2,800 meets 0.95 there. Cluster totals of 30 binary rows are not normal. Excess
  kurtosis $\kappa$ adds $\kappa/J$ to the relative variance of $s^2$ and lowers the ratio to
  about $1 - (2/k + \kappa/J)/8$. A ratio of 0.98 corresponds to an effective variance df of
  12.5 ($1 - 1/(4k)$), which is a generous allowance for that kurtosis. Declare
  **R = 4,000**: pass probability 0.998 at $\rho_J$ and 0.971 at 0.98. The design test
  computes $\rho_\kappa$ from the law and asserts 0.95 there (4.4). A larger R makes the test
  more decisive in both directions, so it buys no pass. Fresh seeds are used because the re-score
  on the committed draws is already known; an unknown outcome is the stronger evidence.
- Declared red-cell reading: a red covariate positive cell whose 99% SE-ratio interval contains 1
  and whose coverage interval contains 0.95 is `finite-sample` and stays under F28 with that
  reading; any other red cell is a defect suspect and is diagnosed before anything else.
- Budget: last run 764 s on 4 cores (0.85 CPU-h); with the larger covariate pair, **2 CPU-h**.

### 5.2 S2: `clustered-few-cluster-tmle`, regenerated (parts f and g)

- Law and grid: unchanged except that `tmle_cv_evaluation` leaves the `unequal_informative` size
  law (12 cells: three counts by four arms). Same seeds for every retained cell, so the `TMLE`,
  `LTMLE` and equal-size fold-evaluated cells reproduce (verified for `tmle_crossfit`) and only
  the DR-TMLE cells change (Finding 1). R = 4,000 per cell (unchanged), primary 1,000 with the R
  `ltmle` comparator (unchanged).
- Controls: every `iid_t_control` reads the two clauses of 2.3. It targets "the law's clustering
  changes this fit's variance by more than any overstatement the SE screen admits". It fails when
  the cluster aggregation is inert (clause 1), and when the positive arm's cluster SE is too wide
  to read the ratio (clause 2) (4.3).
  - Clause 1: committed rows put every cell at 0.59 to 0.77, with upper endpoints at most 0.799
    (old DR-TMLE code). The shipped DR-TMLE gives 0.761 at $J=10$ equal (upper about 0.769 at
    R = 4,000) and 0.728 at $J=30$.
  - Clause 2: the `TMLE`, LTMLE and equal-size fold-evaluated positives sit at most at 1.04.
  - Pass probability is above 0.99 for every cell except the DR-TMLE cells, which the pilot
    computes for both clauses.
- **Pilot before the declaration** (separate stream `pilot`, not the study's): 400 draws of each
  DR-TMLE cell (two size laws by three counts) under the shipped code. From these, compute at
  R = 4,000:
  - the positive arm's pass probability (coverage floor and bias margin);
  - the control's clause 1 pass probability;
  - the control's clause 2 pass probability, from the bootstrap distribution of the SE-ratio
    upper endpoint resampled to R = 4,000, tail included (the $J=10$ maximum was 4.22 in 369
    draws).

  Each must be at least 0.90 for each cell. If a cell falls short, stop and report to the row
  thread, and do not change R, a margin, the ceiling or the law.
- Positive arms: unchanged rule (coverage 99% lower bound at 0.90, bias within 0.25 SD). The
  positive arm's SE ratio is now gated through the control's clause 2.
- Declared red-cell reading:
  - A red DR-TMLE `iid_t_control` on clause 1 is a defect suspect, because the paired ratio does
    not reward noise.
  - A red control on clause 2 means the cluster SE overstates by more than 20%. It is diagnosed
    as a defect suspect of the cluster variance and is not re-declared.
  - A red positive arm with coverage consistent with 0.95 and an SE-ratio interval containing 1
    is `finite-sample`.
  - Anything else is a defect suspect.
- Comparator: R `ltmle` 1.3-0 at the pinned commit and image (`tests/studies/canonical_ltmle.py`),
  primary phase only, unchanged. The R phase runs after the Python phases.
- Budget: last run 2,657 s wall on 16 cores (11.8 CPU-h including R); **12 CPU-h**. Pilot:
  **1.5 CPU-h** (cloud, background, or local).

### 5.3 S3 and S4: `learned-rule-compositions` and `learned-rule-stacked`, regenerated (moved by d)

- Why: their clustered fold-evaluated fits at 200 clusters in 10 folds move from the normal
  reference to $t_{190}$. Nothing else moves; same seeds, same laws, same R. Learned-rule fits are
  outside the (f) refusal (1.4).
- Expected verdicts: unchanged. Re-scoring the committed rows: compositions `clustered__declared`
  coverage 0.9451 to 0.9461; its 200-cluster controls keep the normal critical value and do not
  move (corrected after the design review, nit 6); stacked
  `clustered__fold_evaluated` 0.9433 to 0.9451. SE ratios do not move. Their clustered cells are
  `interval_calibration` and a diagnostic, with no rejection-gated cell (review), and the
  learned-rule band was already refused.
- Policy: both studies keep `gated`, so a red verdict publishes the run and then stops with the
  driver's error.
- Declared reading: any verdict change is a defect suspect, because the only change is a
  quantile 0.64% wider.
- Budgets: compositions 2,179 s on 4 cores (2.4 CPU-h), **3 CPU-h**; stacked 3,947 s on 4 cores
  (4.4 CPU-h), **5 CPU-h**.

### 5.4 S5: `few-cluster-cross-fitted-ltmle`, regenerated (shared control rule; R2)

- Why: the control rule is shared (`few_cluster_crossfit_properties.py:43-45`, `:268`). Once it
  changes, `test_paper_property_verdicts_are_recomputed_from_the_replication_rows`
  (`tests/unit/test_method_evidence.py:942-952`) needs `properties.csv` to equal the new
  summary. `test_the_manifest_hashes_every_published_result` (`:467-494`) needs the manifest to
  hash that file byte for byte. A re-summary would leave a manifest hash describing bytes no run
  wrote, so the study is regenerated in full.
- Declaration: one declaration commit with S2, since both read the one rule. Law, grid
  (`equal40`, `unequal40` by 20 and 30 clusters, three arms), seeds, R (4,000 per cell; primary
  1,000 at 20 clusters) and margins are unchanged.
- Expectation: no LTMLE code changes, so the rows reproduce. Two committed replicates reproduce
  their estimate and SE exactly at the shipped code (2.4). Committed readings put clause 1 at
  0.62 to 0.66 and clause 2 at most 1.04, so every verdict is expected to stay green.
- Declared reading: any row that does not reproduce, or any verdict change, is a defect suspect
  and is diagnosed before registration.
- Budget, from the 2-replicate smoke: 16,000 property fits plus 1,000 primary fits at about
  0.07 s each, about 0.35 CPU-h of fitting, plus the bootstrap summaries. Declared **1 CPU-h**
  (a few minutes of wall time on 16 cores).

### 5.5 Total

About **24.5 CPU-h** (S1 2, S2 12 plus the 1.5 pilot, S3 3, S4 5, S5 1), roughly 1.5 h wall on
16 cores. Order: the S2 pilot first, then S1, S3, S4, S5 and the S2 Python phases, then the S2 R
phase.

## 6. Docs

Rewrite only the text the change touches; then `python -m tests.prose`, judge each finding,
`python -m tests.prose --update`, record `accepted: <reason>` in `tests/prose-report.md`, and
`nox -s docs`.

| page | change |
| --- | --- |
| `docs/technical-reference/inference.md:322-380` | the table row for fold-evaluated estimates: $J-V$ at every count; the paragraph at `:360-364`; replace the "Prefer the stacked report" paragraph (`:366-369`) with the refusal; the band row (`:345-349`) names both cases and says that a clustered fold-evaluated fit at 40 or more clusters has no simultaneous band (R7) |
| `docs/technical-reference/cv-tmle.md:55-95` | the $J-V$ sentence (`:74-76`); replace the unequal-size table and "The fit keeps the interval" with the refusal, its per-estimand trigger (total, treated or control mass) and the identity of 2.2; one paragraph on the row-level boundary of 2.2(7) (the mechanism applies to any random fold denominator; clusters are refused because each fold holds few independent units; rows keep the $O(V/\sqrt n)$ term, by decision); one sentence that the `cv_targeting.fold_evaluated` diagnostic of a fold-targeted fit keeps the equal average (Q6) |
| `docs/technical-reference/point-treatment-tmle.md:571`, `:1311-1316` and `:1680` | the refusal row; the learned-rule `id=` row keeps its experimental note and gains the $J-V$ reference at every count; `:1680` drops "fewer than 40 clusters" for learned rules |
| `docs/technical-reference/scope-and-refusals.md:~147` | a new row: `cv_evaluation=True` with `id=` when a requested estimand's fold-denominator mass differs across clusters, `api_redirection`, link to cv-tmle |
| `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md` | intro (`:5-6`), the control description (two clauses), "Readings of the red cells" (`:168-176`) replaced by the regeneration reason (Finding 1 and its bound), the conservative DR-TMLE SE reading and the refused cells; regenerate the generated blocks |
| `docs/technical-reference/method-evidence/clustered-unequal-cv-tmle.md:66-71` | the removed pair; the covariate pair at $t_{30}$ and R = 4,000; generated blocks |
| `docs/technical-reference/method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md` | the control description (two clauses); generated blocks |
| `docs/technical-reference/method-evidence/learned-rule-compositions.md:45` and `:230` | the formula, and "the normal reference at 200 clusters" becomes $t_{190}$ |
| `docs/technical-reference/method-evidence/learned-rule-stacked.md:169` | the same |
| `docs/user-guide/data-design.md:46` (reader page) | one plain sentence after the $J-2$ sentence: a fit that averages over cross-fitting folds uses the cluster count minus the number of folds, at every cluster count, and needs equal cluster sizes. Link [Clusters](../technical-reference/inference.md#clusters) rather than copying the rules |
| `docs/technical-reference/method-evidence/red-cells.md`, `validation-grid.md` | regenerated from the artifacts; check that nothing hand-written names the removed cells |
| `docs/technical-reference/hard-stop-review.md:127` | F28 items: drop the fold-evaluated df rule, the fold-evaluated point and the DR-TMLE variance from the list |
| `docs/roadmap.md` | X54 (`:1224-1245`): delete rows (d), (f), (g) and say in the intro that they were delivered by this row. Fixes order table (`:41-50`): delete the "clustered intervals" row and renumber. Main-roadmap row (`:133`): tier "3". Tier legend (`:49`): delete the fix line. Red-cell owners: delete the `F28` row (`:532`) and paragraph `:475-478` once no F28 key remains; otherwise reword both to the cells that remain. F28 section (`:2618-2633`): drop "and X54 is the work that closes them" if no red cell remains. Future-investigations table row (`:208`) unchanged |
| `docs/roadmap-delivered.md` | X54 (d), (f), (g): where their record is (this PR, the method-evidence pages, cv-tmle) |
| `tests/canonical/clustered_unequal_cvtmle/README.md`, `tests/canonical/ltmle_few_cluster/README.md`, `tests/canonical/few_cluster_crossfit_ltmle/README.md` | F28 sentences and the control description |
| docstrings | `cluster.py` module and new functions, `influence.py` `ClusterReference`, `tmle.py` `cv_evaluation`, the study modules |

`grep` checklist for the implementer: `X54`, `F28`, `min(J - 2, J - V)`, `min(J-2, J-V)`,
`FEW_CLUSTER_THRESHOLD`, `fewer than 40`, `40 clusters`, `normal reference`, `cv_evaluation`,
`fold-evaluated`, `ratio bias`, `iid_t_control`, `IID_CONTROL_CEILING` across `docs/`, `src/`,
`tests/`. The example notebooks that name X54 (`docs/examples/*.ipynb`) cite it for parts that
stay; leave them unless a cell names (d), (f) or (g), or fits `cv_evaluation=True` with `id=`.

## 7. Order of work, PR split, dependencies

1. (d) code and its tests (3.1, 4.1).
2. (f) refusal and its tests, including the rewrites of the existing tests it breaks (3.2, 4.2).
3. (g) control rule and its tests (3.3, 4.3).
4. Study module edits and design tests (3.4, 4.4); smoke all three regenerated few-cluster and
   unequal studies at 2 replicates per cell; run the S2 pilot (5.2) in the background and record
   its numbers.
5. Docs except generated blocks; fast suite (`pytest -q -n auto --dist loadgroup`), ruff, mypy,
   `nox -s docs`.
6. Implementation review, then the Opus design review of S1 to S5.
7. Declaration commit; local queue items for S1, S2, S3, S4 and S5 (`TRACKER.md` "Study queue").
8. Read and register; red-cell keys, owners table and roadmap edits; generated docs; PR.

One cleverly-tmle PR. The parts share files (`cluster.py`, `influence.py`, the two clustered
studies, `red_cells.py`, the roadmap) and the regenerations must run once, after all three
changes are in (`guide/studies.md`: run a long regeneration once, last). Dependencies: Eric's
answer to Q1 before step 2 is final (the plan proceeds on the refusal meanwhile). Fix-2 owns
`clustered-cross-fitted-ltmle`, which this row does not touch. The band-finite-sample PR 2 may
edit `multiplier.py`; rebase on it if it lands first (the `T_REFERENCE_BAND_REFUSAL` text is the
likely conflict).

## 8. Open questions, with recommended answers

| # | question | recommendation |
| --- | --- | --- |
| Q1 | (f) is closed by refusing the configuration, which removes 12 cells from the few-cluster grid (the three F28 keys among them) and the passing 200-cluster fold-evaluated pair from the unequal study. Is that acceptable under the red-cell rule, or should the configuration stay with its experimental label and the cells stay red under F28? | **With Eric on a decision card; the plan follows his answer.** Working option: **refuse**. The cells leave because the package no longer ships the configuration, a code change that improves what users get: the redirect gives a calibrated interval for the same parameter. It is not a relabelling. The review agrees: shipping the row-weighted average would make the flag a silent alias, and shipping it under the fold-normalised fluctuation would give a point that solves another score. If Eric declines, see "Rev 2" for what changes |
| Q2 | Should the refusal cover clustered `att`/`atc`, whose fold denominators (treated or control mass) are random even at equal sizes? And should unclustered rows stay outside it? | **Answered: yes, as the per-estimand trigger** (1.1, 2.2(6)). It is the same defect, and no registered cell moves. Unclustered weighted rows and unclustered ATT and ATC keep the equal average, as a stated decision (2.2(7)) for Eric to see. They have the same mechanism at $O(V/\sqrt n)$ |
| Q3 | Re-summarize `few-cluster-cross-fitted-ltmle` or regenerate it? | **Answered: regenerate** (R2, 5.4). The harness refuses a re-summary |
| Q4 | Finding 1 shows a DR-TMLE change moved a registered study silently. Add a fast-tier reproduction spot check? | Not in this row: library versions float and a bitwise check would be brittle. The bound is recorded in 2.3. Ask the coordinator to file a harness item ("refit two replicates per study and compare at a loose tolerance") in the fix table at the rank its harm sets |
| Q5 | Fresh seeds and R = 4,000 for the covariate pair? | **Fresh seeds, R = 4,000**, justified in 5.1 from normal-theory Jensen plus a kurtosis allowance, not from the red cell's reading; the design test checks the law's own ratio |
| Q6 | The `cv_targeting.fold_evaluated` diagnostic of a fold-targeted (`cv_evaluation=False`) clustered fit at unequal sizes keeps the equal average. Leave it? | **Leave it.** It takes $J-V$ under (d); cv-tmle.md says it keeps the equal average. The headline is the pooled value |
| Q7 | Source read for the local research thread? | Zheng and van der Laan (2011), *Targeted Learning*, ch. 27 (published locator): confirm the $1/V$ definition with the validation-sample empirical marginal, and whether unequal fold sizes or ratio parameters are discussed. Not blocking: the plan's claims rest on section 2's derivations |
| Q8 | After the fixes, should either clustered study become `gated`? | **No.** Keep `reporting`, as declared (S1, S2, S5; S3 and S4 were already `gated` and stay so) |
| Q9 | Add a reported `d_star_reference` arm (cluster SE of $D^*$ without corrections) to the DR-TMLE cells? | **No.** It needs a private accessor to the correction terms; the diagnosis stays in this plan and the method-evidence narration |
| Q10 (new) | The default estimand set of a binary-treatment fit includes `att` and `atc` (`targets/__init__.py:104-130`). With the per-estimand trigger, a default `TMLE(cv_evaluation=True)` fit with `id=` refuses on almost every clustered observational data set. Refuse, or drop `att`/`atc` from the default set? | **Refuse a default or explicit request, and drop from `estimands="all"`.** That follows the existing precedent (`tmle.py:1955-1968`), where `all` drops what cannot be fitted and an explicit request refuses. Silently shrinking the default report would hide the refusal. The message tells the user to request `("ate", "ey1", "ey0")` explicitly when the total masses are equal, or to use the stacked report |
