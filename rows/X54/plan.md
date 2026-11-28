# X54 plan: few-cluster intervals for TMLE and LTMLE (parts (a), (b), (c), (e), (h), (i))

Rev 3.6, 2026-11-14 (remediates plan reviews 1 and 2, `rows/X54/plan-review.md` and
`plan-review-2.md`, plus the PR B and PR C pilot decisions, the S-i redesign after its declared run, the S-e design review `design-review-c.md` with its confirmation, and the S-a/S-b design review `design-review-d.md`; the changes are listed in section 9). Code read at cleverly-tmle `709e2207` (branch `claude/project-thread-49byk0`,
equal to `origin/main`). Every `file:line` below is at that commit. Probe scripts, their outputs
and the sizing script are in `rows/X54/diag/` (section 2.7 gives the commands). Rev 2's sizing
numbers come from `diag/sizing.py`'s rev 2 functions, output in `diag/sizing-output-rev2.txt`;
rev 3's from its rev 3 functions, output in `diag/sizing-output-rev3.txt`. Fix-4 delivered
parts (d), (f) and (g) in cleverly-tmle #632; its archived plan (`git show 979f23b:rows/Fix-4/plan.md`)
is the model for the study harness this plan reuses.

## Summary

| part | what ships | registered evidence | PR |
| --- | --- | --- | --- |
| prerequisite | the constant-target rule (a fold whose binary training target holds one value predicts that value) extended to the point-treatment outcome regression and to the DR-TMLE leave-two-out outcome regressions (not to any treatment-mechanism regression); the study learner `QuasiBinomialGLM` keeps the last iterate under complete separation, detected scale-free, instead of raising | fast tests only; no registered study moves (3.1) | A |
| (i) | a declared node-variance supplement for a longitudinal parameter whose recursion read a constant 0 or 1 node and whose estimate lies inside its bounds. It changes the interval only on that event, and it is conservative at a true hazard of exactly 0 or 1 | new study `boundary-node-ltmle` (S-i) | B |
| (e) | a calibration verdict for the centered fold cluster variance at 2, 4 and 6 clusters per fold, at V = 2 and V = 5 | new study `few-cluster-fold-variance` (S-e) | C |
| (a), (b) | interval floors per fit family, each set to the smallest count from which every count up to the old floor passes its registered cells. Draws on which the fit withholds or cannot run are counted as misses. A point-TMLE count passes only when both the declared-known and the estimated treatment mechanism pass. A floor certifies an all-draw coverage whose exact 99% lower end is at least 0.90 at R = 4,000 | new studies `few-cluster-floor-tmle` (S-a) and `few-cluster-floor-cross-fitted-ltmle` (S-b) | D |
| (h) | the default learner library at 10, 20 and 40 clusters, in sample and cross-fitted. The "parametric only" caveat goes only where G1, a variance-ratio lower end of 0.8649, a shown-coverage lower end of 0.92 and paired non-inferiority to the GLM baseline all pass and both must-fail controls fail; otherwise an `adaptive_nuisance` support qualifier labels the configurations that fail | new study `few-cluster-adaptive-learners` (S-h) | E |
| (c) | two candidate small-sample constructions measured against the shipped IC variance with $t_{J-2}$ on the same draws: (B) Wang et al.'s inflation $J/(J-p)$ with $t_{J-p}$, a candidate default; (C) a delete-one-cluster jackknife variance with refitted nuisances and $t_{J-2}$ (Fang et al., Section 3.3), offered as `cluster_variance="jackknife"` for fits whose every nuisance is finite-dimensional and, when cross-fitted, whose every fold holds at least 2 clusters; refused otherwise. A declared rule on the same 2,000 draws for all three candidates picks each family's reference, and then its floor | arms of S-a and S-b, extended to 15, 20, 30 and 39 clusters; regeneration of the two existing few-cluster studies if the default changes | D |

Every outcome of every study maps to a declared code and docs change (section 5.8). The
budgets total about 585 CPU-h. Most of that is S-h (R = 4,000 for its new gates) and S-a's
jackknife arms in two mechanism configurations, which run on the local 16-core queue (section 5.9).

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code, tests, artifacts | the `file:line` anchors in section 3; `tests/canonical/ltmle_few_cluster/properties.csv`; `tests/canonical/few_cluster_crossfit_ltmle/` | current behaviour and the committed few-cluster readings | read here |
| `docs/roadmap.md` | X54 (1242-1263), F28 (2613-2629), F31 (2657-2670), Eligibility (217-260), Definition of done (356-394), Red-cell owners (405-) | the request, the kept claims, the acceptance rule | read here |
| `docs/technical-reference/inference.md` | "Few clusters", 417-521 | the shipped floors, the $t_{J-2}$ and $t_{J-V}$ rules, the bootstrap and band behaviour | read here |
| `docs/technical-reference/longitudinal-tmle.md` | "A node with no event", 1037-1083; "Clusters", 2155-2236 | the constant-node rule and status; the clustered LTMLE contract and its few-cluster limits | read here |
| Fix-4 plan, rev 2 | `git show 979f23b:rows/Fix-4/plan.md`, sections 2.3 and 5 | the two-clause IID control, the regeneration practice, the budgets of the existing few-cluster studies | read here |
| Fix-3 plan | `git show 6019021:rows/Fix-3/plan.md`, section 5.1 ("Rule of a gated coverage cell", lines 613-623) and finding B-1 (line 49) | the precedent of counting withheld and failed fits as misses in the lower coverage leg | read here |
| Wang, Park, Small and Li (2024), "Model-robust and efficient covariate adjustment for cluster-randomized experiments", *JASA* 119(548):2959-2971, doi:10.1080/01621459.2023.2289693 | accepted manuscript PMC11795269: Section 4.2, Remark 3; Section 5.2 (simulation results) | Remark 3: machine learning "when the number of clusters is sufficiently large, e.g., m = 100"; "With a small number of clusters, e.g., m = 20, we caution against using complex working nuisance models, and instead recommend parsimonious parametric nuisance models to avoid over-fitting and ensure numerical stability". It cites cross-fitting's finite-sample bias at small samples (Hines et al., 2022, not read here). Section 5.2: "when m = 30, methods with covariate adjustment tend to underestimate the true standard error, causing 0-5% undercoverage" | read first-hand from the PMC accepted manuscript in the rev 1 session; the quoted passages are also recorded in `sources.md` section 4. The published version was not read; the locators are the accepted manuscript's. Rev 2 drops a Section 5.1 learner-library claim that `sources.md` does not record (review m9) |
| Fang, Wang, Hu and Li, arXiv:2510.08438v1 | Section 3.3 (pp. 10-11); Section 4.1; Web Appendix D, Table 16; Discussion (pp. 19-20) | the cluster jackknife: drop cluster $g$, refit the censoring and outcome Cox models, recompute; covariance $((M-1)/M)\sum_g(\hat\theta^{-g}-\bar\theta)(\hat\theta^{-g}-\bar\theta)^\top$; $t(M-2)$ intervals. Applied to a single-stage AIPWCC survival estimator, not a TMLE. No cross-fitting and no machine-learning nuisances (future work, Discussion). **No consistency or coverage result**. Simulations at $M = 50$ and 26, 1,000 replications, coverage about 0.89 to 0.97. No comparison of $t(M-2)$ with any other reference | through `rows/X54/sources.md` (first-hand read by the local research thread, arXiv v1; the journal version was not read). This plan cites only what that file records |
| Wang, Park, Small and Li (2024), arXiv:2210.07324v3 and the accepted manuscript, Section 5 | as recorded in `rows/X54/sources.md` section 4 | the variance multiplied by $m/(m-5)$ (MacKinnon and White 1985, not read), with 5 the number of adjusted covariates, and a $t$ with $m-5$ degrees of freedom. It "improved the coverage probability ... by 1 - 3% for m = 30 and less than 1% for m = 100" (arXiv v3, p. 22). With machine learning at small $m$: "less accurate standard error estimators" from "several outlier point estimates and variance estimates", without undercoverage | through `rows/X54/sources.md` |
| Nugent et al. (2024), arXiv:2208.09508v2, Section 2, p. 9; Benitez et al. (2023), arXiv:2110.09633v4, Section 3.1.2 (p. 16), Section 3.2.1 (p. 19), Section 4.2 | as recorded in `rows/X54/sources.md` sections 2 and 3 | the shipped rule: IC variance of the cluster-level estimator with $t(N-2)$ below 40 clusters (Nugent) or $t(J-2)$ (Benitez). Neither proposes a bias-corrected variance. Benitez's Simulation I: $J = 20$, 500 iterations, TMLE coverage "good-to-conservative" | through `rows/X54/sources.md`. The published versions were not read; the shipped code quotes the published Nugent locator (`_inference_status.py:81-89`) |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542), Theorem 3 | quoted in `longitudinal-tmle.md:2177-2186` | the cross-fitted LTMLE result the cluster-as-unit argument extends | **not read here.** Used only through the shipped contract, which this plan does not change |

No other external source is cited. Hansen (2022), MacKinnon and White (1985), Bell and McCaffrey
(2002), Efron and Stein (1981) and Li et al. (2017) appear only as Fang's or Wang's own citations
and were not read. Section 2 derives everything else from standard steps, marked as this plan's
own derivations: a cluster as the unit, the exact binomial tail, linearity, the delta method,
stacked estimating equations with a Taylor expansion, and the orthogonality of
sequential-regression terms.

## 1. Scope

### 1.1 What ships

1. **Prerequisite (PR A).**
   - `cross_fit_companion` gets the constant-target rule (`_nuisance.py:1133-1149`, `ConstantFit`
     at `:1274-1282`) for the point-treatment binary outcome regression (`:2655-2669`) and for
     the DR-TMLE leave-two-out outcome regressions (`fit_inner_designs`, `:2922-2936`). It never
     reaches a treatment-mechanism regression: a training complement that holds one arm is a
     positivity failure, not a degenerate regression, and keeps its existing refusal (M1). Today
     only the longitudinal recursion passes `constant_folds`. The probe found the DR-TMLE
     leave-two-out fit raising "This solver needs samples of at least 2 classes" on 20 of 400
     draws at 4 clusters on the `equal10` law (traceback in `diag/probe-outputs.txt`).
   - `tests/studies/fractional_glm.py:72-112`: `QuasiBinomialGLM` raises at `:102` when the
     relative deviance change at the iteration cap is at least `1e-8`. Under complete
     separation the deviance falls to about `1e-7` and the relative change sits at the threshold.
     The three probed failures have 29 to 42 rows, deviance below `4e-7`, and coefficients of
     260 to 550. No deviance threshold separates these cases reliably: the separated deviance
     grows with the row count, and its ratio to the null deviance ranged from 2.7e-9 to 1.5e-7
     over the reviewer's 12 separated draws (review 2 N1; rev 2's ratio rule of 1e-8 would still
     raise on 7 of them). The learner therefore detects complete separation directly: at the
     iteration cap, the target is binary on the positive-weight rows and every positive-weight
     fitted value lies within `SEPARATION_TOLERANCE = 1e-6` of its observed class (new). A
     fractional target can never meet that. It then keeps the last iterate and warns
     `QuasiBinomialSeparationWarning`, as its quasi-separation branch already does (m1). This is a
     study learner; the package's `cleverly.learners.GLM` still raises `DataError` at separation
     (`learners/glm.py:340-345`). S-a and S-b therefore also fit every LTMLE draw with the package
     GLM as a reported arm and publish its lost share (M2, 5.1, 5.2). A strictly convex likelihood with a unique maximum
     still returns the same coefficients, so every fit that converges today is unchanged.
2. **Part (i) (PR B).** A longitudinal parameter whose recursion read a constant node
   (`sequential.py:3927-3975`) gets a node-variance supplement when the node's target is an
   observed indicator or its propagated pseudo-outcome, the fit is an `LTMLE` iterated-mean or
   hazard fit (in sample or cross-fitted, static, dynamic, known stochastic or MTP regimes), and
   the estimate lies strictly inside its bounds. The supplement uses the exact one-sided binomial
   bound $\hat h_U = 1-(\alpha/2)^{1/m}$ over the node's $m$ independent units (2.5). If S-i passes, the
   parameter reports an interval under `"influence_curve"`. Otherwise the supplement stays a
   diagnostic and the status is unchanged (5.8).
3. **Part (e) (PR C).** No estimator change unless the study says so. S-e measures
   `TMLE(cv_evaluation=True)` with `id=` at equal sizes, at $(V, J) \in \{(2,4), (2,8), (2,12), (5,10), (5,20), (5,30)\}$,
   on two laws, against a variance-ratio band and a two-sided coverage band (5.3). The declared
   consequences cover a passing result, a fold-count limit and a defect (5.8).
4. **Parts (a) and (b) (PR D).** The single point floor `MINIMUM_INTERVAL_CLUSTERS` (10,
   `_inference_status.py:99`) and the single longitudinal floor
   `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS` (20, `:109`) become a floor per measured fit
   family. Each floor is set by the decision rule of 5.8 from S-a and S-b. The families are
   in-sample `TMLE`, stacked cross-fitted `TMLE`, fold-evaluated `TMLE`, cross-fitted `DRTMLE`
   with a declared known treatment mechanism (`treatment_probabilities=`), in-sample `LTMLE` and
   cross-fitted `LTMLE`. Every other point fit keeps 10 and every other longitudinal fit keeps
   20, because no registered study measures them below those counts. `"few_cluster_plugin"`
   keeps its meaning: from 3 clusters up to one below the fit's floor. A point-TMLE family's
   floor covers fits with an estimated and with a declared known treatment mechanism, so S-a
   measures both and a count passes only when both pass (B4). A floor certifies an all-draw
   coverage whose exact 99% lower end is at least 0.90 at R = 4,000, which is a point coverage
   of about 0.91 or more (M6, 5.8).
5. **Part (h) (PR E).** S-h measures `TMLE` (in sample and stacked) and cross-fitted `LTMLE` with
   the package's default learner library (`learners/library.py:32-110`) for every nuisance, at
   10, 20 and 40 clusters. A pass removes the "parametric only" caveat. A failure adds the
   `adaptive_nuisance` support qualifier and its experimental label where the study failed (5.8).
6. **Part (c) (in PR D).** Two candidates are measured against (A), the shipped IC variance
   with $t_{J-2}$, on the draws of S-a and S-b (2.6, 5.7):
   - **(B) df-corrected inflation** (Wang et al.): variance times $J/(J-p)$, reference $t_{J-p}$,
     with $p = \max(2, d)$ and $d$ the number of baseline covariate columns the fit adjusts for.
     $p = \max(2, \cdot)$ nests the shipped $J-2$, so at $d \le 2$ only the inflation is new.
     (B) is a candidate default for every clustered fit below 40 clusters, except fold-evaluated
     estimates, which keep $t_{J-V}$. If it loses under the 5.8 rule, nothing ships.
   - **(C) cluster jackknife** (Fang et al., Section 3.3): `TMLE(cluster_variance="jackknife")`
     and `LTMLE(cluster_variance="jackknife")`, in sample and stacked or cross-fitted, with
     reference $t_{J-2}$. The variance is $((J-1)/J)\sum_g(\hat\theta^{-g}-\bar\theta)^2$ over refits
     with cluster $g$'s rows removed, every nuisance refitted, and the targeting redone. A
     cross-fitted fit keeps the remaining clusters' fold labels, which needs every fold of the
     split to hold at least 2 positive-mass clusters, so that no refit loses a fold (M4). It is
     allowed only when every nuisance is a `GLM`, an all-`GLM` `SuperLearner` or a declared known
     mechanism, and, when cross-fitted, when every fold of the drawn split holds at least 2
     positive-mass clusters, which the default balanced split gives from $J \ge 2V$ (R5). It ships
     as an option if its arm passes, and it becomes the default for those fits below 40 clusters
     only if the 5.8 rule finds it dominant.
   - Fold-evaluated estimates and `DRTMLE` take neither candidate (1.3).

### 1.2 Refused, with the user-facing text

**R1. An interval at fewer than 4 clusters.** Unchanged (F28). `"no_cluster_variance_plugin"`
below 3; at 3 clusters `"few_cluster_plugin"` stays, because every floor is at least 4.

**R2. The boundary-node supplement outside its reach.** On IPW and g-formula baselines,
sequentially doubly robust (`SDR`) fits, `IPSI`, `msm=` projections and repeated fold draws
(`repeats` above 1), a parameter that reads a constant node keeps `"constant_node_plugin"`. The
status record (`_inference_status.py:596-634`) gains this sentence in `reason`:

```text
On an LTMLE iterated-mean or hazard fit whose estimate lies inside its bounds, the interval adds
the node's variance at the exact one-sided binomial bound of its hazard (X54 part (i)). This fit
is {kind}, whose influence curve at the node is not the node regression's residual times one
clever covariate ({why}), and no construction here bounds its node variance. The plug-in spread
remains under plugin_std_error and plugin_interval.
```

`{kind}` and `{why}` come from a fixed table: SDR reads a doubly robust transform of every later
node; IPSI adds a mechanism term at each tilt node; IPW and g-formula fit no targeted node
regression; MSM pools the regimes' nodes into one projection; repeated draws take a median over
draws whose constant nodes differ. Rev 3.1 adds the kinds PR B found outside 2.5's setting:
`variance="policy_weighted"`, drift-corrected, collaborative, separable-effects, learned-rule,
fold-average, isotonic-projection and continuous-outcome fits (3.2, decision table). Code `inference_gap`, reopened by `F31`. The F31 section
records these kinds as kept claims (section 6).

**R3. A boundary-node interval when the estimate sits on its bound.** Unchanged. A risk of 0 or
1 takes `"out_of_range_plugin"` through `bounded_status` (`longitudinal/estimator.py:4316`,
`:4348`, `:4449`, `:4481`). An exact binomial interval for a zero risk would be a different
construction, and this row does not propose one.

**R4. A boundary-node interval in the rare-event local regime.** Unchanged (F31). The supplement's
validity argument is fixed-law only (2.5).

**R5. The cluster jackknife with a data-adaptive nuisance learner, on a cross-fitted split
with a one-cluster fold, or on `DRTMLE`, a fold-evaluated report, SDR or IPSI.** Pre-fit `CapabilityError`, code `inference_gap`, reopened
by `F28`:

```text
cluster_variance='jackknife' refits every nuisance with one cluster left out and redoes the
targeting. Its variance agrees with the influence-curve variance to first order when each
nuisance is a finite-dimensional model fitted by smooth estimating equations: a GLM, a Super
Learner of GLMs, or a declared known mechanism. {what} is not, and no result read here shows that
leave-one-cluster-out refits of {what} linearize. Fang et al. (arXiv:2510.08438, Section 3.3)
use Cox models only and prove no result. Use the default cluster variance, or pass GLM learners.
```

A cross-fitted fit whose drawn split puts fewer than 2 positive-mass clusters in some fold is
refused after the split is drawn and before any learner, with the same code. The trigger reads
the split, not $J < 2V$: with `stratify_folds` set, `StratifiedGroupKFold`
(`learners/crossfit.py:1257-1261`) does not balance cluster counts, so a fold can hold one cluster
at $J \ge 2V$; the default `random_partition` (`stratify_folds="none"`, `tmle.py:1300`) does
balance them (review 2 m1):

```text
cluster_variance='jackknife' on a cross-fitted fit holds the drawn split fixed and removes one
cluster from its fold. With {J} clusters in {V} folds, fold {k} holds one cluster, so a refit
would lose that fold and change the estimator it is meant to resample. Use at least {2V} clusters
with unstratified folds, fewer folds (n_folds <= {J // 2}), or the default cluster variance.
```

`{what}` names the first offending learner (for example "the outcome learner
HistGradientBoostingClassifier"), or the construction for `DRTMLE` ("the DR-TMLE reduced
regressions, which are fitted on an estimated index"), the fold-evaluated report ("a fold-evaluated
estimate, whose variance is centred within folds"), SDR or IPSI.

### 1.3 Out of scope

- The DR-TMLE linear-remainder exposure in general (`guide/linear-remainder-audit.md`). This row
  lowers the DR-TMLE floor only where the term vanishes: a declared known treatment mechanism (H2).
  A DR-TMLE fit with an estimated treatment mechanism keeps floor 10 (2.2).
- Unequal-size fold evaluation: Fix-4's refusal stands (`cv-tmle.md#clusters-of-unequal-mass`).
- Simultaneous bands under a $t$ reference (unchanged refusal, `inference.md:443-444`).
- The bootstrap at few clusters: it keeps its experimental label (`inference.md:445`).
- A CR2 or Bell-McCaffrey Satterthwaite construction: no source read here gives one for a TMLE or
  AIPW influence-function variance (`sources.md` section 5).
- The jackknife on `DRTMLE`, fold-evaluated reports, SDR and IPSI (R5). Each needs its own
  argument for how the leave-one-out refit interacts with leave-two-out slabs, fold centering or
  the transform.
- Clustered survival targets for part (c): S-b's end-of-study law carries the comparison for
  longitudinal fits. Fang et al.'s survival setting is only motivation here. No cell measures the
  jackknife on a hazard fit, so `cluster_variance="jackknife"` on a hazard fit carries the
  experimental label at every count (its support rows list no evidence).

## 2. Theory

### 2.1 Common setting and the linear-remainder verdict

Clusters $j = 1, \dots, J$ are i.i.d. units with bounded size. The targets are the row-weighted
means and contrasts of the shipped contracts (`inference.md:383-386`). For point treatment the
estimand is identified by consistency, exchangeability given $W$ and positivity. For
longitudinal fits it is identified by the sequential versions. A cluster is the unit of
the influence curve. The variance is $J\,\widehat{\mathrm{var}}(S_j)/n^2$ over cluster totals of
the row curve, which already carries $-\hat\psi$ (`inference.md:355-361`, `:387-396`). The
reference is $t_{J-2}$ below 40 clusters and $t_{J-V}$ for a fold-evaluated estimate
(`cluster.py:695-746`). None of this changes. Parts (a), (b), (e) and (h) are measurements of an
existing construction at smaller $J$ or with other learners: the cluster-as-unit theory is the
same at 4 clusters as at 10 (roadmap X54 intro). Part (i) adds one variance term (2.5); part (c) may swap the variance estimator per family (2.6).

**Linear-remainder check.**

| path | remainder | verdict |
| --- | --- | --- |
| `TMLE` in sample, stacked, fold-evaluated | product $P_0[(g_0-g_n)/g_n\,(\bar Q_0-\bar Q_n)]$, or its fold average; no regression on an estimated index (audit rows "TMLE" and "CV-TMLE") | **no** |
| `LTMLE` iterated mean and hazard, in sample and cross-fitted | a sum over nodes of products; each node regresses a generated outcome on the observed history, never on a fitted index (audit row "LTMLE") | **no** |
| `DRTMLE` cross-fitted, `reduced_crossfit="foldwise"` | the one-wrong branches carry $R_3$ and $\tilde R_5$, linear in one nuisance's error (audit row "DR-TMLE, complete outcome") | **yes** |

For `DRTMLE`, the interval ships at the lowered floor only where the term vanishes: a declared
known treatment mechanism (`treatment_probabilities=`), which is H2 (audit row "DR-TMLE with a
known complete-data treatment mechanism": $R_3 \equiv 0$, and the g-wrong branch cannot occur).
Elsewhere DR-TMLE keeps floor 10 and `"few_cluster_plugin"` below it. That is not a new
withholding status: the DR-TMLE exposure at 10 or more clusters is the DR-TMLE contract remedy's
job, which this row does not take on (1.3). S-a therefore fits `DRTMLE` with
`treatment_probabilities=` set to the exact propensity column, a declared known mechanism the
package can see. The committed few-cluster cells used an oracle learner, which the package cannot
recognize as known. Because the lowered floor applies only under H2, no non-H1 cell is needed:
on its reach the term is identically zero.

### 2.2 Parts (a) and (b): what the estimator does on a draw where a fit "cannot run"

The roadmap records 0.25% to 9% of draws at 4 clusters on which a fit could not run. The probes
at `709e2207` (section 2.7; exploratory, not study streams) separate four causes.

| cause | fits | probe share at 4 clusters | what the estimator does after this row | how the study reads it |
| --- | --- | --- | --- | --- |
| an arm's observed outcomes in the sample take one value | `TMLE`, `DRTMLE` | 5.25% (`equal10`), 0.75% (`unequal_informative`) | point estimate, interval withheld: `"constant_arm_cell_plugin"` (`influence.py:225-278`), unchanged | **withheld**: a miss in the gated coverage leg, absent from the shown-only reading, and its point estimate counts in the bias |
| a node regression's followers all hold 0 or 1 | in-sample and cross-fitted `LTMLE` | 5.25% (`equal10`), 0.75% (`unequal_informative`), 0.6% (`equal40`), 1.5% (`unequal40`) | if S-i ships part (i), an interval with the node supplement; otherwise withheld (`"constant_node_plugin"`) | the shipped behaviour at the declaration commit, which comes after PR B merges (section 7) |
| a training fold's binary outcome takes one value | stacked `TMLE`, `DRTMLE` leave-two-out regressions | 5% of `DRTMLE` fits (`equal10`) | **fixed in PR A**: the fold predicts that value, as the longitudinal recursion already does | an ordinary fit |
| complete separation in a study GLM | in-sample and cross-fitted `LTMLE` (study learner) | 8.3% (`equal40`), 9.4% (`unequal40`); 0.25-0.5% in sample | **fixed in PR A** (study learner): the last iterate is kept, and its predictions near 0 or 1 meet the node bounds and the pooled fluctuation | an ordinary fit |
| the DR-TMLE leave-two-out complement holds no row of an arm | `DRTMLE` foldwise | 1.75% (`unequal_informative`) | post-draw `ValueError` with the `reduced_crossfit='pooled'` remedy (`_strata.py:296-344`), unchanged | **lost**: a miss in the gated leg, as the failure accounting's worst case |

A cross-fitted LTMLE training fold that lacks a first-node level raises `LongitudinalError` after
the draw (`longitudinal-tmle.md:2194-2197`). The probe saw none, and if it occurs it is read as
**lost**.

**Why count these draws as misses.** The fit gives the user no interval on these draws. Coverage
measured on shown fits only is the conditional claim $P(\text{cover}\mid\text{shown})$. That is a
fair claim in itself, but the shown event depends on the data: a law with near-degenerate arms
would show intervals only on its easier draws. The gated leg therefore reads coverage over all
$R$ requested draws, with every withheld or lost fit as a miss. That bounds
$P(\text{shown and cover})$, which can only understate the procedure. This is Fix-3's lower leg
(`git show 6019021:rows/Fix-3/plan.md:613-617`; `tests/studies/small_sample_wald_properties.py:16-21`). The
shown-only coverage and the withheld and lost shares by cause are published beside it, so the
reader can see both the conditional claim and its price. No draw is dropped or redrawn, and the
failure accounting's lost-replicate fill reads a lost fit as a miss.

**What a passing count certifies (M6).** G1 is the rule that set the shipped anchors: the
committed few-cluster cells at 10 and 20 clusters have lower ends of 0.913 to 0.92. It passes a
true all-draw coverage of 0.912 with probability 0.49, 0.915 with 0.74, 0.92 with 0.965 and 0.925
with 0.999 at R = 4,000 (`diag/sizing-output-rev2.txt`). A floor therefore certifies an all-draw
coverage whose exact 99% lower end is at least 0.90, that is a point coverage of about 0.91 or
more, not nominal coverage. The method-evidence pages and the floor tables state exactly that,
with the shown-only SE ratio and its 99% interval published per count. Rev 2 takes option (a) of
the review (keep 0.90 and say what it certifies) rather than adding the [0.80, 1.20] SE-ratio
screen to "passes", because the screen would apply to the committed anchors too and the anchors
were never judged by it; the calibration reading of part (c) (5.7) is where a count's nominal
calibration is judged.

Consequence: a count whose withheld share is above about 3% fails the gated leg at a conditional
coverage of 0.95 (sizing in 5.1). On the `equal10` law at 4 clusters, the 5.25% constant-arm
share puts the leg near its floor even with the 0.97 shown-only coverage the probe read. That
is the honest reading. The fit withholds often there, and the floor stays above 4 unless the
shown intervals are conservative enough to absorb it.

### 2.3 Parts (a) and (b): exploratory readings that the design must expect

These are single-process probes of 400 draws (point fits) or 1,000 draws (cross-fitted LTMLE),
on seeds outside every study stream. The point probes ran the committed configuration, an
oracle treatment learner (`OracleTreatment(ExactPropensity())`), which matches neither of S-a's
two configurations exactly (n2). The constant-arm and leave-two-out shares depend on the
outcomes and the split, not on the mechanism, so they carry over; the S-a pilot re-measures the
coverage of both configurations. Raised fits are excluded here, which the study does not do.
Under the guide's coverage rule they are not narrated as findings. They size the pilot and warn
the reviewer.

- Point fits at 4 and 6 clusters: shown-only coverage 0.93 to 0.99. In-sample `TMLE` on
  `unequal_informative` at 6 clusters read 371 of 398 (0.932).
- Cross-fitted `LTMLE` on `unequal40` read 0.951, 0.925, 0.913 and 0.921 at 4, 6, 8 and 10
  clusters (mean SE over SD 0.84 to 0.94). On `equal40` it read 0.978, 0.942, 0.952 and 0.942.
  The committed `unequal40` cell at 20 clusters passes. Unequal sizes below 20 clusters may
  under-cover by about 3 points. This is the regime where a linearization variance of a ratio
  of cluster sums is known to run small. Part (c) is the place for a better reference. Under
  G1 such a count passes with probability between 0.5 and 0.97 (2.2), so a floor may well be
  set at or below these counts. That is the declared meaning of a floor (a lower end of 0.90),
  and the calibration reading of part (c) reports these counts as uncalibrated if the band
  fails.

### 2.4 Part (e): what "calibrated" means for the centered fold variance

Fold $v$ holds $J_v$ clusters. The fold-evaluated variance is
$\hat\sigma^2 = V^{-2}\sum_v J_v s_v^2/n_v^2$, with $s_v^2$ the divisor-$(J_v-1)$ variance of the
fold's cluster totals (`inference.md:453-458`; Fix-4 plan 2.1). Under i.i.d. cluster totals and
equal folds, $E[s_v^2] = \tau^2$ exactly for any distribution of the totals. So the variance
estimator is unbiased to first order whatever the totals' kurtosis, and the variance ratio
$E[\hat\sigma^2]/\mathrm{Var}(\hat\psi)$ has target 1. The SE ratio does not: even under exact
normality $E[\hat\sigma]/\sigma = c_k = E\sqrt{\chi^2_k/k}$ with $k = J - V$, which is 0.886 at
$k=2$, 0.951 at $k=5$, 0.984 at $k=15$ and 0.990 at $k=25$ (`diag/sizing-output.txt`). A
heavy-tailed total lowers it further by an amount that depends on the law. Gating the SE ratio
against $[0.93, 1.07]$ would fail a perfectly calibrated variance at $k = 2$ and pass a biased one
whose Jensen gap happens to offset its bias. The calibration statistic of S-e is therefore the
**variance ratio**, against the squared calibration band $[0.93^2, 1.07^2] = [0.8649, 1.1449]$,
plus the two-sided exact coverage band $[0.92, 0.98]$ of the $t_{J-V}$ interval. Coverage is what
the $t$ reference claims. The SE ratio and $c_k$ are reported. The two are the same claim at
large $k$, where the SE ratio is the square root of the variance ratio. This is a stricter
instrument than the SE ratio at small $k$, not a looser margin: its band is the same band on the
variance scale.

**Rev 3.2: what the PR C pilot showed, and what follows** (worktree of PR C,
`tests/studies/few_cluster_fold_variance*.py`, `tests/canonical/few_cluster_fold_variance/pilot.csv.gz`;
probe and sizing in `diag/sizing-output-rev32.txt` and `diag/se-iid-median-power.txt`).

1. *The limit is the training complement, not the validation fold.* At 2 clusters per
   validation fold the $V = 5$ cells (8 training clusters) read variance ratios of 1.15 and 1.04
   and the $V = 2$ cells (2 training clusters) 7.63 and 17.4. The fold-centring argument above
   concerns the validation fold and holds at $J_v = 2$; what breaks is the nuisance fitted on the
   training complement of $J - J_v$ clusters. The floor S-e can set is therefore a floor on
   training clusters, $\min_v (J - J_v)$, which is $J(V-1)/V$ at equal folds. The design's
   training counts are 2, 4, 6 ($V = 2$) and 8, 16, 24 ($V = 5$).
2. *The excesses with an estimated propensity are outlier variance estimates.* A propensity
   fitted on 2 to 6 training clusters (20 to 180 rows, unpenalized, bounded at 0.01) occasionally
   nears separation, the clever covariate reaches 100, and that draw's SE explodes: the largest SE
   in SD units is 107 (`cluster_covariate`, (2,4)), 26 (`equal10`, (2,4)) and 9.5 at 4 training
   clusters. The mean of $\hat\sigma^2$ is carried by those draws: dropping the top 5% of
   $\hat\sigma^2$ gives 0.91 to 1.18 where the mean gives 1.3 to 17, and coverage stays 0.92 to
   0.96. This is the failure Wang et al. report for small $m$ ("several outlier point estimates
   and variance estimates", `sources.md` section 4), here driven by the training complement.
3. *The excesses with the true propensity are within pilot noise.* `equal10` at $V = 2$ reads
   1.17, 1.06 and 1.12 and `cluster_covariate` (5,20) reads 1.10 with the true propensity. At 400
   draws the ratio's relative SE is about 0.07 to 0.09 (the variance of $\hat\psi$ alone
   contributes $\sqrt{2/400}$), so these are 1.4 to 1.9 SE from 1, their 5%-trimmed values are 0.99
   to 1.07, and the largest SE is at most 2.7 SD. No mechanism in the construction pushes the
   ratio above 1: given the training folds, $E[s_v^2]$ is the conditional variance of the totals,
   and the variance of $\hat\psi$ adds the variance of the conditional mean, so if anything the
   ratio's target is at most 1. The law needs no change, and the declared run (R = 8,000)
   resolves 0.03 instead of 0.08.
4. *What the variance ratio of means can and cannot gate.* Its lower side detects an
   underestimated variance, which is the failure that costs coverage, and a heavy upper tail
   only raises it. Its upper side measures the mass of outlier SEs, not calibration: a ratio of 7
   came with coverage 0.952. Gating the upper side would make a conservative tail a defect
   suspect with no defect to fix (`guide/studies.md`, "Red cells": a red row is finite-sample
   only when its SE ratio's interval contains 1), so rev 3.2 gates the variance ratio's
   **lower** end only, gates the **two-sided** coverage band, whose upper leg (0.98) still
   catches a variance that is too large on typical draws, and **reports** the upper side, the
   trimmed ratio and the largest SE as the tail limit. This is decided from the mechanism in item
   2, before the declaration.

### 2.5 Part (i): the node-variance supplement

**Setting.** An `LTMLE` iterated-mean or hazard fit. At node $t$ the curve of a parameter has the
term $C_{t,i}(Z_{t,i} - \bar Q^*_{t,i})$ on the node's fitted rows $R_t$
(`SequentialStep.trained_on`, `sequential.py:715`), where $Z_t$ is the node's target and $C_t$ the
parameter's coefficient on that residual: the step's `clever` array (`:734`) for a regimen mean,
or `hazard_clever` (`:905`) on a hazard fit. The same derivative maps a contrast, ratio or
cumulative quantity onto the regimen means. When $Z_t$ holds one value $b\in\{0,1\}$ on $R_t$,
the regression is $b$, the term is identically zero, and the plug-in variance omits
$\sum_{i\in R_t} C_{t,i}^2\,\mathrm{Var}(Z_{t,i}\mid H_{t,i})$ (`longitudinal-tmle.md:1060-1066`).
Upstream nodes whose pseudo-outcome became constant only because of that node are flagged too
(`constant_nodes`, `sequential.py:3927-3959`).

**Construction.** For each flagged node $t$ of each regimen fit, let $m_t$ be the number of
independent units with a positive-weight row in $R_t$: rows when unclustered, clusters when
clustered. Put

$$\hat h_{U,t} = 1 - (\alpha/2)^{1/m_t},\qquad s_t^2 = \hat h_{U,t}(1-\hat h_{U,t}),$$

with $\alpha$ the fit's level. For each regimen fit $r$, flagged node $t$ and unit $u$ define the
loading $\ell_{r,t,u} = s_t \sum_{i \in R_{r,t} \cap u} |C_{r,t,i}|$ (for a regimen mean $C \ge 0$, so the absolute value changes nothing there). An estimate with gradient
$\lambda$ over the regimen levels (a single mean has $\lambda = 1$) adds

$$\hat\sigma^2_{\text{node}}(\lambda) = n^{-2}\sum_u \Big(\sum_{t\ \text{flagged}}\ \sum_r |\lambda_r|\,\ell_{r,t,u}\Big)^2 \quad\text{clustered},$$

$$\hat\sigma^2_{\text{node}}(\lambda) = n^{-2}\sum_u \sum_{t\ \text{flagged}} \Big(\sum_r |\lambda_r|\,\ell_{r,t,u}\Big)^2 \quad\text{unclustered (each unit one row)},$$

and its reported variance is $\hat\sigma^2_{IC} + \hat\sigma^2_{\text{node}}(\lambda)$. A derived estimate
(contrast, ratio, RMST, RMTL, incidence total) uses its delta-method gradient, as the
policy-weighted covariance does (`inference/policy.py:1-30`, `:120-146`), but the node term is
not a quadratic form in a fixed covariance: the fit stores the per-unit loading array and
evaluates the bound for each $\lambda$. On the range-logit scale the term is carried by the same
delta-method slope as the curve variance. The $t$ reference of the curve stays.

**Why each piece.**

1. *The bound.* With zero events among $m$ independent units whose node hazard is $h$,
   $P(\text{no event}) = (1-h)^m$. The value $\hat h_U$ solves $(1-h)^m = \alpha/2$, the exact
   one-sided $1-\alpha/2$ upper limit for $h$ (a binomial tail; no source needed). With
   clusters, $P(\text{no event in a cluster}) \le 1 - h$ for any within-cluster dependence, so
   $P(\text{no event}) \le (1-h)^{J_t}$ and the bound over $m_t = J_t$ clusters holds without a
   dependence model. The case "all hold 1" is the mirror image with $1-h$.
2. *The per-unit sum (m6).* The omitted noise of unit $u$ is $N_u = \sum_{r,t}\lambda_r\sum_{i\in R_{r,t}\cap u}C_{r,t,i}\,e_{r,t,i}$,
   with $e$ the node residual. Its variance, whatever the correlation of residuals of different
   rows, nodes and regimens within the unit, is at most $(\sum_{r,t}|\lambda_r|\,\mathrm{sd}(\sum_{i}C_{r,t,i}e_{r,t,i}))^2$
   (Minkowski), and each inner sd is at most $\ell_{r,t,u}$ when every row's residual
   variance is at most $s_t^2$ (the $\rho = 1$ bound within a node). Units are independent, so
   the sum over $u$ bounds the variance of $\sum_u N_u$. Unclustered, a row's residuals at
   different nodes are martingale increments and are uncorrelated, so the cross-node terms
   vanish and only the cross-regimen terms of the same row and node remain. This replaces
   rev 1's "independent phantoms across regimens".
3. *Where the bound is exact.* Unclustered with static regimens, the followers of `always` and
   `never` are disjoint after the first treatment node (`trained_on` holds the regimen's
   followers, `sequential.py:711-715`), so each row appears in one regimen at a flagged node and
   the formula reduces to the sum of the regimens' own supplements. Rev 1's claim that "two
   regimens' node noises share rows" was false there (m3). Rows are shared across regimens only
   through clusters, or through dynamic regimens whose follower sets overlap, and there the
   absolute-value sum is conservative.
4. *Fixed-law validity.* At a law whose node hazards lie in $(0,1)$ and whose node risk sets
   grow linearly in $n$, a flagged node has probability at most $(1-h_{\min})^{c n}$. The
   supplemented interval differs from the ordinary one only on that event, so it inherits the
   shipped theorem's coverage at every such law. This is the argument the roadmap states
   (X54 (i)), and it needs no new limit theorem.
5. *Conservative at a true hazard of exactly 0 or 1.* There the true node term and every
   upstream term it feeds are identically zero. The true $\bar Q_{0,t}$ is constant, so every
   later-to-earlier pseudo-outcome built from it is exact on that node, and the point estimate
   has no error from it. The supplement adds a non-negative variance to a correct point and a
   correct curve for the other nodes. The interval is then at least as wide as the oracle one,
   which is conservative.
6. *The all-ones case and the bounds (B2).* If every follower of a regimen holds 1 at a node of
   a single-cause risk or binary end-of-study mean, every upstream pseudo-outcome of that regimen
   is 1 and its mean is exactly 1, on its bound, so the level takes `"out_of_range_plugin"` (R3)
   and the supplement never applies to it. The mirror case reaches an estimate inside its bounds
   only through a derived estimate that also reads another regimen (a contrast `always - never`
   with `always` on its bound), or through a cause-specific incidence when the all-cause hazard
   is 1 and the causes vary. Rev 2 measures the zero case only (S-i); item 5's argument and a
   unit witness on such a contrast (4.2) carry the mirror case.

7. *The hazard path (rev 3.1).* On a hazard fit the coefficient of a residual of node $t$'s cell
   in the curve of a risk is the hazard clever weight at $t$ times a survival factor in
   $[-1, 1]$, so $|C_{t,i}| \le$ `hazard_clever` at $t$ (`boundary_coefficient`, `sequential.py:4010-4022` on
   the PR B branch). Using the clever weight as $C$ makes each loading an upper bound, so the Minkowski
   bound of item 2 still holds, and items 4 and 5 hold unchanged: the interval differs from the
   ordinary one only on the flagged event, and at a true hazard of exactly 0 it adds a
   non-negative variance to a correct point. **Decision: part (i) ships on the hazard path**,
   under the same status as the iterated-mean path, on that argument plus a unit witness of the
   bound (4.2) and law B's cells (5.5). The evidence is weaker than on the iterated-mean path and
   is stated so: the hazard path fits a held baseline treatment, under which a node flagged often
   carries at most a few percent of the curve variance (5.5, law B), so no cell can attribute a
   coverage change to the supplement there; law B shows only that the supplement does not lose
   coverage on firing draws, and its width cost. Refusing instead would withhold an interval whose
   validity follows from the same two arguments and a bound that only widens it, which is the
   worse choice on merits. If law B's firing floor or zero cell is red, the hazard path takes
   the R2 refusal with the text "a hazard fit, whose node coefficient is bounded rather than
   computed, and whose registered cells (boundary-node-ltmle, law B) {what failed}" and the
   iterated-mean path ships alone (5.8).

**What it does not claim.** In finite samples at an interior law where the flagged event is
common, nothing above guarantees coverage. That is what S-i measures, on the draws where the
supplement acts. It also does not claim anything about the draws where no node is flagged: at a
law where a node is flagged often, those draws hold one or two events at that node, and the
shipped interval there is in the rare-event regime of R4 (5.5). A common $\hat h_U$ for
every row ignores heterogeneity in $h(H_t)$. The fixed-law argument does not need it, and the
study measures its finite-sample effect. The rare-event local regime stays with F31 (R4).

**Linear remainder.** No. The supplement changes the variance only, and the remainder is the
LTMLE sum of products.

### 2.6 Part (c): the candidate constructions

**What the sources give.** Four sources recommend a $t$ reference with the cluster count minus a
small constant for an influence-function interval: $J-2$ (Benitez, Nugent, Fang) and $m-5$ with
a variance inflation $m/(m-5)$ (Wang et al.). None compares them head to head (`sources.md`
section 5). The only bias-corrected variance is Fang et al.'s jackknife, with simulations and no
theory. The constant 2 in $J-2$ comes from a model with an intercept and a cluster-level
treatment indicator (Fang, p. 11, citing Li et al. 2017, not read). Wang's 5 is the number of
adjusted covariates. Every candidate is asymptotically the shipped interval: $J/(J-p) \to 1$,
$t_{J-p} \to N(0,1)$, and the jackknife variance matches the IC variance to first order (below).
So none needs a new limit theorem, and like $t_{J-2}$ itself (`hard-stop-review.md:127`: "a
recommendation with no derivation") each is a finite-sample choice accepted only by measurement.
The roadmap's X54 (c) acceptance is exactly that: "a reference with its registered study".

**(B) the inflation.** $\hat\sigma^2_B = \frac{J}{J-p}\hat\sigma^2_{IC}$, reference $t_{J-p}$,
$p = \max(2, d)$. The intent is MacKinnon and White's degrees-of-freedom correction for the
fitted parameters (via Wang, not read first-hand). The package's analogue of Wang's adjusted
covariates is the baseline covariate columns of the outcome and treatment designs, $d$ after
encoding. With $p = \max(2, d)$ the rule never loses degrees of freedom relative to the shipped
$J-2$. Where $J - p < 1$ the candidate gives no interval, and the study reads that as withheld.

**(C) the jackknife, and why it is a natural extension only with finite-dimensional
nuisances.** [derivation] With every nuisance a GLM or known, the TMLE (fixed iteration count,
logistic fluctuation) is a finite-dimensional M-estimator over i.i.d. clusters. Its stacked
estimating equations are the nuisance scores, the fluctuation score and the target's plug-in
equation. Write $\tilde\psi_g$ for the cluster-level influence function of that stack, which
includes the nuisance-estimation terms. Under twice continuously differentiable estimating
functions and a nonsingular derivative, a one-step Taylor expansion around the full-sample
solution gives
$\hat\theta^{-g} - \hat\theta = -\tilde\psi_g/(J-1) + r_g$ with $\max_g |r_g| = o_P(J^{-1})$. Hence

$$\frac{J-1}{J}\sum_g(\hat\theta^{-g}-\bar\theta)^2 = \frac{1}{J(J-1)}\sum_g(\tilde\psi_g-\bar{\tilde\psi})^2\,(1+o_P(1)),$$

the cluster variance of the stacked influence function. That is consistent for the estimator's
variance, so with $t_{J-2}$ the jackknife interval has the shipped limit. Two remarks on merit:

1. With an estimated, correctly specified parametric treatment mechanism and a misspecified
   outcome regression, $\tilde\psi$ is the
   efficient curve minus its projection on the propensity score's scores. The IC variance of the
   efficient curve alone, which the package reports, is then conservative, while the jackknife
   targets the actual variance. With the exact propensity they agree.
2. The jackknife carries the finite-sample nonlinearity of the ratio of cluster sums and of the
   nuisance refits that the linearization drops. That is where the probes saw the unequal-size
   under-coverage (2.3), and where Wang et al. saw underestimated SEs at $m = 30$.

The expansion needs smooth estimating functions. The pieces that are not smooth (the $q$
bounds' clip, the `ConstantFit` rule, a constant arm cell in a refit) bind on a set whose
probability vanishes at an interior law. At few clusters they happen, so a leave-one-out refit
that withholds or raises makes the jackknife undefined for that draw. The fit then withholds
the interval with the reason "leave-one-cluster-out refit {g} {what happened}", and the study
reads it as withheld. With a data-adaptive learner, the remainder $r_g$ would need a stability
bound on the learner, which no source read here gives. Fang et al. used Cox models only and list
machine learning as future work. Hence R5.

**Cross-fitted fits.** The jackknife of a cross-fitted fit holds the drawn split fixed and removes
cluster $g$ from its fold. Given the split, the estimator is a deterministic function of the
clusters, and the expansion above applies fold by fold with $V$ fixed. Redrawing the split per
refit would add split noise to every $\hat\theta^{-g}$ and inflate the jackknife.

The argument needs $V$ fixed across refits, so every fold must keep at least one cluster after
any removal: every fold of the split holds at least 2 positive-mass clusters, which for a
balanced whole-cluster split is $J \ge 2V$ (M4). Below it, a refit that removes a fold's only
cluster would run with $V-1$ folds, a different estimator, and the jackknife would resample
something other than the reported fit. Rev 2 does not drop the empty fold; it refuses (R5),
reading the drawn split rather than $J$ and $V$ (a stratified split need not be balanced).
S-a's stacked TMLE uses $V = \min(5, J)$ and S-b's LTMLE caps its five folds at $J$
(`longitudinal-tmle.md:2194`), so (C) is defined for those families only from $J = 10$; the
study reads (C) at counts 4 to 9 as withheld on every draw without running refits.

**Derived estimates.** Contrasts, ratios and other smooth functions take the jackknife covariance
of the arm-level vector, as Fang does with the two-arm covariance, through the delta method. That
is the same gradient route as `PolicyVariance` (`inference/policy.py:120-146`).

**Linear remainder.** No. (B) and (C) change only the variance and the reference.

### 2.7 Diagnostic commands and outputs

Run from `/home/user/cleverly-tmle` with `PYTHONPATH=.` and the five thread variables at 1.

```console
python <plans>/rows/X54/diag/probe_a.py equal10 4 400 0 tmle_crossfit,tmle_in_sample,drtmle_crossfit,ltmle_in_sample
python <plans>/rows/X54/diag/probe_a.py unequal_informative 4 400 0 tmle_crossfit,tmle_in_sample,drtmle_crossfit,ltmle_in_sample
python <plans>/rows/X54/diag/probe_a.py equal10 6 400 0 ...      # and unequal_informative 6
python <plans>/rows/X54/diag/probe_b.py equal40 4 1000           # 4, 6, 8, 10 for equal40 and unequal40
python <plans>/rows/X54/diag/irls.py                              # separation diagnosis
python <plans>/rows/X54/diag/tb.py                                # DR-TMLE two-class traceback
python <plans>/rows/X54/diag/sizing.py                            # rev 1 section 5 numbers
python -c "import sizing; sizing.rev2(); sizing.rev2_sh_sizing()"  # rev 2 numbers, from diag/
```

`sizing.py` needs numpy and scipy (the cleverly-tmle `.venv`). The review's own stand-in for S-i,
`diag/review/si_control.py` and `si_control2.py`, is cited in 5.5.

Wall times: `probe_a` about 450 s per 400 draws (4 fits), `probe_b` about 48 s per 1,000 fits,
`sizing.py` about 2 minutes. Outputs: `diag/probe-outputs.txt`, `diag/sizing-output.txt` and `diag/sizing-output-rev2.txt` (rev 2
functions about 6 minutes). Default
library timing (one fit each, J = 20, `equal10`): stacked `TMLE` 19.1 s, in-sample `TMLE` 3.9 s.

## 3. Code

### 3.1 PR A: prerequisite fixes

- `src/cleverly/estimators/_nuisance.py`:
  - `:2655-2669`: when `outcome_task` is a binary classification without declared classes, pass
    a `constant_folds` list to `cross_fit_companion`, so that a fold whose observed binary
    outcome takes one value predicts it (`ConstantFit`, `:1274-1282`). Record the folds in the
    nuisance diagnostics as `TMLE_CONSTANT_TARGET_IN_FOLD`, the point-treatment twin of
    `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD`. The guard at `:1128-1129` (binary, no classes) already
    states the precondition. The by-arm branch (`_fit_outcome_by_arm`, `:1769-1784`) takes the
    same argument.
  - `:2922-2936` (`fit_inner_designs`, the DR-TMLE leave-two-out outcome regressions): the
    same. **Not** `:2881`, the DR-TMLE mechanism regression: it passes `classes=arms`, which the
    `:1128-1129` guard refuses, and a training complement that lacks an arm is a positivity
    failure. Predicting $g = 1$ for the other arm would make $1/g$ infinite in the held-out slab
    and only `g_bounds` would hide it (M1). That complement keeps its existing refusal path.
  - When the whole sample's binary outcome is constant within an arm, the in-sample fit already
    withholds through `"constant_arm_cell_plugin"`. This change touches only training folds.
- `docs/technical-reference/point-treatment-tmle.md`: one paragraph "A fold with one outcome
  value", in the style of `longitudinal-tmle.md:1037-1083`. The roadmap is not touched.
- `tests/studies/fractional_glm.py:72-112`: add `SEPARATION_TOLERANCE: Final = 1e-6`. In the
  `else:` branch at the iteration cap, if the target is binary on the positive-weight rows and
  `np.all(np.abs(fitted - y)[w > 0] <= SEPARATION_TOLERANCE)` (complete separation, detected
  directly; review 1 m1, review 2 N1), warn
  `QuasiBinomialSeparationWarning` with "complete separation, last iterate kept" and keep the
  coefficients. Raise only when the deviance is neither converged nor separated. Docstring:
  the MLE does not exist under complete separation, and the predictions tend to 0 and 1 on the
  separated rows, which the last iterate approximates.
- **Does any registered study move?** Only a draw that raised today can change. The implementer
  greps every committed `property-replicates.parquet` and `replicates.parquet` failure record
  (the failure accounting writes the exception text) for "at least 2 classes" and "IRLS did not
  converge". If a registered study's recorded failure carries either text, that study moves and
  is regenerated in PR A under the guide's defect rule. The plan expects none, because every
  shipped study grid excludes the counts where these failures occur. Record the grep result in
  `rows/X54/progress.md`.

### 3.2 PR B: part (i)

- `src/cleverly/inference/node_variance.py` (new):
  - `BOUNDARY_ALPHA_SPLIT = 0.5`, the half of $\alpha$ the one-sided bound uses.
  - `hazard_bound(units: int, alpha: float) -> float`, which returns $1-(\alpha/2)^{1/m}$ and
    raises below one unit.
  - `NodeLoadings`, frozen: `levels`, `loadings` (a units $\times$ levels $\times$ flagged-nodes
    array of $\ell_{r,t,u}$), `clustered` (bool), `nodes` (the flagged
    `(regimen, cause, horizon, node, units, bound)` records), and
    `bound(gradient) -> float`, the 2.5 formula: per-unit sum over nodes and levels when
    clustered, per-unit-and-node sum over levels when not. `NodeVariance` follows
    `PolicyVariance` (`inference/policy.py:120-146`): `loadings`, `gradient`,
    `influence_variance`, `node_variance`, with `variance = influence + node`, `interval(...)` and
    `test(...)` that keep the curve's scale, slope and $t$ reference.
- `src/cleverly/inference/influence.py:1111-1130`: add the field `node: NodeVariance | None = None`
  to `ParameterEstimate`. `variance_source` (`:1139`), `_interval` (`:1294`), the test at `:1359`
  and the spread columns at `:1651-1657` read it beside `policy`. A fit carries at most one of
  `policy` and `node` per estimate. When both would apply, the node supplement is added to both
  variances and the larger is reported, which keeps the policy rule's guarantee
  ($\hat\sigma\ge\hat\sigma_{IC}$) and the supplement.
- `src/cleverly/longitudinal/sequential.py`: `boundary_loadings(fit: RegimenFit, data, alpha) -> tuple[NodeLoading, ...]`
  next to `constant_nodes` (`:3927`). For each flagged node it reads `trained_on` and `clever` (or
  `hazard_clever` on a hazard fit), the weights, and the cluster labels. It returns per-unit
  loadings and $m_t$. It returns `None` for a fit outside the reach of 1.1(2), the `{kind}` key
  of R2.
- `src/cleverly/longitudinal/estimator.py:4596-4607` (`_parameter_status`): a parameter whose
  read fits are all inside the reach takes the fit status (not `"constant_node_plugin"`) and a
  `NodeVariance`. A parameter that reads any out-of-reach fit keeps the status with the R2
  reason. The four `bounded_status` calls (`:4316`, `:4348`, `:4449`, `:4481`) still apply after
  it, so an estimate on its bound keeps `"out_of_range_plugin"`.
- Derived estimates: the contrast, ratio, RMST, RMTL and incidence-total builders carry `node`
  through the gradient exactly as they carry `policy`. The implementer greps for `policy=` in
  `src/cleverly/longitudinal/` and `src/cleverly/inference/results.py` and adds `node=` beside
  each.
- Bands: an estimate with `node` is left out of the simultaneous band, as a constant-node
  estimate is today (`longitudinal-tmle.md:1075`). `NO_CONSTANT_ARM_BANDS`-style summary text
  names it: "{names} add a boundary-node variance that the band's multiplier process does not
  carry".
- Summary and warnings: the `DataWarning` of `_warn_parameter_statuses` (`estimator.py:4611-4636`)
  splits into "supplemented" (names, $m_t$, $\hat h_U$) and "withheld" (R2). `constant_node_parameters`
  keeps its meaning (status holders only). A new `boundary_node_parameters(result)` lists the
  supplemented ones.
- Status texts: `_inference_status.py:596-634` (`constant_node_plugin`): `reason` gains the R2
  sentence, and `plain_reason`, `assessment_note` and `reopened_by="F31"` change from "X54
  reopens this" to the reach statement. If S-i fails, PR B changes none of this; see 5.8.

**Rev 3.1: decisions on PR B's deviations from this section** (branch `claude/x54-part-b`,
head `69a1fec`):

| deviation | decision | reason |
| --- | --- | --- |
| hazard path: $C$ is `hazard_clever`, an upper bound on the coefficient | **accept** | 2.5(7): a bound only widens each loading, so items 2, 4 and 5 hold. Add the unit witness of 4.2 (exact coefficient by finite differences on a fixture, $|C_{\text{exact}}| \le$ bound, nonzero) |
| `variance="policy_weighted"` with a flagged node is out of reach (`constant_node_plugin`, R2) rather than "add to both, report the larger" | **accept** | The policy rule reports a maximum of two variances whose guarantee is stated for curve variances; adding a bound that is not a covariance to both terms needs its own argument, and withholding with a named reason is the honest default (CLAUDE.md: refuse well-posed compositions that are unsupported). F31 keeps it |
| `drift`, `collaborative`, `separable`, `learned_rule`, `fold_average`, `isotonic`, `continuous` out of reach | **accept** each, with its R2 `{why}` as in `BOUNDARY_NODE_OUT_OF_REACH` (`_inference_status.py:807-861` on the branch) | Each fails 2.5's setting: drift subtracts residual-regression terms; collaborative selects the mechanism along the fit; separable weights each cause's residual by a different covariate; learned-rule and fold-average curves are not one node residual times one covariate; isotonic pools horizons whose loadings the projection does not carry; a continuous outcome has no binomial bound. None was measured, and the plan's reach (1.1(2)) names none of them. 1.2 R2's table gains these rows |
| `score_check` scales its tolerance by the supplemented SE | **reject** | `score_check` audits whether the targeting solved $P_n \hat D^* = 0$ on the scale of the estimate's own sampling variability (`validation/score.py`, module docstring). The supplement is a bound for a term that the score equation does not contain, so it must not loosen the audit: a flagged node would otherwise widen the tolerance by the ratio of 1.5 to 4 the pilot measured. Keep the curve SE (`plugin_std_error` as the curve's, without the node term); add a test that a supplemented fit's threshold equals the unsupplemented fit's |
| `covariance()` and the simultaneous band refuse supplemented estimates | **accept** | The band exclusion is this section's own rule. The node term is a per-gradient bound, not a quadratic form (2.5), so no covariance matrix exists to return; refusing with the reason ("{names} add a boundary-node variance bound, which has no covariance between estimates") is correct |

### 3.3 PR C: part (e)

No estimator change before the run. Study modules only (3.6). The declared consequences of 5.8
name the code each outcome needs. The only non-trivial one is a training-cluster floor (rev 3.2,
2.4 item 1): `ClusterReference` (`influence.py:583-667`) stamps `"few_cluster_plugin"` on a
fold-evaluated estimate whose smallest training complement holds fewer than
`MINIMUM_FOLD_TRAINING_CLUSTERS[mechanism]` (new mapping, keyed `"estimated"` and `"known"`)
positive-mass clusters, through `cluster_inference_status` gaining a `training_minimum` argument.
The status reason names the smallest training complement and the floor. Rev 2's per-validation-fold
`MINIMUM_FOLD_CLUSTERS` is dropped: the pilot shows a validation fold of 2 clusters is fine when
the training complement is large (2.4). If the fold-evaluated preflight refuses a training
complement that lacks an **outcome class** (the PR C pilot lost 2.1% of `equal10` (2,4) draws to
such refusals at `tmle.py:3837` and `:3869`), PR C routes that case through PR A's constant-target
rule, as the stacked path does, with a test and its mutation; a complement that lacks an **arm**
stays a refusal (a positivity failure, M1) and counts as lost.

### 3.4 PR D: parts (a) and (b)

- `src/cleverly/_inference_status.py:93-109`: replace `MINIMUM_INTERVAL_CLUSTERS` and
  `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS` with

  ```python
  #: The smallest positive-mass cluster count from which a measured fit family reports its
  #: interval without the few-cluster label: the smallest count from which every registered
  #: count of that family passes (X54; few-cluster-floor-tmle, few-cluster-floor-cross-fitted-ltmle).
  CLUSTER_INTERVAL_FLOORS: Final[Mapping[str, int]] = MappingProxyType({
      "tmle_in_sample": ..., "tmle_stacked": ..., "tmle_fold_evaluated": ...,
      "drtmle_cross_fitted_known_mechanism": ..., "ltmle_in_sample": ..., "ltmle_cross_fitted": ...,
  })
  #: Every unmeasured point-treatment configuration.
  DEFAULT_POINT_INTERVAL_CLUSTERS: Final[int] = 10
  #: Every unmeasured longitudinal configuration.
  DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS: Final[int] = 20
  ```

  with values filled from the registered result by the 5.8 rule. Keep the two old names only if
  every family keeps 10 and 20, which is the "nothing passes" outcome.
- `src/cleverly/inference/cluster.py:624-692`: `cluster_inference_status(minimum=...)` is
  unchanged. Its callers pass the family floor.
- `src/cleverly/estimators/tmle.py:1141-1171` (`TMLE._inference_status`): pass
  `minimum=self._cluster_interval_floor(data)`. The new hook returns the family floor from
  `cross_fit`, `cv_evaluation` and the class. It does not read the treatment mechanism: S-a
  measures each TMLE family with both a declared known and an estimated GLM mechanism, and a
  count passes only when both do (B4). `DRTMLE` overrides it: the
  known-mechanism floor when `treatment_probabilities=` is declared and
  `reduced_crossfit="foldwise"` with `cross_fit=True`, else the default. Other point estimators
  (C-TMLE0, ATMLE, `effect_curves.py:1478`) keep `DEFAULT_POINT_INTERVAL_CLUSTERS`.
- `src/cleverly/longitudinal/estimator.py:4171-4175`: `minimum=` reads the in-sample or
  cross-fitted LTMLE floor for an LTMLE fit (`n_folds == 1` or not), and
  `DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS` for SDR, IPSI and the baselines.
  `structural.py:1975` keeps the default.
- `src/cleverly/_support.py:445-471` (`interval_floor`, `_dependence`): read the same floor from
  the key (`kind`, `engine`, `splitting`, `qualifiers`). The `known_mechanism` qualifier already
  exists. `inference/results.py:1350` reads `interval_floor` and needs no change.
- Text that hard-codes 10 or 20: the `few_cluster_plugin` record (`_inference_status.py:522-562`)
  states the floors through a short table rendered from `CLUSTER_INTERVAL_FLOORS`, for example
  "3 to {floor - 1} clusters (by fit: ...)". Also `cluster.py:633-642` and the doctests at
  `:672-682`, `tmle.py:1162-1165`, `estimator.py:2044`, `:4135-4142` and `:5400-5402`, and
  `_support.py:326-329` and `:446`. Grep for `MINIMUM_INTERVAL_CLUSTERS`,
  `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`, "10 clusters", "20 clusters", "3 to 9", "3 to 19" and
  "4 to 19" across `src/`, `tests/` and `docs/`.
- `src/cleverly/_support_rows.py`: every row with `dependence="t"` (`:549`, `:759`, `:1746`,
  `:3856`, `:3864`, `:4034`, `:4169`, `:4181`, `:4392`) is checked against the new families. A row
  whose family has a lower floor covers the new counts automatically through `_dependence`. Its
  evidence list adds the new study cells.

**Part (c), also in PR D.**

- `src/cleverly/inference/cluster_jackknife.py` (new): `jackknife_covariance(leave_one_out: FloatArray) -> FloatArray`,
  the $((J-1)/J)\sum_g(\hat\theta^{-g}-\bar\theta)(\cdot)^\top$ of the $(J, k)$ array of
  leave-one-out level estimates; `JackknifeVariance`, frozen, following `PolicyVariance`
  (`inference/policy.py:120-146`): `covariance`, `gradient`, `influence_variance`,
  `jackknife_variance`, `failed_refits` (the clusters whose refit withheld or raised), and
  `interval`/`test` on the curve's scale and slope with $t_{J-2}$. It reports the jackknife
  variance, not a maximum: unlike the policy rule, the jackknife is meant to correct in both
  directions (2.6, remark 1).
- `src/cleverly/inference/influence.py:1111-1130`: field `jackknife: JackknifeVariance | None = None`,
  read where `policy` is read (`:1139`, `:1294`, `:1359`, `:1651-1657`). One estimate carries at
  most one of `policy`, `node` and `jackknife`. `cluster_variance="jackknife"` with
  `variance="policy_weighted"` is refused before any learner ("choose one variance"), and with a
  boundary-node supplement the supplement is added to the jackknife variance.
- `src/cleverly/estimators/tmle.py`: the `cluster_variance: Literal["influence_curve", "jackknife"] = "influence_curve"`
  parameter, validated pre-fit (R5: learner classes, `cv_evaluation`, `DRTMLE`, missing `id=`,
  and, after the split is drawn and before any learner, a cross-fitted split with a fold of
  fewer than 2 positive-mass clusters).
  After the main fit, `_jackknife(data, folds)` refits once per positive-mass cluster with that
  cluster's rows removed and the same split less that cluster (`random_state` unchanged, no
  redraw), with `n_jobs` parallelism. It collects the level vector the report reads, and stamps
  `JackknifeVariance` on every reported and derived estimate. A refit that raises or withholds
  marks the estimate withheld with the reason of 2.6. A failing refit's error is caught and
  recorded, never ignored.
- `src/cleverly/longitudinal/estimator.py`: the same parameter on `LTMLE` (iterated mean and
  hazard fits, in sample and cross-fitted). It is refused on SDR, IPSI and the baselines, and on
  a cross-fitted split with a fold of fewer than 2 positive-mass clusters, read after LTMLE's
  own reduction of `n_folds` below 10 clusters (R5).
- Candidate (B), only if the 5.8 rule adopts it: `cluster_reference_df` (`cluster.py:695-746`)
  takes `adjusted: int`, `ClusterReference` (`influence.py:583-667`) records $p$, and the
  variance stamp multiplies by $J/(J-p)$ below 40 clusters except for fold-evaluated estimates.
  `T_REFERENCE_NOTE` (`_inference_status.py:114-127`) and the `inference.md` table change. If (B)
  is not adopted, none of this is written. The study computes (B) from the rows (5.7).
- Study columns: each S-a and S-b row records `n_covariates` ($d$) and, for jackknife arms, the
  leave-one-out vector length and `failed_refits`, so (B) and every df variant are recomputed
  from the rows without a refit.

**Rev 3.6 (design review D), also in PR D.**

- **(C) is its own key (B1).** Each part (c) fit has a second property key, `<fit>__jackknife`,
  whose only cell is (C)'s `few_cluster_candidate` row. The key refits the main fit only to
  check that (C)'s point equals (A)'s; a raising main fit there leaves (C) to read its own fit
  and never loses the key. Inside the key, `candidate_c` catches every exception of the
  jackknife fit: a pre-fit `CapabilityError` or `DataError` reads `jackknife_refused`, any other
  exception `jackknife_error` with its class and message, an estimate withheld before any refit
  the main fit's trigger, and a withheld refit `jackknife_refit_plugin`. All are withheld misses
  of (C) and cost (A) nothing. The package-GLM refit stays as columns on (A)'s row, behind a
  catch-all that records `package_glm_raised` and the error text. `reference_df` is checked only
  when an estimate supplies an interval, so a withheld LTMLE estimate keeps (A)'s row. Tests on
  frames of a `"unit"` stream (a constant arm, an out-of-range LTMLE estimate, a failed refit),
  with a mutation that re-raises (C)'s error and a test that a raising package-GLM refit keeps
  the key.
- **Withheld-refit state (m3).** `tmle_jackknife_refit_withheld` (four clusters, one refit with a
  constant treated arm) is a sweep kind: the read rows, `refute` and the plug-in bound rows run,
  `benchmark` is declined (one covariate, so no proper subset), and the truncation curve is
  declined as on the other jackknife kinds. The plot matrix pins it: `influence()` refuses,
  every other plot draws or refuses as on the clean jackknife fit.
- **Refusal wording (m4).** `jackknife_learner_refusal`: "no published result shows that
  leave-one-cluster-out refits of {what} linearize".
- **Property differential subset (B4).** `tests/canonical/property_differential.py` lets a
  property module declare its size: `DIFFERENTIAL_BUDGET` (a replicate cap) and
  `differential_cells()` (`family/cell` names in whole groups of its rule).
  `declared_subset` applies it to committed and synthetic rows alike, and the kind count and
  cost estimate are sized from it. Both floor modules are `SYNTHETIC_MODULES` and
  `UNCOMMITTED_MODULES` again, with their clause-binding rows. The edit is documented in
  `method-benchmarking.md`, "The property differential".

### 3.5 PR E: part (h)

- If S-h passes everywhere: text only (6).
- If it fails anywhere (5.8): `src/cleverly/_support.py:300-345` (`SupportKey.qualifiers`) gains
  `adaptive_nuisance`, set when the fit has clusters and any nuisance learner is not a
  `cleverly.learners.GLM`, a declared known mechanism, or a `SuperLearner` whose every candidate
  is a `GLM`. The detection follows `longitudinal/structural.py:1565`. The t-tier support rows
  that the failure covers list it as a shortfall, with the text "the registered few-cluster
  evidence with the default learner library fails at {counts} clusters for {splitting}
  (few-cluster-adaptive-learners)". The label becomes experimental and the interval stays shown.

### 3.6 Study modules (all PRs)

All new studies follow `clustered_few_cluster_tmle.py` / `clustered_few_cluster_properties.py`
(`StudyRecord`, `fit_properties` keyed per fit, `stream_seed` per cell). Each has its own
`SEED` and `RESAMPLING_SEED`, used by no other study. Each reads `publication_policy="reporting"`,
declared before any run (Q4). New shared pieces:

- `tests/studies/evidence/properties.py:493-547`: a `few_cluster_columns(estimate, *, withheld: str, lost: str)`
  helper writes `withheld` (`""`, `constant_cell`, `constant_node`, `out_of_range`), `lost`
  (`""` or the exception class and first 80 characters), `reference_df`, and `node_supplemented`
  (bool). `WITHHELD_TRIGGERS` gains `constant_node`. A withheld row keeps `covered = 0` and
  `rejected = 0`, as `replicate_row` already writes (`:518-531`).
- `tests/studies/evidence/property_verdicts.py:2056-2140` and `:2860-` (`_few_cluster_rule`): a
  `few_cluster_floor` positive rule: (G1) the exact 99% lower end of covered over **all**
  requested replicates, with withheld and lost as misses, at least `margins.coverage_floor`
  (0.90); (G2) the bias within `margins.standardized_bias` (0.25) empirical SD over every
  replicate with a point (shown and withheld); and the existing two-clause control on the
  shown fits. Published beside it: shown-only coverage with its exact interval, the withheld
  share by trigger and the lost share by cause with exact intervals, the SE ratio with its 99%
  interval, $c_k$, the normal-reference and $t_{J-1}$ arms (input to part (c)), and the
  over-coverage reading against 0.99.
- A `variance_calibration` rule for S-e: the 99% percentile-bootstrap interval of
  $\overline{\hat\sigma^2}/\widehat{\mathrm{Var}}(\hat\psi)$ inside $[0.8649, 1.1449]$, and the exact
  99% coverage interval inside `margins.calibration_coverage` (0.92, 0.98).
- Rev 2 rules (review B1, B3, B4, M3, m10), each in `property_verdicts.py` beside the above and
  each with a deliberate-mutation test in the design test:
  - `few_cluster_floor` reads a count as passing only when every positive configuration of the
    family passes (for point TMLE: `known_mechanism` and `estimated_mechanism`, B4).
  - `variance_ratio_lower` (S-h): the 99% percentile-bootstrap lower end of
    $\overline{\hat\sigma^2}/\widehat{\mathrm{Var}}(\hat\psi)$ over shown fits at least 0.8649 ($0.93^2$).
    One-sided, because the failure Remark 3 names is an underestimated SE; an over-conservative
    variance is read by the over-coverage report.
  - `paired_noninferiority` (S-h): the 99% interval of the paired difference in all-draw
    coverage (withheld and lost as misses in both arms) between the default-library arm and
    `glm_reference`, on the same draws, has a lower end above $-0.02$.
  - `must_fail` controls: the arm's 99% upper end of all-draw coverage below 0.90 (S-h
    interpolating and stacked controls), or, for S-e's `deflated_control`, the variance-ratio
    upper end below 0.8649.
  - `paired_attributable` (S-i, B1): two paired clauses on the same draws (5.5).
  - Part (c) statistics (5.7) read the same first 2,000 draws for (A), (B) and (C) (M3); the
    floor rule of 5.8 reads (A)'s full 4,000. Validity of (B) and (C) is
    `paired_noninferiority` to (A), per cell (margin $-0.03$) and pooled over the family's cells
    (margin $-0.01$) (review 2 N2).
  - `shown_coverage_lower` (S-h, review 2 N3): the exact 99% lower end of shown-only coverage at
    least 0.92.
- The failure accounting: each new study declares `FAILURE_BOUND = 0.10` per cell. A lost fit is a
  miss in G1 by construction, so a looser bound cannot help a cell pass. It only keeps the
  accounting from stopping a run that G1 already judges. The 0.01 bound of the existing
  studies existed because their verdicts did not count lost fits as misses (Q3).

## 4. Tests (fast tier)

### 4.1 PR A

- `TMLE(cross_fit=True)` with a binary outcome on a frame where one training fold holds only
  `Y = 0`: the fit runs, the fold's outcome predictions equal the value the targeting step applies
  to an initial prediction of exactly 0 (its probability bound, read from the package constant,
  not hard-coded; a binary outcome refuses `q_bounds`, `tmle.py:2734-2735`, so no `q` clip
  applies, n1), and the nuisance report names `TMLE_CONSTANT_TARGET_IN_FOLD` with the fold.
  **Mutation**: remove `constant_folds` from the call. The fit raises sklearn's two-class
  `ValueError`, which fails the test.
- `DRTMLE(reduced_crossfit="foldwise")` on a frame whose leave-two-out complement of folds
  $\{k,m\}$ holds only `Y = 1`: the fit runs, and the slab predictions are 1 before clipping.
  The same mutation fails it.
- **The rule never reaches a mechanism regression (M1)**: `DRTMLE(reduced_crossfit="foldwise")`
  on a frame whose leave-two-out complement lacks one treatment arm still raises through the
  existing path (`refuse_untrainable_leave_two_out`, `_strata.py:296-344`, or the classifier's
  error with its remedy), with the same message as at `709e2207`. **Mutation**: passing
  `constant_folds` to the `:2881` call turns the refusal into a fit and fails the test.
- Witness that the rule is a training-fold rule only: a frame whose full-sample arm is constant
  keeps `"constant_arm_cell_plugin"` (the existing status), and the new rule does not hide it.
- `QuasiBinomialGLM`: (i) completely separated designs of 40 and of 320 rows keep the last
  iterate, warn, and their predictions are within `1e-6` of 0 and 1. (i') **Must-not-raise
  fixtures (review 2 N1)**: the node designs of the 12 separated draws, cross-fitted LTMLE on
  `equal40` at $J = 4$, seeds 9204012, 9204031, 9204085, 9204094, 9204097, 9204108, 9204121,
  9204137, 9204144, 9204152, 9204157 and 9204163 (`diag/separation-seeds.txt`). The test
  regenerates each draw with `few_cluster_crossfit_properties.draw("equal40", 4, seed)` and
  asserts `fit_drawn` runs without raising (about 0.05 s per draw). **Mutations**:
  `SEPARATION_TOLERANCE = 0` restores the raise; the rev 2 ratio rule (`1e-8` times the null
  deviance) raises on 7 of the 12 and fails; an absolute deviance floor of `1e-6` fails the
  320-row case. (i'') A fractional target near 0 and 1 (values 0.001 and 0.999) never takes the
  separation branch. (ii) On 20 random non-separated designs, coefficients
  equal the pre-change learner's to `1e-10` (unique MLE). (iii) A design whose deviance does not
  converge and stays above the floor (an oscillating synthetic case, built by monkeypatching the
  lstsq step) still raises.

### 4.2 PR B: part (i)

- `hazard_bound`: $(1-\hat h_U)^m = \alpha/2$ to `1e-12` for $m \in \{1, 5, 200\}$. Refuses $m=0$.
- **Nonzero witness, unclustered**: on a hand-built two-node end-of-study frame with no events at
  node 2 among the followers of `always`, the reported variance equals
  $\hat\sigma^2_{IC} + n^{-2}\hat h_U(1-\hat h_U)\sum_{i\in R_2} C_{2,i}^2$ to `rel=1e-12`, computed
  independently from the step's `clever` and `trained_on`. **Mutations**: (1) dropping the
  supplement gives the plug-in variance and fails; (2) using $m$ = all rows instead of the
  fitted rows changes $\hat h_U$ and fails; (3) using $\sum_i C_i^2$ instead of the unit-sum
  loading on a clustered frame fails the clustered witness below.
- **Clustered witness**: 12 clusters of unequal size with no events at the node. $m_t$ is the
  number of clusters with a fitted row (not rows), and the loading is $(\sum_{i\in u}C_i)^2$. A
  version that counts rows fails.
- **The "all hold 1" mirror (B2)**: a contrast `always - never` in which every follower of
  `always` holds 1 at node 2 and `never` is interior. `risk[always]` is exactly 1 and takes
  `"out_of_range_plugin"` (R3); the contrast is inside its bounds and its node term equals
  $n^{-2}\sum_{i\in R_2}s_2^2 C_{2,i}^2$ with $b = 1$, nonzero. **Mutation**: a version that
  flags only all-zero nodes drops the term and fails.
- **Contrast and ratio, clustered (m3)**: 12 clusters, each holding followers of both `always`
  and `never`, both regimens with a flagged node. The contrast's node term equals
  $n^{-2}\sum_u(\ell_{\text{always},u}+\ell_{\text{never},u})^2$, computed independently, to
  `rel=1e-12`. **Mutation**: the rev 1 independent-phantom version
  ($\sum_u \ell_{\text{always},u}^2 + \ell_{\text{never},u}^2$) is strictly smaller on this
  fixture and fails. Ratio: gradient-weighted with $|\lambda_r|$, the gradient checked against a
  finite difference to `1e-7`.
- **Contrast, unclustered static (where the bound is exact)**: the followers are disjoint after
  the first treatment node, so the contrast's node term equals the sum of the two regimens' own
  supplements. This pins 2.5(3); a fixture where the sets overlapped would not test it.
- **Cross-node, clustered (m6)**: two flagged nodes read by one parameter on 12 clusters. The
  node term equals $n^{-2}\sum_u(\ell_{t_1,u}+\ell_{t_2,u})^2$. **Mutation**: the per-node sum
  of squares is smaller and fails. On the same data unclustered, the per-node sum is the
  formula, and a version that adds cross-node terms there fails.
- **Hazard-path coefficient bound (rev 3.1)**: on a hazard-fit fixture with a flagged node, the
  exact coefficient of each residual of the node's cell (central finite differences of the risk
  in that residual) satisfies $|C_{\text{exact}}| \le$ the `hazard_clever` loading, with at least
  one row strictly inside and the loading nonzero. **Mutation**: a loading of half the clever
  weight violates the bound and fails.
- **`score_check` keeps the curve scale (rev 3.1)**: a supplemented fit's score threshold equals
  the threshold the same fit has with the supplement removed. **Mutation**: scaling by the
  supplemented SE fails.
- **Range-logit scale**: the interval half-width on the logit scale equals the slope times
  $\sqrt{\hat\sigma^2_{IC}+\hat\sigma^2_{node}}$ times the $t$ quantile at the curve's df.
- **Reach and refusals (pre-fit or post-fit pins)**: SDR, IPSI, an IPW baseline, a g-formula
  baseline and `repeats=3`, each with a flagged node, keep `"constant_node_plugin"` with the R2
  text and the right `{kind}`. `msm=` with a constant cell keeps its `CapabilityError`. An
  estimate of 0 keeps `"out_of_range_plugin"`.
- **Off-event identity**: a fit with no flagged node has `node is None` and is bit-identical to
  the fit at `709e2207` (psi, std_error, ci) on two fixtures.
- Existing tests that change: `tests/unit/test_event_free_node.py`. Its mutation "removes the
  status and sees the interval [0, 0] return" becomes "removes the supplement and sees the
  plug-in interval return". The risk-zero case stays out of range.
  `tests/unit/test_inference_status_registry.py` gets the R2 reason.

### 4.3 PR C: part (e)

The design test only: the variance-ratio statistic on synthetic rows equals
`mean(se**2) / var(estimate, ddof=1)`. The bootstrap resamples replicates jointly. The pass
probabilities of 5.3 are recomputed from `diag/sizing.py`'s functions and the pilot.

### 4.4 PR D: parts (a) and (b)

- For each family in `CLUSTER_INTERVAL_FLOORS`: a fit at the floor takes `"influence_curve"`
  with `reference_df = J - 2`, and one below it takes `"few_cluster_plugin"`. **Mutation**: the
  old single floor (10 or 20) fails the first assertion for every family whose floor dropped.
- DR-TMLE: with `treatment_probabilities=` at the known-mechanism floor, `"influence_curve"`;
  the same count with a learned treatment mechanism, `"few_cluster_plugin"`. This pins the
  linear-remainder restriction (2.1). **Mutation**: a hook that ignores the declaration fails.
- An unmeasured point estimator (C-TMLE0 with `cluster=`) and SDR at the lowered count keep
  `"few_cluster_plugin"`.
- Each point-TMLE family at its floor takes `"influence_curve"` both with an estimated GLM
  treatment mechanism and with `treatment_probabilities=` (B4: the floor is mechanism-blind
  because both were measured).
- `_support.py`: `interval_floor` returns the family floor. The t-tier support rows classify a
  fit at the new floor as supported, and a mutation that keeps 10 marks it experimental.
- `tests/unit/test_cluster_status.py`, `test_longitudinal_cluster_status.py`,
  `test_few_cluster_reference.py`, `test_clustered_cross_fitted_ltmle.py` ("20 clusters keep
  $t_{18}$ and 19 take few_cluster_plugin") and the doctests at `cluster.py:672-682` follow the
  new floors.
- The failure-accounting column test: a synthetic cell with 3 withheld, 2 lost and 95 shown
  replicates gives G1 over 100 with 5 misses added, and a shown-only coverage over 95. A version
  that drops the withheld rows from G1 fails.

### 4.4b PR D: part (c)

- `jackknife_covariance` on a hand array equals the formula to `1e-14`. For a sample mean of
  cluster totals with a known closed form, the jackknife variance equals the divisor-$(J-1)$
  cluster variance over $J$ exactly (the classical identity for a linear statistic): a nonzero
  witness that pins the $(J-1)/J$ factor. **Mutation**: a factor of $1/J$ fails.
- **Refit witness**: an in-sample `TMLE` with GLM nuisances on 8 clusters. The stored
  leave-one-out estimates equal 8 independent fits on the frames with each cluster removed, to
  `1e-10`. A version that reuses the full-sample nuisances (no refit) gives different values and
  fails. Cross-fitted: the refit's fold labels equal the full split less the cluster, and a
  redraw fails.
- **Nuisance term witness** [derivation 2.6, remark 1; m2]: one fixed draw of 100 clusters from
  a law with strong confounding, an estimated correctly specified GLM propensity and a
  main-terms outcome GLM that omits a declared interaction (misspecified $\bar Q$, so the
  projection term is not zero). The reference is the stacked-estimating-equation sandwich over
  clusters (nuisance scores, fluctuation score and plug-in equation, derivative by central
  differences), computed in the test. Assert $|\hat\sigma^2_{\text{jack}}/\hat\sigma^2_{\text{sandwich}} - 1| \le 5/J = 0.05$
  and, as a precondition that the fixture can see the term,
  $|\hat\sigma^2_{IC}/\hat\sigma^2_{\text{sandwich}} - 1| > 0.15$. **Mutation**: replacing the
  jackknife by the efficient-curve-only variance fails the first assertion. Both sides are
  functions of the same draw, so no sampling claim rests on one draw.
- R5 pins: each refused learner, `DRTMLE`, `cv_evaluation=True`, SDR, IPSI and the policy-weighted
  combination refuse before any learner with the R5 text and `{what}`. A learner whose `fit`
  raises proves no learner ran.
- **Fold rule reads the split (review 2 m1)**: a stratified split (`stratify_folds` set) of
  12 clusters into 5 folds built so that one fold holds a single cluster, with
  `cluster_variance="jackknife"`, refuses with the R5 fold text naming that fold, although
  $J \ge 2V$. **Mutation**: a trigger on $J < 2V$ lets it run and fails.
- **Cross-fitted fold rule (M4)**: stacked `TMLE(cross_fit=True, n_folds=5)` with
  `cluster_variance="jackknife"` on 5 clusters refuses pre-fit with the R5 fold text naming
  $J = 5$, $V = 5$, and no learner runs. On 10 clusters it runs, and each refit's fold labels are
  the full split less the dropped cluster with all 5 folds non-empty. The same pair for `LTMLE`
  at 9 clusters (`n_folds` reduced to 9, refused) and 10. **Mutation**: a version that drops the
  empty fold and refits with $V-1$ folds passes the 5-cluster fit and fails the test.
- Withheld refit: a 4-cluster frame where dropping one cluster leaves an arm constant. The
  estimate is withheld, its reason names the cluster, and `failed_refits` lists it.
- Contrast: the jackknife variance of `ate` equals $\lambda^\top \hat\Sigma_J\lambda$ from the arm
  vector to `1e-12`.
- If (B) is adopted: `reference_df == J - max(2, d)` and the variance factor $J/(J-p)$ at $d = 2$
  and $d = 5$. **Mutation**: dropping the factor fails at $d = 5$.

### 4.5 PR E: part (h)

- If the qualifier ships: `adaptive_nuisance` is set for a default-library clustered fit and
  unset for `GLM`, known mechanisms and an all-`GLM` `SuperLearner`. Each branch has a witness.
  The support label is experimental where 5.8 says, with the declared text. A mutation that
  never sets the qualifier fails.

### 4.6 Design tests (each new study)

The published set equals the declaration. For each floor family, the design test also computes,
at the pilot values, the probability that every cell at or above the expected floor passes
(G1, G2 and both control clauses, cells independent), and asserts at least 0.95 (M5, 5.8). Each
rev 2 rule (3.6) has a deliberate-mutation test on synthetic rows: dropping the second
configuration from `few_cluster_floor`, gating the variance ratio two-sided, scoring the paired
non-inferiority on shown fits only, reading part (c) on unequal draw sets, scoring (B) or (C) by an absolute G1 instead of the
paired clauses, and dropping the pooled clause each fail. Every
pass probability and power figure of section 5 is recomputed from the pilot rows (committed under `tests/canonical/<study>/pilot.parquet`) and
`diag/sizing.py`'s functions, which move into each study module. Seeds are distinct per stream:
pilot, design and property streams use separate `stream_seed` labels.

## 5. Studies

General rules for every study below:

- **Pilot before the declaration**, on a `"pilot"` stream label: 400 draws per cell. It estimates
  the withheld and lost shares, shown coverage, SE ratio, and the control statistics. If a
  cell's predicted pass probability under the declared reading is below 0.90, it is recorded in
  the design test as a predicted red. R, margins and laws stay as declared. Pilots do not
  change a declared rule after they are seen.
- **Family-wise sizing of a floor (M5)**, fixed before any pilot. A floor needs every count at
  or above it to pass, so one chance red above the true floor raises it, and the guide allows no
  rerun without a code defect. For each floor family the design test takes the **expected
  floor** $\hat F_f$: the smallest ladder count from which every cell's pilot all-draw coverage
  (withheld and lost as misses) is at least 0.925. It then computes the plug-in probability that
  every cell at or above $\hat F_f$ passes G1, G2 and both control clauses. That probability must
  be at least 0.95. If it is not, the family's R rises in steps of 400 up to 6,000 until it is,
  before the declaration; if 6,000 does not reach it, the shortfall is recorded as a predicted
  red and R stays 6,000. For G1 alone, at an all-draw coverage of 0.925 per cell, R = 4,000 gives
  a family product of 0.954 over 38 cells and 0.948 over 44, and R = 6,000 gives 1.000
  (`diag/sizing-output-rev2.txt`). The guarantee is about cells whose true coverage is at least
  that high; a cell at 0.912 to 0.92 passes or fails by chance (2.2), and the floor then reports
  that count honestly either way. The 0.95 is a **plug-in** figure, which treats each 400-draw
  pilot reading as the truth (review 2 m4). A pilot coverage has an SD of about 0.011, and
  integrating it out (Jeffreys beta posterior per cell, `sizing.py:predictive_g1`) gives a per-cell
  G1 pass probability of 0.80 at a pilot reading of 370/400, 0.88 at 372/400 and 0.98 at 376/400,
  so a predictive family figure over 38 cells is near 0 unless the pilots read about 0.94 or
  more. No affordable R fixes that (at R = 6,000 the figures are 0.84, 0.91 and 0.99), because the
  uncertainty is the pilot's, not the study's. The design test therefore reports both figures, the
  rule gates on the plug-in one, and the 6,000 cap stays. The guide's predictive rule is for
  calibration bands, where the pilot SD can be compared with a band width; here it would only
  say that 400-draw pilots cannot place a floor in advance, which the floor rule does not need.
- Policy `reporting` for every new study (Q4). Red-cell reading, declared before the run: a
  positive cell whose shown-only SE-ratio interval contains 1, whose shown-only coverage is
  consistent with 0.95, and whose diagnosis finds no defect is `finite-sample`, owned by F28 in
  the Red-cell owners table. Its family's floor stays above that count under 5.8. Any other red
  cell is a defect suspect and is diagnosed first (`guide/studies.md`, "Red cells").
- Thread variables at 1. Runs on the local 16-core queue unless marked cloud. Python phases only:
  no comparator exists for any of these constructions at few clusters (5.6).

### 5.1 S-a: `few-cluster-floor-tmle` (part (a))

- **Laws**: the two size laws of `clustered-few-cluster-tmle` (`clustered_few_cluster_properties.py`,
  `size_law_parameters`): `equal10` (clusters of 10 rows, `clustered_dgp` main terms with the
  arm-by-latent coefficient 8) and `unequal_informative` (sizes uniform on 2 to 18, informative,
  `clustered_unequal_laws.py`). Truths exact (`informative_truth`).
- **Ladder**: point fits at every $J \in \{4, 5, 6, 7, 8, 9, 10\}$, plus 15, 20, 30 and 39 for
  the part (c) reference decision, which covers every count below 40. In-sample `LTMLE` at every
  $J \in \{4, \dots, 20\}$ (17 counts) plus 30 and 39. 10 and 20 are anchors: they repeat the
  floors' current counts under the new configurations (both mechanism configurations, PR A
  fixes), so a change there is visible.
- **Two mechanism configurations for every point-TMLE fit (B4).** The committed cells used the
  exact propensity through an oracle learner (`clustered_unequal_cvtmle.py:227`). A family floor
  applies to every fit of the family, including a declared known mechanism, whose IC variance
  has no projection slack, and an estimated GLM, whose IC variance is conservative by the
  projection on the propensity scores when $\bar Q$ is misspecified (2.6, remark 1; the
  main-terms outcome is misspecified on both laws, because the cluster latent enters it). Each
  of `tmle_in_sample`, `tmle_stacked` (including its d5 configurations, rev 3.6), `tmle_fold_evaluated` therefore runs
  as `..._known` (`treatment_probabilities=` the exact propensity column, the harder case) and
  `..._estimated` (a binomial main-terms `GLM`), on the same draws. A count passes for the family
  only when both pass. `drtmle_known` is declared-known by construction (2.1). `ltmle_in_sample`
  keeps the committed oracle mechanism learner (`ExactLongitudinalPropensity`), which is the
  no-slack case for LTMLE; an estimated GLM mechanism there is the conservative case and is not
  run.
- **Fits per draw** (one draw shared by all fits of a $(\text{law}, J)$):
  - `tmle_in_sample`: `TMLE(cross_fit=False)`, outcome `LogisticRegression(C=1e6)`
    (`clustered_unequal_cvtmle.py:218-220`); treatment per configuration: declared exact, or
    `GLM` binomial main terms (estimated, correctly specified; `informative_propensity` is
    logistic in `W1, W2`, `clustered_unequal_laws.py:87-89`).
  - `tmle_stacked`: the same, `cross_fit=True`, $V = \min(5, J)$ whole-cluster folds.
  - `tmle_fold_evaluated`: `cv_evaluation=True`, $V = \min(5, \lfloor J/2\rfloor)$, so each validation
    fold holds at least 2 clusters (the preflight's need). **Equal sizes only** (Fix-4 refusal).
  - `drtmle_known`: `DRTMLE(cross_fit=True, reduced_crossfit="foldwise")`, $V = \min(5, J)$,
    `treatment_probabilities=` the exact propensity column, the reduced learners of
    `clustered_few_cluster_properties.py:fit_estimate`.
  - `ltmle_in_sample`: the primary construction of `clustered_few_cluster_tmle.py` (`fit_cleverly`)
    with the PR A learner.
  - `ltmle_in_sample_package_glm` (reported, M2): the same draws fitted with
    `cleverly.learners.GLM` for every node regression. Its `DataError` raises at separation are
    counted as lost and published by count with exact intervals, and the study learner's
    shown-only coverage is published split by whether the package GLM raised or ran on the
    draw (Q15). Not gated.
- **Arms per fit**: `t_reference` (positive, candidate (A)), `iid_t_control` (control), and four
  reported diagnostics: `normal_reference`, `t_j_minus_1_reference`, `shown_only` (the positive
  arm's shown fits), and for `tmle_fold_evaluated` `t_j_minus_2_reference`. Part (c) adds, for
  `tmle_in_sample`, `tmle_stacked` and `ltmle_in_sample` only (5.7): `wang_inflated` (candidate
  (B), recomputed from the rows, every draw) and `cluster_jackknife` (candidate (C), its own
  refits, on the first 2,000 draws of each cell), in both mechanism configurations. For
  `tmle_stacked` (C) runs only at $J \ge 10$, where every fold of $V = \min(5, J)$ holds 2
  clusters (M4); at 4 to 9 it is read as withheld on every draw without refits.
- **Controls and the failures they target**:
  - `iid_t_control`, the two-clause rule of Fix-4. It targets an inert cluster aggregation
    (clause 1, paired IID/cluster ratio upper end below 0.80) and a cluster SE inflated enough
    to fake clause 1 (clause 2, positive SE-ratio upper end at most 1.20). Pilot-based power,
    under both clauses, at the R the family's sizing picks (rev 3.7). The committed paired
    ratios at 10 to 30 clusters are 0.59 to 0.77. At 4 clusters the paired ratio's noise is
    larger, and the design test computes its pass probability from the pilot. A cell whose
    power under both clauses cannot reach 0.90 is a predicted red and is reported as such. No
    ceiling moves. Both SE ratios read the shown draws (`withheld == 0` and a finite positive
    SE), and so do the failure accounting's worst cases (rev 3.7).
  - The G1 reading itself is the control for "dropping hard draws". The design test pins it
    with a mutation that drops withheld rows (4.4).
- **Replications**: R = 4,000 per cell, raised per family by the family-wise rule above (M5).
  Pass probability of G1 at a conditional coverage of 0.95 (`diag/sizing-output.txt`, exact binomial with the 99% Clopper-Pearson lower end):

  | withheld + lost share | 0 | 1% | 2.5% | 4% | 5% |
  | --- | --- | --- | --- | --- | --- |
  | R = 4,000, coverage 0.95 | 1.000 | 1.000 | 1.000 | 0.492 | 0.019 |
  | R = 4,000, coverage 0.94 | 1.000 | 1.000 | 0.841 | 0.018 | 0.000 |
  | R = 6,000, coverage 0.95 | 1.000 | 1.000 | 1.000 | 0.717 | 0.025 |

  R = 4,000 gives at least 0.99 wherever the withheld-and-lost share is at most 2.5% at a
  conditional coverage of 0.95. A larger R does not rescue a 4-5% share, because the leg's
  expectation is then below 0.90 + margin. That is a property of the procedure, not a sizing
  shortfall (2.2). The bias gate passes with probability about 1 at zero bias for R = 4,000
  (its interval half-width is about 0.04 SD). The design test computes each cell's predicted
  pass probability from the pilot and records the predicted reds.
- **Primary**: none new. The `StudyRecord` schema needs a primary, so the primary is the
  in-sample LTMLE at 10 clusters on `unequal_informative`, 1,000 replications, no comparator.
- **Budget** (rev 2): point fits about 1.0 CPU-s per draw (4 fits, `probe_a`), plus 0.2 s for
  the fold-evaluated fit on `equal10`. 7 counts by 2 laws by 4,000 draws is about 17 CPU-h, and
  the counts 15 to 39 add about 13 (fits scale with rows). The second mechanism configuration of
  the three TMLE families adds about 0.6 s per draw: 18 CPU-h. `tmle_stacked_d5` (two
  configurations, `unequal_informative`, 11 counts) about 10. In-sample LTMLE at 11 to 39 about
  2, its package-GLM arm about 3. Jackknife arms per draw: in-sample TMLE $\sum J = 153$ refits
  at about 0.15 s, stacked TMLE $\sum J = 114$ (10, 15, 20, 30, 39) at about 0.35 s, so 63 s,
  by 2 configurations by 2 laws by 2,000 draws: about 140 CPU-h. In-sample LTMLE
  ($\sum J = 273$ at 0.07 s, 2 laws, 2,000 draws) about 21. Pilot about 7. Subtotal about 231;
  **declared 250 CPU-h** with room for one family's R rising to 4,800 under M5 (local, about
  16 h wall at 16 cores). The smoke re-measures the jackknife cost per count before the queue item
  is filed; a measured cost more than 1.25 times this goes back to the row thread.
- **Rev 3.6 (design review D).**
  - *d5 (M2).* `tmle_stacked_d5_known` and `tmle_stacked_d5_estimated` are configurations of
    `tmle_stacked` in the part (c) decision (5.7) and are outside the floor rule:
    `CLUSTER_INTERVAL_FLOORS` has no d5 key, and a five-covariate stacked fit reads
    `tmle_stacked`. Their (A) verdicts and floor reading are published as reported evidence
    (`D5_REPORTED`). The docs state that the stacked floor was measured at two covariates and
    quote the d5 reading. (B) undefined at 4 and 5 clusters counts as (B)'s misses. The d5 lost
    share at 4 clusters (the treatment GLM's singular information matrix) is held under
    `below floor (availability)` (5.8).
  - *Failure bounds (B2).* The primary's `failure_bound` is 0.01, as every registered primary;
    the property bound stays 0.05.
  - *Red owner (B3).* `X54-cluster-floor`, a row of the roadmap's Red-cell owners table and a
    paragraph, with five readings (5.8). `RED_OWNER` names it, and the design test asserts it
    is in `owner_ids()`.
  - *Differential subset (B4).* `DIFFERENTIAL_BUDGET = 200` on six groups:
    `tmle_in_sample_known` `equal10` J4, `tmle_stacked_estimated` `unequal_informative` J10,
    `tmle_fold_evaluated_known` `equal10` J10, `drtmle_known` `unequal_informative` J39,
    `tmle_stacked_d5_estimated` `unequal_informative` J10 and `ltmle_in_sample`
    `unequal_informative` J20. Every clause binds (none, `pair_collapse`, or a `mixed` kind).
    The whole differential of the subject took 300 CPU-seconds on one core, so the four 90-minute
    CI parts keep their margin. The review asked for every fit and law at 4, the anchor and 39;
    that subset multiplies the cost by about 6 for no extra clause, so the declared subset is
    one group per family and construction.
  - *Pilot (M4).* `few_cluster_floor_pilot` writes, beside the declaration, `pilot.csv.gz`,
    `pilot-failures.csv` (each lost key, its fit, law, J, replicate, key, exception class, call
    and message), `pilot-summary.csv`, `pilot-cells.csv` (withheld share by trigger, lost share by
    cause, both coverages, the SE ratio, the control's paired ratio, the package-GLM raised share,
    (C)'s failed-refit share), `pilot-sizing.csv` (per floor family $\hat F_f$, the M5 R, the
    plug-in figure with every control clause, the predictive figure, then each predicted red
    with its reading), `pilot-candidates.csv` ((C)'s discordance with (A) and
    `admissibility_probability`; below 0.95 a predicted shortfall) and `pilot-timing.csv`
    (CPU-seconds per key by fit and J for the main fit, (C) and the package GLM, projected to the
    declared R against 1.25 times the declared budget). The declaration copies R per family,
    `PILOT_PREDICTED_REDS`, `PILOT_SHORTFALLS` and `JACKKNIFE_SHORTFALLS` into the study module,
    and the design test reads the committed tables and checks them.
  - *Budget (m8).* Declared **60 CPU-h**, down from 250. The 250 assumed 0.15 s per jackknife
    refit; measured on 3 serial draws of every cell, a refit costs 0.005 to 0.02 s and the
    property phase at R = 4,000 is 33.6 CPU-h (jackknife arms 10.9, DR-TMLE about 20), about 45
    at R = 6,000. After B1 two-draw smokes of every key, timed per key, project 33 to 35 CPU-h. The
    pilot (about 4.5 CPU-h) re-measures it from 400 draws, and a projection above 75 CPU-h
    (1.25 times 60) goes back to the row thread.

### 5.2 S-b: `few-cluster-floor-cross-fitted-ltmle` (part (b))

- **Law**: the end-of-study law of `clustered_longitudinal_laws.py`, scaled latent, sizes
  `equal40` and `unequal40` (uniform 10 to 70), as `few-cluster-cross-fitted-ltmle`.
- **Ladder**: every $J \in \{4, \dots, 20\}$ plus 30 and 39; 20 is the anchor of the committed
  study.
- **Part (c) arms**: `wang_inflated` (all draws) and `cluster_jackknife` (first 2,000 draws, split
  held fixed less the dropped cluster), as S-a. (C) runs only at $J \ge 10$, where each of the
  five folds holds at least 2 clusters; below 10 LTMLE sets `n_folds = J`, every fold holds one
  cluster, R5 refuses, and the study reads (C) as withheld on every draw (M4).
- **Package-GLM arm (M2)**: `ltmle_cross_fitted_package_glm`, reported, the same draws with
  `cleverly.learners.GLM` node regressions. The rev 1 probes lost 8.3% (`equal40`) and 9.4%
  (`unequal40`) of draws at 4 clusters to the study GLM's separation raise; after PR A those draws
  become fits for the study learner but stay raises for the package GLM. This arm counts them
  as lost and publishes the lost share by count, with the study learner's shown-only coverage
  split by whether the package GLM raised or ran (Q15). Not gated: the floor measures the study
  learner, and the docs say so (5.8). If Eric wants the floor to cover the package GLM, this arm
  becomes the gated positive instead (Q15).
- **Fit**: the `canonical-ltmle-crossfit` subject (`clustered_crossfit_ltmle.py:210-231`), five
  whole-cluster folds capped at $J$, known mechanisms, `QuasiBinomialGLM` with the PR A fix.
- **Arms, controls, rule**: as S-a. The committed control design reads IID/cluster 0.60 to 0.68
  at 20 and 30 clusters (`few_cluster_crossfit_ltmle.py:CONTROL_DESIGN`). At 4 clusters the pilot
  gives the power.
- **Replications**: R = 4,000 per cell, by the same table, raised by the family-wise rule (M5). The pilot shares at 4 clusters after PR A
  are expected near the constant-node share, 0.6% (`equal40`) and 1.5% (`unequal40`).
- **Expected difficulty** (2.3): `unequal40` at 6 to 10 clusters may read coverage near 0.92.
  At R = 4,000, G1 then passes with probability 0.5 to 0.97 (2.2). The expected floor of M5 is
  then above those counts, and the family-wise probability is computed from there. Whatever the
  draw, the floor states only a lower end of 0.90, and part (c)'s calibration reading reports
  these counts.
- **Primary**: 10 clusters `equal40`, 1,000 replications.
- **Budget** (rev 2): 19 counts by 2 laws by 4,000 fits at about 0.05 s is about 2.5 CPU-h, and
  the package-GLM arm the same. The jackknife at $J \ge 10$ adds $\sum J = 234$ refits by 2 laws
  by 2,000 draws at 0.05 s, about 13 CPU-h, and the pilot about 2. Subtotal 20; **declared 22
  CPU-h** (local queue, or about 6 h of cloud background).
- **Rev 3.6 (design review D)**: as S-a for B1 (the key `ltmle_cross_fitted__jackknife`), B2,
  B3 and M4. Differential subset: 200 replicates on `equal40` J4, `unequal40` J10, `equal40` J20
  and `unequal40` J39 (the smallest count, the first with a (C) pair, the anchor and 39), every
  clause bound; the whole differential took 190 CPU-seconds on one core. The 22 CPU-h stands:
  the two-draw smoke projects 13.1, and the pilot (about 2.4 CPU-h) re-measures it against
  27.5.

### 5.3 S-e: `few-cluster-fold-variance` (part (e))

Rev 3.2 rewrites this section after the PR C pilot (2.4, items 1 to 4; sizing in
`diag/sizing-output-rev32.txt`).

- **Laws**: `equal10` (as S-a) and the cluster-level covariate law of `clustered_unequal_laws.py`
  (W1 shared within cluster, 30 rows per cluster). Both have equal sizes. Unchanged: the
  excesses the pilot read are explained without a law defect (2.4 items 2 and 3).
- **Estimands**: `ate` on `equal10`, `ey1` on `cluster_covariate` (deviation accepted, below).
  The claim is about the fold variance construction, which does not depend on the estimand, and
  the docs name both.
- **Cells**: $(V, J) \in \{(2,4), (2,8), (2,12), (5,10), (5,20), (5,30)\}$ by 2 laws, unchanged.
  They are now read by **training clusters** $J(V-1)/V \in \{2, 4, 6, 8, 16, 24\}$, with clusters
  per validation fold (2, 4, 6 at each $V$) as a reported second axis. Fit:
  `TMLE(cv_evaluation=True)` with `id=`, unpenalized logistic outcome and propensity in `W1, W2`,
  `g_bounds = (0.01, 0.99)`.
- **Two positive configurations (rev 3.2, as B4 for S-a)**: `t_reference` (the propensity
  estimated) and `known_propensity` (the same draw refitted with the law's propensity declared
  known), both on $t_{J-V}$. The implementer's reported `known_propensity` arm becomes gated:
  the known mechanism is the configuration with no projection slack, and the pilot shows it is
  the harder one on `equal10` (coverage 0.926 to 0.938 at 4 to 16 training clusters against
  0.939 to 0.944 estimated).
- **Rule per positive cell** (`fold_variance_calibration`, rev 3.2):
  - the exact 99% coverage interval of the shown fits inside $[0.92, 0.98]$;
  - G1 over all draws (withheld and lost fits as misses) at least 0.90, as in S-a;
  - the variance ratio's 99% lower end at least 0.8649 (one-sided, 2.4 item 4).
  Reported, not gated: the two-sided variance ratio, its 5%-trimmed version, the largest SE in SD
  units, the median SE over SD, $c_k$, and the other reference arms.
- **Controls**:
  - **Deflated controls (rev 3.4)**: `deflated_control` and `known_deflated_control`, each
    positive configuration's variance times 0.64 ($0.80^2$, an SE 20% too small, outside the
    SE-ratio band). Must fail in every cell, and the form is rule-level: the control passes when
    its rows **fail the positive rule** (any of the three gates). The rev 2 form (variance-ratio
    upper end below 0.8649) had no power in 6 of 12 cells once the upper side went ungated,
    because the estimated propensity's outlier tail lifts the ratio. The factor was sized from the
    committed pilot columns, no refit: at $0.85^2$ the estimated `equal10` (2,12) control failed the
    rule with probability 0.555 (the positive there is conservative, ratio 1.31 and coverage
    0.955, so a 15% narrower interval still covers 0.927), and that probability falls with R; at
    $0.82^2$ it is 0.9995, at $0.80^2$ 1.000. $0.80^2$ keeps margin against pilot noise (SD about
    0.0065 at 1,600 draws). Plug-in power is at least 0.999 in every cell of both configurations.
  - **IID control, median form (rev 3.2)**: the median over shown draws of the paired ratio
    IID SE over cluster SE, with its 99% upper end below 0.95. An inert cluster aggregation makes
    the two SEs equal on every draw, so the ratio is exactly 1 and its median is 1; the median
    form targets exactly that failure. Fix-4's clause 1 (mean ratio upper end below 0.80) has no
    power at 2 clusters per fold, because a cluster SE on 1 degree of freedom per fold has a heavy
    lower tail that drives the mean of the ratio above 1 (pilot means 1.14 and 1.42 at (2,4), and
    0.84 and 0.86 on `equal10` (2,8) and (5,10)). Pilot medians are 0.35 to 0.47 on
    `cluster_covariate` and 0.72 to 0.90 on `equal10`, with power 1.000 in every cell already at
    R = 4,000 (`diag/se-iid-median-power.txt`, bootstrap of the pilot ratios). The mean form is reported. This replaces a
    control statistic before the declaration, with the failure it targets stated; the Opus plan
    review checks it, since it is a different threshold on a different statistic, not a lowered
    one.
  - `pooled_centered`: reported only, as the declared condition (gated only if the pilot read
    above 1.25 at 2 clusters per fold) did not hold: the pilot read 0.71 to 1.01. Rev 2's
    "between-fold spread" argument was wrong for this arm, which is the stacked variance of the
    same fit and adds no variance in expectation.
- **Training-cluster floor, per configuration** (fixed before the run):
  $T^*_c = \min\{T \in \{2, 4, 6, 8, 16, 24\}$ : every positive cell of configuration $c$ with
  at least $T$ training clusters passes on both laws$\}$ (`training_floor`). The route of each
  configuration is code, `declared_route` in `few_cluster_fold_variance_properties.py`, tested
  branch by branch (5.8). The pilot predicts $T^* = 4$ for the estimated
  propensity (both (2,4) cells fail: the `cluster_covariate` coverage band at 0.920, and
  `equal10` G1 at 7% withheld and lost) and $T^* = 6$ for the known propensity (`equal10` (2,8) at
  coverage 0.926). Validation folds of 2 clusters pass at 8 or more training clusters, so no
  validation-fold floor is set.
- **Replications and family sizing**: R = 8,000 per cell. Plug-in family products from the
  pilot (band, G1 and the variance-ratio clause above the predicted floor, times every cell's
  deflated and IID control, as 4.6 asks): estimated configuration above $T = 4$, 0.970 at
  R = 4,000 and 1.000 at 8,000; known configuration above $T = 6$, 0.847 at R = 4,000 and 0.997 at
  8,000. The 8,000 ceiling of rev 2 is therefore the declared size for every cell. The
  Jeffreys-predictive figures (each cell's shown coverage integrated over its pilot posterior,
  the variance ratio at plug-in) are 0.718 and 0.646; the weakest cells are known `equal10`
  (5,20) at 0.87 and `cluster_covariate` (5,10) at 0.91 in both configurations, so a chance red at
  16 or 24 training clusters is read against these figures. The rule gates the plug-in figure.
- **Red-cell owner (rev 3.4)**: `X54-training-floor`, a row of the roadmap's Red-cell owners
  table. It holds the coverage band and G1 of a positive cell below its configuration's floor.
  A red variance-ratio lower end, a red at or above the floor, or a control that does not do its
  job is not held. Rev 3.5 gives it two readings (`owners[name] = (RED_OWNER, reading)` in
  `declared_route`): `training-floor limit` below the configuration's `PREDICTED_FLOOR`, and
  `finite-sample (plug-in sizing)` at or above it or on the non-monotone signature (a red count
  above a passing count of the same configuration; the training-complement mechanism is monotone
  in the count). The second reading's text cites the predictive figures and does not name the
  training complement. A red at 24 is held only under the `no floor (finite-sample)` outcome
  (5.8). The predicted reds (both (2,4) cells in each configuration, known `equal10`
  (2,8)) are mapped to it in code (`PREDICTED_RED_OWNERS`), and the design test asserts the id is
  in `owner_ids()`. F28 is not an owner id, so section 5's F28 assignment does not apply to S-e.
- **Known mechanism (rev 3.4)**: the known configuration declares the law's propensity through
  `treatment_probabilities=`, the form `MINIMUM_FOLD_TRAINING_CLUSTERS["known"]` will key on. The
  pilot supplied it as an oracle learner; a design-test witness shows the two give the same point,
  SE and status.
- **Failure bound 0.05** (deviation accepted): the pilot's largest lost share is 2.1%; at
  R = 8,000 a 5% bound is not reached with any practical probability, and lost fits are misses
  in G1 whatever the bound.
- **Budget**: two fits per draw (estimated and known), measured at 0.03 to 0.07 s per draw
  together; 12 cells by 8,000 draws is about 1.5 CPU-h, and the run with its primary and
  accounting 1.5 to 2 CPU-h. The ceiling stays **20 CPU-h** (rev 2: 12), local or cloud.

### 5.4 S-h: `few-cluster-adaptive-learners` (part (h))

- **Laws**: (L1) `equal10`; (L2) a nonlinear variant at equal sizes of 10, declared in a new
  `tests/studies/clustered_nonlinear_law.py`. It has an outcome logit with $\sin(2W_1)$, a
  $W_1W_2$ term and the cluster latent, and a propensity logit with $W_1^2$. A main-terms GLM is
  misspecified for both nuisances there, while the default library can fit them. Truth by
  Gauss-Hermite quadrature in the cluster latent and two-dimensional quadrature in $W$, checked
  at two tolerances as `clustered_unequal_laws.py` does. (L3) the cross-fitted LTMLE law of S-b,
  `equal40`.
- **Counts**: $J \in \{10, 20, 40\}$ for L1 and L2, and $J = 20$ for L3. Remark 3 names $m = 20$,
  and 10 is the current point floor. At 40 the normal reference applies, which shows whether a
  failure is a few-cluster effect.
- **Fits**: `TMLE` in sample and stacked ($V = 5$), with every nuisance learner left at the
  default library (`learners/library.py:32-110`: histogram gradient boosting, random forest and
  L1 logistic or lasso, with grouped inner folds on `id`). On L3, cross-fitted `LTMLE` with
  default learners for the outcome nodes and known mechanisms.
- **Arms and controls**:
  - `t_reference` (positive), with the family floor rule G1 and G2 of S-a.
  - `iid_t_control` (control), the two-clause rule.
  - `interpolating_control` (control): an in-sample `TMLE` whose outcome learner is an
    unpruned `DecisionTreeClassifier(min_samples_leaf=1)`, on the same draws. It targets "the
    study cannot see overfitting". An interpolating outcome fit drives the in-sample residuals,
    and so the curve variance, toward zero. Its coverage must read an exact 99% upper end below
    0.90. Its power is computed from the pilot. If the pilot shows the control cannot fail at
    some count, that count's control is recorded as without power before the declaration.
  - `stacked_control` (control, B3): a stacked `TMLE` that must fail, on the same draws: the
    interpolating tree as outcome learner, with the out-of-fold predictions replaced by the
    full-sample fit's (no fold refit), built in the study module and fed through the stacked
    targeting and variance code. Rev 2's first variant (row-level outer folds) cannot run,
    because `check_integrity` refuses a split that puts one cluster's rows in two folds
    (`learners/crossfit.py:1081-1111`; review 2 m2), so it is dropped. **What it targets**: that
    the stacked reading can see an overfit outcome fit whose residuals, and so whose curve
    variance, shrink toward zero. It does not target a cross-fitting finite-sample failure
    (Remark 3's concern), which no control here can plant; that concern is read through the
    reported bias over SD of stacked against in-sample fits, and through the gated clauses on
    the stacked positive cells. Its exact 99% upper end of all-draw coverage must be below 0.90,
    with pilot power at least 0.90 at every count. If it lacks that power at a count, the stacked configuration's caveat cannot be removed at that count (5.8), because
    nothing shows the study can see a stacked failure there. The choice is recorded before the
    declaration.
  - `glm_reference` (gated on L1 through the non-inferiority clause, reported on L2 and L3):
    main-terms GLM nuisances on the same draws, the committed parametric baseline: on L1 the
    propensity is correct and the outcome is misspecified only through the cluster latent (5.1). On L2 it is misspecified for both nuisances and expected to be biased.
  - `wang_inflated` (reported): candidate (B) on the positive fits, recomputed from the rows.
    Wang et al. report that it moved coverage 1 to 3 points at $m = 30$ (`sources.md` section 4),
    and S-h shows whether it does so with the default library. The jackknife is not measured here
    because R5 refuses it with adaptive learners.
- **What the sources say to look for** (`sources.md` section 4): Remark 3 names two risks,
  over-fitting and "numerical stability", and says cross-fitting "may be prone to finite-sample
  bias". Wang et al.'s machine-learning arm at $m = 30$ showed "less accurate standard error
  estimators" driven by "several outlier point estimates and variance estimates", without
  undercoverage. S-h therefore reports, beside the gated reading: the median SE over the
  empirical SD and the largest SE in SD units (the Fix-4 tail diagnostic); the bias over SD
  separately for in-sample and stacked fits, which is Remark 3's cross-fitting concern; and the
  share of draws in which the Super Learner puts all its weight on one candidate. These are
  reported. The source's failure, an underestimated SE costing a few points of coverage, is
  gated (below), because G1 alone passes a true coverage of 0.92 with probability 0.88 at
  R = 3,000 (review B3).
- **Rule for removing the caveat (B3)**, per positive cell (configuration, law, count): all of
  - G1 and G2 (the floor reading);
  - `variance_ratio_lower`: the shown-only variance ratio's 99% lower end at least 0.8649. The
    variance ratio, not the SE ratio, for the reason of 2.4: the SE ratio of a calibrated
    variance sits at $c_k$, 0.969 at $k = 8$, and an SE-ratio gate at 0.93 would fail it about
    half the time. A true variance ratio of 0.90 (SE ratio about 0.95) passes with probability
    0.09 and 0.80 with probability 0 (`diag/sizing-output-rev2.txt`);
  - `shown_coverage_lower` (review 2 N3): the exact 99% lower end of shown-only coverage at least
    0.92, the calibration band's lower leg. It reads coverage directly, so a few outlier SEs
    cannot carry it: mean$(\hat\sigma^2)$ is inflated by exactly the outlier variance estimates
    Wang et al. report, which can lift the variance ratio above its floor while most draws carry
    SEs that are too small. At R = 4,000 shown fits it passes a true coverage of 0.95 with
    probability 1.000, 0.94 with 0.992, 0.935 with 0.855 and 0.93 with 0.418
    (`diag/sizing-output-rev3.txt`). The median SE over SD stays a reported column;
  - on L1, `paired_noninferiority` against `glm_reference`, the committed parametric baseline
    (correct propensity, outcome misspecified only through the latent; review 2 m3): the 99%
    lower end of the all-draw coverage difference above $-0.02$. It reads "no worse than the
    evidence the caveat rests on";
  - both must-fail controls fail (`interpolating_control` in sample, `stacked_control` stacked),
    and the IID control passes.
  G1 alone keeps setting the floor reading; the caveat goes only where all five hold.
- **Replications**: R = 4,000 per positive cell (rev 1: 3,000). At a calibrated variance the
  variance-ratio clause passes with probability 0.990 ($\hat\sigma^2$ relative variance 0.5,
  $\hat\psi$ excess kurtosis 1) and 0.920 (relative variance 2.0); the non-inferiority clause at
  a true difference of 0 passes with 0.995 at 6% discordant draws and 0.923 at 10%; the
  shown-coverage clause passes a true 0.95 with probability 1.000. R = 3,000
  gave 0.816 and 0.813 in the heavy cases. The design test recomputes all three and G1 from the pilot,
  and raises a cell to 4,800 if either is below 0.90 (the budget covers that for L1 and L2 in
  sample). Primaries: L1 stacked at $J = 20$, 1,000 replications.
- **Budget** (measured: stacked 19.1 s and in-sample 3.9 s at $J = 20$; linear in rows assumed):

  | cells (rev 2, R = 4,000) | CPU-h |
  | --- | --- |
  | L1 and L2 stacked at 10, 20, 40 (9.6, 19.1, 38 s) | 2 × (10.7 + 21.2 + 42.2) = 148 |
  | L1 and L2 in sample at 10, 20, 40 (2, 3.9, 7.8 s) | 2 × (2.2 + 4.3 + 8.7) = 30 |
  | L3 cross-fitted LTMLE at 20 (estimate 30 s; the smoke measures it) | 33 |
  | controls (interpolating tree in sample, GLM arm, stacked control; under 1.5 s) | 12 |
  | pilot (400 draws per cell) | 22 |
  | primary (L1 stacked at 20, 1,000 replications; missing in rev 1, m10) | 5 |

  Subtotal 250. **Declared 270 CPU-h** with margin for the in-sample raise to 4,800 (local queue,
  about 17 h wall at 16 cores). The smoke
  (2 replicates per cell) re-measures the per-fit time before the queue item is filed. A
  measured time more than 1.5 times this estimate goes back to the row thread before the run.

### 5.5 S-i: `boundary-node-ltmle` (part (i))

Rev 3.1 records the decisions the PR B pilot needed (cleverly-tmle branch `claude/x54-part-b`,
head `69a1fec`; `tests/studies/boundary_node_laws.py`, `boundary_node_pilot.py`, pilot rows in
`tests/canonical/boundary_node_ltmle/pilot.csv.gz`). Sizing in `diag/sizing-output-rev31.txt`.

- **Law A, iterated-mean path** (as implemented): baseline $W \sim N(0,1)$; three treatment
  decisions before event nodes 1, 3 and 4 with known mechanisms
  $g_k = \mathrm{expit}(\gamma_k + 0.3W)$, $\gamma$ setting the follow probabilities of `always` to
  $(0.5, 0.5, 0.25)$; hazard $h_t = \mathrm{expit}(\alpha_t + 0.4W - 0.5A_{k(t)} + b)$ with $b$ the
  cluster effect (SD 0.5) in the clustered cell only; no censoring. The design constraints of
  rev 2 stand: (1) node 4's share of the `always` risk variance at least 0.4; (2) node 4's flag
  probability under `always` in $[0.3, 0.7]$ at $n = 200$; (3) nodes 1 to 3 flagged with
  probability at most 0.10 at $n = 200$. Rev 3's illustrative hazards (0.03 to 0.07, a $W$-free
  sketch) fail (3) once $W$ is integrated, so the declared grid starts at 0.06 (early nodes
  $\{0.06, 0.08, 0.10, 0.12\}$, node 4 $\{0.04, \dots, 0.20\}$) and the declared selection rule
  (constraints met, node 4 flag closest to 0.5) picks 0.08 at every node: node 4 share 0.696, flag
  probability 0.498 at $n = 200$, nodes 1 to 3 at most 0.070. Choosing a grid point before the
  declaration under constraints fixed in rev 2 is a design step, not a change of rule. Truths:
  `always` 0.195, `never` 0.294, contrast $-0.099$.
- **Law B, hazard path (new in rev 3.1)**: the hazard targeting path fits a held baseline
  treatment only, so it cannot run law A. Law B is law A with one decision before node 1, held
  ($A_t = A_1$), follow probability 0.5, hazards $(e, e, e, \ell)$ at $W = 0, A = 0$ chosen by the
  same constraints (2) and (3) and the same selection rule from the declared grid
  $e \in \{0.2, \dots, 0.6\}$, $\ell \in \{0.01, \dots, 0.08\}$. Constraint (1) is infeasible under a
  held treatment, and that is a property of the hazard path's reach, not of this design: with a
  common follow probability, node $t$'s term has variance about $S_4^2 h_t/((1-h_t)\pi S_{t-1})$, a
  node flagged with probability $f$ has about $-\ln f$ expected events (0.69 at $f = 0.5$), and
  every unflagged node has at least about 2.3, so the flagged node's share is small. Over the
  feasible grid points it is at most 0.09 ($W$-free, `sizing.py:si_held_design`); the chosen point
  $(0.3, 0.3, 0.3, 0.02)$ gives flag probability 0.50 and share 0.03. The design test recomputes
  both with $W$.
- **zero** variants: law A and law B with $h_4 \equiv 0$ for a treated unit, so node 4 is
  flagged under `always` on every draw. The risk stays interior through nodes 1 to 3.
- **Targets**: `risk[always]`, `risk[never]` and their contrast at horizon 4. Law A cells fit the
  iterated-mean path, law B cells the hazard path.
- **Cells**: law A in sample at $n \in \{100, 200, 400\}$, cross-fitted at $n = 200$ ($V = 5$),
  clustered at $J = 40$ clusters of 10 rows, and its zero variant at $n = 200$; law B in sample at
  $n = 200$ and its zero variant at $n = 200$. That is 8 cells by 3 targets.
- **Arms**: `supplemented` (positive), `plugin` (the supplement removed), `oracle_node` (the
  flagged node's variance at the true row hazards), each split into firing draws (node 4 flagged
  under `always`; for `never`, node 4 flagged under `never`), non-firing draws, and a third group
  of draws with node 4 and another node flagged (review 2 m5).
- **What every gated statistic measures (rev 3.1).** The supplement acts only on firing draws.
  A non-firing draw's interval is the interval the package already ships today, with no status,
  and in these laws it sits in the rare-event regime: when node 4 is flagged with probability
  $f$, its expected event count is about $-\ln f$, so a non-firing draw carries one or two events
  at the node that holds most of the variance (law A: 0.70 expected events under `always` at
  $n = 200$, 1.39 at 400). The pilot read non-firing coverage 0.892 at $n = 200$ and 0.893 at
  $n = 400$ in both arms. That is the shipped Wald interval at a node with one or two events
  (R4, owned by F31), and it is the same identity that makes firing common, so no law can make
  node 4 flag often and also give its non-firing draws many events. The all-draw G1 of an
  interior cell therefore mixes the supplement with that pre-existing regime: at $n = 400$ the
  pilot all-draw coverage of `always` is 0.918 (G1 pass probability 0.911), red for a reason the
  supplement does not touch. Rev 3.1 fixes the gates, not the ladder: every gated statistic is
  one the supplement changes, and the all-draw reading is published. Dropping $n = 400$ would
  instead hide a real property of the shipped interval, and raising its R would buy a pass for
  a reading that is not part (i)'s. This is decided before the declaration, from the identity
  above and not from the pilot's value, and the rare-event reading is declared before the run
  as F31's, so it is not a red cell to be explained away afterwards.
- **Rules**:
  - Every cell with an expected 600 or more firing draws for a target at R = 4,000 (exact, from
    the law): `firing_floor`, the exact 99% lower end of supplemented coverage on that target's
    firing draws at least 0.90. At the pilot's firing coverage (about 0.99 or more) it passes with
    probability 1.000 over 920 or more firing draws.
  - Every cell: G2 (bias within 0.25 SD over all draws).
  - Zero variants: G1 on `risk[always]` (every draw firing) with the exact 99% lower end at least
    0.92, the conservative claim of 2.5(5). `never` and the contrast, which also read `never`'s
    unflagged node 4, are reported.
  - **`paired_attributable` control (B1; clause (ii) redesigned in rev 3.3)**, law A,
    `risk[always]`, $n = 200$ in sample, on the firing draws only:
    - clause (i), unchanged: plug-in coverage below supplemented coverage, the exact 99%
      McNemar interval of the paired difference above 0 (the declared run: 304 gained, 0 lost,
      lower end +0.150);
    - **clause (ii'), new**: the omitted node's own contribution. On the same firing draws,
      `oracle_node` (the curve variance plus the flagged node's variance at the true row
      hazards, same centre) minus `plugin` coverage, with the exact 99% lower end at least
      $\delta = 0.05$. The `oracle_node` interval contains the plug-in interval on every draw, so
      the discordant draws are one-sided ($c = 0$ by construction) and the difference is $b/N$,
      read by its Clopper-Pearson lower end. The clause asks whether the node's **true** variance,
      not the supplement's bound, changes coverage materially where the node is flagged; it does
      not use the non-firing draws at all. $\delta = 0.05$ is the gap between nominal coverage and
      the study's coverage floor (0.95 against 0.90): a node whose true variance moves coverage
      by less than that on its own draws is not one the study can be said to see.
    Rev 2's clause (ii) compared plug-in coverage on firing draws with the non-firing draws of
    the same cell. Those draws are not a well-covered reference: they hold one or two events at
    node 4 and under-cover for the rare-event reason of R4 (0.861 in the declared run, 0.900 in
    the pilot), so the clause measured the difference between two shortfalls, and it went red
    (Newcombe -0.0456 to +0.0122) although the supplement gained 304 draws and lost none
    (`rows/X54/postrun-b.md`). Clause (ii') measures the comparison clause (ii) was meant to
    approximate. **This redesign is informed by the declared run** (artifacts `cbbd634c`), and it
    is not gaming for three reasons: the run showed that the old clause compared the wrong
    groups, which is a design error the guide routes to a fresh declaration; no margin or
    threshold of a gated statistic moves, and every other gate stays as declared; and $\delta$
    is set from the floor's meaning, not from the run's value (the run's lower end of 0.134
    would pass any $\delta$ up to 0.13). The run's rows are used only as a second pilot for the
    power of the new clause.
    Power at about 1,950 firing draws (`diag/sizing-output-rev33.txt`): from the pilot
    ($b = 170$ of 1,002, lower end 0.140) and from the run ($b = 303$ of 1,958, lower end 0.134),
    both plug-in and predictive (beta posterior) power are 1.000. The clause can fail: on law B
    the same statistic reads $b = 13$ of 2,056 (lower end 0.003), which is why law B carries no
    attributable control. Across the run's law A cells the gain is 0.10 to 0.32 for `always`.
  - **Law B, no attributable control.** A clause cannot have power at a share of 0.03, which is
    also why the omission matters little on the hazard path. Law B's cells show that the
    hazard-path supplement, with its coefficient bound, does not lose coverage on firing draws
    and what it costs in width. They cannot show that it is needed. That is stated wherever the
    hazard path's evidence is cited (2.5(7), 6).
  - Reported in every cell: all-draw coverage of each arm with its exact interval and G1
    reading, the firing, non-firing and multi-flag coverages, and the median half-width ratio of
    `supplemented` to `oracle_node` on firing draws (pilot: 1.5 to 1.9 in the interior cells,
    3.3 in the zero cell) with the over-coverage reading against 0.99.
- **Withheld rows (rev 3.3, harness fix).** When the plug-in arm's estimate is exactly 0 or 1 its
  curve variance is 0 and the package withholds it (`out_of_range_plugin`). The declared run
  wrote that row with `std_error = 0`, `invalid_rows` rejected it, and 8 `interior_n100` keys
  were lost in all nine cells, including their valid `never` rows (`postrun-b.md` section 4;
  `withheld_draws` read 0 everywhere). `draw_arms` writes a withheld arm's row with `withheld = 1`,
  `covered = 0`, `rejected = 0` and `std_error` NaN, and the row check accepts NaN on a withheld
  row and nothing else; a design test feeds one such row and asserts it reads as a withheld miss,
  with the mutation "SE 0 on a withheld row" failing it. The other arms and targets of the draw
  are kept.
- **Fresh seed stream (rev 3.3).** The redeclared run uses new `SEED` and `RESAMPLING_SEED`
  values that no other stream uses, and new `stream_seed` labels for the property and primary
  streams, so its draws are disjoint from the pilot's and from the declared run's. Rerunning
  the old stream would read the new clause on draws that informed its design. Every cell, R,
  gate, margin and owner other than clause (ii') and the withheld-row fix is unchanged, and the
  primary's declared `X54-supplement-width` reading stays.
- **Replications**: R = 4,000 per cell. Firing shares of law A under `always` at $n = 100, 200,
  400$: 0.74, 0.51 and 0.23 in the pilot (exact 0.70, 0.50 and 0.25), so 920 or more firing draws
  in every law A interior cell.
- **Comparator**: none can be paired. R `survtmle` reads such a node as zero and has no supplement
  (`longitudinal-tmle.md:1041-1043`), so it reproduces only the `plugin` arm. That is
  informative but not acceptance evidence, and it is not run.
- **Budget**: about 0.2 s per fit at $n \le 400$; the three arms reuse one fit. 8 cells by
  4,000 draws is about 2 CPU-h, the law B pilot and smoke about 1, so with the law A pilot already
  run about 4. **Declared 6 CPU-h** (cloud), unchanged.

### 5.6 Comparators

No pinned implementation fits these constructions at few clusters. R `ltmle` 1.3-0 uses $t_{J-1}$
and the household SE (`inference.md:404-412`). Its point and SE pair with in-sample LTMLE at 20
clusters, and that is already registered. A missing comparator blocks nothing
(`guide/science.md`). Docs say "Python property evidence; no comparator".

### 5.7 Part (c): the reference comparison, inside S-a and S-b

- **Families compared**: `tmle_in_sample`, `tmle_stacked`, `ltmle_in_sample` (S-a) and
  `ltmle_cross_fitted` (S-b). Fold-evaluated and DR-TMLE fits are out of scope (1.3).
- **Candidates on the same draws**: (A) shipped; (B) `wang_inflated`, $\frac{J}{J-p}\hat\sigma^2_{IC}$
  with $t_{J-p}$ and $p = \max(2,d)$. Every S-a and S-b law has $d = 2$ (`W1, W2`) or the
  `make_longitudinal` baselines, so (B) at $d = 2$ is (A) times $\sqrt{J/(J-2)}$. To give (B) a
  cell where $p > 2$, S-a adds `tmle_stacked_d5` on `unequal_informative`: the same fit with three
  pure-noise baseline columns (independent N(0,1), declared in the law module), at every point
  ladder count. (C) `cluster_jackknife` with $t_{J-2}$. For the point families the comparison
  runs in each mechanism configuration, and a candidate's result for the family is the worse of
  the two (B4). Rev 3.6 (M2): the d5 cells are configurations of `tmle_stacked`, so rule 3 reads
  (B) on them inside the stacked family.
- **One draw set (M3)**: every part (c) statistic (admissibility, calibration count, length)
  reads the same first 2,000 draws of each cell for all three candidates. Rev 1 judged (A) and
  (B) on 4,000 and (C) on 2,000, and the band's pass probability depends on R: a coverage of
  0.968 passes with probability 0.794 at R = 2,000 and 0.985 at 4,000. (A)'s full 4,000 draws
  set the family floor under 5.8 and nothing else.
- **Rule per candidate, family and count** (on the 2,000 draws):
  - **validity** of (B) and (C), as paired non-inferiority to (A) (review 2 N2): on the same
    draws, the all-draw coverage difference against (A), with withheld, lost, refused and
    undefined jackknife draws as misses for the candidate (and (A)'s own withheld and lost draws
    as misses for (A)). Two declared margins: **(i) per cell**, the 99% interval's lower end above
    $-0.03$; **(ii) pooled** over every cell of the family at or above the admissibility count
    (counts and laws) **in each configuration**, the 99% lower end above $-0.01$, and the
    conjunction over configurations (rev 3.6, m9: this is "the worse of the two", so a loss in
    one configuration is not diluted by the other). Clause (ii) catches a
    systematic loss of one point, which a per-cell margin could only catch with far larger R;
    clause (i) catches a local loss of three points. G2 (bias) is the same point for all three.
    (A) is admissible from $F_f(A)$ by construction: its floor was set on its full 4,000 draws
    by 5.8, and re-judging it by an absolute G1 on 2,000 draws would make its admissibility a
    chance event (about $0.986^{36} \approx 0.60$ for 36 cells at an all-draw coverage of 0.93);
  - **calibration** (reported per count, read by the decision): the shown-only exact coverage 99%
    interval inside $[0.92, 0.98]$;
  - **length**: the paired mean interval half-width ratio against (A) on shown-in-both draws,
    with a 99% percentile-bootstrap interval.
- **Pass probability at R = 2,000** (`diag/sizing-output-rev3.txt`): a candidate exactly as
  good as (A) passes clause (i) in every one of 36 cells with probability 0.999 when 4% of draws
  are discordant (covered by exactly one of the two), 0.935 at 6% and 0.578 at 8%, and in 44 cells
  with 0.999, 0.921 and 0.512; clause (ii) passes with probability about 1 at any of these
  discordances. A true loss of 0.005 passes both with 0.955 (36 cells, 4% discordant); a loss of
  0.01 passes clause (ii) with probability 0.005 and a loss of 0.02 never passes. Rev 2's
  per-cell margin of $-0.02$ alone would admit an equal candidate with probability only 0.347 at
  4% discordance. (B) contains (A)'s interval whenever both are shown, so its discordant draws
  only add coverage. The design test computes the family-wise admissibility probability of (C)
  from the pilot's discordance and records a value below 0.95 as a predicted shortfall before
  the declaration. The calibration
  band passes a shown coverage of 0.95 with 0.998, 0.96 with 0.996, 0.965 with 0.939, 0.94 with
  0.815 and 0.97 with 0.621. Because a candidate whose coverage sits near a band edge passes a
  count by chance, rule 2 below calls two calibration counts different only when they differ by
  at least 2. The design test recomputes both from the pilot.
- **Decision for family $f$** (fixed before the run; ties go to the simpler construction, A then
  B then C):
  1. (A) is **admissible** from $F_f(A)$, the floor it achieves under 5.8. (B) or (C) is
     admissible when it passes both non-inferiority clauses at and above its admissibility count
     $F_f(A)$, or $\max(F_f(A), 2V)$ for (C) on a cross-fitted family, since R5 refuses it below
     $2V$ (M4).
  2. Among admissible candidates, take the one with the most counts that pass calibration, by a
     margin of at least 2 counts. If no candidate leads by 2, take the shortest median paired
     half-width, where "shorter" needs the
     bootstrap interval of its ratio to (A) to lie below 1.
  3. If the winner is (B), it becomes the default reference for every clustered fit below 40
     clusters except fold-evaluated estimates and DR-TMLE (3.4, part (c)). This needs (B) to win
     for **every** compared family, because a reference rule that differed by estimator for the
     same data would be arbitrary. Otherwise (B) is not shipped and is recorded as measured.
  4. If the winner is (C) for a family, `cluster_variance="jackknife"` becomes that family's
     default for fits below 40 clusters whose nuisances pass the R5 check, and those fits'
     floor is $F_f(C)$, its admissibility count. This row claims no floor for (C) below
     $F_f(A)$, because non-inferiority to (A) is read only where (A) is valid. In every other
     case (C) ships as an opt-in, provided it is admissible. Its support rows cover the counts
     from $F_f(C)$ to 39, and it carries the experimental
     label at 40 or more clusters, where no cell measures it.
  5. If (C) is not admissible for a family, the option is refused for that family with the
     measured reason, as an R5-style pre-fit refusal naming the study.
  6. Each family's floor is then recomputed under its default reference: by the 5.8 rule if
     (A) or (B) is the default (both read every draw), and as $F_f(C)$ if (C) is.
- **Verdict rows (rev 3.6, M1, M3).** Part (c) publishes two verdict families that the fast tier
  recomputes. `few_cluster_candidate`: per cell, a pair of the candidate's row (positive) and
  (A)'s copy on the same draws (control), judged by the harness's S7 `coverage_gain_clause`
  (99% lower end of the paired gain at least $-0.03$, the bootstrap interval; rev 3.5 used the
  normal interval with a strict inequality). Under a lost draw the S7 fill reads a lost
  candidate draw uncovered and a lost (A) draw covered. `few_cluster_candidate_pooled`: one row
  per configuration, candidate and admissibility start, the pooled gain over that
  configuration's cells (a bootstrap over the concatenated paired draws, conservative against a
  stratified one), above $-0.01$, recomputed with the same fill. `admissibility` reads both, and
  `reference_decision` applies rules 1 and 2. `outcomes` folds each family's floor route and
  decision into its outcome: (B) adopted only when it wins every compared family (rule 3), (C)
  `default` with the floor at its admissibility count (rules 4 and 6), `option`, or `refused:
  {reason}` (rule 5). `declared_outcome(summary_a, rows_a, summary_b, rows_b)` computes every
  family's outcome from the two runs. Each branch has a constructed-summary test and a mutation:
  a red at 15, a red at the anchor, (B) losing one family of four, (C) inadmissible in one
  family. After both runs commit, a fast-tier test recomputes `declared_outcome` from the rows
  and asserts the shipped `CLUSTER_INTERVAL_FLOORS` and (C) status (`SHIPPED_JACKKNIFE`).
- **Separated draws (rev 3.6, m6)**: (C)'s shown-only coverage is published split by
  `package_glm_raised` for both LTMLE families, and the (C) docs state the split if it ships,
  because a separated last iterate is outside the 2.6 expansion.
- **Regeneration if a default changes**: `clustered-few-cluster-tmle` (12 CPU-h including its R
  `ltmle` phase, on the local queue) and `few-cluster-cross-fitted-ltmle` (1 CPU-h) score their
  `t_reference` arm with the shipped reference and variance, so they are regenerated in PR D
  under one declaration, last (`guide/studies.md`, "run a long regeneration once, last").
  `clustered-cross-fitted-ltmle` (100 clusters) and every study at 40 or more clusters do not
  move.
- **Budget**: included in S-a and S-b (5.1, 5.2). The regeneration is 13 CPU-h if it applies.

### 5.8 Declared consequences of each outcome (fixed before each run)

Notation: for a fit family $f$ and size law $s$, a count $J$ **passes** when every positive
configuration of the family (for point TMLE both mechanism configurations, B4) passes G1 and G2
and its control passes, on every size law it runs on. A passing count certifies an all-draw
coverage whose exact 99% lower end is at least 0.90, about 0.91 in point coverage (M6, 2.2), and
every docs change below that states a floor says exactly that, with the per-count SE ratio. R per
family follows the family-wise rule of section 5 (M5). The family
floor is

$$F_f = \min\{J \in \text{ladder}_f : \text{every count } J' \ge J \text{ in the ladder passes}\},$$

with the old floor (10 or 20) when the anchor itself fails, in which case the anchor failure is
diagnosed as a defect suspect first. Counts are never interpolated: every integer count in the
ladder is measured.

| study | outcome | status and floor change | docs change |
| --- | --- | --- | --- |
| S-a, S-b (c) | (B) wins for every compared family | (B) becomes the default reference below 40 clusters (not fold-evaluated, not DR-TMLE); floors recomputed under it; the two existing few-cluster studies regenerated | inference.md "Few clusters" (the $J-2$ paragraph at 447-451 gains the inflation and the comparison); `T_REFERENCE_NOTE`; references.md Wang entry; X54 (c) row deleted |
| S-a, S-b (c) | (C) wins for family $f$ | jackknife default for $f$ below 40 clusters with finite-dimensional nuisances; $F_f = F_f(C)$; regeneration as above | inference.md and the family's page gain a "Cluster jackknife" section (2.6 derivation, R5, the measurement) |
| S-a, S-b (c) | (C) admissible, not the winner | `cluster_variance="jackknife"` ships as an option for $f$; supported from $F_f(C)$ to 39 | as above, as an option |
| S-a, S-b (c) | (A) wins or nothing else is admissible | no reference change; (B) and (C) recorded as measured; (C) refused for $f$ with the measured reason | inference.md records the comparison and its result; F28 keeps "a small-sample reference other than $t_{J-2}$" only if (A) also fails calibration somewhere, naming the counts |
| S-a | $F_f < 10$ for family $f$ | `CLUSTER_INTERVAL_FLOORS[f] = F_f`; counts 3 to $F_f - 1$ keep `"few_cluster_plugin"` | inference.md "Few clusters" floor table, stating what a floor certifies (M6); point-treatment-tmle.md; the method-evidence page of S-a; roadmap X54 (a) row deleted |
| S-a | $F_f = 10$ (no lower count passes) | none for $f$ | method-evidence page records each failing count and its cause (withheld share, lost share, coverage); F28's table gains the row "an interval at 4 to 9 clusters for {f}: measured limit: {cause}"; X54 (a) row deleted |
| S-a | DR-TMLE passes only with the known mechanism | as row 1 for `drtmle_cross_fitted_known_mechanism`; an estimated mechanism keeps 10 | inference.md states the H2 restriction with the audit link |
| S-a, S-b (rev 3.7) | a red at or above a family's anchor that disagrees with the committed anchor cell (the two-sample 99% interval of the coverage or paired-ratio difference excludes 0; `agrees_with_committed`), with no code defect found | the shipped floor is not supported for that family by the code that ships: `CLUSTER_INTERVAL_FLOORS[f]` keeps its value only under a new roadmap item that owns the re-measurement; the red is a defect suspect that no owner holds until that item exists | the method-evidence page and F28 state the measured coverage (or control ratio) at the anchor; no page says the family is certified from its anchor |
| S-a, S-b (rev 3.7) | a red at or above a family's anchor that no committed cell can be compared with (J15 and J39 of the point families, J39 of in-sample and cross-fitted LTMLE, every d5 cell from 10) | never read as chance: `declared_route` gives `redeclaration: {counts}`, the family's floor stays at the anchor, and the family goes to a redeclaration; a d5 red there sends `tmle_stacked` to that route (`declared_outcome`) | the method-evidence page and F28 state the red and that the family is redeclared; no floor below the anchor ships for it |
| S-a, LTMLE in sample | $F < 20$ | `ltmle_in_sample` floor; `MINIMUM_LONGITUDINAL...` text replaced | longitudinal-tmle.md "Clusters" table and the "4 to 19" limit row; it names the learner behaviour the floor assumed (the study GLM keeps the separated last iterate) and quotes the package-GLM arm's lost share by count (M2) |
| S-b | $F < 20$ / $F = 20$ | as S-a for `ltmle_cross_fitted` | longitudinal-tmle.md "Clusters" limit row "4 to 19 clusters", with the same learner sentence and package-GLM lost share (M2); few-cluster cross-fitted method-evidence page |
| S-e | `unlicensed` (rev 3.4): in some cell a configuration's deflated control passes the positive rule, or the IID control sees no cluster effect | the instrument cannot see the failure it targets, so nothing ships from that configuration; a design-test failure, redesigned under a fresh declaration (plan 5.8's reading, restored; the declaration's cell-level reading of rev 3.2 is withdrawn) | none |
| S-e | `calibrated`: every cell of a configuration passes ($T^*_c = 2$) | no training floor for $c$; the fold-evaluated family's cluster floor comes from S-a | cv-tmle.md and inference.md: "the centred fold variance is calibrated from 2 training clusters at 2 to 6 clusters per validation fold (V = 2 and 5), equal sizes, {c} propensity"; X54 (e) row deleted when both configurations have shipped |
| S-e | `training floor`: configuration $c$ passes from $T^*_c > 2$ training clusters | `MINIMUM_FOLD_TRAINING_CLUSTERS[c] = T^*_c` (3.3): a fold-evaluated estimate whose smallest training complement has fewer positive-mass clusters takes `"few_cluster_plugin"`; validation folds keep only the preflight's 2. Each red positive cell below $T^*_c$ with a passing variance-ratio lower end is held by `X54-training-floor` | inference.md and cv-tmle.md state the training floor per mechanism and why the limit is the training complement (2.4); the owner closes when the floors ship |
| S-e | the upper side of the variance ratio, the trimmed ratio or the largest SE shows outlier variance estimates (reported) | none; this is a reported limit, not a red cell (2.4 item 4) | cv-tmle.md states it: "with an estimated propensity on {T} training clusters, a few fits report very wide intervals (largest SE {x} SD)", with the trimmed ratio |
| S-e | `no floor (finite-sample)` (rev 3.5): a red at 24 training clusters, so no count from which every cell of $c$ passes, every red's variance-ratio lower end passing, and a no-defect diagnosis recorded for $c$ in `NO_DEFECT_DIAGNOSES` (empty at the declaration; the only way to this outcome) | no `MINIMUM_FOLD_TRAINING_CLUSTERS[c]`; $c$'s estimates keep only the cluster-count floor (S-a, `CLUSTER_INTERVAL_FLOORS`; 10 until S-a ships); `X54-training-floor` holds the red at 24 under `finite-sample (plug-in sizing)` | the method-evidence page and F28 record "no certified training count for {c}" with each red cell's reading |
| S-e | `defect suspect`: no training count from which every cell of a configuration passes without that recorded diagnosis, or a red variance-ratio lower end (no owner holds it) | diagnose (the within-fold weight renormalisation in `_estimates_for`, per Fix-4; centering) before anything else; fix and redeclare | per the fix |
| S-h | every positive cell passes all five clauses of the caveat rule (G1 and G2, variance-ratio lower end, shown-coverage lower end, L1 non-inferiority, controls) | none | the T_REFERENCE_NOTE sentence (`_inference_status.py:123-126`) and the "parametric only" sentences (inference.md:474-475, longitudinal-tmle.md:2187-2188, the four method-evidence pages, natural-extension-verdicts.md:38, hard-stop-review.md:127) say "measured with the default learner library at 10, 20 and 40 clusters (few-cluster-adaptive-learners)" and keep Remark 3 as the source's caution; X54 (h) row deleted |
| S-h | G1 and G2 pass but the variance-ratio, shown-coverage or non-inferiority clause fails at a count, or a must-fail control has no power there | `adaptive_nuisance` shortfall for that configuration at that count and below; the floor reading is unchanged | the pages state "measured: coverage lower end at least 0.90, but the SE is underestimated (or the study cannot see the failure) at {counts}" and keep Remark 3; F28 records the limit |
| S-h | stacked passes and in-sample fails at a count (or vice versa) | `adaptive_nuisance` qualifier; the failing configuration's t-tier rows below the smallest passing count list it as a shortfall: experimental label, interval shown | the same pages state the configuration and counts; F28 table records the measured limit |
| S-h | both fail at 10 and pass from 20 | `adaptive_nuisance` shortfall below 20 for both | as above |
| S-h | a positive fails at 40 too | defect suspect for the library or the law; diagnose before reading it as a few-cluster limit | per diagnosis |
| S-i | the gated statistics of 5.5 pass (firing floors, G2, zero-cell G1 on `always`) and the paired control passes | supplement ships on both paths (3.2, 2.5(7)); out-of-reach kinds keep `"constant_node_plugin"` with R2; the published non-firing coverage below 0.925 in an interior cell is recorded under F31 as a measured rare-event limit of the shipped interval (R4), not as a part (i) red cell | longitudinal-tmle.md "A node with no event" rewritten, with the measured half-width ratio to the oracle-node interval (m5); inference.md status table; F31 section narrowed to R2 kinds and R4; X54 (i) row deleted |
| S-i | law A passes, a law B gated statistic is red | iterated-mean path ships; the hazard path takes the R2 refusal of 2.5(7), reopened by F31 | longitudinal-tmle.md states the hazard-path refusal and the measured failure |
| S-i | firing floor red with `finite-sample` reading | supplement ships under a new shown status `"boundary_node_plugin"` (experimental label, interval shown), reopened by F31 | as above, with the measured firing coverage |
| S-i | law A zero cell red | defect suspect (the conservative argument of 2.5(5) failed); diagnose; nothing ships until fixed | none until fixed |
| S-i | a paired control clause fails (the supplement does not change firing-draw coverage, clause (i), or the true node variance changes it by less than 0.05, clause (ii')) or has no power at the declared law | the study cannot license the construction; nothing ships; the law is redesigned under a fresh declaration (a design-test failure, not a red cell) | none |

**Red readings and routes of S-a and S-b (rev 3.6, B3 and M3).** `declared_route` reads each
floor family's route: `lowered` (the floor moved below the anchor), `kept: {count} fails` (no lower
count passes), or `defect suspect: {counts}` (a red at or above the anchor). Every red is held by
`X54-cluster-floor` under one reading. Below the floor, a red positive whose withheld-and-lost
share exceeds 3%, whose shown-only 99% coverage interval contains 0.95 and whose SE-ratio interval
contains 1 reads `below floor (availability)`; any other red positive reads `below floor
(finite-sample)`; a red control reads `control power`. A red at or above the anchor is held under
`finite-sample (plug-in sizing)` only when a no-defect diagnosis is recorded in
`NO_DEFECT_DIAGNOSES` (empty at the declaration) **and** the cell agrees with its committed
counterpart, the cell of `clustered-few-cluster-tmle` or `few-cluster-cross-fitted-ltmle` at the
same family, law and J (an estimated configuration reads the committed oracle cell; d5 has
none), by the two-sample 99% interval of the difference holding 0 (rev 3.7, B3); otherwise no
owner holds it. A red at a count with no committed counterpart (15, 39, any d5 cell) is never
chance: its family goes to a redeclaration with the floor at the anchor. A red at the anchor at R = 6,000 has point coverage below about 0.91, which the
general `finite-sample` rule (shown coverage consistent with 0.95) can never license, so the
diagnosis alone cannot. `tmle_fold_evaluated` is declared to keep F = 10: its J10 control is a
structural red (paired ratio 0.80 to 0.81 wherever each validation fold holds 2 clusters). A red
`few_cluster_candidate` or pooled row below the admissibility count reads `candidate not
non-inferior`. The d5 cells' (A) floor reading is reported, not shipped (M2).

After the last part lands, X54 leaves `docs/roadmap.md` (6).

### 5.9 Budget summary and order of runs

| study | CPU-h (rev 1 → rev 2) | where | runs after |
| --- | --- | --- | --- |
| S-i `boundary-node-ltmle` | 6 → 6 | cloud | PR B code, review |
| S-e `few-cluster-fold-variance` | 7 → 12 → 20 (rev 3.2: R = 8,000, two configurations; rev 3.4: measured 1.5 to 2, ceiling 20) | cloud or local | PR A merged |
| S-b `few-cluster-floor-cross-fitted-ltmle` (with part (c) arms) | 22 → 22 (package-GLM arm added, jackknife only from 10, M2, M4; rev 3.6: smoke projects 13.1, pilot re-measures) | local | PR A and PR B merged, design review D, pilot |
| S-a `few-cluster-floor-tmle` (with part (c) arms) | 145 → 250 → 60 (second mechanism configuration and its jackknife, B4; package-GLM LTMLE arm, M2; rev 3.6: measured jackknife refits at 0.005 to 0.02 s, smokes project 33 to 35, pilot re-measures, m8) | local | PR A and PR B merged, design review D, pilot |
| regeneration of `clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle`, only if a default reference changes | 13 → 13 | local, last | S-a and S-b read |
| S-h `few-cluster-adaptive-learners` | 200 → 270 (R = 4,000, stacked control, primary, B3, m10) | local | PR A merged |
| pilots and smokes (beyond those counted) | 10 → 10 | cloud | before each declaration |
| total | **about 403 → about 591 → about 401** (388 without the regeneration; rev 3.6) | | |

The cloud has 4 cores and the local machine 16. S-h is about 17 h of local wall time, S-a
about 4 h (rev 3.6; 16 h at the old 250) and S-b 1.4 h, each one local queue item. S-i and S-e fit in cloud background runs of under 2 h
each. The regeneration's R phase runs after its Python phases.

## 6. Docs

Each PR rewrites only the text its change touches. Then `python -m tests.prose`, judge every
finding, `python -m tests.prose --update`, record `accepted: <reason>` in `tests/prose-report.md`,
and `nox -s docs`.

| page | PR | change |
| --- | --- | --- |
| `docs/technical-reference/point-treatment-tmle.md` | A | "A fold with one outcome value" paragraph and its test |
| `docs/technical-reference/longitudinal-tmle.md:1037-1083` | B | the node supplement: when it applies, the formula (per-unit sum, 2.5), the reach table (R2), why a single-cause all-ones node is always on its bound (2.5(6)), the band rule, the measured width cost (m5), the tests; the hazard path's weaker evidence (2.5(7): bound plus no-loss cells, no attributable cell); the non-firing rare-event reading (5.5), linked to F31; the risk-zero row stays out of range |
| `docs/technical-reference/inference.md` "Inference status" (201-352) | B | the `constant_node_plugin` row narrows to R2 |
| `docs/technical-reference/inference.md:417-521` "Few clusters" | D, C, E | the floor table by family (D); the per-fold calibration sentence or floor (C); the learner sentence at :474-475 (E) |
| `docs/technical-reference/cv-tmle.md` | C | the calibration result at 2, 4, 6 clusters per fold, V = 2 and 5 |
| `docs/technical-reference/longitudinal-tmle.md:2155-2236` "Clusters" | D, E | the floor row, the "4 to 19 clusters" limit row and the "two registered studies" paragraph |
| `docs/technical-reference/natural-extension-verdicts.md:38` | D, E | the floors and the learner caveat |
| `docs/technical-reference/hard-stop-review.md:127` | C, D, E | the F28 row's list shrinks as each part lands |
| `docs/technical-reference/scope-and-refusals.md` | B | R2 row (`inference_gap`, F31) |
| `docs/technical-reference/method-evidence/` | each | one new page per new study (generated blocks by `python -m tests.studies.evidence.document`), plus `red-cells.md` and `validation-grid.md` regenerated |
| `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md:168`, `few-cluster-cross-fitted-longitudinal-tmle.md:116`, `clustered-cross-fitted-longitudinal-tmle.md:145`, `cross-fitted-longitudinal-msm-projection.md:181` | E | the learner sentence per 5.8 |
| `docs/technical-reference/evidence.md`, `index.md` | each | the new studies' rows |
| `docs/references.md:880-910` | E | Wang et al.: add the Remark 3 and Section 5.2 locators recorded in `sources.md` section 4 (not Section 5.1, m9) |
| `docs/user-guide/data-design.md` | D | one plain sentence: the smallest cluster count with a supported interval now depends on the method; link [Clusters](../technical-reference/inference.md#clusters) and do not copy the table |
| `src/cleverly/_inference_status.py` texts | B, D, E | as section 3 |
| `docs/technical-reference/inference.md` "Few clusters" $J-2$ paragraph (447-451), `docs/references.md` (Fang et al. new entry; Nugent, Benitez arXiv locators) | D | part (c): the sources' rules side by side (`sources.md` section 5), the comparison, and the 5.8 outcome; the jackknife section if (C) ships; R5 in `scope-and-refusals.md` |
| `docs/roadmap.md` | each | X54 table (1242-1263): delete each part's row in its PR. The last PR deletes the X54 section, its main-roadmap row (132), its entry in the tier-3 order (72) and the links in the future-investigations rows (204, 206). It also rewrites F28's routing sentence (2625-2627) and F31's (2665-2666) to the kept claims: F28 keeps "below 4 clusters" plus any measured limit of 5.8; F31 keeps the rare-event regime and the R2 kinds. The Red-cell owners table gains an F28 row only if a finite-sample red cell is registered |
| `docs/roadmap-delivered.md` | each | one line per delivered part with its PR |
| `docs/workflow.md:177` (data-scientist page: "From 3 to 9 households") | D | the plain sentence follows the new floors: "below a method-dependent number of households", linked to the floor table, no copied numbers |
| `docs/examples/cross-fitting.ipynb:733` | D | the few-cluster sentence follows the stacked floor; refit cells untouched, so no slow-marker run unless a cell's code changes |
| `docs/technical-reference/conditional-effects.md:459` | D | "from 3 to 9 clusters" stays 9 (conditional effects are an unmeasured point configuration, default 10); reword to name the default floor |
| `docs/technical-reference/structural-dynamic-effects.md:202` | D | keeps 3 to 19 (SDR and structural fits keep the longitudinal default); check that the row names the default, not "the LTMLE floor" |
| `docs/technical-reference/inference.md:220` (status row) and `:445` (bootstrap row, "3 to 9 clusters (3 to 19 for `LTMLE`)") | D | both ranges read "3 to one below the fit's floor" with a link to the floor table |
| `docs/technical-reference/cv-tmle.md:569` | C, D | the X54 sentence becomes the S-e verdict (C) and the fold-evaluated floor (D) |
| `docs/technical-reference/evidence.md:225` | D | the few-cluster rows gain S-a and S-b |
| `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md:257`, `few-cluster-cross-fitted-longitudinal-tmle.md:6` and `:115` | D | their X54 pointers become links to the new studies |
| `docs/architecture-invariants.md:338` | B | part (i) delivered: the boundary-node interval for in-reach LTMLE fits; the invariant keeps `constant_node_plugin` for the R2 kinds, whose status still reads a fitted quantity |
| `docs/user-guide/results-assessment.md:169` | last PR | it uses `X54` as its example id; replace it with an open row id (`F28`), checked to exist at that commit |
| `tests/unit/test_support_label.py:510`, `tests/unit/test_cluster_status.py:4`, `:267`, `:478` | D (and last PR) | they assert `"X54"` in the support evidence; they assert the evidence id the new floors' shortfall rows carry (`F28` below a floor), and the module docstring at `:4` drops X54 |
| example notebooks naming X54 | last PR | grep `docs/examples/*.ipynb` for X54. A cell that cites it for a delivered part is rewritten. No notebook shows a refusal |

The rows from `docs/workflow.md` down were missing in rev 1 (review m7; the review's command was
`grep -rn "X54\|3 to 9\|4 to 19\|3 to 19" docs`). Grep checklist for the implementer: `X54`, `F28`, `F31`, `MINIMUM_INTERVAL_CLUSTERS`,
`MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`, `3 to 9`, `3 to 19`, `4 to 19`, `4 to 9`, `parametric
nuisance`, `Remark 3`, `constant_node_plugin`, `node with no event`, across `docs/`, `src/` and
`tests/`.

## 7. Order of work, PR split, dependencies

| PR | content | depends on | merge gate |
| --- | --- | --- | --- |
| A | constant-target rule (point outcome, DR-TMLE leave-two-out outcome regressions; never a mechanism regression, M1); scale-free study GLM separation fix (m1); 4.1 tests; the registered-failure grep | none | fast suite; no study regenerated, or the one the grep names |
| B | part (i): code, tests, S-i pilot, declaration, run, registration | A (S-i fits use the study GLM) | S-i registered, all 5.8 consequences applied |
| C | part (e): S-e modules, pilot, declaration, run | A | S-e registered |
| E | part (h): S-h modules, law, pilot, declaration, local run | A | S-h registered |
| D | parts (a), (b) and (c): floors by family, the jackknife option, the (B) candidate, S-a and S-b, and the conditional regeneration | A and B **merged** before the S-a and S-b declaration commit, so their LTMLE cells measure the shipped constant-node behaviour; code work runs in parallel | S-a and S-b registered; the regeneration registered if 5.7 triggers it |

Order: A first. Then B, C and E in parallel (C and E can declare as soon as A merges). D's
declaration waits for B. Part (c) shares D's draws, because its decision and the floors read the
same cells, and splitting them would cost a second run of the same ladder. Each part's PR
deletes its roadmap row, and the last PR closes X54. Python studies gate each merge. The only R
phase is the conditional regeneration of `clustered-few-cluster-tmle`, which runs last.

Shared-file conflicts: `_inference_status.py` (B, D, E), `_support.py` (D, E), `inference.md`
(B, C, D, E), `influence.py` (B and D both add a variance record beside `policy`; D rebases on
B), `roadmap.md` (all). Each PR rebases on the previous merge. Only D can regenerate an existing
study, and only under 5.7.

Dependencies on other rows: none blocking. Fix-3's bounded-estimate rule (`out_of_range_plugin`)
is shipped, and part (i) relies on it for R3. If any open row edits `few_cluster_plugin` texts
or `_support_rows.py` t-tier rows, rebase. `TRACKER.md` lists no such row today.

## 8. Open questions, with recommended answers

Rev 2 adopts every answer of plan review 1 (`plan-review.md`, "Open questions"); none was found
wrong. The recommendation column states the adopted answer.

| # | question | recommendation (rev 2) |
| --- | --- | --- |
| Q1 | Count withheld and lost fits as misses in the gated leg (G1), or gate shown-only coverage and only report the withheld share? | **Count them as misses** (2.2), with shown-only coverage and the shares published, and the package-GLM lost share of every LTMLE cell published beside the study learner's (M2). It follows Fix-3's lower leg, and it is the only reading under which a law with frequent withholding cannot pass on its easy draws. Its cost: a count whose withheld share is above about 3% fails even if every shown interval is calibrated |
| Q2 | Gate at the family's coverage floor (0.90 lower end), as the floors of 10 and 20 were set, or at the calibration band (0.92 to 0.98)? | **0.90 for the floor decision**, which is monotone with the committed anchors (lower ends 0.913 to 0.92), with review M6 option (a): every floor states that it certifies an all-draw lower end of 0.90 at R = 4,000, about 0.91 in point coverage, and the SE ratio is published (2.2). **Not** acceptable for removing the (h) caveat, which needs the variance-ratio and non-inferiority clauses (B3, 5.4) |
| Q3 | Raise the failure bound to 0.10 in the new studies? | **Yes.** G1 counts every lost fit as a miss, so the bound cannot help a cell pass |
| Q4 | `reporting` or `gated` policy for the new studies? | **`reporting`**, like every few-cluster study |
| Q5 | Floors per fit family, or one point floor and one longitudinal floor as today? | **Per family**, and each point-TMLE floor must hold for the harder declared-known configuration as well as the estimated one (B4). Unmeasured configurations keep 10 and 20 |
| Q6 | DR-TMLE's lowered floor only with a declared known mechanism? | **Yes** (2.1), the one case where the linear-remainder term vanishes |
| Q7 | Part (i): ship the supplement as `"influence_curve"` if S-i passes, or always under an experimental shown status? | **`"influence_curve"` on a pass**, now that S-i's control is paired and attributable (B1), the unmeasurable all-ones cell is dropped with its reason stated (B2), and the width is reported (m5) |
| Q8 | Part (i)'s reach: extend to SDR and IPSI now? | **No, refuse with R2**, under F31 |
| Q9 | The learner library for (h): the package default or a hand-picked "complex" library? | **The default library**, with B3's gates (variance-ratio lower end, L1 non-inferiority to the GLM) and a stacked must-fail control |
| Q10 | The study GLM separation fix: change `QuasiBinomialGLM` in place or add an opt-in flag? | **In place**, with the scale-free separation test (m1) and the reported package-GLM arm (M2) |
| Q11 | Is the jackknife's first-order equivalence (2.6) a standard step under the Eligibility rule? | **Yes, for finite-dimensional nuisances**: stacked estimating equations plus the classical jackknife expansion, for in-sample fits, and for cross-fitted fits only where every fold keeps at least 2 clusters ($J \ge 2V$, M4). R5 refuses the rest |
| Q12 | (B)'s $p$: the number of baseline covariate columns, floored at 2? | **Yes.** The `d5` cell is the only place where $p > 2$ is measured, and the docs say so if (B) ships |
| Q13 | Should (B) be adopted for only some families? | **No** (5.7, rule 3) |
| Q14 | The jackknife at 4 clusters refits on 3 clusters, and many refits may withhold. Should it be offered there at all? | **Let the study decide**, on the same 2,000 draws as (A) and (B) (M3) and under the fold rule of M4 |
| Q15 (new) | S-a and S-b gate the study learner, which keeps a separated last iterate; the package GLM raises on those draws. Gate the package-GLM arm instead? | **No, report it** (M2's first remedy; review 2 agrees). On draws where both run the fits coincide (unique MLE), so a package-GLM user loses availability, not validity. **Condition adopted from review 2**: each LTMLE cell publishes the study learner's shown-only coverage separately on the draws where the package GLM raised and on those where it ran, with exact intervals, so a reader sees that the gated coverage is not carried by the separated draws. This is a reported column of S-a's in-sample LTMLE and of S-b (5.1, 5.2). The floor is a property of the interval, and the study learner is the better-behaved parametric fit; the docs name the learner behaviour and quote the package-GLM lost share, so a user of the package GLM sees what they lose. If Eric prefers the floor to cover the package GLM, the package-GLM arm becomes the gated positive with no other change to the design |

## 9. Changes in rev 2, rev 3, rev 3.1, rev 3.2, rev 3.3, rev 3.4, rev 3.5, rev 3.6, rev 3.7 and rev 3.8

Each finding of plan review 1 and where rev 2 answers it. No finding is rejected. Numbers come
from `diag/sizing.py`'s rev 2 functions (`diag/sizing-output-rev2.txt`).

| finding | fix |
| --- | --- |
| B1 | S-i's control is now `paired_attributable`: on the same draws, plug-in below supplemented coverage on firing draws, and plug-in coverage on firing below non-firing draws, both by 99% intervals. A redesigned law (a third treatment node before node 4) gives the flagged node a variance share of at least 0.4 by constraint (feasibility: 0.79). Non-firing coverage is reported per cell (5.5, 3.6) |
| B2 | The "one" cell is dropped. 2.5(6) shows that a single-cause all-ones node puts its regimen on its bound (R3), so the mirror case is interior only through a contrast or a cause-specific incidence. A unit witness on such a contrast carries it (4.2). 5.8 rows renamed |
| B3 | Removing the (h) caveat now also needs a shown-only variance-ratio 99% lower end of at least 0.8649 (the variance ratio rather than the SE ratio, for the Jensen reason of 2.4) and, on L1, a paired non-inferiority to `glm_reference` (99% lower end above −0.02). A stacked must-fail control is added. R rises from 3,000 to 4,000: pass probabilities of 0.92 or more in the heavy-tailed cases, against 0.82 at 3,000. A new 5.8 row covers the case where only these clauses fail (5.4) |
| B4 | Every point-TMLE family runs with `treatment_probabilities=` (exact) and with an estimated GLM on the same draws, and a count passes only when both do. This includes the part (c) arms. The floor hook stays mechanism-blind, which is justified because both are measured (1.1, 3.4, 4.4, 5.1, 5.7) |
| M1 | `:2881` is dropped from PR A. A test pins the existing refusal for a complement that lacks an arm, with a mutation that passes `constant_folds` there (3.1, 4.1) |
| M2 | A package-GLM arm is reported in S-b and in S-a's in-sample LTMLE, with its lost share published by count. The floor docs name the learner behaviour and quote that share. Gating the arm is offered as Q15 (5.1, 5.2, 5.8) |
| M3 | All part (c) statistics read the same 2,000 draws. Pass probabilities at R = 2,000: band 0.998 at 0.95 and 0.815 at 0.94; G1 0.905 at 0.925. Calibration counts must differ by at least 2 to decide (5.7) |
| M4 | (C) on a cross-fitted fit needs $J \ge 2V$. It is refused below that (R5 text), read as withheld in the study without refits, admissible only from $\max(F_f(A), 2V)$, and tested at J = 5 and 10 (2.6, 1.2, 3.4, 4.4b, 5.1, 5.2, 5.7) |
| M5 | A family-wise sizing rule: from the expected floor up, P(all cells pass) must be at least 0.95 at pilot values, with R raised in steps of 400 up to 6,000. For G1 at an all-draw coverage of 0.925, R = 4,000 gives 0.954 over 38 cells and 0.948 over 44; R = 6,000 gives 1.000 (section 5, 4.6) |
| M6 | Option (a): G1 stays at 0.90, and every floor states that it certifies a lower end of 0.90 (point coverage about 0.91), with the SE ratio published. The wrong sentence in 2.3 is replaced. Q2 is answered (2.2, 2.3, 5.8) |
| m1 | Rev 2: separation detected as deviance at most 1e-8 × null deviance. Superseded in rev 3 by direct detection (review 2 N1) |
| m2 | The jackknife witness now compares with a stacked-estimating-equation sandwich on one draw of 100 clusters with misspecified $\bar Q$: tolerance 5/J, a precondition that the projection term exceeds 15%, and the efficient-curve-only mutation (4.4b) |
| m3 | 2.5(3) is corrected (static followers are disjoint unclustered). The contrast fixture is clustered, and an unclustered exact-case witness is added (2.5, 4.2) |
| m4 | Firing shares are computed exactly from the law in the design test. Rev 1's arithmetic is replaced. The gated firing cells are those with an expected 600 or more firing draws (5.5) |
| m5 | Every S-i cell reports the half-width ratio to an `oracle_node` arm and over-coverage against 0.99. The width cost goes into `longitudinal-tmle.md` (5.5, 6) |
| m6 | The node term is a per-unit sum over flagged nodes and regimens (Minkowski bound), replacing rev 1's independent phantoms. A clustered cross-node witness is added (2.5, 3.2, 4.2) |
| m7 | Section 6 lists the 11 missing page sites and the 4 test sites |
| m8 | `ClusterReference` is at `influence.py:583-667`. The fold-weight anchor is now `tmle.py:6119-6150`. `inference.md` anchors corrected: bands :443-444, bootstrap :445, J−2 :447-451, J−V and fold variance :453-458, learner caveat :474-475 |
| m9 | The Wang Section 5.1 claim is dropped from section 0 and from the `references.md` change |
| m10 | S-e gains a gated `deflated_control` (power at least 0.987) and a conditional `pooled_centered` must-fail. $\hat\psi$ kurtosis enters the sizing, which drops the k = 2 heavy-tailed pass probability to 0.69 at R = 4,000, so R per cell is sized from 4,000 to 8,000 (budget 7 → 12). S-h's primary is added to its budget (5.3, 5.4) |
| n1 | 4.1 asserts the targeting step's actual bound. A binary outcome refuses `q_bounds` |
| n2 | 2.3 says the probes ran the oracle-learner configuration, and why the withheld shares carry over |
| Open questions | All adopted (section 8). Q15 is new, from M2 |

Budgets: S-i 6, S-e 7 → 12, S-b 22, S-a 145 → 250, S-h 200 → 270, regeneration 13, pilots 10.
Total about 403 → about 583 CPU-h.

### Rev 3: plan review 2

Each finding of plan review 2 (`plan-review-2.md`) and where rev 3 answers it. No finding is
rejected. Numbers come from `diag/sizing.py`'s rev 3 functions (`diag/sizing-output-rev3.txt`).

| finding | fix |
| --- | --- |
| N1 | `QuasiBinomialGLM` detects complete separation directly: the target is binary on the positive-weight rows and every positive-weight fitted value is within `1e-6` of its observed class. A fractional target can never meet this. The reviewer's 12 separated draws are must-not-raise fixtures (`equal40`, J = 4, seeds in `diag/separation-seeds.txt`, found by rerunning the reviewer's scan). The rev 2 ratio rule is a mutation that fails on 7 of them (1.1, 3.1, 4.1) |
| N2 | (B) and (C) are judged by paired non-inferiority to (A) on the same 2,000 draws, with two declared margins: per cell, a 99% lower end above −0.03; pooled over the family's cells, above −0.01. (A) is admissible from F_f(A) by construction. Sizing for a candidate equal to (A): every one of 36 cells passes with probability 0.999 at 4% discordant draws and 0.935 at 6%. The pooled clause rejects a true loss of 0.01 with probability 0.995. (C)'s floor is its admissibility count. The design test computes the family-wise admissibility probability (5.7, 3.6, 4.6) |
| N3 | S-h's caveat rule gains `shown_coverage_lower`, a shown-only exact 99% lower end of at least 0.92, which outlier SEs cannot carry. At R = 4,000 it passes a true 0.95 with probability 1.000 and 0.94 with 0.992. The median SE over SD stays reported. The 5.8 rows now read five clauses (5.4, 5.8) |
| m1 | The R5 fold trigger reads the drawn split (any fold with fewer than 2 positive-mass clusters), not J < 2V, because a stratified split need not be balanced. The R5 text names the fold, and a stratified-split test is added (1.2, 2.6, 3.4, 4.4b) |
| m2 | S-h's stacked control is declared as the no-fold-refit variant only, since `check_integrity` refuses row-level folds. The plan states that it targets overfitting seen through the stacked reading, not a cross-fitting failure (5.4) |
| m3 | L1's `glm_reference` is described as the committed parametric baseline: correct propensity, outcome misspecified only through the latent. The non-inferiority clause reads "no worse than the evidence the caveat rests on" (5.4) |
| m4 | The family-wise 0.95 is stated as a plug-in figure. The predictive figures, integrated over a beta posterior, are reported beside it: 0.80, 0.88 and 0.98 per cell at pilot readings of 370, 372 and 376 of 400. The rule gates on the plug-in figure and the 6,000 cap stays (section 5) |
| m5 | S-i's firing split is by node 4. Draws with several flagged nodes are a separately reported group, because constraint (3) holds at n = 200 only. The stand-in's width numbers (SE ratio 3.0 to 4.0) are quoted, and the width cost goes to the docs (5.5) |
| Q15 | Adopted with review 2's condition: the study learner's shown-only coverage is published split by whether the package GLM raised or ran on the draw (5.1, 5.2, section 8) |

Budgets are unchanged by rev 3 (every new clause reads existing rows): about 583 CPU-h. The N1
fixtures add about 1 s to the fast tier (cross-fitted LTMLE draws at J = 4 take about 0.05 s
each, `probe_b` timing in 2.7).

### Rev 3.1: decisions for PR B's S-i declaration

The PR B implementer stopped before declaring S-i and asked for these decisions (branch
`claude/x54-part-b`, head `69a1fec`). Sizing is in `diag/sizing-output-rev31.txt`.

| question | decision |
| --- | --- |
| Hazard path | **Ships**, under the same status, on 2.5(4) and (5) plus the coefficient bound (`hazard_clever` bounds the coefficient, since the survival factor lies in [-1, 1]), a unit witness of the bound, and law B's cells: a held-baseline-treatment variant run on the hazard path, gated on the firing floor, G2 and the zero-cell G1. Under a held treatment, a node that is flagged often carries at most about 0.09 of the variance (0.03 at the chosen point), so no attributable control is possible there. The docs say the hazard-path evidence shows no loss of coverage, not that the supplement is needed. If law B is red, the hazard path is refused with a stated R2 text and the iterated-mean path ships alone (2.5(7), 5.5, 5.8) |
| S-i law and ladder | Law A is accepted as implemented. The grid starts at 0.06 because rev 3's sketch fails constraint (3) once W is integrated, and the declared rule picks 0.08 at every node (share 0.696, flag 0.498). The n = 400 predicted red (all-draw 0.918, G1 pass probability 0.911) comes from non-firing draws, which hold about −ln f, that is 1.4, expected events at node 4. That is the shipped interval in the rare-event regime (R4), and the same identity that makes flagging common, so no law fixes it. **Fix**: only statistics the supplement changes are gated (firing floors, G2, zero-cell G1 on `always`, the paired control). All-draw coverage is published, and a non-firing shortfall is declared before the run as an F31 measured limit. The ladder is kept. This is a design fix and not gaming: it follows from the identity, not from the pilot value; it keeps every cell and every draw published; it moves no margin; and it buys no replications. Dropping n = 400 would hide a real property of the shipped interval (5.5) |
| `policy_weighted` out of reach | accepted (3.2) |
| drift, collaborative, separable, learned_rule, fold_average, isotonic, continuous out of reach | accepted. R2's table gains them (1.2, 3.2) |
| `score_check` on the supplemented SE | **rejected**: keep the curve SE, and add a test (3.2, 4.2) |
| `covariance()` and band refuse supplemented estimates | accepted (3.2) |

Budget: S-i stays at 6 CPU-h (8 cells, law B adds about 1). Total about 583 CPU-h.

### Rev 3.2: decisions for PR C's S-e declaration

From the PR C pilot (worktree `/home/user/x54-c`, uncommitted). The probe and sizing are in
`diag/sizing-output-rev32.txt` and `diag/se-iid-median-power.txt`.

| question | decision |
| --- | --- |
| What S-e measures and gates | Cells are read by training clusters (2, 4, 6, 8, 16, 24). Per positive cell and configuration, three gates: the two-sided coverage band, all-draw G1, and the variance-ratio lower end. A training-cluster floor is set per mechanism configuration. It replaces rev 2's per-validation-fold floor, because the V = 2 cells fail where V = 5 cells with equally small validation folds pass (2.4 item 1, 3.3, 5.3, 5.8) |
| Over-conservative variance | A reported limit, not a red cell. Its upper side measures the mass of outlier SEs, not calibration: a ratio of 7.6 came with coverage 0.952. The coverage band's upper leg still gates a variance that is too large on typical draws (2.4 item 4) |
| The two excesses | With the estimated propensity: outlier SEs from a propensity fitted on 2 to 6 training clusters (largest SE 107, 26 and 9.5 SD; trimmed ratios 0.91 to 1.18). With the true propensity: 1.4 to 1.9 pilot SEs from 1, trimmed 0.99 to 1.07, largest SE at most 2.7 SD, and no mechanism pushes the ratio's target above 1. The law needs no change (2.4 items 2 and 3) |
| IID control power | Use a median form: the median paired IID/cluster SE ratio must have a 99% upper end below 0.95. An inert aggregation gives exactly 1. Power is 1.000 in every cell. Fix-4's mean form is reported. Flagged for the Opus review as a new statistic with its own threshold (5.3) |
| ey1 on the covariate law | accepted (5.3) |
| `known_propensity` arm | accepted, and **promoted** to a second gated configuration with its own floor (5.3) |
| `pooled_centered` gated nowhere | accepted: the declared condition did not hold, and rev 2's rationale was wrong (5.3) |
| failure bound 0.05 | accepted (5.3) |
| closed-form sizing checked by simulation | accepted |
| Lost fits (2.1%) | Outcome-class gaps in a training complement go through PR A's constant-target rule in PR C. Arm gaps stay refusals and count as lost in G1 (3.3) |

Budget: S-e 12 → 20 CPU-h, total about 591.

### Rev 3.3: S-i redesign after the declared run

The S-i run (declaration `91cb39ae`, artifacts `cbbd634c`, reading `postrun-b.md`) followed the
declared route for a failed paired clause: nothing ships, and the study is redesigned under a
fresh declaration. The sizing is in `diag/sizing-output-rev33.txt`.

| item | change |
| --- | --- |
| clause (ii) | Replaced by clause (ii'): on the firing draws, `oracle_node` minus `plugin` coverage (paired; c = 0 by construction), exact 99% lower end at least 0.05. The new clause measures the true omitted node's effect where it is flagged, not the quiet draws' own rare-event shortfall. Power is 1.000 from both the pilot and the run. Law B's 0.003 shows the clause can fail. The redesign is informed by the run, and why that is not gaming is stated in 5.5 |
| withheld rows | A withheld arm's row is written with SE NaN, read as a withheld miss, and kept. Previously its SE was 0, the key was rejected and the draw lost. A design test with a mutation is added (5.5) |
| seed stream | Fresh `SEED`, `RESAMPLING_SEED` and stream labels for the rerun (5.5) |
| everything else | Unchanged: cells, R, firing floors, G2, zero cells, failure bound, clause (i), the primary and its declared owner, and the F31 rare-event reading |

Budget: S-i rerun about 3 CPU-h within its declared 6. Total about 591 CPU-h.

### Rev 3.4: the S-e design review

Each finding of `design-review-c.md` (verdict "fix then run") and where rev 3.4 and PR C answer
it. No finding is rejected.

| finding | fix |
| --- | --- |
| B1: the estimated floor rides on a deflated control with power 0.555 that R cannot repair | deflation $0.85^2 \to 0.80^2$, sized from the committed pilot columns with no refit; plug-in power at least 0.999 in every cell of both configurations; the design test multiplies every control into the family product and asserts at least 0.95, and its mutation at $0.85^2$ reads the coin flip; `DEFLATED_PREDICTED_PASS` removed (5.3) |
| B2: the predicted reds have no owner the ledger accepts | roadmap owner `X54-training-floor` (row and paragraph, as PR B's `X54-supplement-width`); `PREDICTED_RED_OWNERS` maps the predicted reds to it; `declared_route` assigns it to below-floor reds whose variance-ratio lower end passes; the design test asserts the id is in `owner_ids()` (5.3, 5.8) |
| M1: the pooled constant-fold plain TMLE has no sweep kind | `constant_fold` (stacked) and `cv_evaluation+constant_fold` (fold-evaluated, `ate`/`ey1`/`ey0`) in `KINDS` with the twelve rows as `must_run`; the plot matrix covers both |
| M2: plan and declaration disagree; the licensing route is prose | this revision (5.3, 5.8, 5.9); `declared_route` maps a summary to `unlicensed`, `calibrated`, `training floor` or `defect suspect`, tested on constructed summaries with a mutation per branch. 5.8's reading is restored: a must-fail control that does not fail in any cell withholds the configuration |
| M3: run on the code that merges | `origin/main` merged into PR C before the redeclaration; the design test, the sweep and plot tests for the new kinds and the targeted suites rerun; the pilot readings did not move |
| m1: the learned-rule conjunct has no test | a learned-rule fit on the stranded draw must still refuse with the learned-rule remedy; removing the conjunct fails it |
| m2: `methods-learners.md` states the old refusal | rewritten, with the link to the one-value section; prose procedure run |
| m3: predictive figures not reported | 0.718 (estimated) and 0.646 (known), in the design test and the declaration (5.3) |
| m4: the known configuration is an oracle learner | switched to `treatment_probabilities=`; a design-test witness shows the oracle form the pilot used gives the same point, SE and status (5.3) |
| m5: stale figures | budget measured at 1.5 to 2 CPU-h with the 20 CPU-h ceiling kept; 0.847 at 4,000 (5.3, 5.9) |

Budget: S-e measured 1.5 to 2 CPU-h within its 20 ceiling. Total unchanged, about 591 CPU-h.

### Rev 3.5: the S-e confirmation review

The confirmation section of `design-review-c.md` finds every rev 3.4 fix in place except c-M1.
Rev 3.5 and PR C answer it as the review writes it; no further review is needed.

| finding | fix |
| --- | --- |
| c-M1: a chance red at or above the predicted floor has no declared reading, and the owner's text publishes the training-complement mechanism at 8 or 16 | `X54-training-floor` gains the reading `finite-sample (plug-in sizing)`, whose roadmap text cites the predictive figures 0.718 and 0.646 and does not name the mechanism; `declared_route` returns `(RED_OWNER, reading)` per owned cell and lists the non-monotone signature in `Route.non_monotone`; the fifth outcome `no floor (finite-sample)` (5.8) is reached only through a recorded entry in `NO_DEFECT_DIAGNOSES`. Design tests: a chance red at 8 or 16 raises the floor under the finite-sample reading; a red at the predicted floor and a non-monotone red below it read finite-sample; a red at 24 is a defect suspect without the flag and `no floor` with it. Mutations: the other configuration's flag, a red variance-ratio lower end at 24, and a flag on a configuration with a floor each leave the outcome unchanged; dropping the signature from the reading fails a test |

Budget: unchanged.

### Rev 3.6: the S-a and S-b design review

Each finding of `design-review-d.md` (verdict "fix then run pilots") and where rev 3.6 and PR D answer
it. No finding is rejected; three answers depart from the review's letter and say why.

| finding | fix |
| --- | --- |
| B1: a failure of (C), the package-GLM refit or a withheld LTMLE estimate deletes (A)'s row | (C) is its own key `<fit>__jackknife`, and a raising main fit there never loses it; every (C) failure is a withheld miss with its trigger and error; the package-GLM refit is caught and recorded on (A)'s row; `reference_df` is checked only when an interval is supplied. Tests on `"unit"`-stream frames, a re-raise mutation, a package-GLM catch-all test, and a lost-draw accounting test where (C) keeps its rows (3.4) |
| B2: the primary failure bound | `failure_bound=0.01` on both primaries; the property bound stays 0.05 (5.1, 5.2) |
| B3: owner not in the table; three red routes unread | `X54-cluster-floor` row and paragraph in the roadmap and the ledger, with readings for lost-draw (availability), control and chance reds plus finite-sample and candidate readings; `RED_OWNER` in code; the design test asserts it is in `owner_ids()` (5.8) |
| B4: the studies cannot leave the differential | the reviewed harness change: a module declares `DIFFERENTIAL_BUDGET` and `differential_cells()`, applied by `declared_subset`; both modules restored to `SYNTHETIC_MODULES`, `UNCOMMITTED_MODULES` and the clause-binding table; measured 300 and 190 CPU-seconds on one core. Departure: one group per family and construction rather than every fit and law at 4, the anchor and 39, which costs about 6 times as much and binds no further clause (3.4, 5.1, 5.2) |
| M1: part (c) has no verdict rows | `few_cluster_candidate` (S7 `coverage_gain_clause` on each candidate/(A) pair) and `few_cluster_candidate_pooled` (per configuration, recomputed with the S7 fill), a module `PROPERTY_RULES` entry, and a post-run test that recomputes the floors and the (C) status from the committed rows. Clause (i) now uses the S7 bootstrap interval with `>=` (5.7) |
| M2: d5 scored as its own floor family | removed from `ANCHORS` and the floor rule; configurations of `tmle_stacked` in part (c); d5 (A) verdicts and floor reading reported; its lost-share reds read `below floor (availability)` (5.1, 5.7, 5.8) |
| M3: consequences in prose | `declared_route`, `outcomes` and `declared_outcome`, each branch tested on constructed summaries with a mutation (5.7, 5.8) |
| M4: the pilot must produce more | seven outputs, the design test reading them, and the copied constants (5.1) |
| M5: merge `origin/main` | merged before the fixes |
| m1: constant-arm trigger published as `other` | `trigger_of` matches `constant_arm_cell`; every status in `TRIGGERS` tested, with a mutation |
| m2: `sizing_inputs` reads rows, not requests | reads `requested_replicates`; tested on a cell with lost draws |
| m3: no sweep kind for a withheld refit | `tmle_jackknife_refit_withheld` in `KINDS` and in the plot matrix (3.4) |
| m4: refusal wording | "no published result shows that leave-one-cluster-out refits of {what} linearize" (3.4) |
| m5: the lost half of the 4.4 accounting test | two lost main fits on S-b's `equal40` J10 at budget 40, read as misses by `property_accounting`, with the S7 fill on the candidate pair |
| m6: (C) on separated study-GLM draws | (C)'s shown-only coverage split by `package_glm_raised` for both LTMLE families (5.7) |
| m7: family names | `PACKAGE_FAMILIES`, tested against `FLOOR_FAMILY_NAMES` |
| m8: budget provenance | S-a declared 60 CPU-h from measured refit costs, re-measured by the smokes (33 to 35) and the pilot against 75 (5.1, 5.9) |
| m9: pooling the two mechanisms | clause (ii) runs per configuration and takes the conjunction, matching "the worse of the two" (5.7) |

Budget: S-a 250 → 60, S-b 22 unchanged. Total about 591 → about 401 CPU-h.

### Rev 3.7: the S-a and S-b post-pilot confirmation

`design-review-d.md`, "Confirmation (post-pilot, c141ba8f)", verdict "fix, then run". No floor,
threshold, margin, law, ladder or R moves.

| finding | fix |
| --- | --- |
| B1: the gate's shown draws included withheld rows that keep an SE | the shown set is `withheld == 0` with a finite positive SE (`property_failures.shown_mask`), with a witness; both pilot summaries rebuilt from the raw rows, then resized; four predicted reds at J4 and J5 move from finite-sample to availability; R and family figures unchanged (5.1) |
| B2: the accounting read another statistic and could raise | `few_cluster_rule(shown_only=True)` in both floor modules' `PROPERTY_RULES`: S9m and S5 take the lost count from the unfiltered cell, then drop withheld rows; tested with a lost replicate and withheld rows, with mutation controls |
| B3: a red at the anchor needs a coded precondition and a consequence | the chance reading needs a diagnosis and agreement with the committed anchor cell (`COMMITTED_CELLS`, `agrees_with_committed`, tested both ways with the skip mutation); new 5.8 row for an anchor red that disagrees (5.8) |
| B4: merge main | merged; the status text keeps the per-family floors with main's fold training floor; a two-draw refit of every key at J >= 10 of both studies reproduces the pilot rows exactly; the J4 to J7 shares predate the merge and stay records |
| m1: clause independence | stated in `control_pass_probability` and the declaration |
| m2: fold-evaluated J10 is structural | declared F = 10; the 0.804 against 0.758 comparison is the first item of its diagnosis (5.8) |
| m3: 5.1 wording | both clauses, at the R the family's sizing picks (5.1) |
| m4: `--resize` after a verdict change | docstring and `--help` say to use `--from-raw` |
| m5: the four J10 reds are one event | stated in the declaration and `postpilot-d.md` |
| re-confirmation item 1: a shown arm under two draws with a lost draw raised | the shown-only S9m and S5 clauses return the complete-case reading there (it fails, as the verdict does); tested against the old code |
| re-confirmation item 2: a red with no committed counterpart | declared now: `redeclaration: {counts}`, floor at the anchor, never chance; the d5 case folds into `tmle_stacked`; tested with the compare-anyway mutation (5.8) |


### Rev 3.8: the S-a and S-b post-run rulings

`design-review-d.md`, "Post-run ruling" (`11f569dd`) and "Post-run ruling 2" (`fc5c84cc`). The
five families register with `tmle_stacked` held at 10. No gate, threshold, margin, R or measured
verdict moves. The two rules marked *omission* below are corrections of omissions in the
declaration, made after the run and after its verdicts were read.

| item | change |
| --- | --- |
| P1: the d5 J10 red | new owner `X54-stacked-d5-redeclaration` for exactly `few_cluster_reference/tmle_stacked_d5_estimated__unequal_informative__j10__iid_t_control`, reading `redeclaration`. `REDECLARED_REDS` names that one row and is read by `red_owners`, the post-run test and the ledger claims; any other unowned red raises. `NO_DEFECT_DIAGNOSES` stays empty and `declared_route` is unchanged. No new roadmap ID: X54 keeps part (h) and gains part (j), the stacked redeclaration (d5 estimated SE tail at 10 clusters; slack at J15 and J20) |
| P2: departure | the declared outcome ships an admissible (C) as an option; the stacked (C) is withheld instead, a declared conservative departure (`JACKKNIFE_DEPARTURES`), because its admissibility was read against the stacked (A) under redeclaration. `SHIPPED_JACKKNIFE` is in-sample TMLE `refused` (clause (i) fails at `equal10` J6: lower end -0.07 against -0.03), stacked `deferred`, both LTMLE fits `option`; the post-run test compares it with `declared_outcome` plus the one departure. The redeclaration decides the stacked (C) |
| P3: scope of the redeclaration | option (a): the stacked part (c) result stands as measured ((A) wins, 5 to 2), and the redeclaration covers only the stacked floor and its control reading, so rule 3 cannot later adopt (B) and move the registered floors |
| P4: text | the stacked floor stays 10 pending the redeclaration, and the evidence page quotes d5 J10 (SE ratio 1.158 [1.062, 1.390], conservative, control unlicensed); F28 records it; the roadmap figure becomes the run's 13.4% at J4; the fold-evaluated pilot 0.804 is recorded as a shared-draw event (run 0.761 and 0.772 against the committed 0.758), and m2 is not run |
| *omission* 1: what a floor certifies (5.8) | a passing count certifies the measured contrast only: the ATE for the point families, `ate_regimen[always vs never]` for both LTMLE families. Every other estimate keeps its pre-X54 floor (10 point, 20 longitudinal) until cells measure it. The package ships this per estimate: an estimate other than the measured contrast, on a fit at or above its family's floor but below the default, takes the new parameter status `few_cluster_estimand_plugin` (shown interval, experimental label, reopened by X54). Ruling 2 named `few_cluster_plugin` for those estimates; a fit status is one per fit (`reported_status` refuses a mix), so the label is a parameter status beside it with the same shown interval. The cluster bootstrap of such an estimate reads the default floor too, so below it the bootstrap prints as a diagnostic range. The LTMLE contrast floor holds only on the measured design (implementation review m1): in sample one binary node without censoring, cross-fitted two binary nodes with censoring (`MEASURED_LONGITUDINAL_DESIGNS`); any other design keeps 20 for every estimate. The bootstrap of the measured contrast follows its interval floor; no cell measured a bootstrap below the default (m2). Labels only; nothing reruns |
| *omission* 2: every gated row needs a declared red reading | the primaries were gated with none. A primary truth row below its estimand's floor reads `below floor (finite-sample)` under `X54-cluster-floor` (`primary_owners`), and one at or above it is a defect suspect. S-a's `ey_regimen[never]` at J10 (coverage 0.914 [0.889, 0.935], SE ratio 0.887) is below the arm-mean floor of 20 and is held so. Tests: an arm mean red at or above 20, or the contrast red at or above 6, stays unowned; the contrast-floor mutation leaves the S-a row unowned |
| R4: arm-mean cells | X54 part (k): arm means at every count from the contrast floor to one below the default floor (`ey1`, `ey0` of in-sample TMLE at 6 to 9, of fold-evaluated TMLE and declared-mechanism DR-TMLE at 8 to 9; `ey_regimen[always]`, `ey_regimen[never]` of in-sample LTMLE at 6 to 19 and of cross-fitted LTMLE at 4 to 19) |
| support rows | both studies are added to `EXEMPT_STUDIES`: they set `CLUSTER_INTERVAL_FLOORS`, which the t-tier rows read, no support row was declared before the run, and their reds are held. A conservative departure for the implementation review: 5.7 rule 4 said an admissible LTMLE (C) would be "supported from F_f(C) to 39"; it ships as an experimental option with no row |
