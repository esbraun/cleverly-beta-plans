# X25 plan: cross-fitted clustered longitudinal TMLE (rev 2)

Rev 2 adopts every finding and decision of `X25-plan-review.md` (1 critical, 4 major) and the
orchestrator decision on the unowned cross-fitted `msm=` refusal (a new roadmap row X27, 2.8).
"Review disposition" at the end gives each finding.

Row: new beta row X25 (X18 part (f)). Contract sources: `X18-plan.md` Section 1 (f), its review
finding 7 ("X25's contract must say it inherits X24's unequal-size and few-cluster rules and cannot
ship before X24"), the X25 section that `_x18_final_step.patch` writes into `docs/roadmap.md`
(quoted in 1.2), the (f) row of `docs/technical-reference/natural-extension-verdicts.md` in the X18
worktree, and `X24-plan.md` rev 2 (the df, status and band plumbing this row reuses).
Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x25` (branch `agent/beta-x25`, at
origin/main `6a55f038`). Implementation starts after RM36, X20, X18, F4, X23, F20, X8 and X24 merge.

Planning probes (plans dir, never commit): `_x25_probe.py` (the shipped generator's clustering),
`_x25_probe2.py` (the study law of 3.3, all scenarios). Logs: `_x25_probe_m*.log`,
`_x25_probe2.log`, `_x25_probe3.log`. Each probe patches the cluster refusal off in memory and runs
the `canonical-ltmle-crossfit` subject fit with `id=`. They ran single-process beside another
agent's study run.

Line numbers below are at `6a55f038`. The implementer re-greps after the merges (checklist step 2).

---

## 1. Scope, contract, definition of done

### 1.1 What ships today, and what this row changes

| surface | today (`6a55f038`) | after X25 |
| --- | --- | --- |
| `LTMLE` with `id=` and `n_folds > 1` | `LongitudinalError` from `LTMLE._refuse_cross_fitted_design` (`longitudinal/estimator.py:2553-2562`, "cross-fitted longitudinal TMLE has no clustered result ... F22"; X18 rewrites the tail to "X25 tracks this work") | the fit runs. The outer split is whole-cluster, the inner Super Learner folds are grouped, the targeting is the shipped pooled fluctuation, and the curve is cluster-summed. Status, df and bands follow X24's rules |
| `CausalStudy` with `LongitudinalTreatment(cluster=...)` and a cross-fitting method | reaches the same refusal (the default `CrossFitting` is enabled with 10 folds) | runs, with the same result as the engine |
| `LTMLE` default (`n_folds=10`) with `id=` | refused | **cross-fitted with 10 whole-cluster folds.** The default behaviour of every clustered `LTMLE` fit changes. The CHANGELOG-equivalent note goes in the PR body |
| `LTMLE(n_bootstrap>0)` (X20) with `id=` above one fold | refused at fit time by the cluster refusal | runs. The bootstrap is a diagnostic: its design kind is new and unlicensed (2.6) |
| `msm=` with `n_folds > 1` | `ValueError` at construction, for every fit (`estimator.py:2008-2014`) | unchanged. It is not a cluster refusal and stays out of scope |
| `shifts=`, `incremental=`, a stochastic categorical node, a continuous dose | refused for every `LTMLE` fit (X12, X19, F1) | unchanged |

What already holds, so no new estimator code is needed for it:

| piece | where | evidence |
| --- | --- | --- |
| whole-cluster outer folds | `LTMLE._folds` calls `random_partition(n, K, cluster=data.cluster, seed=...)` (`estimator.py:2576-2593`); `random_partition` ends with `check_integrity(folds, cluster=cluster)` (`learners/crossfit.py:1303`) | the refusal fires before `_folds`, so the grouped branch has never run in a longitudinal fit |
| grouped inner Super Learner folds | `groups=data.cluster` at every mechanism and node regression (`sequential.py:717, 770, 947`) | already used by the in-sample clustered fit |
| pooled targeting over the stitched out-of-fold initial fits | `fit_regimen` (Díaz et al. 2023, Section 5.2, Steps 1-4; module docstring `sequential.py:50-64`) | unchanged; the fluctuation solves $P_n D^* = 0$ over every follower |
| cluster-summed curve | `make_estimate(..., cluster=data.cluster)` in `_estimates` and `_msm_estimates` (`estimator.py:1712, 1733, 1795`), `estimate_covariance(..., cluster=)`, `incidence_total` (`:1071`), `_bands(cluster=)` (`:2471`) | probe: the reported SE equals $\sqrt{J\,\widehat{\mathrm{var}}(S_j)/n^2}$ exactly (max abs difference 0.0 on every probe fit, `_x25_probe2.log`, `_x25_probe3.log`) |

### 1.2 Contract (the roadmap's X25 section, after X18 and X24 edit it)

The roadmap section reads (X18 text; X24 checklist step 15 replaces the last contract sentence):

| item | contract |
| --- | --- |
| base result | Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542), Section 5.2, journal page 852, for the cross-fitted TMLE over a random partition, and Theorem 3, page 853 |
| step | a cluster as the unit. Whole-cluster folds make each validation fold independent of its training fold. The estimating equation summed over rows is a cluster-level estimating equation, so the curve is the cluster-summed row curve divided by $E(N)$. The in-sample clustered `LTMLE` ships this curve |
| objection search | F22's earlier "no read source" was an absence. Balkus, Laith and Hejazi (2026), and Nugent et al. (2024), Section 2.3, support grouped folds with aggregated cluster curves. Schnitzer, van der Laan, Moodie and Platt (2014), Section 3.4.1, give the in-sample clustered longitudinal TMLE with a sandwich variance. None records a defect |
| inherited conditions | independent clusters; no interference between units; a bounded cluster size; the Theorem 3 rates and bounded density ratios in the cluster count; the unequal-size and few-cluster rules of X24 (after X24: "of [clusters](technical-reference/inference.md#clusters)") |

Acceptance (roadmap, verbatim): whole-cluster folds for `LTMLE` cross-fitting and the refusal of
`id=` lifted; a nonzero witness that the cluster-summed curve differs from the row curve under
within-cluster correlation, and a mutation control that splits a cluster across folds and fails; a
registered study of the clustered cross-fitted longitudinal fit.

The theorem step in one paragraph, for the docs (2.7). Theorem 3 takes $n$ iid units, a random
partition $V_1,\dots,V_K$ of $\{1,\dots,n\}$, nuisances trained on $T_k$, and the pooled
substitution estimator that solves $P_n\{\varphi(\cdot,\tilde\eta_{j(\cdot)})-\hat\theta\}=0$.
Take the unit to be the cluster $O_c=(O_{c1},\dots,O_{cN_c})$ and $\varphi_c=\sum_i\varphi(O_{ci})$.
Then the row estimating equation is $\sum_c\{\varphi_c - N_c\hat\theta\}=0$, which is a
cluster-level equation for the ratio $E\varphi_c/EN_c$ (X24 2.1, Wang et al. 2024 $\mu_I$). A
partition of clusters is a random partition of the iid units. Each training fold is then
independent of its validation fold, which is the conditional-independence step of the proof. The
remainder rates read $o_P(J^{-1/2})$. The curve is $(\varphi_c-N_c\theta)/E(N)$, and its variance
estimate is $J\,\widehat{\mathrm{var}}(S_c)/n^2$ with $S_c=\sum_{i\in c}D_i$, which
`influence_variance(ic, cluster)` computes.

Decisions this plan fixes (before any study is declared):

| decision | rule |
| --- | --- |
| fold unit | the cluster, always. There is no option to split a cluster: the scheme name `"row_within_cluster"` stays refused (`learners/crossfit.py:1513-1520`) |
| fold count | the requested `n_folds`, capped at the cluster count by `resolve_n_folds` with its existing warning. Below 2 clusters `resolve_n_folds` raises "cluster-respecting cross-fitting needs at least 2 clusters" |
| variance unit | the cluster, with X24's ratio-of-cluster-sums curve at unequal sizes |
| reference | X24: normal at $J \ge 40$, Student $t_{J-2}$ for $4 \le J < 40$, `few_cluster_plugin` below 4. $J$ counts positive-mass clusters in the whole fit (`LongitudinalData` has no strata) |
| bands | X24: built at $J\ge 40$ with cluster multipliers; skipped with `NO_T_REFERENCE_BANDS` below 40 |
| bootstrap | a new design kind `<outcome>/cluster_cross_fit`, unlicensed, so the percentile output is a diagnostic (2.6) |
| learner caution | Wang et al. (2024), Remark 3, applies: the registered evidence uses parametric nuisances. The docs say so, as X24 states it |

### 1.3 Definition of done (row-specific, plus the roadmap's general DoD)

- D1 the cluster branch of the refusal is deleted, and the remaining q_bounds branch is renamed
  (2.1). No message, docstring, doc page or test still says that `LTMLE` takes `id=` in sample only.
- D2 the fit asserts whole-cluster folds at the point it draws them (2.1), with a mutation test.
- D3 nonzero witnesses and mutation controls (3.1): the held-out cluster is unseen (leakage
  witness), the cluster-summed curve differs from the row curve, the ratio term at unequal sizes,
  the df, the band skip, and the bootstrap kind.
- D4 every target the cross-fitted fit ships is exercised with `id=`: end of study (static,
  dynamic, categorical), survival, competing risks with `incidence_total`, weights, X20's derived
  `ratio` and `rmst`, the truncation curve, `CausalStudy`. `msm=` stays refused by its own rule,
  whose message now names X27.
- D5 Study A (gated) and Study B (reporting) are registered, run once, last, and committed with
  their pages. Red-cell policy declared here (3.5, 3.6).
- D6 docs (checklist step 12), the verdict page row (f) reads "shipped", the prose ledger is
  refreshed, `nox -s docs` passes.
- D7 roadmap: the X25 grid row and section are deleted, every `#x25-` link is rewritten, the X27
  row and section are added (2.8), and the F28 owner text names the new studies. Fast suite, ruff, mypy pass, and CI is green.

---

## 2. Design

### 2.1 Code changes

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/estimator.py` | delete the `if data.cluster is not None:` branch of `_refuse_cross_fitted_design`. Rename the method `_refuse_unbounded_cross_fitted_scale`, since only the q_bounds refusal remains. Update its docstring and the call site in `fit`. Rewrite the docstring sentences that state the in-sample rule: `fit` ("``id=`` is taken in sample only", `:2068`), `_inference_status` (`:1628-1631`), `_folds` (add: with `id=` the draw is grouped and reads the cluster labels and the seed). Rename references in docs (`cv-tmle.md` table rows, step 12) |
| same, `fit` | immediately after `folds = self._folds(prepared)` (`estimator.py:2157`), call `check_integrity(folds, cluster=prepared.cluster)`. `_folds` stays as it is. The call sits at the call site because `tests/studies/ltmle_crossfit_properties.py:268-289` already overrides `_folds` with a subclass, and a check inside `_folds` would not cover an override. It is a no-op without clusters, so it is result-neutral for every registered study. The D2 mutation patches `random_partition` or `_folds` |
| same, `bootstrap_design_kind` (X20, `estimator.py:3143-3187` in the X20 worktree) | split the cluster kinds: `cluster` stays the in-sample kind (licensed or not by X20's run), and a fit with `id=` and `folds.n_folds > 1` returns `"<outcome>/cluster_cross_fit"`. The new kind is not in `LICENSED_BOOTSTRAP_DESIGNS`. Docstring lists it. Re-read X20's merged code first: if X20 renamed the kinds, follow its naming |
| `src/cleverly/longitudinal/sequential.py` | `_CROSS_FIT_NODE_REMEDY` (`:166-170`) says "The split reads none of the data". Under `id=` the grouped split reads the cluster labels. New text: "The split reads no treatment, outcome or covariate, so trying fold counts or seeds until one fits would choose the partition by the values it must not read. Fit in sample (CrossFitting(enabled=False), or n_folds=1 on the engine), or {alternative}." Update the comment above it, `tests/unit/test_longitudinal_data.py:366, 434`, the comment at `tests/e2e/test_ltmle.py:1774`, and `cv-tmle.md:298` |
| `src/cleverly/inference/cluster.py`, `_inference_status.py` | none beyond X24. The LTMLE status function already passes the whole-fit labels and weights. After X24 removes `cross_fit=` from `cluster_inference_status`, `_inference_status(data, folds)` loses its `folds` reader; X24 decides whether to keep the parameter. Rewrite its docstring either way |
| `src/cleverly/longitudinal/estimator.py` summary | none. The summary already prints "clusters = J (name, cluster-robust variance)" and the X24 df column and notes |

No change to the recursion, the fluctuation, the mechanism fit, or `make_estimate`. The probes
confirm that the shipped code computes the cluster-summed curve on a cross-fitted fit once the
refusal is gone (1.1).

### 2.2 Whole-cluster folds for every longitudinal target

One split serves every target, because `fit` draws it once (`estimator.py:2157`) and passes it to
the mechanism fit, the preflights and `_run_recursion`. So the per-target work is evidence, not
code.

| target | what reads the split | what reads the cluster for the variance | fast-tier coverage (3.1) |
| --- | --- | --- | --- |
| end-of-study regimen means and contrasts, static, dynamic and categorical | `fit_mechanism`, `fit_regimen` | `_estimates` → `make_estimate(cluster=)` | `TestEveryTargetKind`, study A primary |
| `rr` / `or` on regimens, X20 `ratio`, `rmst`, `rmtl`, `contrast` | derived from the fitted curves | X20 builders → `make_estimate` / `smooth_contrast` with the cluster; X24 min df | `TestEveryTargetKind` |
| survival risk curve and contrasts over horizons | the same, once per horizon | `_estimates` | `TestEveryTargetKind`, study A survival pair |
| competing-risk cumulative incidence, `incidence_total()` | the same, per cause and horizon | `_estimates`; `incidence_total` (`estimator.py:1071`) | `TestEveryTargetKind` (no study: the competing generator has no cluster option, 5) |
| weighted fits | the same | positive-mass cluster count (X24) | `TestEveryTargetKind` with a zero-mass cluster |
| `msm=` | refused above one fold for every fit | n/a | `TestTheWorkingModelStaysRefused` pins the construction-time `ValueError` with `id=` in the fit call |
| the truncation curve (`_refit_bound`) | holds the fit's folds fixed and refits the bound-dependent recursion | the replayed estimates carry the same cluster | `TestTheTruncationReplayKeepsTheClusters` |
| the X20 bootstrap | each replicate redraws `random_partition` over the resampled, distinct cluster codes | the replicate reports psi only | `TestTheClusteredCrossFitBootstrapIsADiagnostic` |
| `CausalStudy` longitudinal route | `methods.py` passes `n_folds` through | the engine | `TestTheStudyWorkflowCrossFits` |

### 2.3 The cluster-summed curve, and why the row curve is wrong

`influence_variance(ic, cluster)` returns $J\,\widehat{\mathrm{var}}_{\mathrm{ddof}=1}(S_c)/n^2$,
and X24 shows it is the ratio-of-cluster-sums delta method at unequal sizes. On a cross-fitted fit
the row curve $D_i$ is built from the stitched out-of-fold initial fits and the pooled targeted
fits, exactly as the iid cross-fitted fit builds it. The probes measure what the row variance
misses on the study law (3.3): the iid SE over the empirical SD is 0.51 to 0.59 at 40 rows per cluster, where the
cluster SE reads 0.93 to 1.03 (`_x25_probe3.log`, table in 3.3).

The shipped generator `make_longitudinal(cluster_size=m)` is too weakly clustered for a control:
its iid SE over SD is 0.98 at $m=10$ and 0.84 at $m=25$ on the contrast (`_x25_probe_m*.log`),
above the 0.80 ceiling the `clustered_inference` control must fall below. Its docstring
(`datasets/longitudinal.py:69-114`) reports the same weakness. So the studies use their own law
(3.3), and the shipped generator is not changed (the two longitudinal notebooks use it).

### 2.4 Reuse of X24's df, status and band rules

Nothing new is decided here. The table states where each X24 rule lands on a cross-fitted
longitudinal fit, so that the sweep test can assert each one.

| X24 piece | on a cross-fitted clustered `LTMLE` fit |
| --- | --- |
| `cluster_inference_status(cluster, weights=)` | the same call as in sample. Unequal sizes take no status. Below `MINIMUM_INTERVAL_CLUSTERS = 4` positive-mass clusters the fit takes `few_cluster_plugin` |
| `cluster_reference_df` | $J-2$ for $4\le J<40$, `None` at $J\ge40$, on every estimate, set by X24's LTMLE stamp (`_estimates`, `_msm_estimates`, the replay) |
| derived estimates | min of the inputs (X24 2.3 step 4) |
| bands | built with cluster multipliers at $J\ge40$; skipped with `NO_T_REFERENCE_BANDS` below 40 |
| bootstrap label below 40 | `bootstrap_is_diagnostic` already returns true below 40. Above 40 the new unlicensed kind makes it a diagnostic too (2.6) |
| `cv_evaluation` per-fold variance (X24 2.0) | does not apply. `LTMLE` has no fold-evaluated report (`methods.py:503-506` refuses `fold_evaluation`, `repeats`, `targeting_scheme` and `split_plan` for a longitudinal design), and `_pooled_targeting` solves one score over all followers, so the curve is centred at the pooled estimate and `influence_variance` takes `ddof=1` over all $J$ cluster sums. Fold-level offsets left in $S_c$ are real between-fold variance. The docs state this in two sentences, and add: a future fold-targeted or fold-evaluated `LTMLE` (F21 or X22) must apply X24's centred rule |
| fold count at few clusters | `resolve_n_folds` caps `n_folds` at $J$ with a warning. At $J=4$ and the default 10 folds, the fit draws 4 folds of one cluster each. The stacked curve is unaffected by the fold count |
| `T_REFERENCE_NOTE`, Remark 3 caution | printed by the longitudinal summary as X24 wires it |

### 2.5 Refusals that remain, with exact messages

| request | raise | message (unchanged unless marked) |
| --- | --- | --- |
| `LTMLE(msm=..., n_folds>1)` | `ValueError` at construction | **changed (owner added, 2.8):** "msm= with n_folds > 1 is not supported. Cross-fitted longitudinal MSM coefficient inference needs a dedicated unsaturated projection property and repeated-sampling study before it can be reported; docs/roadmap.md X27 tracks this work. Pass n_folds=1 for the evidenced in-sample longitudinal MSM construction." |
| a cross-fitted continuous outcome with `q_bounds=None` | `LongitudinalError` from the renamed `_refuse_unbounded_cross_fitted_scale` | unchanged text |
| a grouped split whose training fold lacks a node level or a regimen follower | `LongitudinalError` before the first learner | **changed:** "The split reads no treatment, outcome or covariate, so trying fold counts or seeds until one fits would choose the partition by the values it must not read. ..." (2.1) |
| a requested row-within-cluster split | `ValueError` from `refuse_scheme` (`learners/crossfit.py:1457`) | unchanged ("splitting a cluster across folds is refused ...") |
| `id=` naming one cluster under cross-fitting | `UserWarning` "reducing n_folds from 5 to 1: only 1 clusters ...", then `ValueError("cluster-respecting cross-fitting needs at least 2 clusters")` from `resolve_n_folds` (`learners/crossfit.py:1129-1138`) | unchanged. A test pins the warning and the message, before any learner |
| `CTMLE` with `id=` | `CapabilityError` (F22) | unchanged |

A whole-cluster split that cannot carry a first-node level raises after the draw with the remedy
above. Collecting more clusters at the rare level is the remedy the message names. This plan adds no
pre-draw count of clusters per level, because the longitudinal path has no pre-draw row count
either. Parity with the point-treatment pre-draw check (`cv-tmle.md:296-297`) is noted as risk R6.

### 2.6 The bootstrap kind (X20 overlap)

X20 licenses the full-refit percentile interval per design kind from its registered study
(`LICENSED_BOOTSTRAP_DESIGNS`, empty until X20's run). Its kind function maps every clustered fit to
`"<outcome>/cluster"`, because a clustered fit could only be in sample. After X25 that would let a
cross-fitted clustered fit borrow the in-sample clustered cell's licence. The split in 2.1 prevents
that. A replicate of a cross-fitted clustered fit redraws a grouped partition over the resampled
codes, and `_BootstrapDesign.sample` gives each drawn occurrence a distinct code, so two copies of
one cluster can land in different folds. That matches the point-treatment bootstrap and X20's
contract row "duplicates and folds". The docs state it.

Decision: no bootstrap cell for the new kind in this PR. The analytic interval is the inference
this row ships. A cell would cost about 1,000 × 201 fits at 0.19 s, about 11 CPU-hours at the
study size, for an output that the package already publishes as a labelled diagnostic. Open
question Q2.

### 2.7 Docs claim, in one place

`longitudinal-tmle.md` gains a section "Clusters" (anchor `#clusters`). It states: the fold unit
and the variance unit are the cluster; the outer split and the inner learner folds are grouped; the
targeting is the pooled fluctuation over every follower; the curve is cluster-summed; X24's df,
status and band rules apply; the base result is Díaz et al. (2023), Theorem 3, with the cluster as
the iid unit (the 1.2 paragraph); the inherited conditions; the Remark 3 learner caution; the
evidence (Study A and Study B); and the limits (no competing-risk study, no informative-size
longitudinal cell, no bootstrap licence, `lmtp` pairs at equal sizes only, the unmeasured
cross-fitted range $J=4$ to 9). The verdict page row (f) links this section as its owning page.

One sentence states the scope rule: the cluster handling (the split, the inner groups, the
cluster-summed curve and the status) is target-agnostic, so X12, X19, F1 and X27 inherit it when
they ship. Two side effects are stated in this section and in the PR body: a plain `fit(id=)` with
fewer than 10 clusters now emits `resolve_n_folds`'s `UserWarning`, and at few clusters the
after-draw support refusals are likelier than in sample (probe: half the fits at $J=4$). The
remedy text already names the in-sample fit.

### 2.8 The unowned `msm=` refusal: new roadmap row X27 (orchestrator decision)

X25 does not implement cross-fitted longitudinal MSM targeting. `msm=` with `n_folds > 1` is
refused for every `LTMLE` fit at construction (`estimator.py:2008-2014`), clustered or not, and no
roadmap row owns it (`scope-and-refusals.md:58` has no link; the X18 verdict table has no row).
X25's roadmap edit adds the owner. The ID is X27: unused in `git log -S` on `docs/` and `src/`; the
F20 plan's Q1 considered and rejected an X27 for DR-TMLE PAR/PAF, so the implementer re-checks
the F20 merge for any X27 before writing it. TRACKER row 4f2 already reserves it.

Grid row, placed right after the X25 row's position (X25 itself leaves the roadmap in this PR, so
X27 takes its priority slot and the later rows keep their order):

| priority | row | basis | needs | details |
| --- | --- | --- | --- | --- |
| (X25's slot) | Cross-fitted longitudinal MSM targeting | published support; fixed-dimension stack | none | [X27](#x27-cross-fitted-longitudinal-msm-targeting) |

Section `### X27. Cross-fitted longitudinal MSM targeting`:

| item | contract |
| --- | --- |
| refusal today | `LTMLE(msm=..., n_folds>1)` raises `ValueError` at construction for every fit |
| base result | Díaz, Williams, Hoffman and Schenck (2023), Section 5.2, journal page 852, and Theorem 3, page 853, for each regimen-horizon cell under one random partition; the shipped in-sample longitudinal MSM projection ([MSM projections](technical-reference/msm-projections.md)) |
| steps | a fixed-dimension stack of the cross-fitted cell estimates over the regimen × horizon (× cause) cells, then the projection, which is a smooth map of the stacked cells, so the delta method gives the coefficient curve. Pooled targeting per node, as the shipped cross-fitted cells use. The point-treatment cross-fitted MSM already ships (`msm-projections.md:142`) |
| objection search | the refusal text names an evidence gap ("needs a dedicated unsaturated projection property and repeated-sampling study"), not a theory gap. No source read records a defect |
| inherited conditions | Theorem 3 rates and bounded ratios in every cell; a fixed number of cells; full rank of the realized design; with `id=`, the cluster rules of [clusters](technical-reference/longitudinal-tmle.md#clusters) |

Acceptance: the pooled cross-fitted projection for `msm=` above one fold, with an exact-law
witness that it equals the stacked delta-method curve; a mutation control that fluctuates per fold
(the engine's fold path) and fails the pooled identity; a registered study of an unsaturated
working model under cross-fitting, with the in-sample longitudinal MSM study's law. No pinned
comparator cross-fits a longitudinal MSM, so the study is unpaired.

Code in X25 (message only): the refusal message gains the owner, so it reads "msm= with
n_folds > 1 is not supported. Cross-fitted longitudinal MSM coefficient inference needs a
dedicated unsaturated projection property and repeated-sampling study before it can be
reported; docs/roadmap.md X27 tracks this work. Pass n_folds=1 for the evidenced in-sample
longitudinal MSM construction." Pin it in `TestTheWorkingModelStaysRefused` and update
`longitudinal-tmle.md` (the `msm=` paragraph near line 290), `msm-projections.md:112, 140, 142`,
and `scope-and-refusals.md:58` to link X27.

---

## 3. Evidence

### 3.1 Fast-tier tests (new file `tests/unit/test_clustered_cross_fitted_ltmle.py`)

All fits use cheap learners (`LinearRegression`, `LogisticRegression(max_iter=1000)`, or the
study's `QuasiBinomialGLM` and `KnownLongitudinalMechanism`), `simultaneous=False` unless a band is
the subject, and fixed seeds. Mark the module `xdist_group("clustered_crossfit_ltmle")`.

| class | claim | nonzero witness | mutation control (must fail) |
| --- | --- | --- | --- |
| `TestTheFoldsKeepEveryClusterWhole` | on the law module's draw at $J=40$, $m=10$, `n_folds=5`, `random_state=7`: `result.folds.origin.scheme == "grouped"`; every cluster has one fold label; `result.folds.assignment` equals `random_partition(n, 5, cluster=data.cluster, seed=7).assignment`; at $J=4$ with `n_folds=10` the fit warns and draws 4 folds | | patch `estimator.random_partition` to drop `cluster=`: the fit raises `DataError` from the new call-site `check_integrity` in `fit` ("have rows in more than one fold"). A second mutation patches `LTMLE._folds` to a row-level draw and meets the same refusal, before any learner (a counting learner records 0 fits) |
| `TestTheInnerFoldsAreGrouped` | at the learner boundary: a stub learner whose `fit` names `groups` (or a `SuperLearner`), used for the treatment, censoring, outcome and pseudo-outcome slots, records at every `fit` call that `groups` equals `data.cluster[rows]` for exactly the rows it received. This covers the mechanism path (`cross_fit_companion`, `sequential.py:717, 770`) and the outer recursion (`_fit_regimen_crossfit` → `_fit_node_regression` with `fit_rows=outer_train` → `cross_fit_predictions(groups=)` → `fit_on_rows`, which subsets the codes, `_nuisance.py:893-921`; `fit_learner` routes them only to a `fit` that names `groups`, `_fitting.py:122-171`). The `QuasiBinomialGLM` study subject never exercises this path | | patch `fit_on_rows` to drop `groups`: the recorded `groups` is `None` and the test fails. Patch a call site to `groups=None`: the same |
| `TestAHeldOutClusterIsUnseen` (leakage witness) | a test learner `SiteMean` (it implements `predict_proba` with `classes_` for the binary final node and `predict` for the pseudo-outcome nodes; `site` is passed in `baseline=`) predicts the training mean of the rows that share the row's `site` value, and the training mean when the site is unseen. `site` is a baseline column equal to the cluster code. Flip the outcome of row $j$, a follower in row $i$'s cluster. Under the grouped split, the stitched out-of-fold initial prediction at the final node is bit-identical for row $i$ before and after the flip, and equals the unseen-site fallback | row $j$'s flip moves the prediction of rows in **other** folds (it is in their training set), so the learner does read outcomes | bypass both the post-condition and the grouping (patch `_folds` to a row-level `random_partition` and `check_integrity` to a no-op), choosing $i, j$ in different row-level folds: row $i$'s prediction moves. The test proves this mutation one at a time with a hash-verified backup |
| `TestTheCurveIsClusterSummed` | on the law module's unequal-size draw ($J=60$, sizes Uniform{2..18}, $\delta=0.95$, seed 20261101), for every reported estimate: `std_error**2 == J * var(S_c, ddof=1) / n**2` from `result.influence_curves()` and `result.data.cluster`, to `rel=1e-12` | the cluster variance exceeds the row variance $\mathrm{var}(D)/n$ by more than 30% on `ate_regimen[always vs never]` at this seed (the implementer measures the ratio once and pins it with margin below the measured value; the probes give 1.5 to 1.9 in variance) | patch `cluster_module.cluster_sums` to return the rows (no aggregation): equality fails. Patch it to cluster means: equality fails (unequal sizes) |
| `TestTheSizeTermIsCarried` | X24's `-N_c\hat\psi` witness on a cross-fitted longitudinal fit: at unequal sizes, the hand variance from $A_c-N_c\hat\psi$ equals `std_error**2`, and differs by more than 10% from $J\,\mathrm{var}(A_c)/n^2$ | the share of $N_c\hat\psi$ in $\mathrm{var}(S_c)$ is above 5% | the target builder patched to drop $-\hat\psi$ from the level curve fails the equality |
| `TestPooledTargetingSolvesTheClusteredScore` | `result.validate()["score_equations"].status is PASSED`, and $|\bar D| < 10^{-8}$ for every level on the cross-fitted clustered fit | | |
| `TestEveryTargetKind` (parametrized) | end of study (static, dynamic, categorical with three levels from `multivalue_panel`), survival over two horizons, competing risks with `incidence_total()`, weights with one zero-mass cluster, and X20's `ratio` and `rmst` (survival). Each at $J=40$ and $J=12$, `n_folds=5`: the clustered equality above for **every name the result reports** (iterate `result.estimates` and the derived builders' outputs, never a fixed list, so a future target is checked automatically); `reference_df` is `None` at 40 and 10 at 12, exactly; at 40 with `simultaneous=True` the band exists and was drawn with the cluster (spy on `simultaneous_bands(cluster=)`); at 12 the band is `None` and the summary prints `NO_T_REFERENCE_BANDS`; at $J=3$ (`n_folds=3`, training folds of 2 clusters; the implementer picks a seed that fits and notes it in the test) the status is `few_cluster_plugin` and `ci` raises | the weighted case counts 39 positive-mass clusters at $J=40$ and gets df 37. First confirm that `LongitudinalData` accepts a zero-weight cluster under cross-fitting; if a training fold then holds no positive mass at some node, choose the zero-mass cluster and seed so it does not, and record why | a df patched to $J-1$, or a status function patched to read the label count, fails the exact values |
| `TestTheWorkingModelStaysRefused` | `LTMLE(..., msm=DOSE, n_folds=5)` raises the 2.5 `ValueError` at construction; the message names X27 and no cluster | | |
| `TestTheTruncationReplayKeepsTheClusters` | `truncation_curve([fit bound, 0.3])` on a cross-fitted clustered fit: the row at the fit bound has zero delta, `replay.folds` equals the fit's grouped folds, and the replayed `std_error` is clustered (equality above) | | |
| `TestTheClusteredCrossFitBootstrapIsADiagnostic` | `bootstrap_design_kind` returns `"end_of_study/cluster_cross_fit"` for a cross-fitted clustered fit and the in-sample kind for an in-sample clustered fit. With `n_bootstrap=4` at $J=40$ the summary prints "percentile range" and `to_dict` publishes `bootstrap_range_*`. A spy shows each replicate's `random_partition` received a cluster vector with distinct codes per drawn occurrence | | the kind function patched back to one `"cluster"` kind, with `"end_of_study/cluster"` added to the licensed set in the test: the cross-fitted fit then prints "percentile CI", and the test fails |
| `TestTheStudyWorkflowCrossFits` | `CausalStudy` with `LongitudinalTreatment(..., cluster="team")` and `TMLEMethod(cross_fitting=CrossFitting(n_folds=5))` returns grouped folds and the same estimates as the engine fit with the same seed | | |
| `TestOneClusterCannotBeSplit` | `id=` with one distinct label and `n_folds=5` warns "reducing n_folds from 5 to 1" and raises `ValueError` "cluster-respecting cross-fitting needs at least 2 clusters" before any learner | | |

Tests to rewrite (grep after the merges, checklist step 2):

| test | change |
| --- | --- |
| `tests/unit/test_fold_policy_rules.py:870-907` (`TestTheLongitudinalRefusals`) | docstring "The two cross-fitted longitudinal designs" becomes one. `test_clusters_are_refused_under_cross_fitting` becomes `test_clusters_cross_fit_with_whole_cluster_folds` (asserts the grouped scheme). Keep the in-sample control |
| `tests/unit/test_regimen_rule_declarations.py:438-443` (`LATER_REFUSALS["clustered cross-fit"]`) | replace with `"unbounded cross-fitted scale"`: a continuous outcome, `n_folds=2`, `q_bounds=None`, `LongitudinalError`, "needs a declared q_bounds". Check what the fourth tuple element counts and set it from the new path |
| `tests/unit/test_longitudinal_cluster_status.py` | module docstring (X18 wrote "until X25 ships"). Parametrize the witness and control fits over in sample and `n_folds=5` for every kind but `msm` |
| `tests/e2e/test_ltmle.py:650-653, 1652-1654` | the comments say cross-fitting has no clustered result. Rewrite: the subject is the variance, so the fits stay in sample |
| `tests/unit/test_longitudinal_data.py:366, 434`, `tests/e2e/test_ltmle.py:1774` | the 2.1 message text |
| X24's `TestEveryEstimateCarriesItsReference` | add the cross-fitted LTMLE kinds to its sweep, or point it at `TestEveryTargetKind`; one owner, no duplicate |

### 3.2 Mutation proofs

Write a hash-verified backup of `src/` before the first proof, run one mutation process at a time in
this worktree (memory: never parallelize mutation probes), and record each proof's failing test in
the PR body. The proofs: grouping dropped (`random_partition` without `cluster=`), post-condition
and grouping dropped (leakage witness), `groups=None` in the inner folds, row aggregation, mean
aggregation, $-\hat\psi$ dropped, df $J-1$, label count in place of positive mass, one bootstrap
kind. The row-level-variance mutation is also a registered control (3.4).

### 3.3 The study law (`tests/studies/clustered_longitudinal_laws.py`, new)

`make_longitudinal(n, seed, censoring=True)` without `cluster_size`, then a marginal-preserving
cluster component on the final outcome:

$$Y_i \sim \mathrm{Bernoulli}\{p_i + \delta\, u_{c(i), A_{1i}}\min(p_i, 1-p_i)\},\qquad
u_{c,a} \overset{iid}{\sim} \mathrm{Uniform}\{-1, +1\},$$

with $p_i$ = `_outcome_probability(W1, W2, L2, A1, A2)` at the row's own history, two independent
latents per cluster keyed by $A_1$ (so a regimen contrast carries the clustering, the reason
`_shared_within_clusters` gives), and $\delta = 0.95$. The row's other columns are byte-identical to
`make_longitudinal`'s at the same seed. Sizes, latents and outcome uniforms come from three
separate child streams of the replication seed, `[seed, 7, 0]`, `[seed, 7, 1]` and `[seed, 7, 2]`,
so an `equal` and an `unequal40` cell at one seed do not share latents by stream position. The
replication seed itself comes from `stream_seed` labels per cell. The redraw applies to observed
outcomes only.

**Two declared latents** (review finding 1). Study A uses the Rademacher latent above. Study B uses
$u_{c,a} = s_{c,a}\,v_{c,a}$ with $s$ Rademacher and $v \sim \mathrm{Uniform}[0.5, 1]$, independent per
cluster and per $A_1$ arm, $\delta = 0.95$. Both have $E[u]=0$, so the truth argument below holds for
both. The reason for two: with Rademacher latents every training cluster of a few-cluster fit can
share one sign, the followers then carry one outcome value, and the fit fails (about
$K\,2^{-(\text{training clusters})}$, 1 to 2% at $J=10$). The harness forbids failed replications
(`tests/studies/evidence/properties.py:505-510`, reporting included). With $v$ continuous, a
degenerate fold needs every training cluster near $v=1$. $E[u^2]=0.583$ weakens the clustering,
which Study B's control can afford (iid ratio about 0.65 expected) and Study A's survival control
cannot (finding 3), so Study A keeps Rademacher. The law module docstring states this.

Truth: $E_u[p+\delta u\min(p,1-p)] = p$ exactly, and $u$ enters no node but $Y$, so no earlier node
carries information about $u$, the conditional law of $Y$ given the history is the
`make_longitudinal` law, and the regimen truths are `make_longitudinal`'s quadrature truths. The
latent enters no treatment or censoring node, so `KnownLongitudinalMechanism` stays exact and there
is no confounding.

Survival: `make_longitudinal_survival` draws the hazards. The same component goes on the
**last** event node only. The redraw rule, exactly: redraw $Y_2$ only where $Y_1 = 0$ and $C_2 = 1$,
from $h_2 + \delta u\min(h_2, 1-h_2)$ at the row's history; keep the carried-forward 1 where
$Y_1 = 1$; keep NaN elsewhere. Exactness: $F(2) = E[h_1 + (1-h_1)h_2]$ is linear in $h_2$, and $L_2$
does not read $Y_1$ (`survival_truth` docstring), so $E_u$ returns `survival_truth` exactly. A latent
on $Y_1$ would make survival to node 2 informative about $u$, so none is placed there. The
implementer reads the survival generator's private hazard function the way the end-of-study law
reads `_outcome_probability`, and confirms the node order.

Sizes: `equal(m)` gives $J$ clusters of $m$ rows; `unequal40` draws $N_c \sim$ Uniform$\{10,\dots,70\}$
(mean 40, finite support, X24's Assumption 1(b)), non-informative. The size is redrawn per
replication, so the row count varies; the rows publish their realized `n` (X24 R4).

Law tests (`tests/unit/test_clustered_longitudinal_laws.py`, fast tier):

- the identity $E_u[\cdot]=p$ on arrays, exactly, for $p$ at 0, 1 and interior values;
- every column but `Y` and `id` equals `make_longitudinal`'s at the same seed;
- the truth dictionary is `make_longitudinal`'s, by identity, and the survival truths are
  `make_longitudinal_survival`'s, by identity;
- the survival redraw touches only rows with $Y_1 = 0$, $C_2 = 1$; $Y_2 = 1$ is kept where $Y_1 = 1$;
- the Study B latent has mean zero and support in $[-1, -0.5] \cup [0.5, 1]$;
- the three child streams are distinct (changing the sizes draw does not move the latents);
- a nonzero within-cluster witness: the intracluster correlation of $Y-p$ among observed rows of one
  $A_1$ arm exceeds 0.15 at a fixed seed (the implementer measures it once and pins below it);
- censored rows keep `NaN` in `Y`.

Measured on this law (single-process probes, `canonical-ltmle-crossfit` subject with `id=`,
`n_folds=5`, `random_state=0`; "SE/SD" is the mean reported SE over the empirical SD):

| law, sizes | $J$ | $n$ | status on main | fits kept | estimand | bias / SD | cluster SE / SD | iid SE / SD | coverage, cluster SE, normal | coverage, cluster SE, $t_{J-2}$ | coverage, iid SE |
| --- | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `equal(10)`, $\delta=0.80$ | 200 | 2,000 | `influence_curve` | 400/400 | contrast | +0.056 | 1.031 | 0.878 | 0.940 | 0.943 | 0.907 |
| `equal(10)`, $\delta=0.95$ | 200 | 2,000 | `influence_curve` | 400/400 | contrast | +0.059 | 0.988 | 0.797 | 0.927 | 0.927 | 0.885 |
| `equal(10)`, $\delta=0.95$, in sample | 200 | 2,000 | `influence_curve` | 400/400 | contrast | +0.061 | 0.979 | 0.788 | 0.920 | 0.922 | 0.887 |
| **`equal(40)`**, $\delta=0.95$ | 100 | 4,000 | `influence_curve` | 400/400 | `ey_regimen[always]` | +0.081 | 0.988 | 0.569 | 0.943 | 0.945 | 0.738 |
| **`equal(40)`**, $\delta=0.95$ | 100 | 4,000 | `influence_curve` | 400/400 | contrast | +0.083 | 1.008 | 0.549 | 0.935 | 0.940 | 0.710 |
| **`unequal40`**, $\delta=0.95$ | 100 | about 4,000 | `unequal_cluster_plugin` (plug-in SE read) | 400/400 | contrast | +0.101 | 1.027 | 0.521 | 0.945 | 0.948 | 0.662 |
| `equal(40)` | 20 | 800 | `few_cluster_plugin` (plug-in SE read) | 600/600 | contrast | +0.022 | 0.998 | 0.555 | 0.938 | 0.947 | 0.715 |
| `unequal40` | 10 | about 400 | `unequal_cluster_plugin` | 588/600 | contrast | -0.055 | 0.925 | 0.511 | 0.881 | 0.920 | 0.687 |
| `equal(10)` | 10 | 100 | `few_cluster_plugin` | 175/600 | contrast | -0.366 | 1.062 | 0.864 | 0.914 | 0.926 | 0.886 |
| `equal(40)` | 4 | 160 | `few_cluster_plugin` | 95/200 | contrast | -0.561 | 1.259 | 0.797 | 0.947 | 0.989 | 0.779 |
| survival, `equal(40)` (review probe `_x25_review_survival_probe.log`) | 100 | 4,000 | `influence_curve` | 600/600 | risk contrast at $t=2$ | +0.028 | 0.990 | 0.658 | 0.943 | n/a | 0.813 |

The shipped generator for comparison (`make_longitudinal(cluster_size=m)`, $J=2000/m$): contrast iid SE / SD 0.978 at $m=10$ and 0.842 at $m=25$; with row-level folds (the mutation) at $m=25$ the numbers do not move (0.843, coverage 0.893 against 0.907), because the GLM learners cannot memorize a cluster. So **row-level folds are not a statistical control with parametric learners**; the fold-unit mutation lives in the fast tier (3.1, the leakage witness), where a cluster-memorizing learner makes it visible.

Failures (`_x25_probe_failures.log`): at $n \le 200$ a fit fails on quasibinomial IRLS separation or on a training fold where every regimen follower has one outcome value (`LongitudinalError` "... has the same outcome ..."). The survivors are biased by selection (-0.37 to -0.56 SD). At $J=4$, $m=40$ half the fits fail. At $J=10$, $m=40$ 2% fail. At $J \ge 20$ none fail.

Reading: at $m=40$ the iid control sits at 0.51 to 0.59, far under the 0.80 ceiling, and the cluster SE at 0.93 to 1.03. Below 40 clusters the $t_{J-2}$ reference restores the coverage the normal reference loses at $J=10$ (0.920 against 0.881). Unequal sizes need no status (X24): the cluster SE reads 1.03 at $J=100$.

### 3.4 Study A: `clustered-cross-fitted-ltmle` (gated)

| item | declaration |
| --- | --- |
| record | name "clustered cross-fitted end-of-study longitudinal TMLE", slug `clustered-cross-fitted-ltmle`, artifacts `tests/canonical/lmtp_clustered_ltmle/`, document `docs/technical-reference/method-evidence/clustered-cross-fitted-longitudinal-tmle.md`, `implementation="cleverly-clustered-cross-fitted-ltmle"`, `reference="lmtp"`, `publication_policy="gated"`, `Margins()` |
| subject | the `canonical-ltmle-crossfit` subject (`fit_cleverly`, `canonical_ltmle_crossfit.py:194-224`) with `id="id"`: `QuasiBinomialGLM` outcome and pseudo learners, `KnownLongitudinalMechanism` for treatment and censoring, `n_folds=5`, `learner_folds=2`, `G_BOUNDS`, `simultaneous=False`, `max_iter=100`, `tol=1e-10`, `random_state=0`. Regimens `never`, `always`, the dynamic rule; reference `never`. Five estimands: three means and two contrasts. The grouped partition is fixed at the cluster labels and seed 0, as in `clustered-tmle` (coverage is conditional on the split law) |
| primary scenario | `clustered_end_of_study`: the 3.3 law, `equal(40)`, $J=100$, $n=4{,}000$, 1,600 replications (the `canonical-ltmle-crossfit` count) |
| reference | `lmtp` 1.5.4 at `f04a2b4` with `ife` 0.2.3, through `lmtp_tmle_with_folds` (`tests/canonical/lmtp_crossfit_adapter.R`) with `id="id"`, the realized grouped `fold` column, the exact per-node density ratios of `tests/canonical/lmtp_ltmle/run_study.R` (`exact_ratios`), `SL.glm`, `.trim = 1`. The standard error is `ife`'s clustered SE; contrasts subtract the two `ife` objects, as `tests/canonical/lmtp_clustered_tmle/run_study.R` does. At equal sizes `ife`'s cluster-mean rule equals the cluster-sum rule algebraically (`references.md:1376-1381`), which is why the paired scenario has equal sizes. The adapter already refuses a split cluster (`smoke_clustered.R`). Inside `lmtp` the outcome library is `SL.glm` alone, so its inner Super Learner split does not change the fit |
| R runner | new `tests/canonical/lmtp_clustered_ltmle/run_study.R` (the `lmtp_ltmle` runner plus `id`), reusing the `lmtp_crossfit` Dockerfile and adapter. The R-runner hash is gated: declare it in the record's `modules` |
| construction labels | `POOLED_LONGITUDINAL_CROSS_FIT` against `TRAINING_FOLD_FLUCTUATION`, as `canonical-ltmle-crossfit` declares (`method-benchmarking.md:58`: `lmtp` fluctuates on training rows, `cleverly` pools) |
| property `clustered_inference` (existing family, `clustered_inference_verdicts`) | four pairs on three fit sets (the primary and dynamic pairs share fits), each from one fit per replication with both variances from the same curve, **R = 6,000 each** (finding 2: `_clustered_positive_rule`, `property_verdicts.py:1229-1240`, needs the exact 99% coverage interval inside (0.92, 0.98) and the SE-ratio interval inside (0.93, 1.07); at the probed coverage 0.935 the pass probability is 0.59 at R = 2,400, 0.86 at 4,000 and 0.97 at 6,000). (`cluster_robust`, `iid_control`) on `ate_regimen[always vs never]`, primary law. (`cluster_robust_dynamic`, `iid_control_dynamic`) on the dynamic contrast, same fits (a second pair on shared draws: the implementer confirms the verdict function accepts two pairs on one draw set, otherwise give it its own stream). (`cluster_robust_unequal`, `iid_control_unequal`) on the contrast, `unequal40`, $J=100$. (`cluster_robust_survival`, `iid_control_survival`) on the survival risk contrast at $t=2$, survival law, `equal(40)`, $J=100$, the `canonical-ltmle-survival-crossfit` subject with `id=` |
| property `simultaneous_coverage` (RM36 harness `tests/studies/evidence/simultaneous.py`: `joint_cells`, `JointLaw`, `joint_property_cells`, `joint_coverage_rows`; template `default_band_properties.py`'s `clustered` shape) | (`cluster_robust__simultaneous_band`, `cluster_robust__pointwise_joint_control`) over the five estimands, the primary law, `simultaneous=True` with the engine default draws and cluster multipliers. R from RM36's rule: 2,400, raised to 4,000 or 9,600 if the design power of the control is below 0.99; fixed in the declaration commit |
| design power (declaration commit) | the design test commits a positive-arm table beside RM36's control rule: for each positive arm, the Clopper-Pearson probability that the coverage gate passes at true coverage 0.935, 0.940 and 0.945, and the SE-ratio band half-width at R = 6,000 (the unequal arm's probed 1.027 needs the band to clear about 0.97 to 1.03 at R = 2,400). R is fixed there, before any run. This is sizing, not buying a pass after a result |
| smoke checks (before declaration) | (1) on one replicate, `ife`'s SE equals the hand cluster-sum formula applied to `lmtp`'s own row EIF, to 1e-10 (an exact identity witness, equal sizes); (2) the longitudinal adapter path with `id`, censoring, exact ratios and the realized grouped fold column runs (today `smoke_clustered.R` covers point treatment only); (3) R fit times, which replace the 2 to 4 s guess in the budget |
| seeds | `stream_seed(STUDY, "property_sample", <family>, <cell label>, r)`; labels disjoint across pairs; `declared_cells()` exposes every cell for the collision and truth-binding gates |
| margins | `Margins()` defaults, `CLUSTER_ROBUST_CONTROL_SE_CEILING = 0.80`, `CLUSTERED_COVERAGE_GAIN = 0.03` |
| budget | measured 0.115 to 0.19 s per fit at $n=4{,}000$ (probes, one thread). Python: 1,600 + 3 × 6,000 + the band cell (2,400 to 9,600), about 22,000 to 29,000 fits, about 1 to 1.5 CPU-hours. R `lmtp`: 1,600 × 3 regimens, an estimated 2 to 4 s per regimen fit at $n=4{,}000$, about 3 to 5 CPU-hours (time it in the smoke run; the R phase runs after the Python phase). Total under 2 hours wall on 16 cores |

Red-cell policy for Study A, declared now: the study is gated. If the first full run is red, stop and
look for a defect. A defect found is fixed, and the study is regenerated once with the revision
declared in `tests/canonical/provenance-revisions.md`. If none is found, re-declare the study
`reporting` **before** any re-run, with owner **F28** under the extended owner text below. Never
move a margin, a budget, the law, $\delta$, the sizes or the learners after a result is seen.

### 3.5 Study B: `few-cluster-cross-fitted-ltmle` (reporting, declared before the run)

| item | declaration |
| --- | --- |
| record | slug `few-cluster-cross-fitted-ltmle`, artifacts `tests/canonical/few_cluster_crossfit_ltmle/`, document `docs/technical-reference/method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md`, no reference (empty equivalence), `publication_policy="reporting"` |
| primary scenario | `few_equal_j20`: the 3.3 law with the Study B latent, `equal(40)`, $J=20$, 1,000 replications, the Study A subject (normal-gated truth rows read the $t_{18}$ interval) |
| property `few_cluster_reference` (X24's family and verdict function) | one fit per replication, three arms. `t_reference` (positive): the 99% exact coverage lower bound is at least 0.90, and the bias lies within 0.25 empirical SD. `iid_t_control` (control): the same estimate with the row SE and the same $t$ quantile has an SE-ratio upper bound below 0.80. `normal_reference` (reported): the cluster SE with the normal quantile. Each cell also reports its SE ratio and its over-coverage against 0.99 |
| cells | $J \in \{10, 20, 30\}$ × sizes $\in$ {`equal(40)`, `unequal40`} = 6 cells, target `ate_regimen[always vs never]`, `n_folds=5` (2 clusters per fold at $J=10$). **$J=4$ is not a cell.** The binding reason: the harness forbids failed replications (`properties.py:505-510`), and at $J=4$ the failures are structural (half the probe fits). Where it was observed the survivors over-cover ($t_2$: 0.989), so the shipped $t_2$ interval was not anti-conservative there. The page states the unmeasured cross-fitted range $J=4$ to 9 as an F28 limit and names the in-sample fit, which X24's Study B measures at $J=4$, as the measured path. The floor stays 4 |
| replications | 4,000 per cell (MC SD of coverage 0.0034 at 0.95) |
| critical values | `control_row(critical=t.ppf(0.975, J-2))`; `norm.ppf` for `normal_reference` |
| failures | **zero-failure design** (finding 1). The harness refuses a study that lost replications (`properties.py:505-510`; `method-benchmarking.md:206-208`). X20's 1% rule counts bootstrap draws inside one replication and does not apply. Before the declaration commit, run a failure-only probe: 2,000 draws per Study B cell with the Study B latent, counting exceptions and recording no estimates; record the control's design power as RM36's rule does. **A cell with any failure in that probe is dropped**, and its gap becomes an F28 limit on the page. No other remedy (no law, learner, size or δ change) is allowed, decided now |
| budget | 24,000 fits at about 0.05 to 0.1 s (0.10 s per fit at $n=800$ measured), about 0.7 CPU-hours, plus the failure-only probe (12,000 fits, about 0.3 CPU-hours) |
| reporting policy | cells may read red. Every red verdict is published and owned by **F28**. No margin, budget, law or learner changes after any result |

### 3.6 Owner text and comparator parity

F28 (X24) owner text gains the two new studies. Declared now, used only if a red row exists:
`F28` | "finite-sample limits of clustered intervals: the listed few-cluster, unequal-size or
fold-evaluated cells of `clustered-few-cluster-tmle`, `clustered-unequal-cvtmle`,
`clustered-cross-fitted-ltmle` and `few-cluster-cross-fitted-ltmle`" | X24's acceptance text,
unchanged.

| comparator | clustered cross-fitted longitudinal support | used here |
| --- | --- | --- |
| R `lmtp` 1.5.4 with `ife` 0.2.3 | `id=` with grouped folds (`origami` cluster folds in its own setup; our adapter supplies the exact grouped assignment), clustered SE from cluster **means**; per-fold fluctuation | Study A primary, equal sizes |
| R `ltmle` 1.3-0 | `id=` with `HouseholdIC` cluster sums, in sample only, no cross-fitting | not here. X24 Study B pairs it in sample |
| R `tmle3` | point treatment only | no |

### 3.7 Run order and cost

1. Smoke both studies at 20 replications per cell, disposable.
2. Run Study A, then Study B, once and last, after every source change is final and the fast suite
   passes, on all cores with nothing else running (tracker rule: one heavy run across worktrees).
   Write artifacts as LF and verify the manifest hashes (autocrlf trap).
3. No existing registered study moves, by construction: every `LTMLE` fit with `id=` and
   `n_folds > 1` raised at `estimator.py:2553` before any learner, so no committed artifact,
   notebook output or doc number comes from such a fit. No longitudinal study subject passes `id=`;
   the only `cluster=` reference is the stratified `_folds` subclass of
   `ltmle_crossfit_properties.py`, which has no cluster. The X24 and X20 clustered `LTMLE` cells and
   the notebooks fit in sample. The new call-site `check_integrity` is a no-op without clusters. The
   grep at checklist step 2 confirms this after the merges.

---

## 4. Ordered checklist

1. [ ] Wait for X24 to merge. `git fetch && git merge origin/main` into `agent/beta-x25` (memory:
   merge main first). Check `cleverly.__file__` is under this worktree in every shell.
2. [ ] Re-grep after the merges and update this plan's tables where the merged code differs:
   - `_refuse_cross_fitted_design`, "no clustered result", "in sample only", `X25`, `#x25-`;
   - X24 names: `cluster_inference_status`, `cluster_reference_df`, `reference_df`,
     `MINIMUM_INTERVAL_CLUSTERS`, `NO_T_REFERENCE_BANDS`, `bootstrap_is_diagnostic`, `F28`, the
     `few_cluster_reference` family and its verdict function;
   - X20 names: `bootstrap_design_kind`, `LICENSED_BOOTSTRAP_DESIGNS` (and its run's contents);
   - RM36 names: the `simultaneous_coverage` harness module and `declared_cells` pattern;
   - `tests/studies/` for clustered longitudinal subjects (3.7 item 3).
3. [ ] Write the hash-verified `src/` backup. Code (2.1): delete the cluster branch and rename the
   refusal; the call-site `check_integrity` in `fit`; the docstrings; `_CROSS_FIT_NODE_REMEDY`;
   `bootstrap_design_kind`; the X27 owner in the `msm=` message (2.8).
4. [ ] Tests (3.1): the new module, the rewrites, the law tests. Prove each mutation of 3.2 one at a
   time. Run the fast suite, ruff (format and check over the whole tree) and mypy.
5. [ ] Commit: "Cross-fit clustered longitudinal TMLE with whole-cluster folds".
6. [ ] Law module (3.3) and its tests. Record the measured ICC and variance ratios in the module
   docstring.
7. [ ] Study A modules: `tests/studies/clustered_crossfit_ltmle.py` (record, draw, fit, rows),
   `tests/studies/clustered_crossfit_ltmle_properties.py` (pairs, band cell, `declared_cells`),
   the R runner and `regenerate.py`, `descriptions.py` keys, `registered()` entry. Study B modules
   likewise. Bump any cache generation that pickles results (memory: cache-generation trap).
8. [ ] Run the Study B failure-only probe (3.5) and the Study A smoke checks (3.4: the `ife`
   identity, the longitudinal adapter path, R timings). Drop any Study B cell with a failure.
   Design test `tests/unit/test_clustered_crossfit_ltmle_design.py`: every number in 3.4 and
   3.5, the seeds and child streams, the margins, the RM36 control power, the positive-arm power
   table (R = 6,000), the dropped cells, the zero-failure rule. Commit it as the
   declaration commit **before** any full run, with the red-cell policies of 3.4 and 3.5 in its
   message.
9. [ ] Smoke both studies (20 replications per cell). Confirm the failure shares are in line with
   3.3. Nothing in the declaration changes after the smoke run.
10. [ ] Run `ruff format`, `ruff check`, mypy and the fast suite. Nothing else may run beside the
    regeneration.
11. [ ] Run Study A, then Study B, once. Commit the artifacts as LF and verify the hashes. Run
    `python -m tests.studies.evidence.document` and `python -m tests.studies.evidence.red_cells`.
    Apply 3.4 or 3.5 if a cell is red (owner row only when a red row exists).
12. [ ] Docs:
    - `longitudinal-tmle.md`: new "Clusters" section (2.7); lines 127-128 (replay of a clustered
      fit); lines 284-288 ("Two designs are refused above one fold" becomes one); delete the
      refusal-table row "`id=` above one fold" (line 316); the evidence list and limits.
    - `cv-tmle.md`: the clusters row (line 269) and the refusal row (line 292, delete); the
      longitudinal refusal method name in the outcome-scale row (line 266); the message text at
      line 298; the grouped-folds sentence that X18 rewrote (line 343) becomes the shipped
      statement with the Theorem 3 step and a link to `longitudinal-tmle.md#clusters`.
    - `inference.md`: status table row (line 90, "`LTMLE` takes `id=` in sample only"); the
      clusters section names the cross-fitted longitudinal fit.
    - `scope-and-refusals.md:69`: delete the row "`LTMLE` with `id=` above one fold"; line 58 links X27.
    - `longitudinal-tmle.md` evidence table (near line 380): add the two study rows; change "the ten
      registered longitudinal TMLE rows" to the new count; the `msm=` paragraph links X27.
    - `msm-projections.md:112, 140, 142`: link X27.
    - X20's text, wherever it landed: the licensing-scope sentence (X20 worktree
      `longitudinal-tmle.md:264`, "fitted in sample, cross-fitted or clustered") names the new
      `cluster_cross_fit` kind; the contract row "A clustered cross-fitted fit stays refused at fit
      time" (`X20-plan.md:371`) is rewritten.
    - `_inference_status.py:208` ("cross-fitted clustered fit reports no confidence interval"):
      X24 owns it; confirm it is gone after the merge.
    - `user-guide/data-design.md:39-42`, `user-guide/methods-learners.md:158-163`,
      `architecture-invariants.md:194-197` (the refusal sentence becomes the invariant: every outer
      split of a clustered fit, point or longitudinal, is whole-cluster and checked).
    - `references.md:741, 810-811`: the "does not derive" and "None covers" sentences point to the
      verdict page and `longitudinal-tmle.md#clusters`.
    - `method-benchmarking.md:58`: the `lmtp` row adds clustered longitudinal effects.
    - `evidence.md`: an "Estimator variants over registered targets" row for the clustered
      cross-fitted fit (instruments: the 3.1 classes; mistakes none can see: competing-risk
      clustering beyond the exact identity, informative sizes).
    - `natural-extension-verdicts.md`: row (f) verdict "shipped", owning row
      `[longitudinal clusters](longitudinal-tmle.md#clusters)`; update the intro's "ships now"
      sentence.
    - Study pages A and B, `validation-grid.md` rows, the technical-reference `index.md` counts.
    - `docs/examples/longitudinal-tmle.ipynb`: the Step 6 markdown ("A longitudinal design with
      `cluster=` needs `CrossFitting(enabled=False)` ... A cross-fitted longitudinal fit needs a
      design without `cluster=`") and the trust section ("No registered study covers a clustered
      longitudinal fit"). Markdown only: the code keeps its in-sample fit, which the page's subject
      justifies. Say that a cross-fitted clustered fit is supported and link Study A. Confirm the
      docs build does not execute notebooks; if a code cell changes, re-execute per the nbconvert
      traps. `longitudinal-survival.ipynb:1582-1584` likewise if its sentence becomes false.
13. [ ] Roadmap:
    - delete the X25 grid row (priority 1.7 in X18's grid) and the X25 section;
    - every `#x25-cross-fitted-clustered-longitudinal-tmle` link (F22 section paragraph, verdict
      page, `cv-tmle.md`, any other) is rewritten to `technical-reference/longitudinal-tmle.md#clusters`
      or removed;
    - F22 keeps C-TMLE only: delete "X25 holds cross-fitted longitudinal TMLE with `id=`" and
      check the grid row's needs column. Catch X18's rewrite of the F22 table row that named
      `LTMLE._refuse_cross_fitted_design` (`roadmap.md:1345` at `6a55f038`);
    - add the X27 grid row in X25's priority slot and the X27 section (2.8);
    - the F28 owner text (3.6), only if a red row exists; the F28 section names the two new studies
      and the unmeasured cross-fitted J = 4 cell (3.5) in either case;
    - renumber the grid priorities if the file numbers them.
14. [ ] Run `python -m tests.prose`, judge every finding, `--update`, record `accepted:` reasons in
    `tests/prose-report.md`. Run `nox -s docs`, ruff, mypy and the fast suite again.
15. [ ] PR per `docs/development/pull-requests.md`: lead with the lifted refusal and the default
    behaviour change for clustered fits (2.1, 1.1), list both studies and their regeneration
    commands, the mutation proofs, and the bootstrap-kind split.

---

## 5. Risks and open questions (with proposed decisions)

- **R1. X24 lands names this plan guesses.** Checklist step 2 re-greps. The plan reuses X24's
  rules and adds none.
- **R2. The shipped generator is too weakly clustered** for a control (2.3). Decided: a study-side
  law (3.3). The generator and the notebooks that use it stay as they are.
- **R3. Comparator conventions.** `lmtp` fluctuates on training rows and `cleverly` pools; the
  registered margin covers that, as in `canonical-ltmle-crossfit`. `ife` aggregates cluster means,
  so the pairing is at equal sizes only.
- **R4. Few clusters and fold support** (replaced by review finding 1). Zero-failure design: the
  Study B latent, the failure-only probe before declaration, and any failing cell dropped to F28.
- **R5. The default changes** (accepted, review finding 6). `LTMLE(...).fit(id=...)` now cross-fits with 10 folds, where it
  refused before. That is intended (the package default is cross-fitted). Below 10 clusters the
  fold count caps at J with the existing warning. The PR body says it.
- **R6. No pre-draw cluster count per first-node level.** Point treatment counts independent units
  before the draw (`cv-tmle.md:296-297`); the longitudinal path counts nothing before the draw,
  with or without clusters. Proposed: leave it. The after-draw refusal names the correct remedy.
  If the reviewer wants parity, add one pre-draw check for the first node, counting clusters under
  `id=` and rows otherwise, with the point-treatment message shape.
- **R7. The data fingerprint omits the cluster labels** (`_provenance`). With grouped folds the
  fold fingerprint covers them. Out of scope; not a regression.
- **R8. Bootstrap duplicates across folds** (2.6). Stated, as X20 states it for point treatment.
- **Q1. One study or two?** Proposed: two. Study A gated at $J\ge40$ (the claim), Study B reporting
  below 40 (X24's precedent for few-cluster cells, which may read red under F28). The alternative,
  adding a cross-fitted LTMLE fit to X24's `clustered-few-cluster-tmle`, would regenerate that study
  and run a one-node law there.
- **Q2. A bootstrap licence for the new kind?** Proposed: no (2.6). It stays a labelled diagnostic.
  A later row may add the cell.
- **Q3. Informative cluster size for the longitudinal fit?** Proposed: not measured. X24 Study A
  measures the $\mu_I$ against $\mu_C$ algebra, which is the same row-mean ratio here. The page
  lists it as a limit.
- **Q4. Competing risks.** No study cell: `make_longitudinal_competing` has no cluster option, and a
  third law module is not worth it. The fast tier pins the exact clustered identity for every
  competing estimate and `incidence_total`. The page lists it as a limit.
- **Q5. Overlaps.** RM36 (band harness and `default-simultaneous-bands`; this row adds its own band
  cell and does not touch RM36's study), X20 (bootstrap kind, 2.6), X18 (the roadmap X25 section,
  the refusal text, the verdict page row, the test docstrings, all rewritten here), X24 (df,
  statuses, F28, `cv-tmle.md` and `inference.md#clusters` text), F20 (its stacked PAR/PAF clustered
  refusal names X24/X25; X25 does not reopen it: rewrite F20's pointer to X24 only if it names X25).
  X8, F4 and X23 touch no file this row edits beyond the shared docs pages.

---

## Review disposition

| finding | disposition | where |
| --- | --- | --- |
| 1 critical, Study B failure rule cannot run | adopted: 1% rule deleted; Study B latent $u=s\,v$, $v\sim U[0.5,1]$, δ = 0.95; failure-only probe of 2,000 draws per cell before the declaration; any failing cell dropped to F28; Study A keeps Rademacher; two latents declared in the law module | 3.3, 3.5, step 8, R4 |
| 2 major, positive arms underpowered | adopted: R = 6,000 per `clustered_inference` pair; positive-arm power table in the design test | 3.4, step 8 |
| 3 major, survival law unprobed | adopted: the review probe row added; exact $Y_2$ redraw rule; exactness argument; law tests | 3.3 |
| 4 major, post-condition placement and message | adopted: `check_integrity` at the `fit` call site; one-cluster warning and message corrected and pinned | 2.1, 2.5, 3.1 |
| 5 major, remaining refusals and the unowned `msm=` | adopted: target-agnostic sentence; `TestEveryTargetKind` iterates every reported name; orchestrator decision implemented as the X27 row and section plus the message owner, X25 does not implement the targeting | 2.7, 2.8, 2.5, 3.1, step 13 |
| 6 default behaviour change | adopted: construction proof replaces the grep; the warning and few-cluster failure modes stated | 3.7, 2.7, R5 |
| 7 inner grouping at the learner boundary | adopted: stub learner asserting `groups == data.cluster[rows]`; `fit_on_rows` mutation | 3.1 |
| 8 no `cv_evaluation` analogue | adopted: two-sentence reason and the future-fold-targeting note | 2.4 |
| 9 lmtp + ife pairing checks | adopted: `ife` identity witness, longitudinal adapter path and R timing in the smoke run | 3.4, step 8 |
| 10 J = 4 reason | adopted: harness reason, the over-coverage observation, the J = 4 to 9 limit text | 3.5, 2.7 |
| 11 gated beside a reporting sibling | kept, as decided | 3.4 |
| 12 missed doc and roadmap edits | adopted | step 12, step 13 |
| 13 seeds, budget, test details | adopted: three child streams; budget recount (three fit sets); `SiteMean` interface and `baseline=`; zero-weight cluster check; J = 3 seed note | 3.1, 3.3, 3.4 |
| 14 optional registered fold-unit control | not in this PR, as decided | 3.3 |
| Section 5 decisions | adopted as listed; Q5's `msm=` escalation resolved by the orchestrator (X27) | 2.8 |

No finding is rejected.

## Orchestrator decision (2026-10-03, before any registered run): cross-fitted floor at 20

The declared failure-only probe (2,000 draws per cell) found 3 and 8 unfittable draws at
J = 10 (equal40, unequal40) and none at 20 or 30, so Study B's 10-cluster cells were dropped and
Study B measures J in {20, 30} only. Same principle as X24's floor: the package does not ship an
interval that no registered study measures. A cross-fitted clustered LTMLE fit with fewer than
20 positive-mass clusters takes `few_cluster_plugin` (no interval); its reason names F28, which
owns 4 to 19 clusters for that fit. The in-sample clustered LTMLE keeps X24's floor of 10
(measured by X24's Study B). Implementation: `MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS = 20`
in `_inference_status.py`; `cluster_inference_status(..., minimum=)`; LTMLE passes it when
`folds.n_folds > 1`. Tests pin status at J = 19 and df 18 at J = 20 (cross-fitted), df 17 at
J = 19 in sample, with a mutation that reads the in-sample floor. Docs and F28 text follow.
