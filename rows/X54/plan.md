# X54 plan: few-cluster intervals for TMLE and LTMLE (parts (a), (b), (c), (e), (h), (i))

Rev 1, 2026-11-14. Code read at cleverly-tmle `709e2207` (branch `claude/project-thread-49byk0`,
equal to `origin/main`). Every `file:line` below is at that commit. Probe scripts, their outputs
and the sizing script are in `rows/X54/diag/` (section 2.7 gives the commands). Fix-4 delivered
parts (d), (f) and (g) in cleverly-tmle #632; its archived plan (`git show 979f23b:rows/Fix-4/plan.md`)
is the model for the study harness this plan reuses.

## Summary

| part | what ships | registered evidence | PR |
| --- | --- | --- | --- |
| prerequisite | the constant-target rule (a fold whose binary training target holds one value predicts that value) extended to the point-treatment outcome regression and to the DR-TMLE leave-two-out regressions; the study learner `QuasiBinomialGLM` keeps the last iterate under complete separation instead of raising | fast tests only; no registered study moves (3.1) | A |
| (i) | a declared node-variance supplement for a longitudinal parameter whose recursion read a constant 0 or 1 node and whose estimate lies inside its bounds. It changes the interval only on that event, and it is conservative at a true hazard of exactly 0 or 1 | new study `boundary-node-ltmle` (S-i) | B |
| (e) | a calibration verdict for the centered fold cluster variance at 2, 4 and 6 clusters per fold, at V = 2 and V = 5 | new study `few-cluster-fold-variance` (S-e) | C |
| (a), (b) | interval floors per fit family, each set to the smallest count from which every count up to the old floor passes its registered cells. Draws on which the fit withholds or cannot run are counted as misses | new studies `few-cluster-floor-tmle` (S-a) and `few-cluster-floor-cross-fitted-ltmle` (S-b) | D |
| (h) | the default learner library at 10, 20 and 40 clusters, in sample and cross-fitted. Either the "parametric only" caveat goes, or an `adaptive_nuisance` support qualifier labels the configurations that fail | new study `few-cluster-adaptive-learners` (S-h) | E |
| (c) | two candidate small-sample constructions measured against the shipped IC variance with $t_{J-2}$ on the same draws: (B) Wang et al.'s inflation $J/(J-p)$ with $t_{J-p}$, a candidate default; (C) a delete-one-cluster jackknife variance with refitted nuisances and $t_{J-2}$ (Fang et al., Section 3.3), offered as `cluster_variance="jackknife"` for fits whose every nuisance is finite-dimensional, and refused with a data-adaptive learner. A declared rule picks each family's reference, and then its floor | arms of S-a and S-b, extended to 15, 20, 30 and 39 clusters; regeneration of the two existing few-cluster studies if the default changes | D |

Every outcome of every study maps to a declared code and docs change (section 5.8). The
budgets total about 400 CPU-h. Most of that is S-h and S-a's jackknife arms, which run on the
local 16-core queue (section 5.9).

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| cleverly-tmle code, tests, artifacts | the `file:line` anchors in section 3; `tests/canonical/ltmle_few_cluster/properties.csv`; `tests/canonical/few_cluster_crossfit_ltmle/` | current behaviour and the committed few-cluster readings | read here |
| `docs/roadmap.md` | X54 (1242-1263), F28 (2613-2629), F31 (2657-2670), Eligibility (217-260), Definition of done (356-394), Red-cell owners (405-) | the request, the kept claims, the acceptance rule | read here |
| `docs/technical-reference/inference.md` | "Few clusters", 417-521 | the shipped floors, the $t_{J-2}$ and $t_{J-V}$ rules, the bootstrap and band behaviour | read here |
| `docs/technical-reference/longitudinal-tmle.md` | "A node with no event", 1037-1083; "Clusters", 2155-2236 | the constant-node rule and status; the clustered LTMLE contract and its few-cluster limits | read here |
| Fix-4 plan, rev 2 | `git show 979f23b:rows/Fix-4/plan.md`, sections 2.3 and 5 | the two-clause IID control, the regeneration practice, the budgets of the existing few-cluster studies | read here |
| Fix-3 plan | `rows/Fix-3/plan.md`, section 5.1 ("Rule of a gated coverage cell", lines 613-623) and finding B-1 (line 49) | the precedent of counting withheld and failed fits as misses in the lower coverage leg | read here |
| Wang, Park, Small and Li (2024), "Model-robust and efficient covariate adjustment for cluster-randomized experiments", *JASA* 119(548):2959-2971, doi:10.1080/01621459.2023.2289693 | accepted manuscript PMC11795269: Section 4.2, Remark 3; Section 5.1 (simulation design); Section 5.2 (simulation results) | Remark 3: machine learning "when the number of clusters is sufficiently large, e.g., m = 100"; "With a small number of clusters, e.g., m = 20, we caution against using complex working nuisance models, and instead recommend parsimonious parametric nuisance models to avoid over-fitting and ensure numerical stability". It cites cross-fitting's finite-sample bias at small samples (Hines et al., 2022, not read here). Section 5.1: the machine-learning arm is a Super Learner of generalized linear models, regression trees and neural networks, at m = 30 and m = 100. Section 5.2: "when m = 30, methods with covariate adjustment tend to underestimate the true standard error, causing 0-5% undercoverage" | read first-hand from the PMC accepted manuscript in this session. The published version was not read; the locators are the accepted manuscript's |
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
     the DR-TMLE leave-two-out outcome regressions (`fit_inner_designs`, `:2922-2936`). Today
     only the longitudinal recursion passes `constant_folds`. The probe found the DR-TMLE
     leave-two-out fit raising "This solver needs samples of at least 2 classes" on 20 of 400
     draws at 4 clusters on the `equal10` law (traceback in `diag/probe-outputs.txt`).
   - `tests/studies/fractional_glm.py:72-112`: `QuasiBinomialGLM` raises at `:102` when the
     relative deviance change at the iteration cap is at least `1e-8`. Under complete
     separation the deviance falls to about `1e-7` and the relative change sits at the threshold.
     The three probed failures have 29 to 42 rows, deviance below `4e-7`, and coefficients of
     260 to 550. The learner now takes a total deviance below `DEVIANCE_FLOOR = 1e-6` (new) as
     converged, keeps the last iterate and warns `QuasiBinomialSeparationWarning`, as its
     quasi-separation branch already does. A strictly convex likelihood with a unique maximum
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
   keeps its meaning: from 3 clusters up to one below the fit's floor.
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
     cross-fitted fit keeps the remaining clusters' fold labels. It is allowed only when every
     nuisance is a `GLM`, an all-`GLM` `SuperLearner` or a declared known mechanism (R5). It ships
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
draws whose constant nodes differ. Code `inference_gap`, reopened by `F31`. The F31 section
records these kinds as kept claims (section 6).

**R3. A boundary-node interval when the estimate sits on its bound.** Unchanged. A risk of 0 or
1 takes `"out_of_range_plugin"` through `bounded_status` (`longitudinal/estimator.py:4316`,
`:4348`, `:4449`, `:4481`). An exact binomial interval for a zero risk would be a different
construction, and this row does not propose one.

**R4. A boundary-node interval in the rare-event local regime.** Unchanged (F31). The supplement's
validity argument is fixed-law only (2.5).

**R5. The cluster jackknife with a data-adaptive nuisance learner, or on `DRTMLE`, a
fold-evaluated report, SDR or IPSI.** Pre-fit `CapabilityError`, code `inference_gap`, reopened
by `F28`:

```text
cluster_variance='jackknife' refits every nuisance with one cluster left out and redoes the
targeting. Its variance agrees with the influence-curve variance to first order when each
nuisance is a finite-dimensional model fitted by smooth estimating equations: a GLM, a Super
Learner of GLMs, or a declared known mechanism. {what} is not, and no result read here shows that
leave-one-cluster-out refits of {what} linearize. Fang et al. (arXiv:2510.08438, Section 3.3)
use Cox models only and prove no result. Use the default cluster variance, or pass GLM learners.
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
- Simultaneous bands under a $t$ reference (unchanged refusal, `inference.md:448-452`).
- The bootstrap at few clusters: it keeps its experimental label (`inference.md:451`).
- A CR2 or Bell-McCaffrey Satterthwaite construction: no source read here gives one for a TMLE or
  AIPW influence-function variance (`sources.md` section 5).
- The jackknife on `DRTMLE`, fold-evaluated reports, SDR and IPSI (R5). Each needs its own
  argument for how the leave-one-out refit interacts with leave-two-out slabs, fold centering or
  the transform.
- Clustered survival targets for part (c): S-b's end-of-study law carries the comparison for
  longitudinal fits. Fang et al.'s survival setting is only motivation here, and S-i's clustered
  cell reads the jackknife on a hazard fit as a reported arm.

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
(`rows/Fix-3/plan.md:613-617`; `tests/studies/small_sample_wald_properties.py:16-21`). The
shown-only coverage and the withheld and lost shares by cause are published beside it, so the
reader can see both the conditional claim and its price. No draw is dropped or redrawn, and the
failure accounting's lost-replicate fill reads a lost fit as a miss.

Consequence: a count whose withheld share is above about 3% fails the gated leg at a conditional
coverage of 0.95 (sizing in 5.1). On the `equal10` law at 4 clusters, the 5.25% constant-arm
share puts the leg near its floor even with the 0.97 shown-only coverage the probe read. That
is the honest reading. The fit withholds often there, and the floor stays above 4 unless the
shown intervals are conservative enough to absorb it.

### 2.3 Parts (a) and (b): exploratory readings that the design must expect

These are single-process probes of 400 draws (point fits) or 1,000 draws (cross-fitted LTMLE),
on seeds outside every study stream. Raised fits are excluded here, which the study does not do.
Under the guide's coverage rule they are not narrated as findings. They size the pilot and warn
the reviewer.

- Point fits at 4 and 6 clusters: shown-only coverage 0.93 to 0.99. In-sample `TMLE` on
  `unequal_informative` at 6 clusters read 371 of 398 (0.932).
- Cross-fitted `LTMLE` on `unequal40` read 0.951, 0.925, 0.913 and 0.921 at 4, 6, 8 and 10
  clusters (mean SE over SD 0.84 to 0.94). On `equal40` it read 0.978, 0.942, 0.952 and 0.942.
  The committed `unequal40` cell at 20 clusters passes. Unequal sizes below 20 clusters may
  under-cover by about 3 points. This is the regime where a linearization variance of a ratio
  of cluster sums is known to run small. Part (c) is the place for a better reference. Here
  the study measures it, and the decision rule keeps the floor where it fails.

### 2.4 Part (e): what "calibrated" means for the centered fold variance

Fold $v$ holds $J_v$ clusters. The fold-evaluated variance is
$\hat\sigma^2 = V^{-2}\sum_v J_v s_v^2/n_v^2$, with $s_v^2$ the divisor-$(J_v-1)$ variance of the
fold's cluster totals (`inference.md:466-472`; Fix-4 plan 2.1). Under i.i.d. cluster totals and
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

with $\alpha$ the fit's level. For each unit $u$ define the loading
$\ell_{t,u} = s_t \sum_{i \in R_t \cap u} C_{t,i}$. The supplement of a parameter is

$$\hat\sigma^2_{\text{node}} = n^{-2}\sum_{t\ \text{flagged}}\ \sum_u \ell_{t,u}^2,$$

and its reported variance is $\hat\sigma^2_{IC} + \hat\sigma^2_{\text{node}}$. Loadings of different
regimen fits are independent phantom units. A derived estimate (contrast, ratio, RMST, RMTL,
incidence total) takes the gradient-weighted loadings, as the policy-weighted covariance does
(`inference/policy.py:1-30`, `:120-146`). The fit computes one covariance over its levels,
$\hat\Sigma_{\text{node}}$, and an estimate with gradient $\lambda$ adds
$\lambda^\top\hat\Sigma_{\text{node}}\lambda$. On the range-logit scale the term is carried by
the same delta-method slope as the curve variance. The $t$ reference of the curve stays.

**Why each piece.**

1. *The bound.* With zero events among $m$ independent units whose node hazard is $h$,
   $P(\text{no event}) = (1-h)^m$. The value $\hat h_U$ solves $(1-h)^m = \alpha/2$, the exact
   one-sided $1-\alpha/2$ upper limit for $h$ (a binomial tail; no source needed). With
   clusters, $P(\text{no event in a cluster}) \le 1 - h$ for any within-cluster dependence, so
   $P(\text{no event}) \le (1-h)^{J_t}$ and the bound over $m_t = J_t$ clusters holds without a
   dependence model. The case "all hold 1" is the mirror image with $1-h$.
2. *The loading.* $\mathrm{Var}(\sum_{i\in u} C_i Z_i) = h(1-h)\,[\sum C_i^2 + \rho\sum_{i\ne k}C_iC_k]$
   under a common node hazard with exchangeable within-cluster correlation $\rho\in[0,1]$. For a
   regimen mean $C_i \ge 0$, so $(\sum_{i\in u} C_i)^2$ bounds it at $\rho = 1$. Unclustered,
   each unit is one row and the loading is exact for a common hazard.
3. *Independent phantoms across regimens.* Two regimens' node noises share rows, with
   non-negative loadings, so their covariance is non-negative. Treating them as independent
   overstates the variance of a contrast, and of a ratio, whose gradient has opposite signs. It
   is exact for a single mean.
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

**What it does not claim.** In finite samples at an interior law where the flagged event is
common, nothing above guarantees coverage. That is what S-i measures. A common $\hat h_U$ for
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

1. With an estimated, correctly specified parametric treatment mechanism, $\tilde\psi$ is the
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
python <plans>/rows/X54/diag/sizing.py                            # section 5 numbers
```

Wall times: `probe_a` about 450 s per 400 draws (4 fits), `probe_b` about 48 s per 1,000 fits,
`sizing.py` about 2 minutes. Outputs: `diag/probe-outputs.txt`, `diag/sizing-output.txt`. Default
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
  - `:2922-2936` (`fit_inner_designs`, the DR-TMLE leave-two-out regressions) and `:2881`
    (its mechanism regressions): the same.
  - When the whole sample's binary outcome is constant within an arm, the in-sample fit already
    withholds through `"constant_arm_cell_plugin"`. This change touches only training folds.
- `docs/technical-reference/point-treatment-tmle.md`: one paragraph "A fold with one outcome
  value", in the style of `longitudinal-tmle.md:1037-1083`. The roadmap is not touched.
- `tests/studies/fractional_glm.py:72-112`: add `DEVIANCE_FLOOR: Final = 1e-6`. In the `else:`
  branch at the iteration cap, if `after < DEVIANCE_FLOOR` (complete separation), warn
  `QuasiBinomialSeparationWarning` with "complete separation, last iterate kept" and keep the
  coefficients. Raise only when the deviance is neither converged nor below the floor. Docstring:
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
  - `NodeCovariance`, frozen: `levels`, `matrix` ($k\times k$), `nodes` (the flagged
    `(regimen, cause, horizon, node, units, bound)` records). `NodeVariance` follows
    `PolicyVariance` (`inference/policy.py:120-146`): `covariance`, `gradient`,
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

### 3.3 PR C: part (e)

No estimator change before the run. Study modules only (3.6). The declared consequences of 5.8
name the code each outcome needs. The only non-trivial one is a per-fold floor:
`ClusterReference` (`influence.py:467-547`) would stamp `"few_cluster_plugin"` on a fold-evaluated
estimate whose smallest validation fold holds fewer than `MINIMUM_FOLD_CLUSTERS` (new constant)
positive-mass clusters, through `cluster_inference_status` gaining a `fold_minimum` argument.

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
  `cross_fit`, `cv_evaluation` and the class. `DRTMLE` overrides it: the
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
  parameter, validated pre-fit (R5: learner classes, `cv_evaluation`, `DRTMLE`, missing `id=`).
  After the main fit, `_jackknife(data, folds)` refits once per positive-mass cluster with that
  cluster's rows removed and the same split less that cluster (`random_state` unchanged, no
  redraw), with `n_jobs` parallelism. It collects the level vector the report reads, and stamps
  `JackknifeVariance` on every reported and derived estimate. A refit that raises or withholds
  marks the estimate withheld with the reason of 2.6. A failing refit's error is caught and
  recorded, never ignored.
- `src/cleverly/longitudinal/estimator.py`: the same parameter on `LTMLE` (iterated mean and
  hazard fits, in sample and cross-fitted). It is refused on SDR, IPSI and the baselines (R5).
- Candidate (B), only if the 5.8 rule adopts it: `cluster_reference_df` (`cluster.py:695-746`)
  takes `adjusted: int`, `ClusterReference` (`influence.py:467-547`) records $p$, and the
  variance stamp multiplies by $J/(J-p)$ below 40 clusters except for fold-evaluated estimates.
  `T_REFERENCE_NOTE` (`_inference_status.py:114-127`) and the `inference.md` table change. If (B)
  is not adopted, none of this is written. The study computes (B) from the rows (5.7).
- Study columns: each S-a and S-b row records `n_covariates` ($d$) and, for jackknife arms, the
  leave-one-out vector length and `failed_refits`, so (B) and every df variant are recomputed
  from the rows without a refit.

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
- The failure accounting: each new study declares `FAILURE_BOUND = 0.10` per cell. A lost fit is a
  miss in G1 by construction, so a looser bound cannot help a cell pass. It only keeps the
  accounting from stopping a run that G1 already judges. The 0.01 bound of the existing
  studies existed because their verdicts did not count lost fits as misses (Q3).

## 4. Tests (fast tier)

### 4.1 PR A

- `TMLE(cross_fit=True)` with a binary outcome on a frame where one training fold holds only
  `Y = 0`: the fit runs, the fold's outcome predictions are exactly the bound of 0 (after `q`
  clipping), and the nuisance report names `TMLE_CONSTANT_TARGET_IN_FOLD` with the fold.
  **Mutation**: remove `constant_folds` from the call. The fit raises sklearn's two-class
  `ValueError`, which fails the test.
- `DRTMLE(reduced_crossfit="foldwise")` on a frame whose leave-two-out complement of folds
  $\{k,m\}$ holds only `Y = 1`: the fit runs, and the slab predictions are 1 before clipping.
  The same mutation fails it.
- Witness that the rule is a training-fold rule only: a frame whose full-sample arm is constant
  keeps `"constant_arm_cell_plugin"` (the existing status), and the new rule does not hide it.
- `QuasiBinomialGLM`: (i) a completely separated design keeps the last iterate, warns, and its
  predictions are within `1e-6` of 0 and 1 on the separated rows. **Mutation**: setting
  `DEVIANCE_FLOOR = 0` restores the raise. (ii) On 20 random non-separated designs, coefficients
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
- **The "all hold 1" mirror**: a node whose followers all have the event. The same formula
  with $b = 1$ applies, and the witness is nonzero.
- **Contrast and ratio**: `always - never`, with both regimens holding a flagged node on shared
  rows. The contrast variance equals the sum of the two supplements plus the curve variance of
  the contrast. A version that applies a shared phantom (covariance) gives a smaller value and
  fails. Ratio: gradient-weighted, checked against a finite-difference gradient to `1e-7`.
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
- **Nuisance term witness** [derivation 2.6, remark 1]: with an estimated correctly specified GLM
  propensity on a law with strong confounding, the jackknife variance is smaller than the IC
  variance by more than 5% at 30 clusters on a fixed draw. With the exact propensity
  (`treatment_probabilities=`) the two agree within 3%. This shows the jackknife sees the
  nuisance-estimation term.
- R5 pins: each refused learner, `DRTMLE`, `cv_evaluation=True`, SDR, IPSI and the policy-weighted
  combination refuse before any learner with the R5 text and `{what}`. A learner whose `fit`
  raises proves no learner ran.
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

The published set equals the declaration. Every pass probability and power figure of section 5
is recomputed from the pilot rows (committed under `tests/canonical/<study>/pilot.parquet`) and
`diag/sizing.py`'s functions, which move into each study module. Seeds are distinct per stream:
pilot, design and property streams use separate `stream_seed` labels.

## 5. Studies

General rules for every study below:

- **Pilot before the declaration**, on a `"pilot"` stream label: 400 draws per cell. It estimates
  the withheld and lost shares, shown coverage, SE ratio, and the control statistics. If a
  cell's predicted pass probability under the declared reading is below 0.90, it is recorded in
  the design test as a predicted red. R, margins and laws stay as declared. Pilots do not
  change a declared rule after they are seen.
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
  floors' current counts under the new configuration (estimated GLM propensity, PR A fixes), so a
  change there is visible.
- **Fits per draw** (one draw shared by all fits of a $(\text{law}, J)$):
  - `tmle_in_sample`: `TMLE(cross_fit=False)`, outcome `LogisticRegression(C=1e6)`
    (`clustered_unequal_cvtmle.py:218-220`), treatment `GLM` binomial main terms (estimated,
    correctly specified; `informative_propensity` is logistic in `W1, W2`,
    `clustered_unequal_laws.py:87-89`).
  - `tmle_stacked`: the same, `cross_fit=True`, $V = \min(5, J)$ whole-cluster folds.
  - `tmle_fold_evaluated`: `cv_evaluation=True`, $V = \min(5, \lfloor J/2\rfloor)$, so each validation
    fold holds at least 2 clusters (the preflight's need). **Equal sizes only** (Fix-4 refusal).
  - `drtmle_known`: `DRTMLE(cross_fit=True, reduced_crossfit="foldwise")`, $V = \min(5, J)$,
    `treatment_probabilities=` the exact propensity column, the reduced learners of
    `clustered_few_cluster_properties.py:fit_estimate`.
  - `ltmle_in_sample`: the primary construction of `clustered_few_cluster_tmle.py` (`fit_cleverly`)
    with the PR A learner.
- **Arms per fit**: `t_reference` (positive, candidate (A)), `iid_t_control` (control), and four
  reported diagnostics: `normal_reference`, `t_j_minus_1_reference`, `shown_only` (the positive
  arm's shown fits), and for `tmle_fold_evaluated` `t_j_minus_2_reference`. Part (c) adds, for
  `tmle_in_sample`, `tmle_stacked` and `ltmle_in_sample` only (5.7): `wang_inflated` (candidate
  (B), recomputed from the rows, every draw) and `cluster_jackknife` (candidate (C), its own
  refits, on the first 2,000 draws of each cell).
- **Controls and the failures they target**:
  - `iid_t_control`, the two-clause rule of Fix-4. It targets an inert cluster aggregation
    (clause 1, paired IID/cluster ratio upper end below 0.80) and a cluster SE inflated enough
    to fake clause 1 (clause 2, positive SE-ratio upper end at most 1.20). Pilot-based power
    at R = 4,000. The committed paired ratios at 10 to 30 clusters are 0.59 to 0.77. At 4
    clusters the paired ratio's noise is larger, and the design test computes its pass
    probability from the pilot. A cell where clause 1 cannot reach 0.90 power is a predicted
    red and is reported as such. No ceiling moves.
  - The G1 reading itself is the control for "dropping hard draws". The design test pins it
    with a mutation that drops withheld rows (4.4).
- **Replications**: R = 4,000 per cell. Pass probability of G1 at a conditional coverage of
  0.95 (`diag/sizing-output.txt`, exact binomial with the 99% Clopper-Pearson lower end):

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
- **Budget**: point fits about 1.0 CPU-s per draw (4 fits, `probe_a`), plus 0.2 s for the
  fold-evaluated fit on `equal10`. 7 counts by 2 laws by 4,000 draws is about 17 CPU-h. The
  counts 15 to 39 add about 13 CPU-h (fits scale with rows). In-sample LTMLE at 11 to 39 adds
  about 2 CPU-h. Jackknife arms: $\sum J$ refits per draw over the ladder ($\sum J = 153$ for the
  point ladder) at about 0.5 s for the two TMLE fits, by 2 laws by 2,000 draws, is about 85 CPU-h.
  For in-sample LTMLE ($\sum J = 273$ at 0.07 s) it is about 21 CPU-h. The pilot adds 5.
  **Declared 145 CPU-h** (local, about 9 h wall at 16 cores). The smoke re-measures the
  jackknife cost per count before the queue item is filed.

### 5.2 S-b: `few-cluster-floor-cross-fitted-ltmle` (part (b))

- **Law**: the end-of-study law of `clustered_longitudinal_laws.py`, scaled latent, sizes
  `equal40` and `unequal40` (uniform 10 to 70), as `few-cluster-cross-fitted-ltmle`.
- **Ladder**: every $J \in \{4, \dots, 20\}$ plus 30 and 39; 20 is the anchor of the committed
  study.
- **Part (c) arms**: `wang_inflated` (all draws) and `cluster_jackknife` (first 2,000 draws, split
  held fixed less the dropped cluster), as S-a.
- **Fit**: the `canonical-ltmle-crossfit` subject (`clustered_crossfit_ltmle.py:210-231`), five
  whole-cluster folds capped at $J$, known mechanisms, `QuasiBinomialGLM` with the PR A fix.
- **Arms, controls, rule**: as S-a. The committed control design reads IID/cluster 0.60 to 0.68
  at 20 and 30 clusters (`few_cluster_crossfit_ltmle.py:CONTROL_DESIGN`). At 4 clusters the pilot
  gives the power.
- **Replications**: R = 4,000 per cell, by the same table. The pilot shares at 4 clusters after PR A
  are expected near the constant-node share, 0.6% (`equal40`) and 1.5% (`unequal40`).
- **Expected difficulty** (2.3): `unequal40` at 6 to 10 clusters may read coverage near 0.92.
  At R = 4,000, G1 then passes or fails near its floor. The 5.8 rule then keeps the
  cross-fitted floor at the smallest count from which every larger count passes, which may be
  above 10.
- **Primary**: 10 clusters `equal40`, 1,000 replications.
- **Budget**: 19 counts by 2 laws by 4,000 fits at about 0.05 s is about 2.5 CPU-h. The
  jackknife adds $\sum J = 273$ refits by 2 laws by 2,000 draws at 0.05 s, about 15 CPU-h, and
  the pilot about 2. **Declared 22 CPU-h** (local queue, or about 6 h of cloud background).

### 5.3 S-e: `few-cluster-fold-variance` (part (e))

- **Laws**: `equal10` (as S-a) and the cluster-level covariate law of `clustered_unequal_laws.py`
  (W1 shared within cluster, 30 rows per cluster, `COVARIATE_LAW_ROWS`). Both have equal sizes.
  The second is the X24 probe law, where the plug-in part of the curve carries the cluster effect
  and the fold centering matters most.
- **Cells**: $(V, J) \in \{(2,4), (2,8), (2,12), (5,10), (5,20), (5,30)\}$, that is 2, 4 and 6
  clusters per fold at each $V$, by 2 laws: 12 cells. Fit: `TMLE(cv_evaluation=True)` with `id=`,
  `ate` (equal sizes, so Fix-4's refusal does not apply), GLM propensity, outcome
  `LogisticRegression(C=1e6)`.
- **Arms**: `t_reference` (positive, $t_{J-V}$), `iid_t_control` (control), and the reported
  `t_j_minus_2_reference`, `normal_reference` and `pooled_centered` diagnostics. The last is the
  stacked-style cluster variance centred at the pooled estimate on the same fits, which shows
  what fold centering buys.
- **Rule**: positive `variance_calibration` (2.4): the variance-ratio 99% interval inside
  $[0.8649, 1.1449]$ and the exact coverage 99% interval inside $[0.92, 0.98]$, both over the
  shown fits. The withheld share is published and also read by G1 (the floor rule) as a
  reported column. Control: clause 1 of the IID control.
- **Pass probability**: under exact calibration (variance ratio 1, coverage 0.95), R = 4,000
  gives 0.996 at $k = 5$, 0.999 at $k = 15$ and 0.999 at $k = 25$ with Gaussian totals. With an
  added relative variance of 0.5 for heavy-tailed totals it gives 0.989, 0.994 and 0.995
  (`diag/sizing.py:variance_ratio_pass`, 1,500 simulated studies each). The coverage band at
  R = 4,000 passes with probability about 1. The design test redoes this at each cell's
  pilot kurtosis of cluster totals, including $k = 2$ (the $(2,4)$ cell) and $k = 6$ and 10 at
  $V = 2$, and asserts at least 0.90 per cell and at least 0.95 for the family of 12, or records
  the shortfall before the declaration.
- **Budget**: about 0.25 s per fit on `equal10` and 0.5 s on the covariate law (900 rows at 30
  clusters). 12 cells by 4,000 is about 5 CPU-h, plus the pilot. **Declared 7 CPU-h** (cloud or
  local).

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
  - `glm_reference` (reported): main-terms GLM nuisances on the same draws, the parametric
    baseline of the existing evidence. On L2 it is misspecified for both nuisances and expected
    to be biased.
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
  share of draws in which the Super Learner puts all its weight on one candidate. None of these
  is gated. The over-fitting risk is gated through G1 and the interpolating control.
- **Replications**: R = 3,000 per positive cell. G1 at a conditional coverage of 0.95 and a 1%
  withheld share passes with probability at least 0.99 (same calculation as 5.1). The design
  test computes the pilot-based value. Primaries: L1 stacked at $J = 20$, 1,000 replications.
- **Budget** (measured: stacked 19.1 s and in-sample 3.9 s at $J = 20$; linear in rows assumed):

  | cells | CPU-h |
  | --- | --- |
  | L1 and L2 stacked at 10, 20, 40 (3,000 each; 9.6, 19.1, 38 s) | 2 × (8 + 16 + 32) = 112 |
  | L1 and L2 in sample at 10, 20, 40 (2, 3.9, 7.8 s) | 2 × (1.6 + 3.3 + 6.5) = 23 |
  | L3 cross-fitted LTMLE at 20 (estimate 30 s; the smoke measures it) | 25 |
  | controls (interpolating tree in sample, GLM arm; under 1 s) | 5 |
  | pilot (400 draws per cell) | 22 |

  **Declared 200 CPU-h** with margin (local queue, about 12.5 h wall at 16 cores). The smoke
  (2 replicates per cell) re-measures the per-fit time before the queue item is filed. A
  measured time more than 1.5 times this estimate goes back to the row thread before the run.

### 5.5 S-i: `boundary-node-ltmle` (part (i))

- **Law**: a new `tests/studies/boundary_node_laws.py`. Baseline $W \sim N(0,1)$. Two
  treatment nodes with known mechanisms $g_t = \mathrm{expit}(0.3W)$. A discrete-time event
  process over 4 nodes with hazard $h_t(W, \bar A) = \mathrm{expit}(\alpha_t + 0.4W - 0.5A_{\lfloor t/2\rfloor})$,
  and no censoring. $\alpha_t$ are chosen before the declaration so that the marginal node hazards
  are about $(0.04, 0.01, 0.005, 0.005)$ under `always` and `never`. A node with about 0.5% hazard
  among about $n/2$ followers is flagged with probability about 0.6, 0.3 and 0.008 at
  $n = 200, 500, 2000$. Truth: the risk at horizon 4 under each static regimen, by quadrature in $W$
  (closed-form product of the conditional survivals).
  - **zero** variant: $h_4 \equiv 0$ (a true hazard of exactly 0 at node 4).
  - **one** variant: $h_4 \equiv 1$ for every unit still at risk (exactly 1). The target is then
    the risk at horizon 3 and the probability of reaching node 4 event-free. Both have exact
    truths.
- **Targets**: `risk[always]`, `risk[never]` and their contrast at the horizon, on the hazard
  targeting path and on the iterated-mean path (two fits per draw).
- **Cells**: interior law at $n \in \{200, 500, 2000\}$, in sample. Interior at $n = 500$,
  cross-fitted ($V = 5$). Interior at $J = 40$ clusters of 10 rows (cluster latent on the
  hazard). The zero and one variants at $n = 500$, in sample. That is 7 cells by 2 paths by 3
  targets. Learners: GLM main terms for the hazards and the node regressions, known mechanisms.
- **Arms**: `supplemented` (positive: the shipped construction), `plugin_control` (control: the
  same fits with the supplement removed, i.e. the plug-in interval the status withholds today),
  and the reported `firing_only` (positive arm restricted to draws with a flagged node).
- **Rules**:
  - Interior cells: G1 and G2 of S-a over all draws. In addition, on the firing draws, the
    exact 99% lower end of coverage is at least 0.90 (`firing_floor`). Gated at $n = 200$ and
    500, and in the cross-fitted and clustered cells, where the pilot's firing share gives at
    least 600 firing draws. Reported at $n = 2000$, where it is about 30 draws.
  - Zero and one variants: G1 with the exact 99% lower end at least 0.92 (the conservative claim),
    and the upper end reported.
  - `plugin_control`, firing draws only: the exact 99% upper end of coverage below 0.90 in at
    least the $n = 200$ interior cell. It targets "the law cannot see the omitted node". Before
    the declaration, the pilot must show at least 0.90 power for this clause at $n = 200$. If
    not, the $\alpha_t$ are re-chosen (a design choice, recorded) before the declaration commit,
    never after.
- **Replications**: R = 4,000 per cell. At a firing share of 0.3 that gives about 1,200 firing
  draws. A firing-only coverage of 0.95 then has a 99% lower end near 0.934, and the firing
  floor passes with probability about 1. The design test computes it from the pilot firing share.
- **Comparator**: none can be paired. R `survtmle` reads such a node as zero and has no supplement
  (`longitudinal-tmle.md:1041-1043`), so it reproduces only the `plugin_control` point. That is
  informative but not acceptance evidence, and it is not run.
- **Budget**: about 0.2 s per fit (two paths) at $n \le 500$ and 0.6 s at 2,000. 7 cells by 4,000
  draws by 2 fits is about 4 CPU-h with the pilot. **Declared 6 CPU-h** (cloud).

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
  ladder count. (C) `cluster_jackknife` with $t_{J-2}$, first 2,000 draws.
- **Rule per candidate, family and count** (the same for all three):
  - **validity**: G1 (withheld, lost and undefined jackknife draws as misses, 99% lower end at
    least 0.90) and G2 (bias, shared by A and B, and computed on the jackknife subset for C);
  - **calibration** (reported per count, read by the decision): the shown-only exact coverage 99%
    interval inside $[0.92, 0.98]$;
  - **length**: the paired mean interval half-width ratio against (A) on shown-in-both draws,
    with a 99% percentile-bootstrap interval.
- **Pass probability**: (A) and (B) at R = 4,000 as in 5.1. (C) at R = 2,000: at a conditional
  coverage of 0.95 and a 1% withheld share, G1's expectation is 0.9405 and its 99% lower end is
  near 0.926, so the pass probability is about 1. The calibration band's 99% interval at
  coverage 0.95 is about $\pm 0.0125$, which is inside $[0.92, 0.98]$ with probability about 1.
  The design test recomputes both from `diag/sizing.py` and the pilot.
- **Decision for family $f$** (fixed before the run; ties go to the simpler construction, A then
  B then C):
  1. A candidate is **admissible** when it passes validity at every ladder count $\ge F_f(A)$,
     the floor (A) achieves under 5.8.
  2. Among admissible candidates, take the one with the most counts that pass calibration. If
     that ties, take the shortest median paired half-width, where "shorter" needs the
     bootstrap interval of its ratio to (A) to lie below 1.
  3. If the winner is (B), it becomes the default reference for every clustered fit below 40
     clusters except fold-evaluated estimates and DR-TMLE (3.4, part (c)). This needs (B) to win
     for **every** compared family, because a reference rule that differed by estimator for the
     same data would be arbitrary. Otherwise (B) is not shipped and is recorded as measured.
  4. If the winner is (C) for a family, `cluster_variance="jackknife"` becomes that family's
     default for fits below 40 clusters whose nuisances pass the R5 check, and those fits'
     floor is $F_f(C)$. In every other case (C) ships as an opt-in, provided it is admissible.
     Its support rows cover the counts from $F_f(C)$ to 39, and it carries the experimental
     label at 40 or more clusters, where no cell measures it.
  5. If (C) is not admissible for a family, the option is refused for that family with the
     measured reason, as an R5-style pre-fit refusal naming the study.
  6. Each family's floor is then recomputed under its default reference by the 5.8 rule.
- **Regeneration if a default changes**: `clustered-few-cluster-tmle` (12 CPU-h including its R
  `ltmle` phase, on the local queue) and `few-cluster-cross-fitted-ltmle` (1 CPU-h) score their
  `t_reference` arm with the shipped reference and variance, so they are regenerated in PR D
  under one declaration, last (`guide/studies.md`, "run a long regeneration once, last").
  `clustered-cross-fitted-ltmle` (100 clusters) and every study at 40 or more clusters do not
  move.
- **Budget**: included in S-a and S-b (5.1, 5.2). The regeneration is 13 CPU-h if it applies.

### 5.8 Declared consequences of each outcome (fixed before each run)

Notation: for a fit family $f$ and size law $s$, a count $J$ **passes** when the family's
positive cell passes G1 and G2 and its control passes, on every size law it runs on. The family
floor is

$$F_f = \min\{J \in \text{ladder}_f : \text{every count } J' \ge J \text{ in the ladder passes}\},$$

with the old floor (10 or 20) when the anchor itself fails, in which case the anchor failure is
diagnosed as a defect suspect first. Counts are never interpolated: every integer count in the
ladder is measured.

| study | outcome | status and floor change | docs change |
| --- | --- | --- | --- |
| S-a, S-b (c) | (B) wins for every compared family | (B) becomes the default reference below 40 clusters (not fold-evaluated, not DR-TMLE); floors recomputed under it; the two existing few-cluster studies regenerated | inference.md "Few clusters" (the $J-2$ paragraph at 455-460 gains the inflation and the comparison); `T_REFERENCE_NOTE`; references.md Wang entry; X54 (c) row deleted |
| S-a, S-b (c) | (C) wins for family $f$ | jackknife default for $f$ below 40 clusters with finite-dimensional nuisances; $F_f = F_f(C)$; regeneration as above | inference.md and the family's page gain a "Cluster jackknife" section (2.6 derivation, R5, the measurement) |
| S-a, S-b (c) | (C) admissible, not the winner | `cluster_variance="jackknife"` ships as an option for $f$; supported from $F_f(C)$ to 39 | as above, as an option |
| S-a, S-b (c) | (A) wins or nothing else is admissible | no reference change; (B) and (C) recorded as measured; (C) refused for $f$ with the measured reason | inference.md records the comparison and its result; F28 keeps "a small-sample reference other than $t_{J-2}$" only if (A) also fails calibration somewhere, naming the counts |
| S-a | $F_f < 10$ for family $f$ | `CLUSTER_INTERVAL_FLOORS[f] = F_f`; counts 3 to $F_f - 1$ keep `"few_cluster_plugin"` | inference.md "Few clusters" floor table; point-treatment-tmle.md; the method-evidence page of S-a; roadmap X54 (a) row deleted |
| S-a | $F_f = 10$ (no lower count passes) | none for $f$ | method-evidence page records each failing count and its cause (withheld share, lost share, coverage); F28's table gains the row "an interval at 4 to 9 clusters for {f}: measured limit: {cause}"; X54 (a) row deleted |
| S-a | DR-TMLE passes only with the known mechanism | as row 1 for `drtmle_cross_fitted_known_mechanism`; an estimated mechanism keeps 10 | inference.md states the H2 restriction with the audit link |
| S-a, LTMLE in sample | $F < 20$ | `ltmle_in_sample` floor; `MINIMUM_LONGITUDINAL...` text replaced | longitudinal-tmle.md "Clusters" table and the "4 to 19" limit row |
| S-b | $F < 20$ / $F = 20$ | as S-a for `ltmle_cross_fitted` | longitudinal-tmle.md "Clusters" limit row "4 to 19 clusters"; few-cluster cross-fitted method-evidence page |
| S-e | all 12 cells pass | no change; the fold-evaluated family's floor comes from S-a | cv-tmle.md and inference.md: "the centred fold variance is calibrated at 2, 4 and 6 clusters per fold (V = 2 and 5) at equal sizes"; X54 (e) row deleted |
| S-e | cells pass from $m^*$ clusters per fold but fail below it (for both laws) | `MINIMUM_FOLD_CLUSTERS = m^*` (3.3): a fold-evaluated estimate whose smallest validation fold has fewer than $m^*$ positive-mass clusters takes `"few_cluster_plugin"` | inference.md and cv-tmle.md state the per-fold floor; F28 table gains the measured limit |
| S-e | a variance ratio outside the band with its interval excluding 1 at every per-fold count | defect suspect: diagnose (fold-normalised fluctuation weights, `tmle.py:5482-5490` per Fix-4; centering) before anything else; fix and redeclare | per the fix |
| S-h | every positive and control passes | none | the T_REFERENCE_NOTE sentence (`_inference_status.py:123-126`) and the "parametric only" sentences (inference.md:475-476, longitudinal-tmle.md:2187-2188, the four method-evidence pages, natural-extension-verdicts.md:38, hard-stop-review.md:127) say "measured with the default learner library at 10, 20 and 40 clusters (few-cluster-adaptive-learners)" and keep Remark 3 as the source's caution; X54 (h) row deleted |
| S-h | stacked passes and in-sample fails at a count (or vice versa) | `adaptive_nuisance` qualifier; the failing configuration's t-tier rows below the smallest passing count list it as a shortfall: experimental label, interval shown | the same pages state the configuration and counts; F28 table records the measured limit |
| S-h | both fail at 10 and pass from 20 | `adaptive_nuisance` shortfall below 20 for both | as above |
| S-h | a positive fails at 40 too | defect suspect for the library or the law; diagnose before reading it as a few-cluster limit | per diagnosis |
| S-i | interior, firing and structural cells pass | supplement ships (3.2); out-of-reach kinds keep `"constant_node_plugin"` with R2 | longitudinal-tmle.md "A node with no event" rewritten; inference.md status table; F31 section narrowed to R2 kinds and R4; X54 (i) row deleted |
| S-i | interior all-draw cells pass, firing floor red with `finite-sample` reading | supplement ships under a new shown status `"boundary_node_plugin"` (experimental label, interval shown), reopened by F31 | as above, with the measured firing coverage |
| S-i | structural (zero or one) cell red | defect suspect (the conservative argument of 2.5(5) failed); diagnose; nothing ships until fixed | none until fixed |
| S-i | control has no power at the declared law | the study cannot license the construction; nothing ships; the law is redesigned under a fresh declaration (a design-test failure, not a red cell) | none |

After the last part lands, X54 leaves `docs/roadmap.md` (6).

### 5.9 Budget summary and order of runs

| study | CPU-h | where | runs after |
| --- | --- | --- | --- |
| S-i `boundary-node-ltmle` | 6 | cloud | PR B code, review |
| S-e `few-cluster-fold-variance` | 7 | cloud or local | PR A merged |
| S-b `few-cluster-floor-cross-fitted-ltmle` (with part (c) arms) | 22 | local | PR A and PR B merged |
| S-a `few-cluster-floor-tmle` (with part (c) arms) | 145 | local | PR A and PR B merged |
| regeneration of `clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle`, only if a default reference changes | 13 | local, last | S-a and S-b read |
| S-h `few-cluster-adaptive-learners` | 200 | local | PR A merged |
| pilots and smokes (beyond those counted) | 10 | cloud | before each declaration |
| total | **about 403** (390 without the regeneration) | | |

The cloud has 4 cores and the local machine 16. S-h is 12.5 h of local wall time, S-a 9 h and
S-b 1.4 h, each one local queue item. S-i and S-e fit in cloud background runs of under 2 h
each. The regeneration's R phase runs after its Python phases.

## 6. Docs

Each PR rewrites only the text its change touches. Then `python -m tests.prose`, judge every
finding, `python -m tests.prose --update`, record `accepted: <reason>` in `tests/prose-report.md`,
and `nox -s docs`.

| page | PR | change |
| --- | --- | --- |
| `docs/technical-reference/point-treatment-tmle.md` | A | "A fold with one outcome value" paragraph and its test |
| `docs/technical-reference/longitudinal-tmle.md:1037-1083` | B | the node supplement: when it applies, the formula, the reach table (R2), the band rule, the tests; the risk-zero row stays out of range |
| `docs/technical-reference/inference.md` "Inference status" (201-352) | B | the `constant_node_plugin` row narrows to R2 |
| `docs/technical-reference/inference.md:417-521` "Few clusters" | D, C, E | the floor table by family (D); the per-fold calibration sentence or floor (C); the learner sentence at :475-476 (E) |
| `docs/technical-reference/cv-tmle.md` | C | the calibration result at 2, 4, 6 clusters per fold, V = 2 and 5 |
| `docs/technical-reference/longitudinal-tmle.md:2155-2236` "Clusters" | D, E | the floor row, the "4 to 19 clusters" limit row and the "two registered studies" paragraph |
| `docs/technical-reference/natural-extension-verdicts.md:38` | D, E | the floors and the learner caveat |
| `docs/technical-reference/hard-stop-review.md:127` | D, C, E, F | the F28 row's list shrinks as each part lands |
| `docs/technical-reference/scope-and-refusals.md` | B | R2 row (`inference_gap`, F31) |
| `docs/technical-reference/method-evidence/` | each | one new page per new study (generated blocks by `python -m tests.studies.evidence.document`), plus `red-cells.md` and `validation-grid.md` regenerated |
| `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md:168`, `few-cluster-cross-fitted-longitudinal-tmle.md:116`, `clustered-cross-fitted-longitudinal-tmle.md:145`, `cross-fitted-longitudinal-msm-projection.md:181` | E | the learner sentence per 5.8 |
| `docs/technical-reference/evidence.md`, `index.md` | each | the new studies' rows |
| `docs/references.md:880-910` | E | Wang et al.: add the Section 5.1 and 5.2 locators read here |
| `docs/user-guide/data-design.md` | D | one plain sentence: the smallest cluster count with a supported interval now depends on the method; link [Clusters](../technical-reference/inference.md#clusters) and do not copy the table |
| `src/cleverly/_inference_status.py` texts | B, D, E | as section 3 |
| `docs/technical-reference/inference.md` "Few clusters" $J-2$ paragraph (455-460), `docs/references.md` (Fang et al. new entry; Nugent, Benitez arXiv locators) | D | part (c): the sources' rules side by side (`sources.md` section 5), the comparison, and the 5.8 outcome; the jackknife section if (C) ships; R5 in `scope-and-refusals.md` |
| `docs/roadmap.md` | each | X54 table (1242-1263): delete each part's row in its PR. The last PR deletes the X54 section, its main-roadmap row (132), its entry in the tier-3 order (72) and the links in the future-investigations rows (204, 206). It also rewrites F28's routing sentence (2625-2627) and F31's (2665-2666) to the kept claims: F28 keeps "below 4 clusters" plus any measured limit of 5.8; F31 keeps the rare-event regime and the R2 kinds. The Red-cell owners table gains an F28 row only if a finite-sample red cell is registered |
| `docs/roadmap-delivered.md` | each | one line per delivered part with its PR |
| example notebooks naming X54 | last PR | grep `docs/examples/*.ipynb` for X54. A cell that cites it for a delivered part is rewritten. No notebook shows a refusal |

Grep checklist for the implementer: `X54`, `F28`, `F31`, `MINIMUM_INTERVAL_CLUSTERS`,
`MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`, `3 to 9`, `3 to 19`, `4 to 19`, `4 to 9`, `parametric
nuisance`, `Remark 3`, `constant_node_plugin`, `node with no event`, across `docs/`, `src/` and
`tests/`.

## 7. Order of work, PR split, dependencies

| PR | content | depends on | merge gate |
| --- | --- | --- | --- |
| A | constant-target rule (point outcome, DR-TMLE leave-two-out); study GLM separation fix; 4.1 tests; the registered-failure grep | none | fast suite; no study regenerated, or the one the grep names |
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

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Count withheld and lost fits as misses in the gated leg (G1), or gate shown-only coverage and only report the withheld share? | **Count them as misses** (2.2), with shown-only coverage and the shares published. It follows Fix-3's lower leg, and it is the only reading under which a law with frequent withholding cannot pass on its easy draws. Its cost: a count whose withheld share is above about 3% fails even if every shown interval is calibrated. That is a true property of what the user receives |
| Q2 | Gate at the family's coverage floor (0.90 lower end), as the floors of 10 and 20 were set, or at the calibration band (0.92 to 0.98)? | **The family floor (0.90) for the floor decision**, with the calibration band reported. A stricter gate below 10 than the one that set 10 would make the floor non-monotone in evidence: the anchor at 10 could fail a rule that its own floor never met (committed `tmle_in_sample__unequal_informative__j10` has a lower end of 0.913). S-e and part (c) are the calibration instruments. Eric may prefer the band. If so, the anchors are judged by it too, and a failing anchor raises that floor |
| Q3 | Raise the failure bound to 0.10 in the new studies? | **Yes.** G1 counts every lost fit as a miss, so the bound cannot help a cell pass. It only stops the accounting from aborting a run that G1 already judges |
| Q4 | `reporting` or `gated` policy for the new studies? | **`reporting`**, like every few-cluster study. A red cell is published, diagnosed and owned, and the 5.8 rule keeps the floor above it |
| Q5 | Floors per fit family, or one point floor and one longitudinal floor as today? | **Per family.** The measured families differ in their failure causes (DR-TMLE's leave-two-out refusals, LTMLE's constant nodes, cross-fitted LTMLE's unequal-size coverage), and a shared floor would let the weakest family set it for all, or let the strongest extend to unmeasured ones. Unmeasured configurations keep 10 and 20 |
| Q6 | DR-TMLE's lowered floor only with a declared known mechanism? | **Yes** (2.1). It is the one case where the linear-remainder term vanishes. A DR-TMLE fit with a learned treatment mechanism keeps 10. Its exposure at 10 or more clusters belongs to the DR-TMLE contract work |
| Q7 | Part (i): ship the supplement as `"influence_curve"` if S-i passes, or always under an experimental shown status? | **`"influence_curve"` on a pass.** The fixed-law argument is the shipped theorem's, and S-i measures the finite-sample regime. The shown experimental status is the declared fallback for a `finite-sample` red on the firing draws only (5.8) |
| Q8 | Part (i)'s reach: extend to SDR and IPSI now? | **No, refuse with R2.** Their node terms are not one residual times one clever covariate, and a bound needs its own derivation for each. That would be a separate natural extension with its own witnesses. It stays under F31, named, rather than becoming a new row |
| Q9 | The learner library for (h): the package default or a hand-picked "complex" library? | **The default library.** It is what a user gets without choosing, and it is what Remark 3 warns about (trees, boosting). The interpolating-tree control shows the study can detect overfitting |
| Q10 | The study GLM separation fix: change `QuasiBinomialGLM` in place or add an opt-in flag? | **In place**, because the MLE is unique wherever the learner converges today (4.1 test ii), so only draws that raised can change. The PR A grep confirms that no registered study recorded such a failure. If one did, that study is regenerated in PR A |
| Q11 | Is the jackknife's first-order equivalence (2.6, a Taylor expansion of stacked estimating equations) a standard step under the Eligibility rule, given that Fang et al. prove nothing and Hansen (2022) was not read? | **Yes, for finite-dimensional nuisances only.** It uses the M-estimator expansion that "stacked estimating equations" already licenses, and it adds no limit theorem. With adaptive learners the leave-one-out stability is a new argument, so R5 refuses it. If the reviewer disagrees, (C) is demoted to a reported arm and cannot become a default or an option |
| Q12 | (B)'s $p$: the number of baseline covariate columns, floored at 2? | **Yes.** Wang et al.'s 5 is their count of adjusted covariates, and the floor of 2 keeps the shipped $J-2$ as the minimum loss. The `d5` cell is the only place where $p > 2$ is measured. A reviewer may prefer $p$ to count the outcome model's parameters. That is ill-defined for learners other than GLMs, which is why the covariate count is chosen |
| Q13 | Should (B) be adopted for only some families? | **No** (5.7, rule 3). One reference rule per data set and count is the coherent choice. A family-specific variance correction is what (C) provides, and it has a per-family rule |
| Q14 | The jackknife at 4 clusters refits on 3 clusters, and many refits may withhold. Should it be offered there at all? | **Let the study decide.** An undefined jackknife is a withheld interval and a miss in G1, so (C)'s floor rises on its own where refits fail |
