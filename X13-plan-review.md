# X13 plan review

Reviewer: opus (high effort), 2026-10-03. Plan: `X13-plan.md` revision 1 plus the orchestrator decisions.
Code read at `cleverly-tmle-beta-x13` f71548ce and `cleverly-tmle-beta-x25` b8cc5244. Sources read:
`_x13_survtmle/` (`makeDataList.R`, `censoring_estimate.R`, `iterated_mean_estimate.R`, `checkInputs.R`,
`DESCRIPTION`), `_x13_tmle3_tmle3_Spec_survival.R`, `_x13_benkeser2018.txt`, `_x18_diaz.txt` page 850,
`X12-plan.md`, `F1-plan.md`. Probes: `_x13_review_probe.py`, `_x13_review_probe_b.py` (this folder).

Verdict: the held-node core is sound and it reuses the engine as claimed. Revise before
implementation. Finding 1 invalidates the binning contract, D3, the S4 cell and one witness. Finding 2
makes the default grid crash on today's engine. Findings 3 and 4 settle D5 and the X12/F1 policy
composition under the generous rule.

## Verified, no change needed

| claim | evidence |
| --- | --- |
| integer-grid censoring map $C_k=1\{C\ge k\}$ and event-before-censoring match `survtmle` | `censoring_estimate.R`: `include` drops failure rows at their failure time, so events come first. The model is predicted at `t-1` and `G_dC[t==1] <- 1`, so a unit censored at $t$ is observed event-free through $t$. `iterated_mean_estimate.R`: the regression at $t$ excludes only `C.(t-1)==1` |
| clever covariate and IC equal the shipped telescoping form | `G_dC` at row $t$ is $\prod_{s<t}(1-\lambda_C(s))=P(C\ge t)$, which is cleverly's $\prod_{s\le t}c_s$. Benkeser et al. (2018) Section 4 $H_k$ has no later treatment factor |
| two-$\varepsilon$ `survtmle` fluctuation vs per-arm fluctuation | the per-arm clever covariates have disjoint support, so the joint logistic score separates by arm. The remaining unmatched setting is covariate vs weighted-intercept submodel, as the plan declares (R-d) |
| held vs copied-column identity can be bit-exact | `CellMeans.fit` computes `bincount(weights*target)/bincount(weights)`. With `target==1.0` the two sums are the same floats, so the copied fit's $g_t$ on followers is exactly `1.0`, weighted or not. The censoring design's duplicate blocks leave the cell partition unchanged |
| `survtmle` 1.1.1 mean/glm path on R 4.5.2 | `NeedsCompilation: no`. The `if (class(x) != ...)` conditions that can fail under R >= 4.2 sit on the SuperLearner and hazard paths (`censoring_estimate.R:139,163`, `hazards_estimate.R:166,198`, `treatment_estimate.R:54`). On the glm path each condition has length one (`unique(class(m) %in% ...)`). `fast_glm` falls back to `glm` if `speedglm` errors. Feasible; keep A3 and the GitHub fallback |
| multi-arm and competing-risk recursion in `survtmle` | `checkInputs.R:47` refuses more than two `trt` values. `Q_j,t = N_j,t-1 + (1-NnotJ-N_j)*pred` is cleverly's $Z=Y_j+(1-Y_{\text{all}})Q_{t+1}$ |

## Findings

### 1. Critical: the interval-binning rule is not exact, D3 is wrong, and S4 will fail

**Evidence.** Plan 2.3 claims that with $C_k=0$ for a censoring inside $(g_{k-1},g_k)$ the rule "is
exact" under within-interval independent censoring. It is not exact. An event unit in interval $k$
has an unobserved $C$ ($C>T$ only), so it counts as observed at node $k$ even when $C<g_k$. A
censored unit with $C<g_k$ is removed. So the discrete censoring indicator depends on the order of
$T$ and $C$ within the interval, and the discrete hazard is biased upward. One interval, $T\sim$
Exp(0.3), $C\sim$ Exp(0.2), $g_1=1$, 4,000,000 draws:

| rule | estimate of $P(T\le 1)$ |
| --- | --- |
| truth $1-e^{-0.3}$ | 0.2592 |
| plan rule ($C_1=0$ if censored inside) | 0.2803 |
| "observed through the interval" rule | 0.2362 |

Both rules are off by about 0.02, which is larger than the SE at $n=2000$. The roadmap's "tie that
the grid cannot order" is this case: a censoring strictly inside an interval that holds events
cannot be ordered against those events. D3 says the case has no instance, and that is false. The
governing source has no such case. Benkeser et al. (2018) Section 2.1 is visit-based. Attendance
$A_k$ (the censoring) is recorded at visits, and an endpoint is "observed at or before the kth
visit". So censoring sits on the grid, and the event is coarsened to its interval. The rule is exact
when every censoring time is a grid point or later than $g_K$. In that case $C_k=1\{C\ge g_k\}$ is
known for every unit, including event units, because $C\ge T>g_{k-1}$ and $C$ is on the grid, which
gives $C\ge g_k$.

**Required change.**
- Rewrite the 2.3 censoring bullet and contract step 5. Events at any time are binned by
  $g_{k-1}<T\le g_k$. A censoring time must be a grid value or greater than $g_K$. Name the condition
  as Benkeser's visit structure.
- Add a refusal R11. On `ftype==0`, a time in $(0,g_K]$ that is not a grid value raises `DataError`,
  naming the count, an example, and the remedy (declare the grid at the visit times). This is the
  roadmap's tie refusal. Delete D3, or invert it.
- Do not add an opt-in approximate mode. CLAUDE.md says to refuse rather than return an
  approximation to a different estimand.
- Redesign S4 with continuous event times and visit-based censoring on the grid (for example, dropout
  at a visit with an $(A,W)$-dependent probability). The closed-form truth is then exact.
- Replace the 3.2 "interval binning" witness with three tests: (a) the R11 refusal; (b) an exact
  hand table with on-grid censoring and off-grid events; (c) a monkeypatched floor-binning mutation
  ($T$ assigned to node $k-1$ when $T<g_k$) that misses (b).
- Integer times on the default grid always satisfy the condition, so S1 and S2 are unaffected.

### 2. High: a constant censoring node crashes the shipped engine, and node 1 is constant on every default grid

**Evidence.** On the integer grid $C_1=1\{C\ge 1\}\equiv1$ because R1 makes every time at least 1.
`fit_mechanism` calls `cross_fit_companion` on that constant target. `fit_learner` has no
single-class guard. `predict_mean` handles one class only at prediction time. Probe
`_x13_review_probe.py` uses a wide survival fit, `LogisticRegression` mechanisms and an all-ones
`C1`. The shipped engine raises
`ValueError: This solver needs samples of at least 2 classes in the data, but the data contains only one class`.
The same data with a varying `C1` (`_x13_review_probe_b.py`) fits. So every `TimeToEvent` fit on the
default grid with a standard classifier crashes with a non-refusal exception. Sparse integer nodes
with no censoring do the same. R-c and A1 leave this as "verify". `survtmle` hard-codes `G_dC=1` at
`t=1` and uses a `noCens` class when no censoring is observed.

**Required change.** Make this a design decision, not an A-step. In `fit_mechanism`, a censoring node
whose at-risk rows are all retained gets the factor exactly 1. It fits no learner and has an empty
diagnostics tuple, as the held treatment node does. Record it as an omission in the nuisance report
(see finding 6). Under cross-fitting, decide whether the test applies to the eligible sample or to
each training fold, and state the choice. A training fold with no censoring while the sample has
some is the same crash. Add tests: the default integer grid with `LogisticRegression` fits; a
wide-path fit with an all-ones censoring column fits; a mutation that forces a learner fit on the
constant node fails. State the `survtmle` parity (`G_dC[t==1]=1`) in the contract.

### 3. High: D5 should support the baseline treatment with an end-of-study outcome, not refuse it (delete R6)

**Evidence.**
- The design is the same held-node design. Identification step 1 and `fit_mechanism`'s held branch do
  not depend on the outcome type, and the shipped end-of-study recursion is unchanged.
- The plan contradicts itself. Test 3.1 "reductions: event only at the last node = end-of-study fit
  (re-pinned on the held design)" needs a held end-of-study fit. `longitudinal-tmle.md:205` pins that
  reduction bit for bit.
- Without $L_t$ the design reduces exactly to the shipped point TMLE with `delta=`, with
  $\Delta=C_K$. With saturated nuisances $\prod_t c_t(A,W)=P(\Delta=1\mid A,W)$, and every
  $Q_t=E[Y\mid A,W,\Delta=1]$. So the telescoping IC
  $\sum_t H_t(Q_{t+1}-Q_t)+Q_0-\psi$ leaves only the $H_K(Y-Q_K)$ term, which is the point-TMLE IC.
  This is an indicator and missing-outcome reduction, which is a standard step.
- With $L_t$, R6's advice ("use TMLE with `delta=`") is wrong. The point TMLE cannot condition
  censoring on post-baseline $L_t$, and the held longitudinal fit can.

**Required change.**
- Delete R6. A `str` treatment with a `str` outcome takes $K$ from `censoring=`, else from
  `time_varying=`, else $K=1$. Refuse only when the two lengths disagree.
- Add exact-law tests: (a) held end-of-study = copied-column end-of-study, estimate and IC; (b) with
  no $L_t$, held end-of-study = `TMLE(..., delta=)` with $\Delta=C_K$, estimate and IC to 1e-12.
- Add an evidence row that names the shipped end-of-study study plus the identity as coverage. No new
  study cell is needed under the generous rule. Optionally add one interval-calibration cell to study
  A.
- `TimeToEvent` stays survival-only. Its input has no end-of-study outcome.

### 4. High: the held design under X12 MTP and F1 stochastic policies is unspecified, and R9's "broadcast" is wrong for both

**Evidence.**
- R9 accepts "a `DynamicRegimen` with one node ... broadcast to every node". Today a single callable
  is broadcast to $K$ nodes and re-evaluated on each node's history: `regimen.py` `_nodes` returns
  `(plan,) * n_times`, and `DynamicRegimen.assignment` calls the rule on `history_frame(time)` at
  every node. So:
  - a rule that reads $L_t$ can assign different arms at later nodes;
  - R9's literal trigger ("more than one node") refuses the natural one-rule form, because
    `resolve_regimens(spec, n_times=K)` builds $K$ nodes.
- F1 (`F1-plan.md` 2.2-2.3) multiplies $q_t$ at every policy node. A broadcast `Stochastic` node
  makes $K$ policy nodes, so the numerator becomes $q(A_1\mid W)^K$. The result is a silent wrong
  estimand.
- X12 (`X12-plan.md` 2.x) puts the shifted dose in the plan at MTP nodes, and the follower test at a
  held node compares it with the observed copy. Either nobody follows, or each held node becomes an
  MTP node with its own ratio and a duplicate dose column in `outcome_design`.
- `_encode_node_treatment` level-codes the node-1 column, so a continuous baseline dose is refused or
  binned.
- `lmtp` with `trt` of length 1 (`R/density_ratios.R` `stack_data`) is a native point-treatment
  survival MTP. That makes this a parity item with a pinned comparator.

**Required change.** Define a held node as an *identity node*:
- Its plan value is the observed node-1 value on rows still in the study. It is not the regimen's
  value.
- Its factor is 1 in both the numerator and the denominator.
- It is never a policy or MTP node, and it contributes no block to any mechanism or outcome design.
- Resolve regimens on a held design with `n_times=1`. Evaluate node 1 once, on `history_frame(1)`.
  Static and rule plans then copy the assigned code forward, which equals the observed code on
  followers. Policy and MTP plans copy the observed code.
- Rewrite R9 to refuse only a multi-node `Regimen` whose arms differ, or a multi-node
  `DynamicRegimen` passed explicitly.
- Support an F1 policy and an X12 MTP at node 1 of a held design (generous rule, `lmtp` parity).
  Tests: an F1 point-mass collapse on a held survival law equals the held rule fit bit for bit (F1
  T6a pattern); a held stochastic-policy Gateaux test with censoring; a held MTP on a discrete dose
  equals the copied-column MTP fit with identity policies at the later nodes; a mutation that makes
  held nodes policy nodes fails. If the implementer defers MTP because of the continuous storage,
  refuse it explicitly with a named reason and add a roadmap row. Do not leave it unspecified.

### 5. Medium: held-node names and identification surfaces are unspecified

**Evidence.**
- `LongitudinalTreatment.__post_init__` runs `tuple(self.treatment)`, so `"arm"` becomes
  `('a','r','m')`. The plan says only "a `str` declares one baseline treatment".
- `from_frame` builds `treatment_names` of length $K$ and calls `_refuse_duplicates(wanted)`.
- About ten sites index `data.treatment_names[time-1]`: fold-support messages, the nuisance-row
  names, `_check_categorical_fold_support`, and `encode_assignment` errors.
- `study.py:_identify_longitudinal` builds `history` from `treatment_names[: time - 1]` and passes
  `BackdoorMeanContrast(treatment=tuple(design.treatment))`. The identification report would claim
  $K$ treatment decisions with growing adjustment sets.

**Required change.**
- State the container fields: for example `treatment_names=(name,)*K` with a `held` flag, or one name
  plus `n_decisions=1`.
- List every reader that changes: the design `__post_init__`, `_check_prepared`, the identification
  `history` (one decision, adjustment `baseline` plus `L_1`), messages, and `summary()`.
- Add the held-node rule to `docs/architecture-invariants.md`: no mechanism model and factor exactly
  1; one design block per *decision*. Its mutation test is in 3.2.

### 6. Medium: assessment reports would show a perfect model at every held node

**Evidence.** `validation/longitudinal.py:_longitudinal_nuisances` emits one treatment row per node
from `mechanism.treatment_observed[time-1]`. With the plan's one-hot `treatment_observed`, a held node
reports log loss 0, AUC 1 and perfect calibration for a model that was never fitted. The same holds
for constant censoring nodes after finding 2.

**Required change.** Emit a `LongitudinalNuisanceOmission` per held node (and per constant censoring
node), with a reason constant, in place of a model row. Add a test in the e2e module. Check
`summary()` per-node positivity lines for the same artifact.

### 7. Medium: `survtmle` pairing details

**Evidence.**
- `censoring_estimate.R` predicts at `t-1` and warns "this will fail if t enters model as a factor".
  The plan's "fully time-interacted `glm.ctime`" cannot use `factor(t)`.
- The estimation rows (`makeDataList.R` `rankftime`) exist only at observed unique `ftime` values. A
  gap time has no rows, and its indicator coefficient is not estimable.
- `survtmle` has no RMST. Its initial (plug-in) estimate needs `Gcomp=TRUE` or a second call. It
  targets one `t0` per call (`timepoints()` refits).

**Required change.**
- Write the formula as numeric indicators, `I(t==1)*(trt+W1+W2) + ... + I(t==K-1)*(...)`. Assert in
  the runner that every grid time has estimation rows. Keep the first-replicate per-node refit check.
- Mark `rmst(·,5)` and the RMST contrast as unpaired, property-only rows.
- State how the R runner gets the initial estimate for the targeting witness.
- State that S1 fits horizons 1..5, because `rmst(·,5)` needs $F(1..4)$, and reports $\{1,3,5\}$.

### 8. Medium: on a grid, RMST is the RMST of the discretized time

**Evidence.** $\sum_k(g_k-g_{k-1})S(g_{k-1})$ is $E[\min(\tilde T,g_m)]$ with $\tilde T$ the grid
ceiling of $T$. For a continuous $T$ (S4, or binned input) it is not $\int_0^{g_m}S(u)\,du$, which it
overstates. The shipped `rmst` allows $\tau$ up to $K+1$. R7 limits the grid path to grid times, so
the default integer grid loses $\tau=K+1$.

**Required change.**
- Define the grid RMST in the contract and docs as the RMST of the grid-discretized event time. It
  equals $\int S$ only when events fall on grid points.
- State the $\tau$ range on the grid path. Either refuse beyond $g_K$ with the reason, or accept
  $g_{K+1}$ only on the default integer grid for parity with the wide path. Pin with a unit-grid test
  that the grid `rmst(g_k)` equals the wide `rmst(k)`.
- Decide whether the `rmst_regimen[... @ t=...]` name carries $m$ or $g_m$ (D2 says node index), and
  show $g_m$ in `to_frame()`.

### 9. Medium: the roadmap's "refuse an event time outside the grid" is dropped without a decision

**Evidence.** Roadmap X13 part (b): "must refuse an event time outside the grid". Plan 2.6 treats
events beyond $g_K$ as administrative end and does not refuse them. The reason (`survtmle` `t0`
semantics) is defensible, but the plan records no decision.

**Required change.** Add a decision D7 with the reason and the `survtmle` citation
(`makeDataList.R`: prediction rows `1:t0`, and `ftime` past `t0` gives no event by `t0`). Reword the
acceptance accordingly in the PR body. A time at or below zero stays refused (R1).

### 10. Medium: `to_time_to_event()` in node units breaks the round trip on a declared grid

**Evidence.** Plan 2.1 returns `(time, event)` in node units. The roadmap's round-trip condition is
"a law whose event times sit on the grid", which includes declared grids such as `[30, 60, 90]`. A
node-unit inverse returns `1, 2, 3`.

**Required change.** Return grid values $g_k$. A censored unit returns its last observed grid value,
and an administratively event-free unit returns $(g_K, 0)$. Round-trip tests run on both the
integer and a declared unequal grid, with censoring times on the grid (finding 1).

### 11. Low: contract step 1 mis-cites Díaz et al. (2023) page 850

**Evidence.** `_x18_diaz.txt` page 850: "(L_k, A_{1,k}) and Y become degenerate for k > t" refers to
variables after loss to follow-up, not to a treatment node fixed at the baseline value. Benkeser et
al. (2018) Section 2.1 and 2.3 already has one baseline treatment $T$, so no reduction is needed for
the no-$L_t$ case.

**Required change.** Cite Benkeser Section 2.3 directly. For the wide path with $L_t$, cite Díaz et al.
(2023) Definition 1 with the identity policy $d_t(a_t,h_t)=a_t$ at the later nodes (density ratio 1).
That is also the composition finding 4 needs.

### 12. Low: stale symbols and an impossible cell size

- `_design_kind` in plan 2.2 is `bootstrap_design_kind` (`estimator.py:3149`). `msm.py:_design_kind`
  is unrelated, and the implementer must not edit it.
- `unequal_cluster_plugin` (plan 2.7) does not exist at X25 HEAD. Only `few_cluster_plugin` (below 10
  clusters) exists in `_inference_status.py`. Re-read after the merge.
- "60 equal clusters" at $n=2000$ is impossible (33.3 per cluster). Use 40 or 50 clusters, or
  $n=1800$.

### 13. Low: exact-law identity test details

- The three-arm law needs `CellProbabilities` (`tests/discrete_law_longitudinal_multivalue.py`).
  `CellMeans.predict_proba` is binary.
- Bit identity holds at `n_folds=1` only. At `n_folds>1` a training fold can miss a $(W,L,a)$ cell,
  and the copied $g_t$ then falls back to the training mean. State the scope.
- Compare `cumulative` on follower rows only. Non-follower rows legitimately differ (copied: fallback
  values; held: exactly 1), as do any diagnostics computed over all rows.

### 14. Low: study declarations

- Declare the seed scheme before the smoke run, for example a `SeedSequence` keyed by study,
  scenario and replicate.
- Study B (five folds, S3 with three arms and $L_t$, 12,800 fits) probably exceeds 10 CPU-h. F4
  replaces the estimate, so record the replacement rule, not only the number.
- R4: name a missing (`NaN`) event code. Refuse per cause when a declared cause has no event by
  $g_K$.
- Default grid on day-level times: $K=\max T$ (for example 3,650) gives about $6.7\times10^6$
  regressions per arm. "No refusal on $K$" is acceptable. Print $K$ in `summary()` and put the cost
  sentence next to the default in the API docstring, not only in the narrative docs.

### 15. Info: parity gaps to record for X14 and X6

| gap | owner |
| --- | --- |
| `tmle3` `k_grid <- 1:max(T_tilde)` uses all observed times. `survtmle` `t0` defaults to the last event time. The X14(b) pairing must pass the same grid | X14(b) |
| MOSS / `tmle3` whole-curve monotone targeting, `survtmle` `method="hazard"`, `timepoints()` | X14(a)/(b) |
| `survtmle` `bounds=` | X22 (D4) |
| `concrete` continuous-time intensities. Its intervention functions return assignment probabilities, so stochastic baseline interventions need a held design plus F1 (finding 4). Verify against the `concrete` 1.0.5 source when X6 is planned | X6 |
| `lmtp` `trt` of length 1 with `shift` (point-treatment survival MTP) | X13 plus X12 (finding 4) |
| long-format input with time-varying covariates (start-stop rows): no pinned comparator offers it, so R8 is acceptable | none |
