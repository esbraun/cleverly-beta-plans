# X19 plan: incremental (odds-tilt) interventions over time, part (a)

**Revision 2 (2026-10-07).** Adopts all 12 findings of `X19-plan-review.md` (none rejected) and its
Q6 decision: the repeated-outcome curve is not in X19; F3 cites Kim et al. (2021), and a new
main-grid row **X32 "Repeated-outcome curves"** follows X19. **Section 6 is binding and supersedes
conflicting text in sections 1-5** (superseded rows are marked). Section 7 is the review
disposition. Revision 1 is saved as `_x19_plan_rev1.md`. Implementation starts after X14 merges.

Revision 1 (2026-10-06). Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x19`, branch `agent/beta-x19`, at `origin/main`
d7727727 (PR #268, F1). In flight before X19, in queue order: X12 (studies running; delivers X19(b)
as `RiskRatioTilt` and rewrites the X19 row), X13, X15, X17, X29, X16, X30, X4, X14. X19 starts by
merging `origin/main` after X14 lands. Line numbers are at d7727727 and will move; search by symbol.
Items marked **[A3]** are facts the implementer confirms in step A3 before writing code.

## 0. Sources read first-hand for this plan

| source | copy | what was read |
| --- | --- | --- |
| Kennedy (2019), *JASA* 114(526):645-656, DOI 10.1080/01621459.2017.1422737 | arXiv:1704.00211v3 (`_x8_kennedy.txt`). **The published version is paywalled and was not read** (no PMC copy; search 2026-10-06) | Section 2 (data `Z=(X_1,A_1,...,X_T,A_T,Y)`, binary `A_t`, "completely observed Z (so there is no missingness or dropout)", Remark 1 time-varying outcomes); Section 3.1 Equation (1) $q_t=\delta\pi_t/(\delta\pi_t+1-\pi_t)$; Section 3.2 Assumptions 1-2, Theorem 1 (no positivity; $\delta\in D=[\delta_l,\delta_u]$); Section 3.3 Theorem 2 (EIF), Remark 2 (sequential regression), Corollaries 1-2, "double robustness is not possible", known vs unknown propensity bound; Section 4.1 (Z-estimator, IPW), Section 4.2 Algorithm 1 (sample splitting, all nuisances on $D_0$, average over $D_1$); Section 4.3 Theorem 3 (conditions 1-4, Gaussian process over $D$, known-propensity remark); Section 4.4 Theorem 4 (Rademacher multiplier band) and the no-effect test; Appendix 8.2 Lemma 2 (EIF for a known stochastic $Q$), Lemma 3 (extra term when $Q$ depends on $P$), Lemma 4 (EIF of $dQ_t$, $\delta(2a-1)(A-\pi)/D^2$); 8.3 Algorithm 2 (no splitting) |
| Kim, Kennedy and Naimi (2021), *J Causal Inference* 9(1):302-344, DOI 10.1515/jci-2020-0031 | arXiv:1907.04004v3 (25 Nov 2021) `_x19_kim2021_arxiv.pdf/.txt`, downloaded for this plan. The published PDF did not download (empty response); it is open access, so A3 reads it | Section 2 (monotone dropout $R_t$ after $(X_t,A_t)$, time-varying $Y_t$); Section 3 Assumptions A1, A2-E, A2-M, A3 (dropout positivity only), Theorem 3.1, Corollary 3.1; Section 4 Theorem 4.1 (EIF with dropout weights $1(R_s=1)/\omega_s$), Remark 2; Section 5.1 estimator (6) (average of fold means), Section 5.2 Theorem 5.1 (conditions 1-4; joint Gaussian process over $(\delta,t)$), multiplier band; Appendix A Algorithm 1 (steps 1-5, $M_s$ formula); Appendix E.1 Remark 6 (recursion); Appendix F Lemmas F.3-F.5 (Lemma 2/3 with dropout, "intervention distribution completely general") |
| `npcausal` 0.1.0 `R/ipsi.R` at 56a5ac11 (the pinned point-incremental container) | `_x19_npcausal_ipsi.R` (`gh api`, 260 lines) | whole file (see 1.5) |
| Kim's research code `kwangho-joshua-kim/Incremental-dropout` at 6dc23fb4 (no package, no tag, 2021-11-05) | `_x19_kim_src/` | `inc_dropout_utils.R::estimation.sample.splitting` (Algorithm 1 with dropout; ranger or SuperLearner with `ksvm`/`kernelKnn`; `omega` floored at 0.01; output averages fold means) |
| code at d7727727 | worktree | `interventions/incremental.py` (module docstring, `refuse_multi_arm_tilt`, `Incremental`, `IPSISet`), `fluctuation/mechanism.py` docstring, `longitudinal/estimator.py` `_REFUSED` and `LTMLE.__init__`, `longitudinal/sequential.py` (module docstring, `Mechanism`, `outcome_design`, `_carried`), `longitudinal/regimen.py::_node_numerator`, `study.py` incremental estimands, `targets/builtin.py` ipsi rows, `tests/canonical/npcausal_incremental/{Dockerfile,run_study.R}`, `tests/discrete_law_longitudinal.py` (header, `CellMeans`), `docs/references.md` Kennedy entries, `docs/roadmap.md` X19 |
| plans | `X12-plan.md` rev 2 (6.5 `RiskRatioTilt`, 6.14 factor order, 2.8 hooks), `X4-plan.md` rev 2 (6.1 training-fold recursion, 6.2 gates, 6.6 MSM links, 6.7 range rule, 6.12 sibling class, Q10 bootstrap), `X15-plan.md` (C6/C7 known mechanism, E8), X12 branch roadmap X19 row | |

Planning probes (not committed): `_x19_law_probe.py` computes the candidate S1 law's exact truths and
EIF SDs; `_x19_identity_probe.py` checks that npcausal's Algorithm-1 form equals the Lemma 2 + Lemma
3/4 form on that law (max difference 7e-15 at $\delta\in\{0.5,2,3\}$). Probe results:

| $\delta$ | $\psi(\delta)$ | EIF SD | SD without the mechanism term | SD of the mechanism term |
| --- | --- | --- | --- | --- |
| 0.25 | 2.6996 | 2.2218 | 1.7488 | 1.3704 |
| 0.5 | 3.4472 | 2.3200 | 1.5285 | 1.7453 |
| 1 | 4.4245 | 2.3746 | 1.4459 | 1.8836 |
| 2 | 5.4186 | 2.3537 | 1.6058 | 1.7209 |
| 4 | 6.2033 | 2.3980 | 1.9951 | 1.3304 |

At $\delta=1$ the full EIF equals $Y-\psi$ to 2e-15. Contrasts: $\psi(2)-\psi(1)=0.9941$ (IC SD 0.9332),
$\psi(0.5)-\psi(1)=-0.9773$ (SD 0.8849). Saturated node-3 cells (64): smallest mass 0.00176; the
mass of empty cells in a training fold is 1.3e-3 at 1,000 training rows and 2.3e-4 at 1,600.

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

| surface | today | locator |
| --- | --- | --- |
| point odds tilt | `TMLE(incremental=[Incremental(delta)])`, a TMLE with a logistic mechanism fluctuation alternating with the outcome fluctuation; IC with the $\partial m/\partial g\,(A-g)$ term; names `ey_ipsi[...]`, `ate_ipsi[...]`; `IncrementalMean`/`IncrementalEffect` on `PointTreatment` | `interventions/incremental.py`, `fluctuation/mechanism.py`, `targets/builtin.py` 423-430, 705-724; `study.py` 1156-1215 |
| longitudinal | `LTMLE` refuses `incremental=` (`_REFUSED["incremental"]`, names X19); categorical nodes; static, dynamic, F1 known stochastic policies; after X12: MTP nodes, `RiskRatioTilt` nodes; after X4: sibling estimator `SDR` (training-fold recursion); after X15: known treatment and censoring mechanisms on `LTMLE.fit` | `longitudinal/estimator.py` 234-238 |
| evidence | `npcausal-incremental` (point, npcausal 0.1.0 at 56a5ac11, container `tests/canonical/npcausal_incremental/Dockerfile`), `npcausal-stratified-incremental` (X8) | `tests/canonical/npcausal_incremental/` |

### 1.2 The row (as X12 rewrites it)

Part (a): "the incremental intervention at every node of a binary longitudinal treatment",
Kennedy (2019), comparator `npcausal` 0.1.0, "The audit must confirm that its `ipsi()` fits
time-varying data". Acceptance: exact-law witnesses with a nonzero tilt at every node; a mutation
control that drops one node's tilt; a registered study against `npcausal`.

Audit result: **`npcausal::ipsi()` fits time-varying data** (long format with `time`, `id`;
cumulative weights by `id`; end-of-study `y` only; no dropout; one pooled treatment regression over
all rows; one outcome regression per time). Section 1.5 lists its defects.

### 1.3 Contract

| item | contract |
| --- | --- |
| base result (complete data) | Kennedy (2019). Equation (1); Theorem 1 (identification under Assumptions 1-2, no positivity, $\delta$ in a compact $D\subset(0,\infty)$); Theorem 2 (EIF); Remark 2 (sequential regression); Algorithm 1 (cross-fitted estimator, $\hat\psi=P_n\varphi(Z;\hat\eta_{-S})$); Theorem 3 (pointwise and uniform asymptotics); Theorem 4 (multiplier band); Appendix Lemmas 2-4. Locators are arXiv v3 until A3 reads the published version (Q5) |
| base result (dropout) | Kim, Kennedy and Naimi (2021): Theorem 3.1 (identification under A1, A2-E, A2-M, A3; dropout positivity only), Theorem 4.1 (EIF with $1(R_{s+1}=1)/\omega_s$), estimator (6), Theorem 5.1 (joint process over $(\delta,t)$, conditions 1-4), Appendix A Algorithm 1, Lemmas F.3-F.5 (any intervention distribution). Dropout after treatment at each node is the shipped `LTMLE` encoding (`W -> A1 -> C1 -> L2 -> ...`) |
| estimator (decision Q1) | Kennedy's estimator, not a TMLE: the average of the uncentered EIF at cross-fitted nuisances (Algorithm 1; Kim Algorithm 1 with dropout). In sample (`n_folds=1`) it is Algorithm 2, the Z-estimator, under Donsker-type conditions (Section 4.1) |
| IC | $w_i(\varphi(Z_i;\hat\eta_{j(i)})-\hat\psi)$, cluster-summed under `id=`; Theorem 3 / Theorem 5.1 variance $P_n(\varphi-\hat\psi)^2$ |
| steps beyond the base (each standard) | (1) **per-node $\delta_t$**: Lemmas 3-4 apply node by node (chain rule; Lemma 4 at $\delta_t$). (2) **mixed plans** (tilt nodes beside label, rule and F1 known-policy nodes): Lemma 2 covers any known $Q_t$ and Lemma 3 adds the term only at the nodes whose $Q_t$ reads $P$ (Kim Lemma F.5: "intervention distribution completely general"). Positivity applies at the label and rule nodes. (3) **survival and competing risks**: Kennedy Remark 1 and Kim Section 2 put $Y_{t-1}$ in $H_t$; an absorbing event makes $m_t(H_t,1)=m_t(H_t,0)$ after it, so every node term vanishes there (the shipped indicator reduction, one cause at a time). (4) **observation weights**: tilted law, weighted regressions, $w\varphi$ (the shipped weighting argument). (5) **clusters**: the cluster is the unit, whole-cluster folds (X24/X25 rules). (6) **contrasts, bands, horizons**: a fixed finite grid of plans and horizons is a fixed-dimension stack; Theorem 3/4 and Theorem 5.1 already give the joint process over $D\times\{1..T\}$, of which a grid is a subset. (7) **MSM over a finite plan set**: projection plus stacked estimating equation (X4 6.6). (8) **known treatment mechanism** (X15): the tilt with a known $\pi$ is a known stochastic policy (Kennedy 3.3, "efficiency bound is different when the propensity scores are known"; Theorem 3 remark; X15 C6) |
| objection search | Kennedy 3.3 and 4.3: not doubly robust; the rate condition needs $\lVert\hat\pi-\pi\rVert$ in every product. Stated as a condition and witnessed (T10), not a refusal. Díaz et al. (2023) page 850: no multiply robust estimation for $d$ depending on $P$, so SDR refuses tilts (R2). Kennedy Section 2: "no missingness or dropout" in the 2019 paper; Kim et al. (2021) supply dropout. No source records a step above as open |
| inherited conditions | Theorem 3 / 5.1: (1) every $\delta_t$ in a compact subset of $(0,\infty)$; (2) bounded $m_t$, $\hat m_t$; (3) consistency of $\hat\sigma$ and $\varphi(\hat\eta)$; (4) $\sup_D(\lVert\hat m_t-m_t\rVert+\lVert\hat\pi_t-\pi_t\rVert)\lVert\hat\pi_s-\pi_s\rVert=o_P(n^{-1/2})$, with $\lVert\hat\omega-\omega\rVert$ terms under dropout (Kim condition 4). Dropout positivity (Kim A3), positivity at label and rule nodes. **No treatment positivity at tilt nodes** |
| out of scope | a TMLE for the tilt over time (Q1); the mean of a non-absorbing time-varying outcome (Kim's $E[Y_t^{Q}]$ for general $Y_t$; F3, Q6); a band over the continuum $D$ (grid only, Q7); Kennedy's no-effect test (Q8); multi-arm tilts (shipped point refusal); tilts mixed with X12 MTP or `RiskRatioTilt` nodes (R4) |

### 1.4 Definition of done

| item | how X19 meets it |
| --- | --- |
| estimand registered, both directions | longitudinal estimands sit outside the target registry: add an `evidence.md` row in "Longitudinal estimands outside the target registry" (law module, Gateaux tests, mutation tests, studies) and state what no instrument sees (a wrong $\hat\pi$ that is wrong only off the support of the data; a $\delta$ grid outside the declared one) |
| refusals pinned | 2.9; one pre-fit test each, with a learner that raises if fitted |
| nonzero witnesses and mutation controls | 3.2, 3.3 |
| architecture invariants | 2.10 |
| comparator parity | 1.5 and the S1 paired rows |
| docs, prose ledger, roadmap | phase F |
| checks | phase H |

### 1.5 Comparator parity

`npcausal` 0.1.0 `ipsi()` (56a5ac11), read first-hand:

| `ipsi` feature (line) | after X19 | evidence |
| --- | --- | --- |
| time-varying long data, end-of-study `y` (90-105) | `IPSI(regimens=[Incremental(d), ...]).fit(LongitudinalData)` | S1 paired rows |
| `delta.seq` grid (k values) | a list of plans; bands over the grid | S1 |
| `nsplits` sample splitting; folds `s <- sample(rep(seq_len(nsplits), ceiling(n/nsplits))[seq_len(n)])` (114) | `n_folds=K`; training-fold recursion (2.4) | S1 at K = 2 and 5 with injected folds |
| one pooled treatment regression over every `(id, time)` row (128-139) | one treatment model per node | exact when `x.trt` is time-blocked (3.4 condition 3) |
| outcome regression of `rtp1` on `x.out` at time `t` plus `a`, predictions at `a=1`, `a=0` (166-191); training rows use the fold's own in-sample predictions | identical recursion | S1 |
| pseudo-outcome `rtp1 = (delta*pi*m1 + (1-pi)*m0)/(delta*pi+1-pi)` (194) | `_carried` with the tilted density | T8 |
| `ifvals = cumwt_T*y + sum_t cumwt_t*vt_t*rt_t` (199-202); estimate = mean over **all** units (208) | same function, pooled mean | T8 identity (verified by `_x19_identity_probe.py`) |
| SE `sd(ifvals)` (212, `n-1`) | shipped variance convention [A3] | S1 compares per-unit IC exactly and SE after the `n/(n-1)` factor |
| uniform band: Rademacher, `nbs = 10000`, `calpha` (224-234) | shipped multiplier band (`multiplier_kind="rademacher"`) | S1 reports `calpha` beside cleverly's critical value (no exactness: random draws) |
| `x.trt`, `x.out` separate covariate sets | full history for both | not offered; Markov order is X22(e); stated |
| `fit="rf"` (ranger) / `fit="sl"` | any learner | pairing uses `sl` (below) |
| no dropout, no weights, no clusters, no survival | supported (Kim et al.; standard steps) | S2, unpaired |

`npcausal` defects found (designed around, never patched; stated on the evidence page):

| defect | effect | design |
| --- | --- | --- |
| `nsplits = 1` trains on `slong != split`, which is empty (documented path not implemented; already recorded in `npcausal_incremental/run_study.R`) | in-sample fits fail | `n_folds = 1` rows unpaired |
| `fit = "rf"` builds `cbind(x.out, rtp1)` with `rtp1` of length `n` against `n*T` rows (178-179), so R recycles `rtp1` and pairs each row with another unit's pseudo-outcome when `T > 1` | wrong longitudinal estimates under `rf` | pairing uses `fit = "sl"` only |
| `return_ifvals = TRUE` returns `ifvals - est.eff` recycled column-major for `k > 1` (255; recorded in the point runner) | wrong centred IC for `k > 1` | one call per `delta`, injected folds |
| `fit = "sl"` prints `c(i, j)` for every regression (185) | log noise | runner captures output |

`lmtp` 1.5.4 `ipsi()` is the risk-ratio tilt (X12 `RiskRatioTilt`), a different parameter; no
`lmtp` pairing exists for the odds tilt. Kim's research code is unpinned and fits only ranger,
`ksvm` and `kernelKnn`, so it is not a comparator; the dropout cells are calibrated against the
truth only.

---

## 2. Design

### 2.1 Decision Q1: Kennedy's one-step estimator, in a sibling class

| option | for | against |
| --- | --- | --- |
| (A) **Kennedy's estimator (chosen)** | the base paper's own estimator; Theorem 3 covers it with no extension; Kim Algorithm 1 covers dropout; **exact pairing with `npcausal`** (same algorithm, injected folds); no convergence risk; the training-fold recursion is X4's shipped construction (`SDR_TRAINING_FOLD_RECURSION`), which the Theorem 3 proof template requires; the tilt weight is bounded by $\max(\delta,1/\delta)^T$ times the censoring product, so the non-substitution estimate is stable | not a substitution estimator: an estimate can leave the outcome range (handled as X4 6.7) |
| (B) iterative TMLE in `LTMLE` | consistent with point `TMLE(incremental=)` | needs a mechanism fluctuation at every node coupled to every later weight $W_s(\pi)$ and every earlier target $Z_t(\pi)$; the alternation is not coordinate ascent on one likelihood (pseudo-outcomes move), so convergence is unproven; either refit every learner each outer pass or carry stale offsets (an extra remainder argument); no published construction; `npcausal` pairing only under margins |

Placement follows X4 6.12 (one class per estimator; sibling of `LTMLE` calling shared module-level
functions). Name (Q2): **`IPSI`** (`cleverly.IPSI`, `cleverly.longitudinal.IPSI`), functional
`ipsi()`, method `IPSIMethod` (`name="ipsi"`). It matches Kennedy's R function and the shipped
`ey_ipsi` target prefix. `LTMLE` keeps refusing an estimated-mechanism tilt (R1, rewritten to name
`IPSI`). The point `TMLE(incremental=)` is unchanged.

### 2.2 Public API

```python
from cleverly import IPSI
from cleverly.interventions import Incremental
from cleverly.longitudinal import DynamicRegimen

IPSI(
    regimens=[Incremental(0.5), Incremental(1.0), Incremental(2.0)],  # constant delta at every node
    reference="natural course",
    horizons=None, msm=None,
    outcome_learner=None, pseudo_learner=None, treatment_learner=None, censoring_learner=None,
    n_folds=10, learner_folds=5, g_bounds=DEFAULT_LTMLE_G_BOUNDS, q_bounds=None,
    alpha_sig=0.05, simultaneous=True, n_multiplier=2000, multiplier_kind="rademacher",
    random_state=None, run_id=None, n_jobs=1, n_bootstrap=0, bootstrap_resampling="auto",
    **refused,
).fit(data, id=None, weights=None, ...)   # LTMLE.fit signature, incl. X15 known mechanisms
```

- `regimens=` takes what `LTMLE` takes plus `Incremental` plan nodes. A sequence of `Incremental`
  objects is shorthand: each broadcasts to every node and its `name` is the label (mirrors
  `TMLE(incremental=[...])`). A mapping value `Incremental(2.0)` broadcasts. Per-node $\delta_t$:
  `DynamicRegimen("ramp", (Incremental(1.5), Incremental(2.0), Incremental(3.0)))`.
- Mixed plans (step 2): `DynamicRegimen("tilt then stop", (Incremental(2.0), Incremental(2.0), 0))`
  and F1 `Stochastic(density_kind="known")` nodes are accepted. A plan with no tilt node is accepted
  (Lemma 2 alone), so a contrast against a static plan shares one fit's rows (Q3).
- Parameter names are the shipped longitudinal names (`ey_regimen[<label>]`,
  `ate_regimen[<a> vs <ref>]`, `risk_regimen[...]`, `cif_regimen[...]`, `msm_regimen[...]`), so
  `LongitudinalResult`, `contrast()`, bands and plots work unchanged. Node kind `odds_tilt` in the
  plan description; `LongitudinalConfig.estimator = "ipsi"` and `describe()` cite Kennedy (2019)
  Algorithm 1 (and Kim et al. Algorithm 1 under censoring) [A3: X4's config field name].
- `CausalStudy`: `IncrementalMean`/`IncrementalEffect` on `LongitudinalTreatment` become
  identifiable; `available_methods()` lists `ipsi`; `ltmle` and `sdr` report unavailable with R1/R2
  text. `IPSIMethod` is on the example spine (`EXAMPLE_TARGETS`: Examples and See Also). Capability
  rows and the 30-kind sweep gain the method.
- `Incremental` gains no field. Its point validation (`delta > 0`, finite) applies at every node.

### 2.3 The recursion (one fold), with dropout and survival

Notation: at node $t$, `at_risk(t)` = uncensored through $t-1$ and event-free through $t-1$;
$\pi_t(H_t)=P(A_t=1\mid H_t,\text{at risk})$ from `Mechanism.treatment_observed`;
$\omega_t(H_t,A_t)=P(C_t=1\mid H_t,A_t)$ from `censoring_observed`; at a tilt node
$q_t(1\mid H_t)=\delta_t\pi_t/(\delta_t\pi_t+1-\pi_t)$.

- Node factor, cancelled form (never $q/g$): $r_t=(\delta_tA_t+1-A_t)/(\delta_t\pi_t+1-\pi_t)$ at a
  tilt node; $1\{A_t=d_t\}/g_t$ at a label or rule node; $q_t(A_t)/g_t$ at an F1 policy node.
- Weight $W_t=\prod_{s\le t}r_s\cdot\prod_{s\le t}1\{C_s=1\}/\omega_s$, with `g_bounds` applied to
  the cumulative product of the **non-tilt** factors only, and the tilt product multiplied in after
  the bound (X12 6.14 order). $W_0=1$.
- Backward pass, $t=T,\dots,1$: regress $Z_{t+1}$ on $(H_t,A_t)$ over uncensored at-risk rows
  (the F1 policy-node design: `outcome_design(..., arm=)` holds the current arm and the observed
  arms of earlier non-deterministic nodes); predict $m_t(H_t,1)$, $m_t(H_t,0)$ for every at-risk
  row; carried value $\bar m_t=\sum_aq_t(a\mid H_t)m_t(H_t,a)$ (`_carried`). Targets:
  $Z_{T+1}=Y$ (end of study) or $Z_{t+1}=Y_t+(1-Y_t)\bar m_{t+1}$ seeded at the horizon (survival;
  one cause's indicator for competing risks).
- Uncentered EIF (Lemma 2 + Lemmas 3-4; Kim Theorem 4.1):
  $$\varphi=\bar m_1(H_1)+\sum_{t=1}^{T}W_t\{Z_{t+1}-m_t(H_t,A_t)\}+\sum_{t\in\text{tilt}}W_{t-1}\frac{\delta_t\{m_t(H_t,1)-m_t(H_t,0)\}(A_t-\pi_t)}{(\delta_t\pi_t+1-\pi_t)^2},$$
  every node term zero on rows not at risk at $t$, and the $W_t$ term zero on rows censored at $t$.
  The last sum is the **mechanism term**; it is absent at non-tilt nodes and when the treatment
  mechanism is declared known (X15).
- Estimate $\hat\psi=\sum_iw_i\varphi_i/\sum_iw_i$; IC $w_i(\varphi_i-\hat\psi)$ (normalised weights,
  shipped convention).

`_x19_identity_probe.py` shows this equals `npcausal`'s
`cumwt_T*y + sum_t cumwt_t*vt_t*rt_t` on a three-node law; T8 pins it on the exact laws, and T9
pins the dropout form against Kim's Algorithm 1 step 4b ($M_s$) and step 5.

### 2.4 Cross-fitting (decision Q11 for the default)

Kennedy Algorithm 1 is fold-measurable: fold $k$ fits $\hat\pi_t$, $\hat\omega_t$ and every
$\hat m_t$ on its training rows $D_0$, building each training pseudo-outcome from the fold's own
in-sample predictions, and evaluates $\varphi$ on its held-out rows with fold $k$'s models. That is
X4's `SDR_TRAINING_FOLD_RECURSION` with the plug-in carried value in place of the SDR transform.

- Reuse X4's per-fold training slabs (`fit_mechanism` through `cross_fit_companion`) and its
  fold fan-out [A3: merged names]. A tilt node reads fold $k$'s $\hat\pi$ at training rows and the
  out-of-fold $\hat\pi$ at held-out rows.
- The estimate is the **pooled** mean over every row (as `npcausal` line 208 and X4). Kim's (6)
  averages fold means; they coincide at equal fold sizes; M10 pins the pooled form. (Superseded
  wording, see 6.6: Kennedy's Algorithm 1 also averages fold means.)
- Construction label `IPSI_TRAINING_FOLD_RECURSION`. No fluctuation exists, so "a fold-local
  update replacing a pooled one" does not arise.
- `id=` draws whole-cluster folds (X24/X25); the inner learner folds split units as shipped.
- `n_folds=1` is Algorithm 2 (Donsker; the page says so, as X4 6.3 does for SDR).
- Default `n_folds=10` (house default, Kennedy's application uses 10); Q11.

### 2.5 Compositions

| composition | behaviour | base | evidence |
| --- | --- | --- | --- |
| end of study, `n_folds` 1 and K | supported | Kennedy Thm 3; Alg 1/2 | T1, T7; S1 |
| censoring (monotone dropout) | supported; `g_bounds` bound the censoring product only | Kim Thm 4.1, 5.1 | T2, T9; S2 |
| survival, any horizon set | supported; one backward pass per horizon; joint band over plans x horizons | Kim Thm 5.1 joint over $t$; step 3 | T3; S2 |
| competing risks | supported, per cause | step 3 | T4; S2 cell |
| observation weights | supported | step 4 | T5; S2 cell |
| clusters `id=`, in sample and grouped folds | supported; few-cluster status rules inherited from `LTMLE` (20 clusters; F28 keeps the gap) | step 5 | T6; S2 cell |
| per-node $\delta$, mixed plans, static plans | supported | steps 1-2 | T1; S1 cell |
| contrasts, bands | supported (stacked IC, shipped multiplier) | Thm 3-4; Thm 5.1; step 6 | T12; S1, S2 |
| `msm=` over the plan set (e.g. linear in $\log\delta$) | identity link always; logit/log only when `solve_projection` converges, else R7 | step 7; X4 6.6 | T11; S2 cell |
| known treatment mechanism (X15 keywords) | IC without the mechanism term | step 8 | T14; S1 cell |
| `LTMLE` with tilt nodes and a known treatment mechanism at every node | translated to F1 `Stochastic(density_kind="known")` nodes with $q_t$ from the known $\pi_t$, fitted by `LTMLE` (X15 C6 over time) | step 8 | T14 bit-identity to the hand-built fit |
| bootstrap | runs, unlicensed (X4 Q10 status) [A3: status name] | none | T13 status test |
| `CausalStudy` | 2.2 | | T15 |
| `truncation_curve` | replays only the bounded factors; the tilt factor has no bound to sweep (stated) | | T13 |

### 2.6 Range and scale (X4 6.7 pattern)

The one-step estimate is an average and can leave the outcome range. A level outside `[0, 1]` on a
binary or survival outcome, or outside `q_bounds` on a continuous one, warns. A log-scale functional
at a level $\le 0$, or a logit/odds functional outside $(0,1)$, refuses (R6). No regression is
clipped by default (`npcausal` parity); a clipping learner is accepted (X4 6.5 argument: $m_t$ is
bounded, so clipping cannot raise the error beyond a second-order term).

### 2.7 Diagnostics

Per node and plan: the tilt factor's range (bounded by $\max(\delta,1/\delta)$ by construction), the
cumulative weight max and Kish ESS, the share of rows where the censoring or label bound binds, the
mechanism term's share of the IC variance, the share of $\hat\pi_t$ at exactly 0 or 1 (reported, not
warned: the tilt needs no positivity), and the range warning of 2.6.

### 2.8 Private helpers

- `regimen.py`: an `odds_tilt` node kind on `Plan` (node -> $\delta_t$), resolved without a density;
  `_node_numerator` is not used at tilt nodes. A new `_tilt_factor(plan, pi, observed, time)` returns
  the cancelled $r_t$ and `_tilt_density(plan, pi, time)` returns $(1-q_t, q_t)$ for `_carried`
  [A3: X12's hook that lets `_node_numerator` read `Mechanism.treatment_observed`; reuse it if it
  fits, without the $q/g$ division].
- `sequential.py`: the cumulative-weight builder takes the tilt product outside the bound;
  `LTMLE` paths stay byte-identical (T16).
- A new module `longitudinal/ipsi.py` holds the recursion, the EIF, the in-fold driver and the
  class; shared plumbing is called, not copied (X4 6.12).

### 2.9 Refusals (exact messages; each with a pre-fit test and a learner that raises if fitted)

| id | trigger | class, where | message |
| --- | --- | --- | --- |
| R1 | `LTMLE(incremental=...)` (rewrites `_REFUSED["incremental"]`), or `LTMLE` regimens with an `Incremental` node and an estimated treatment mechanism | `TypeError` / `CapabilityError`, `estimator.py` | `"an odds tilt reads the estimated treatment mechanism, so its influence function has a mechanism term at every node (Kennedy 2019, Theorem 2), and LTMLE fits no mechanism fluctuation over time. Fit IPSI(regimens=[Incremental(2.0), ...]), which runs Kennedy's cross-fitted estimator. With a known treatment mechanism, LTMLE fits the tilt as a known stochastic policy"` |
| R2 | `SDR` regimens with an `Incremental` node | `CapabilityError` | `"the SDR estimator needs a policy that does not depend on the observed-data law (Díaz, Williams, Hoffman and Schenck 2023, Section 4). An odds tilt reads the treatment mechanism, so its estimator is not doubly robust (Kennedy 2019, Section 3.3). Fit IPSI(regimens=[...])"` |
| R3 (text superseded, see 6.10) | a tilt node with more than two levels | `DataError` | the shipped `refuse_multi_arm_tilt` text, generalised to name the node: `"an incremental propensity-score intervention tilts the *odds* of treatment, which names two arms; node {node!r} has {k} ({levels}). Kennedy's binary odds multiplier alone does not select a multinomial policy. This API has no declared multi-arm tilt; one odds per contrast or a cost-based reference policy defines a different intervention with its own influence function."` (one string, shared by both callers) |
| R4 (text superseded, see 6.10) | an `IPSI` plan with an X12 modified-treatment-policy node, a `RiskRatioTilt` node, or a continuous node | `CapabilityError` | `"regimen {label!r} sets node {node!r} by {kind}. IPSI fits odds tilts beside label, rule and known-policy nodes (Kennedy 2019, Appendix Lemmas 2 and 3). Fit modified treatment policies and risk-ratio tilts with LTMLE or SDR"` |
| R5 | `IPSI(alpha=, max_iter=, tol=, targeting=, fluctuation=)` | `TypeError`, `refuse_unsupported` | `"IPSI fits no fluctuation: Kennedy's estimator averages the influence function at the fitted nuisances, so it has no logistic shrink, iteration limit, score tolerance or submodel"` |
| R6 | a log-scale functional at a level $\le 0$; a logit or odds functional outside $(0,1)$ | `CapabilityError` at the functional | `"{name} is {value:.4g}, at or below 0. Kennedy's estimator averages influence-function values and can leave the outcome range; the log scale needs a positive level. Report the difference scale"` (and the X4 6.7 variant for logit/odds) |
| R7 | `msm=` with a logit or log link whose projection does not converge | `CapabilityError` | `"the working model's {link} projection of the IPSI estimates did not converge. A one-step estimate can leave [0, 1], so a {link} link can have no finite solution. Use the identity link"` |
| R8 | `IPSI().fit(CausalData)` | `TypeError` | `"IPSI fits a LongitudinalData panel. For a point treatment fit TMLE(incremental=[...]), or pass a one-node panel"` |
| kept | `Incremental(delta <= 0 or non-finite)` | `DataError` | shipped |

`scope-and-refusals.md` quotes R1, R2, R4.

### 2.10 Architecture invariants

"Longitudinal" paragraph: an odds-tilt node's factor is computed in the cancelled form
$(\delta A+1-A)/(\delta\pi+1-\pi)$ and is never divided by a bounded mechanism; `g_bounds` bound only
the censoring, label, rule and policy factors. `IPSI` uses the fold-measurable training-fold
recursion and the pooled mean of $\varphi$; it fits no fluctuation. The mechanism term is present
exactly at tilt nodes with an estimated mechanism.

---

## 3. Evidence

### 3.1 Exact laws

- Extend `tests/discrete_law_longitudinal.py` (two nodes, censoring, quarter grid, `N = 8,192`) with
  `functional_ipsi(probs, deltas, plan)` by finite sums, and use its complex-step `gateaux_at` for
  the EIF. The tilt reads $\pi$ from the perturbed law, so the Gateaux derivative contains the
  mechanism term without being told.
- Survival and competing variants on `discrete_law_survival.py` and `discrete_law_competing.py`.
- A three-node law (`tests/discrete_law_longitudinal_ipsi.py`, the probe law of section 0 with
  quarter-grid probabilities so `N` is exact) for "nonzero tilt at every node" with $T=3$.
- A no-positivity variant: one positive-mass cell with $\pi_t=0$ and one with $\pi_t=1$.
- Nonzero requirements, each asserted in the law module: $|m_t(H_t,1)-m_t(H_t,0)|\ge0.05$ on
  positive-mass cells at every node; the mechanism term's share of the EIF variance at least 0.10
  at every node for $\delta\in\{0.5,2\}$; $|\psi(\delta)-\psi(1)|>0.01$; dropping the censoring
  factor moves $\psi$ by more than 0.01; per-node plan $(2,0.5)$ differs from both constants by more
  than 0.01.

### 3.2 Fast-tier tests

| id | test | assertion |
| --- | --- | --- |
| T1 | in-sample `CellMeans` fit on each exact law: constant $\delta\in\{0.5,2,3\}$, per-node $(2,0.5)$, mixed (tilt then static; tilt beside an F1 policy), static only | estimate equals `functional_ipsi` to 1e-12; IC equals the Gateaux derivative at every support point to 1e-10 |
| T1r | reductions | $\delta=1$ at every node, no censoring: estimate is the sample mean of $Y$ and IC is $Y-\bar Y$ to 1e-12; a mixed plan whose tilt nodes have $\delta=1$ equals the corresponding natural-course-at-those-nodes functional |
| T2 | censored law | as T1 |
| T3 | survival, two horizons | as T1, per horizon; joint IC stacked |
| T4 | one competing cause | as T1 |
| T5 | weights | weighted-law oracle (`CellMeans` honours weights) |
| T6 | clusters | `id=` in sample and grouped folds; cluster-summed IC; few-cluster status |
| T7 | cross-fitted longhand | sklearn longhand of the training-fold recursion at 5 folds with an estimated **non-saturated** logistic $\hat\pi$ and linear $\hat m$ reproduces estimate, IC and each fold's pseudo-outcomes to 1e-12; there $P_n$ of the mechanism term is nonzero (> 1e-3), which is the estimate-side witness (in sample with saturated $\hat\pi$ it sums to zero) |
| T8 | `npcausal` transcription | numpy transcription of `ipsi.R` 150-202 (weights, `cumwt`, `vt`, `rtp1`, `ifvals`) on the T1 and T7 nuisances equals cleverly's $\varphi$ to 1e-12 |
| T9 | Kim transcription | numpy transcription of Kim Algorithm 1 steps 3-5 on the censored law equals $\varphi$ to 1e-12; the Gateaux test (T2) is the authority if they disagree |
| T10 | remainder and non-double-robustness | $\Psi(P_\epsilon)-\Psi(P)-\epsilon PD=O(\epsilon^2)$ with a nonzero coefficient; with $\hat\pi=\pi$ exact and $\hat m$ wrong, $P\varphi(\hat\eta)=\psi$ to 1e-12; with $\hat m$ exact and $\hat\pi$ wrong, the error exceeds 1e-3 (the asymmetry the point `test_remainder_ipsi.py` asserts) |
| T11 | MSM over $\delta\in\{0.5,1,2\}$, identity link linear in $\log\delta$ (not saturated) | projection and its IC equal the exact-law Gateaux to 1e-10; saturated MSM equals the per-plan fits to 1e-12; logit non-convergence raises R7 |
| T12 | bands | the multiplier band reads the stacked IC over plans x horizons; joint covariance equals the exact-law EIF covariance |
| T13 | refusals and statuses | R1-R8 exact strings, pre-fit; bootstrap status; truncation-curve statement |
| T14 | known mechanism | `IPSI` with X15's known $\pi$: IC equals the Gateaux derivative in the model with $\pi$ fixed (no mechanism term); `LTMLE` with tilt nodes and a known $\pi$ equals the hand-built F1 `Stochastic(density_kind="known")` fit to 1e-12 (X15 E8 pattern) |
| T15 | `CausalStudy` | `IncrementalEffect` on `LongitudinalTreatment` fits through `ipsi`; `ltmle` and `sdr` unavailable with R1/R2; identification text names Assumptions 1-2 (Kim A2-M, A3 under dropout) and "no treatment positivity at tilt nodes" |
| T16 | shipped paths unchanged | replay of the first 5 replicates of every longitudinal study (LTMLE, SDR, MSM, F1, X12): max abs diff 0.0 locally (`float_precision="round_trip"`), `rtol=1e-12` in CI |
| T17 | range | warning and R6 on a law and learner that put a level outside the range |
| T18 (law superseded, see 6.3) | no positivity | on the no-positivity law with `g_bounds=(0.01, 1)` the tilt fit is exact (T1 tolerances); the same law with a label node refuses or warns as shipped |

### 3.3 Mutation controls (monkeypatch; serial; hash-verified backup of `src/cleverly/longitudinal/` and `interventions/` first)

| id | mutation | test that must fail (effect size asserted > 1e-4) |
| --- | --- | --- |
| M1 | drop node 2's mechanism term | T1 IC (Gateaux), T7 estimate |
| M2 | **drop node 2's tilt** ($\delta_2\to1$ in both factor and carried value) | T1 estimate (roadmap acceptance) |
| M3 | tilt factor as $q_t(A_t)/\text{bound}(g_t)$ | T18 |
| M4 | $\delta\leftrightarrow1/\delta$ at node 1 | T1 |
| M5 | $W_t$ in place of $W_{t-1}$ in the mechanism term | T1 IC |
| M6 | $D_t$ in place of $D_t^2$ | T1 IC |
| M7 | carried value at the observed arm instead of the tilted mean | T1 |
| M8 | censoring factor dropped from $W_t$ | T2 |
| M9 | stitched cross-fit (out-of-fold training pseudo-outcomes) | T7 |
| M10 | average of fold means instead of the pooled mean, with unequal folds | T7 |
| M11 | node 2 reads node 1's $\delta$ | T1 per-node plan |
| M12 | survival at-risk mask one node late | T3 |
| M13 | known-mechanism path keeps the mechanism term | T14 |
| M14 | `g_bounds` applied after multiplying the tilt into the product | T18 and a binding-bound law |

### 3.4 `npcausal` pairing (new runner, same container)

`tests/canonical/npcausal_longitudinal_incremental/run_study.R` sourcing a new
`tests/canonical/npcausal_ipsi_adapter.R`, run in the existing `npcausal_incremental` image (no new
Dockerfile; the new R files get their own gated hashes in the new manifest). Exactness conditions,
each asserted by the runner or the smoke:

1. **Folds.** `ipsi()` draws folds internally (line 114) and takes no fold argument. The adapter
   builds a copy of `npcausal::ipsi` whose only change is that one statement replaced by the Python
   assignment (`s <- fold_assignment + 1`), and it stops unless the replaced statement's `deparse`
   equals the pinned text. Precedent: `lmtp_crossfit_adapter.R` replaces only `task$folds`.
   Estimation stays in the pinned body. (Q9.)
2. **Data.** No dropout, end-of-study `y`, every unit at every time, rows id-major and time-minor,
   `id = 1..n` (the `aggregate` calls sort by id).
3. **Treatment design.** `x.trt` is time-blocked: per row, the one-hot of `(time, H_t cell)`, so the
   pooled cell-mean fit equals cleverly's per-node fit.
4. **Outcome design.** `x.out` at time `t` is cleverly's node-`t` outcome design without the current
   arm (Python writes it as wide columns); `ipsi` appends `a`.
5. **Learners** (fallback superseded, see 6.1). `fit = "sl"`, `sl.lib = "SL.cellmeans"` (a runner-defined SuperLearner wrapper:
   cell means, unseen cell -> training mean; reuse X4's G2 wrapper if merged) against
   `tests`' `CellMeans`; the runner asserts the SuperLearner coefficient is exactly 1.
6. **One call per `delta`** (superseded, see 6.8: one full-grid call per fold mode).
7. **SE** (superseded, see 6.8). compare per-unit centred IC, then SE after the `sqrt(n/(n-1))` factor [A3: the shipped
   convention].

Gates: **G1** (blocks before declaration): 3 replicates on the S1 law at `n_folds` 2 and 5,
`|estimate|` and max per-unit IC difference below 1e-10, SE below 1e-10 after the factor. **G2**:
the same on the T1 exact law. Failure: diagnose first; never loosen.

### 3.5 Registered studies

Laws (exact enumeration over binary cells, so every truth is a finite sum; design test asserts
truths to 1e-12 against `functional_ipsi` on a discretised copy):

- **Law A** (S1 primary): section 0 probe law ($T=3$, $H_1=W$, binary $L_2,L_3$, continuous
  $Y=\mu(\text{cell})+N(0,1)$).
- **Law A0** (sharp null): law A with $\mu$ free of $A_1,A_2,A_3$ and $L_t$ free of $A_{t-1}$, so
  $\psi(\delta)$ is constant and the mechanism term is identically zero.
- **Law Aw** (power): law A with every treatment coefficient in $\mu$ scaled by $c$, $c$ chosen in
  the design test so the exact-law power of $\psi(1.5)-\psi(1)$ at $n=2,000$, $\alpha=0.05$, lies in
  $[0.80, 0.90]$ (from the exact contrast, its EIF SD, and $n$; F1 lesson).
- **Law Ax** (no positivity; superseded, see 6.3): $T=2$ variant with $\pi_t\in\{0.01,0.99\}$ in some cells.
- **Law C** (S2): law A plus dropout after each $A_t$, $\omega_t\in[0.85,0.97]$ depending on history.
- **Law D** (S2 survival): binary absorbing $Y_t$, hazards in $[0.05,0.30]$, dropout as law C, one
  competing cause in its own cell.

| field | S1 `longitudinal-incremental` (paired) | S2 `longitudinal-incremental-dropout` (unpaired) |
| --- | --- | --- |
| base | Kennedy (2019) Thm 3, Alg 1 | Kim et al. (2021) Thm 5.1, Alg 1 |
| primary rows | law A; $\delta\in\{0.5,1,2\}$; `ey_regimen[...]`, `ate_regimen[odds x2 vs natural course]`, `ate_regimen[odds x0.5 vs natural course]`; `n_folds` 2 and 5 paired, 1 unpaired | law C end of study and law D risk at horizons 1-3; same plans; `n_folds` 1 and 5 |
| truth | exact finite sums, constant | same |
| n / replicates | 2,000 / 1,000 (MC SE of 95 % coverage 0.0069; bias MC SE about $2.37/\sqrt{2000}/\sqrt{1000}=0.0017$) | 2,000 / 1,000 |
| learners | `CellMeans` (saturated, consistent on the law) both sides | `CellMeans` |
| reference | `npcausal` 0.1.0 at 56a5ac11, adapter of 3.4 | none |
| property cells | `interval_calibration` (+ shrunken-SE and noise controls); `type_i_error` (law A0, $\delta=2$ vs 1); `power` (law Aw); `root_n` (n 500 / 2,000 / 8,000); `simultaneous_coverage` (9-point grid `geomspace(0.25, 4)`); `per_node_and_mixed` (plan $(2,0.5,1.5)$ and tilt-then-static); `known_mechanism` (law A with $\pi$ declared known); `no_positivity` (law Ax); controls without verdict: `mechanism_term_dropped` (IC without the Lemma 3 term; exact-law coverage limit computed in the design test, SD ratio 0.61-0.83 by the probe, so it must fail), `no_double_robustness` (constant $\hat\pi$, correct $\hat m$: exact-law bias limit computed, reported) and its mirror (correct $\hat\pi$, constant $\hat m$: gated absolute bias at n 2,000 and 8,000, X4 6.8 rule) | `interval_calibration` (law C, law D per horizon); `simultaneous_coverage` over plans x horizons (Kim Thm 5.1); `competing_cause`; `weighted`; `clustered` (200 clusters of 10, grouped folds); `msm_log_delta` (identity link); control `censoring_dropped` (no verdict) |
| margins | `Margins()` defaults, declared before the run | same |
| seeds | two unused seeds each, checked against the register | same |
| publication | `gated` | `gated` |
| red-cell policy (declared in the record commit before any run) | a red primary truth row or a red paired row blocks the merge and gets a diagnosis. A red property cell that reads as finite-sample is re-registered `reporting` with an owner row before any re-run. No budget, margin, law or learner moves after a verdict. Controls carry no verdict | same |
| budget | smoke `--replicates 4`, time single-process, then declare. Estimate: Python under 1 CPU-h (cell means, 3 fold modes); R about 24 SuperLearner fits per replicate and fold mode, about 2-4 CPU-h | Python about 3-5 CPU-h |

Existing studies: none move (T16). `npcausal-incremental` and `npcausal-stratified-incremental`
are untouched (point `TMLE` path unchanged; the shared incremental refusal string moves only if R3
generalises it, which changes no number).

---

## 4. Ordered checklist

### Phase A: start
- [ ] A1 After X14 merges: `git fetch && git merge origin/main` (X12, X13, X15, X17, X29, X16, X30,
      X4, X14 all in). Confirm the branch is clean against main (stacked-branch trap).
- [ ] A2 Worktree venv; assert `cleverly.__file__` is under the worktree.
- [ ] A3 Verify: X4's merged names (`_SequentialEstimator` or sibling functions, in-fold recursion,
      per-fold slabs, config field, bootstrap status name, R3/range helpers, `SL.cellmeans`); X12's
      tilt hook on `_node_numerator` and the `RiskRatioTilt` node kind; X15's LTMLE known-mechanism
      keywords; the shipped SE convention; parameter-name builders. Read the **published** Kennedy
      (2019) and Kim et al. (2021) (JCI is open access) and record journal locators; check that
      Theorem/Lemma/Algorithm numbers and the Algorithm 1 text match arXiv (memory: preprint and
      published locators differ). If Kennedy's published PDF is unobtainable, keep arXiv v3
      locators with the existing "published locators were not read" sentence. Record in
      `X19-progress.md`.
- [ ] A4 Baseline fast suite.

### Phase B: engine
- [ ] B1 `regimen.py`: `odds_tilt` node, resolution, broadcast and list shorthand, R3/R4 plumbing.
- [ ] B2 `longitudinal/ipsi.py`: recursion, EIF, in-sample and training-fold drivers, pooled mean,
      weights, clusters, survival and competing pseudo-outcomes, diagnostics (2.7).
- [ ] B3 `IPSI` class, `ipsi()`, `IPSIMethod`, exports, config field; R5, R8; range rule R6; MSM
      R7.
- [ ] B4 `LTMLE`: R1 rewrite; known-mechanism translation to F1 known nodes. `SDR`: R2.
- [ ] B5 `CausalStudy`: longitudinal `IncrementalMean`/`IncrementalEffect`; capability rows; sweep.

### Phase C: tests
- [ ] C1 Law modules (3.1) with nonzero assertions.
- [ ] C2 T1-T18. Commit.
- [ ] C3 Mutation proofs M1-M14, serially, after a hash-verified backup.

### Phase D: comparator and studies
- [ ] D1 R adapter and runner (3.4); transcription gate test of the replaced statement; study
      modules, `StudyRecord`s, `REFERENCE_METADATA`, property modules, design tests (truths, power
      floors, control limits), descriptions entries.
- [ ] D2 Smoke to a disposable output; G1 and G2; time it.
- [ ] D3 Declaration commit (budgets, seeds, margins, red-cell policy, reference, control limits).
      Push `agent/beta-x19` (run guard).

### Phase E: runs (once, last, one heavy run on the machine)
- [ ] E1 S1 (Python, R, properties), then S2.
- [ ] E2 LF check, manifest hashes, `python -m tests.studies.evidence.document --slug ...`.

### Phase F: documentation and roadmap
- [ ] F1 Method-evidence pages for S1 and S2; `validation-grid.md`; `technical-reference/index.md`;
      `evidence.md` row (1.4).
- [ ] F2 Technical reference: a section "Incremental interventions over time" in
      `longitudinal-tmle.md` (or a new page, decided by the page's length): Equation (1), Theorem 2
      and the mechanism term, the recursion, the training-fold recursion, conditions (1.3), no
      treatment positivity, not doubly robust, the grid band, range rule.
- [ ] F3 `scope-and-refusals.md`: replace the X19 row; quote R1, R2, R4.
- [ ] F4 User guide: "Estimate an incremental intervention over time" with the smallest working
      example (explicit learners, fast tier); API pages; numpydoc on every new public object;
      `EXAMPLE_TARGETS` entry.
- [ ] F5 `references.md`: rewrite the Kennedy entry (published locators per A3; Algorithm 1,
      Theorems 2-4, Lemmas 2-4); add Kim et al. (2021) with locators; `npcausal` `ipsi.R` line
      locators at 56a5ac11 and the three defects; Kim's code as provenance only.
- [ ] F6 `natural-extension-verdicts.md`: one verdict per step 1-8 of 1.3.
- [ ] F7 `architecture-invariants.md` (2.10).
- [ ] F8 Roadmap: delete the X19 grid row and section; rewrite every `#x19-` link and every "X19"
      mention in `src/`, `tests/`, `docs/` (at least `_REFUSED["incremental"]`, the point
      `incremental.py` docstring if it names X19 [A3 grep]); if the orchestrator adopts Q6, edit
      the F3 row.
- [ ] F9 `python -m tests.prose`, review, `--update`, judge findings in `tests/prose-report.md`.

### Phase H: checks and handoff
- [ ] H1 `ruff format .`, `ruff check .`, mypy.
- [ ] H2 Fast suite `pytest -q -n auto --dist loadgroup` (never beside a run).
- [ ] H3 `nox -s docs`.
- [ ] H4 PR body per `docs/development/pull-requests.md`: new studies and their regeneration
      commands; no existing study moved (T16); the estimator decision; the `npcausal` defects.

---

## 5. Risks and open questions, with proposed decisions

| id | question | proposed decision | why |
| --- | --- | --- | --- |
| Q1 | TMLE or Kennedy's estimator | Kennedy's cross-fitted estimator (2.1); no roadmap row for a longitudinal tilt TMLE (the estimand ships; a TMLE would be an estimator preference) | base result covers it without extension; exact `npcausal` parity; no unproven iteration |
| Q2 | API: `IPSI` class vs `LTMLE(incremental=)` | `IPSI` sibling class | X4 6.12 house pattern; `LTMLE` keywords `alpha`, `max_iter`, `tol` do not apply; R1 points users to it |
| Q3 | mixed and static-only plans inside `IPSI` | support | Kennedy Lemma 2 covers any known $Q$ and Lemma 3 adds terms at tilt nodes only; lets a tilt be contrasted with a static plan on one fit's rows; limits refusals |
| Q4 | `LTMLE` with tilt nodes and a known mechanism | support by translation to known stochastic nodes | X15 C6 over time; one bit-identity test, no new study |
| Q5 | published Kennedy locators unavailable here | A3 obtains them; otherwise arXiv v3 with the stated caveat | memory: never report arXiv locators as journal pages |
| Q6 (decided, see 6.11) | Kim et al. give $E[Y_t^Q]$ for a non-absorbing time-varying outcome, which the F3 future-investigation row treats as missing theory for "additional longitudinal estimands" | out of X19 (the panel has no non-absorbing time-varying outcome). Orchestrator: amend F3 to name Kim et al. for the incremental case, or open a post-beta main row | F3's rule moves an item when a paper supplies the result |
| Q7 | band over the continuum $D$ | grid only; the page says the band covers the grid points | Theorem 4's band over $D$ needs interpolation of a curve the API does not represent |
| Q8 | Kennedy's no-effect test (Section 4.4) | not offered | `npcausal` does not return it; no study; a later row if wanted |
| Q9 | fold injection into `ipsi()` | body copy with one statement replaced and a `deparse` check | the function takes no folds; reproducing R's RNG in Python is fragile |
| Q10 | bootstrap | runs, unlicensed status (X4 Q10) | no study measures it |
| Q11 | default `n_folds` | 10 (house default) | `npcausal` defaults to 2; the pairing passes K explicitly |
| K1 (superseded, see 6.1, 6.2) | empty saturated cells in training folds | identical fallback both sides (training mean); probe: empty mass 1.3e-3 at 1,000 training rows, about 0.04 SE of bias; the design test records it | a consistent learner on the law |
| K2 | X4 or X12 helper names move before X19 | A3 re-reads; plan names roles, not symbols | queue position 12 |
| K3 | `sequential.py` refactor moves LTMLE or SDR numbers | T16 replay; new module `ipsi.py` | no study may move |
| K4 | CI ULP differences | `rtol=1e-12` in CI; bit-exact local only | AGENT-BRIEF CI trap |
| K5 | Kim's code floors $\hat\omega$ at 0.01 and averages fold means | cleverly keeps `g_bounds` on the cumulative censoring product and the pooled mean; stated on the page | parity with the shipped LTMLE and `npcausal` |
| K6 | near-zero comparisons (null law contrasts, mechanism term at $\delta=1$) | named absolute floors; mutations above them | AGENT-BRIEF near-zero trap |

## Orchestrator decisions (2026-10-07)
- Q1: accept the IPSI sibling class (Kennedy's estimator), following X4's pattern. LTMLE(incremental=) points to it.
- Q6: Kim et al. (2021) supply the theory for a non-absorbing time-varying outcome mean under the tilt. If that target is a fixed linear combination of per-time IPSI means that the same estimator already produces (linearity, a standard step), include it in X19 with a study cell. Otherwise amend F3 to cite Kim et al. as the source that closes it and add a main-grid row (beta, right after X19). The reviewer decides.
- A3 must read the published Kennedy (2019) and Kim (2021) before docs; cite arXiv locators explicitly if unavailable.

---

## 6. Revision 2 (binding; supersedes conflicting text above)

### 6.1 Treatment-fit fallback inside the time block (finding 1)

`ipsi.R` 135-139 fits one SuperLearner over every training `(id, time)` row. A `(time, H_t)` cell
that is empty in a training fold therefore falls back to the pooled training mean of `A` over all
times, while `CellMeans` per node falls back to the node-`t` training mean. On law A that breaks
exactness in about 3 % of `K = 2` replicates, and G1's 3 replicates would rarely see it.

- The runner defines two wrappers. `SL.cellmeans.trt` reads the time-block columns of `x.trt` (the
  runner names them) and falls back to the training mean of `A` among rows of the **same time
  block**. `SL.cellmeans` (outcome fits, one time per call) keeps the plain training mean. Both
  match `CellMeans` per node bit for bit in their fallback.
- Self-check: a constructed fold with an empty `(time, H_t)` cell; the Python and R fallbacks agree
  to 1e-12 (a fast-tier transcription test on the Python side, a runner `stop()` on the R side).
- G1 adds one replicate with a forced empty cell (a seed and fold assignment found by the design
  test, recorded in the declaration). G1 then reads: 3 ordinary replicates plus the forced one,
  `n_folds` 2 and 5, 1e-10 on estimate, per-unit IC and SE.

### 6.2 Fallback-read mass in every declared cell (finding 2)

Under a tilt the estimator **reads** counterfactual-arm predictions at held-out rows, so the
training-mean fallback is not only a masked-row path. Held-out mass in unseen node-3 `(H_3, a)`
cells on law A: 4.7e-2 at 250 training rows, 1.8e-2 at 400, 1.3e-3 at 1,000, 2.3e-4 at 1,600
(`_x19_review/fallback.py`).

- The design test computes, for every declared `(law, n, K)` of every cell (primary, `root_n`,
  `power`, `type_i_error`, `simultaneous_coverage`, `per_node_and_mixed`, `known_mechanism`, and the
  S2 cells), the expected fallback-read mass and a bias bound in SE units:
  mass x max(delta, 1/delta)^T x max |fallback - m| / (EIF SD / sqrt(n)). It asserts the bound is
  below **0.1 SE** before the declaration commit.
- `root_n` declares `n_folds = 5`, on the grid **1,000 / 4,000 / 16,000** (cell means are cheap and
  memory is linear in n; ad hoc probes stay at n <= 8,000 while any study runs, and the 16,000 cell
  runs only inside the declared study). If any other cell fails the 0.1 SE bound, raise its n.
  Never relax the bound.
- Correct the `CellMeans` docstring sentence "Only rows the estimator masks away can hit that path"
  in the same PR: under a tilt (and under X12 randomized MTPs) held-out rows read predictions at
  arms unseen in a cell.

### 6.3 No-positivity witness that M3 can fail (finding 3)

T18 and law Ax are rebuilt:

- **T18 law** (exact; the quarter grid extended with a 1/32 cell): one positive-mass cell with
  $0<\pi_t=1/32<0.05$ where the observed arm is the rare one, fitted with `g_bounds=(0.05, 1)`. There
  $q_t(A_t)/\text{bound}(g_t)$ differs from the cancelled form. T18 asserts the IPSI fit is exact
  (T1 tolerances) and that M3 moves the estimate by more than 1e-4.
- **M14 law** (named in 3.1): a mixed plan (label node 1, tilt node 2) whose non-tilt cumulative
  product stays above the lower bound while the product with the tilt factor folded in crosses it
  (tilt factor below one, $\delta=0.25$ at an observed treated row). M14 (bound applied after the
  tilt) must move the estimate by more than 1e-4.
- **Law Ax** (S1 `no_positivity`) has exact 0/1 propensity cells (Kennedy's claim) **and**,
  separately, small-$\pi$ cells ($\pi=0.02$) under the default `g_bounds`. The design test states
  and asserts: at a 0/1 cell the never-observed arm's prediction is multiplied by $\hat q=0$ in the
  carried value and by $A-\hat\pi=0$ in the mechanism term, so the fallback value cannot enter.

### 6.4 Added nonzero witnesses and mutations (finding 4)

| id | mutation | witness and test (effect asserted > 1e-4) |
| --- | --- | --- |
| M15 | the mechanism term's weight $W_{t-1}$ built from tilt factors only (censoring factors $1\{C_s=1\}/\omega_s$, $s<t$, dropped) | T2 IC on the censored law, whose mechanism share at node 2 is at least 0.10 (asserted in 3.1) |
| M16 | label factor dropped from $W_{t-1}$ at a tilt node | T1 gains a **label-then-tilt** plan (static node 1, tilt node 2) |
| M17 | competing risks: continuation $(1-Y^{j}_t)$ instead of all-cause $(1-Y^{\text{any}}_t)$ | T4. Section 2.3 now reads $Z_{t+1}=Y^{j}_t+(1-Y^{\text{any}}_t)\bar m_{t+1}$, the shipped `sequential.py::_pseudo_outcome` rule, confirmed at d7727727 |
| M18 | unweighted treatment regression under `weights=` ($\pi$ of $P_0$ instead of $P_w$) | T5 with weights correlated with $A$ given $H$ (asserted: weighted and unweighted $\pi$ differ by more than 0.05 on some cell) |

### 6.5 `LTMLE` with a known mechanism inherits `g_bounds` (finding 5)

Q4 stays: `LTMLE` with tilt nodes and a known $\pi$ at every node is translated to F1
`Stochastic(density_kind="known")` nodes. That route computes numerator x 1/bound(denominator)
(X12 6.14), so it estimates a truncated functional where the bound binds and needs positivity at
tilt nodes. Decisions:

- The page states this and points users with a known $\pi$ to `IPSI`, which keeps the cancelled
  form and the known-$\pi$ IC (no mechanism term).
- T14 adds the 6.3 binding law: IPSI with known $\pi$ equals the functional to 1e-12; translated
  `LTMLE` differs by more than 1e-4 where the bound binds, and equals IPSI to 1e-12 on a law where
  it does not.
- The cancelled form inside translated `LTMLE` nodes (the review's alternative) is not the default:
  it would change the shipped F1 factor convention for one node kind. It stays the implementer's
  fallback only if the translation cannot carry the bound as described.

### 6.6 Kennedy's Algorithm 1 averages fold means too (finding 6)

Sections 1.3 and 2.4 quote both texts. Kennedy Section 4.2 writes
$\hat\psi(\delta)=\frac1K\sum_kP^k_n\{\varphi(Z;\hat\eta_{-k})\}=P_n\{\varphi(Z;\hat\eta_{-S})\}$, an
identity at equal fold sizes, and Algorithm 1 ends "set $\hat\psi(\delta)$ to be the average of the K
estimators"; Kim's (6) is the same. The package uses the pooled form
$P_n\{\varphi(Z;\hat\eta_{-S})\}$: it is the form of Theorem 3's statement and of `npcausal` line
208. The two differ by $\sum_k(n_k/n-1/K)P^k_n\varphi$, which is $O(1/n)$ under balanced folds. The
page states the choice and that grouped cluster folds can be unequal. M10 stays.

### 6.7 Proof source for Lemmas 2-4 (finding 7)

Kennedy Appendix 8.2 omits the proofs of Lemmas 2-3 ("lengthy ... forthcoming paper"). Step 2 of
1.3 (mixed plans), the F5 `references.md` entry and the F6 verdicts cite **Kim et al. (2021)
Appendix F, Lemmas F.2-F.5** (proved; "intervention distribution completely general") as the proof
source, with Kennedy Lemmas 2-4 as the statements.

### 6.8 `npcausal` pairing details (findings 8, 9)

- **One full-grid call per fold mode** replaces one call per $\delta$. `est`, `se` and `calpha` are
  correct for $k>1$. The returned `ifvals` are `raw - est.eff` recycled column-major; the runner
  un-recycles exactly: entry $(i,j)$ had `est.eff[((j - 1) * n + i - 1) %% k + 1]` subtracted, so
  the runner adds that back and subtracts `est.eff[j]`. A runner check confirms
  `sd(raw[, j]) == res.ptwise$se[j]` to 1e-12 per column (the point runner's self-check). This cuts
  the R refits and the 10,000-draw multiplier loops by about $k$.
- **SE.** `res$se` and `res.ptwise$se` are `sigma = sd(ifvals)`, an IC SD (lines 212, 243). Compare
  cleverly's SE with `sigma / sqrt(n) * sqrt((n - 1) / n)` [A3: the shipped convention].
- **`calpha`.** With the full-grid call, `calpha` is the sup over `delta.seq`; S1 reports it beside
  cleverly's critical value for the same grid (report only; random draws).
- **The copied function.** `environment(copy) <- asNamespace("npcausal")`. The adapter asserts that
  the deparse of the **whole** body, with the one replaced statement restored, equals the deparse of
  the pinned `npcausal::ipsi` body.
- **Kim transcription (T9).** Kim Algorithm 1 overloads $M_s$: step 4a regresses $M_{s+1}$ and step
  4b defines $M_s$ as the augmentation term. T9 transcribes the code's split (regression target =
  the Appendix E.1 recursion `M.tp1`; augmentation = step 4b `M.t`; step 5 sums `cumW * M.t`). The
  page records the overload. The review checked algebraically that Kim Theorem 4.1 telescopes to the
  2.3 form.

### 6.9 Study specifics (finding 10)

- `clustered` (S2): a shared cluster effect in $L_2$ and $Y$ chosen so that an iid-unit SE
  under-covers; the design test computes the iid-SE coverage limit (witness) and asserts it is below
  0.90.
- `weighted` (S2): weights correlated with $Y$ given $H$ (informative), so the weighted truth differs
  from the unweighted truth by more than 1 SE at n 2,000 (asserted in the design test).
- `no_double_robustness` control: "correct $\hat m$" means the recursion's limit under the constant
  $\hat\pi$ (the $m_t$ the pseudo-outcome regressions converge to when the carried values use the
  wrong $\hat\pi$). The bias limit is computed from that limit on the exact enumeration.
- Survival: the one-step risk curve can be non-monotone across horizons. The page says so beside the
  range rule (2.6); X14 owns monotone curves.

### 6.10 Refusal and API text (finding 11)

| id | message (replaces section 2.9) |
| --- | --- |
| R3 | the shared function takes the subject label (`treatment 'A'` at a point fit, `node 'A2'` over time): `"an incremental propensity-score intervention tilts the *odds* of treatment, which names two arms; {subject} has {k} ({levels}). Kennedy's binary odds multiplier alone does not select a multinomial policy. This API has no declared multi-arm tilt; one odds per contrast or a cost-based reference policy defines a different intervention with its own influence function."` [A3: list the pinned tests of the point string that the `{subject}` form touches] |
| R4 | `"regimen {label!r} sets node {node!r} by {kind}. IPSI estimates no density ratio for a modified treatment policy or a risk-ratio tilt, so a plan that mixes them with an odds tilt has no estimator here. Fit plans of those nodes alone with LTMLE or SDR"` |

- `reference=`: the label must be among `regimens`; IPSI adds no plan implicitly. `reference=None`
  behaves as in `LTMLE` [A3]. The docstring says that under dropout $\psi(1)$ is the natural course
  with dropout prevented, not the observed mean, and the example lists `Incremental(1.0)`
  explicitly.
- Docs disambiguate `IPSI` (Kennedy's odds tilt) from `lmtp::ipsi` (the risk-ratio tilt, cleverly
  `RiskRatioTilt`) in the class docstring, the user guide and `references.md`.

### 6.11 Q6 decided: repeated-outcome curves are X32, not X19 (finding 12)

- X19 docs (F2 technical reference, F4 user guide) state in one sentence each: "A mean of a
  non-absorbing outcome $Y_t$ under a tilt is the end-of-study estimand on the panel truncated after
  node $t$, with $Y_t$ as the outcome and earlier $Y_s$ as covariates (Kim et al. 2021, Theorem 3.1
  at that $t$)."
- F8 roadmap edits add:
  - **F3 amendment**: cite Kim, Kennedy and Naimi (2021) Theorems 3.1, 4.1 and 5.1 as the source that
    closes the incremental case of a non-absorbing time-varying outcome, with a pointer to X32.
  - **New main-grid row X32 "Repeated-outcome curves"** at priority 1.16, directly after X19
    (X22, X21 and X26 move to 1.17, 1.18 and 1.19; IDs and anchors unchanged). Readiness:
    "published support for the incremental case; fixed-dimension stack for static and dynamic
    plans". Dependency: "X19". Section text:

    > `LongitudinalData` reads `outcome=[...]` only as an absorbing event. X32 adds a declaration
    > of a non-absorbing outcome $Y_t$ at each node and the curve $t\mapsto E[Y_t^{Q}]$ over a
    > declared set of horizons.
    >
    > | item | contract |
    > | --- | --- |
    > | base | Kim, Kennedy and Naimi (2021), *J Causal Inference* 9(1):302-344, Theorems 3.1, 4.1 and 5.1 (tilts, dropout, joint process over $(\delta,t)$). For static and dynamic plans each horizon is the shipped end-of-study estimand on the panel truncated after node $t$, and the curve is their fixed-dimension stack |
    > | estimators | one backward pass per horizon seeded at $Y_t$, with earlier $Y_s$ in the history; `IPSI`, `LTMLE` and `SDR` each fit the declaration or refuse it by name |
    > | inference | a joint band over plans x horizons from the stacked IC |
    >
    > Acceptance:
    >
    > - exact-law witnesses with a non-absorbing outcome that returns to zero, so an absorbing
    >   reading fails;
    > - a mutation control that treats $Y_t$ as absorbing;
    > - a truth-calibrated registered study. Kim's code is unpinned, so no paired comparator exists.
  - ID check (2026-10-07): X32 appears in no roadmap revision and in no plan; X31 is reserved by X12.
    The tracker lists "12b X32? repeated-outcome curves"; the orchestrator confirms the ID there.

### 6.12 Checklist deltas

- A3: also read Kim et al. JCI (the local `_x19_kim2021_jci.pdf` is empty); confirm X4's
  `SL.cellmeans` and whether it can take a time-block fallback.
- B2: the competing pseudo-outcome per 6.4; the pooled-mean statement per 6.6.
- B3: R3, R4 texts and the `reference=` rule per 6.10.
- B4: the T14 binding-law statement on the translated `LTMLE` route (6.5).
- C1: T18 and M14 laws (6.3); the label-then-tilt plan; weights correlated with $A$ (M18); the
  censored-law mechanism share at node 2.
- C2/C3: M15-M18; T9 per 6.8; the `CellMeans` docstring fix (6.2).
- D1: the `SL.cellmeans.trt` time-block fallback and its self-check (6.1); the full-grid call with
  the un-recycle and the whole-body deparse check (6.8); the design-test fallback bound in every
  cell and the `root_n` grid 1,000 / 4,000 / 16,000 at `n_folds = 5` (6.2); the cluster and weight
  witnesses and the `no_double_robustness` limit (6.9).
- D2: G1 with the forced empty-cell replicate (6.1).
- F2/F4: the truncation sentence (6.11); the non-monotone survival sentence (6.9); `IPSI` versus
  `lmtp::ipsi` (6.10); the `LTMLE` known-mechanism bound statement (6.5).
- F5/F6: Kim Appendix F as the proof source (6.7); both fold-average texts (6.6).
- F8: the F3 amendment and the X32 row (6.11).

## 7. Review disposition

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 pooled treatment fallback breaks exact pairing | HIGH | adopted: time-block fallback wrapper, self-check, forced empty-cell replicate in G1 | 6.1 |
| 2 fallback bias at small n; `root_n` K | MEDIUM | adopted: 0.1 SE bound in every cell, `root_n` 1,000 / 4,000 / 16,000 at K 5, docstring fix | 6.2 |
| 3 T18 blind to M3; law Ax positive | MEDIUM | adopted: binding small-$\pi$ cell, named M14 law, exact 0/1 plus small-$\pi$ cells | 6.3 |
| 4 missing witnesses (M15-M18) | MEDIUM | adopted; the competing rule confirmed in `sequential.py::_pseudo_outcome` | 6.4 |
| 5 translated `LTMLE` inherits `g_bounds` | MEDIUM | adopted (state and test; keep the F1 convention) | 6.5 |
| 6 Kennedy also averages fold means | LOW | adopted | 6.6 |
| 7 Lemma proofs omitted by Kennedy | LOW | adopted: Kim Appendix F as the proof source | 6.7 |
| 8 Kim $M_s$ overload | LOW | adopted | 6.8 |
| 9 `npcausal` SE, `calpha`, copy checks | LOW | adopted: full-grid call with exact un-recycle | 6.8 |
| 10 study specifics | LOW | adopted | 6.9 |
| 11 refusal and API text | LOW | adopted | 6.10 |
| 12 Q6 | decision | adopted: X32 row after X19, F3 amended, truncation route documented | 6.11 |

No finding was rejected.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.
