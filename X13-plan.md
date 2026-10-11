# X13 plan: point-treatment survival and time-to-event input

**Revision 2 (2026-10-03).** This revision adopts all 15 findings of `X13-plan-review.md`. None is
rejected; section 6 holds the disposition. It also applies the orchestrator's confirmations:

- R11 refuses censoring times off the grid, and S4 is redesigned.
- The shipped crash on a censoring node with no censoring is fixed in this PR as a defect fix. The
  node gets the fixed factor 1, with a regression test.
- D5 is reversed. A baseline treatment with an end-of-study outcome is supported, and the old R6 is
  deleted.
- Held nodes are identity nodes, and regimens resolve on one node.
- F1 stochastic policies and X12 MTPs are supported at node 1, for `lmtp` parity.
- Every medium and low finding is resolved, including D7 (event times beyond the grid), the seeds,
  and the budget rule.

Revision 1 is kept at `_x13_plan_rev1.md`.

Planner: opus. The worktree is read-only for the planner:
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13`, branch `agent/beta-x13`, at `origin/main`
f71548ce. In flight first: X8 -> X24 -> X25 (stacked), then X27, F1 and X12. **Implementation starts
after X12 merges**, with a merge of `origin/main`.

X25, X27, F1 and X12 all edit the longitudinal engine: `fit_mechanism`, `history_design`,
`resolve_regimens`/`resolve_plans`, `bootstrap_design_kind`, `_REFUSED`, the policy and MTP node
types, and the continuous node storage. Line numbers are at f71548ce, so search by symbol. X14
extends this design (section 2.10).

Sources read first-hand:

| source | copy | what was read |
| --- | --- | --- |
| Benkeser, Carone and Gilbert (2018), *Stat Med* 37(2), 280-293, doi 10.1002/sim.7337 | PMC5735003 (author manuscript), `_x13_benkeser2018.txt` | Section 2.1: the data are $O=(B,T,A_1,F_1,G_1,A_2,F_2,G_2)$. There is one baseline treatment $T$. At each **visit** $k$ the attendance $A_k$ (the censoring) comes before the endpoints. An endpoint is "observed at or before the kth visit". Section 2.2: the intervention sets $T=t$ and every $A_k=1$. Section 2.3: identification under sequential randomization (i)-(iii) and positivity, as iterated means. Sections 4.2-4.4: the at-risk sequential regressions, the clever covariate $H_k$, and key equations (5)-(7). Section 5: asymptotics as in van der Laan and Gruber (2012). Appendix: the $K$-visit TMLE, and the hazard form that X14 uses |
| R `survtmle` 1.1.1 (CRAN archive; archived 2023-02-07) | `_x13_survtmle/survtmle/`, tarball sha256 `d286799265f35f2ae7631f2f1714936ff2b1866cdd95a2848c252482f9ce23d0` | `survtmle.R` holds the API. `checkInputs.R`: it refuses more than two `trt` values and refuses `ftime <= 0`. `makeDataList.R`: estimation rows exist only at observed unique `ftime` values, and prediction rows run `1:t0`. `censoring_estimate.R`: a pooled hazard in `t`, predicted at `t-1`, with `G_dC[t==1] <- 1`, a `noCens` branch, and failure rows dropped at their failure time. `iterated_mean_estimate.R`, `iterated_mean_fluctuate.R`, `tmle_mean.R`: the IC covariance `t(IC) %*% IC / n^2` |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | `_x18_diaz.txt` | Definition 1 (page 848) covers the identity policy $d_t(a_t,h_t)=a_t$. Theorem 1. The survival encoding (pages 849-850). Section 5.2 and Theorem 3 |
| R `lmtp` 1.5.4 | `_x12_lmtp_src/` | `R/checks.R` 35-51: `trt` has length 1 or tau. `R/density_ratios.R` `stack_data`: with `length(trt)==1`, nodes after the first are identity nodes. This is native point-treatment survival, with `shift` (an MTP) or with stochastic shifted data |
| R `tmle3` at `ed72f8a` (pinned) | `_x13_tmle3_*.R` | `tmle3_Spec_survival.R` uses `k_grid <- 1:max(T_tilde)`, binary treatment only, and a treatment-level parameter only. `tmle3_Update_survival.R` takes constrained hazard steps with `cvtmle=TRUE`. This is the X14(b) construction |
| code | worktree; `cleverly-tmle-beta-x25` b8cc5244 | `longitudinal/{data,sequential,estimator,regimen}.py`. `bootstrap_design_kind` (`estimator.py:3220` at X25). `validation/longitudinal.py` (`_longitudinal_nuisances`, `LongitudinalNuisanceOmission` at 318). `_inference_status.py` (`few_cluster_plugin`). `study.py` (`LongitudinalTreatment`, `_identify_longitudinal`, the dispatch sites). `tests/studies/evidence/{registry,seeds}.py`. The survival studies. `tests/discrete_law_*`. The review probes `_x13_review_probe*.py` |

Not read first-hand: Stitelman, De Gruttola and van der Laan (2012), and van der Laan and Gruber
(2012). A bot wall blocks the copies, and both already back the shipped recursion. MOSS and Moore and
van der Laan (2009) govern X14. `concrete` governs X6.

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

| surface | today |
| --- | --- |
| survival and competing-risk recursion | a wide table with one treatment, censoring and event column per node (or one event column per cause). The recursion uses $Z_t=Y_t+(1-Y_t)Q^*_{t+1}$, with cause-specific numerators. It supports pooled cross-fitting, weights, clusters, MSM, the bootstrap, bands, `curve`, `ratio`, `rmst`, `rmtl` and `incidence_total` |
| baseline-only treatment | `treatment=["A"]` with $K>1$ event columns raises `DataError`. A str is split into characters. The only route is to copy `A` into `A1..AK`, and the engine then learns a degenerate $g_t$ at every later node |
| **defect**: a censoring node with no censored at-risk unit | `fit_mechanism` hands a constant target to the learner. The fit raises `ValueError: This solver needs samples of at least 2 classes`, which is not a refusal. Probes `_x13_review_probe.py` and `_x13_review_probe_b.py` show it |
| long-format input | none |

### 1.2 The row (roadmap lines 401-429)

Part (a) is a point-treatment survival or incidence curve, as a design of its own. A test pins the
equality of the two build options on one law. Part (b) is the converter from `ftime`/`ftype` to
nodes at a declared grid. It refuses an event time outside the grid and a tie that the grid cannot
order, states its binning rule, and round-trips on on-grid times.

Acceptance: exact-law witnesses with nonzero censoring; an ordinary study against `tmle3`, which D1
replaces with `survtmle`; one converter test per refusal. D7 states the reading of "outside the
grid".

### 1.3 Contract

| item | contract |
| --- | --- |
| base result | Benkeser, Carone and Gilbert (2018): Sections 2.1-2.3, Sections 4.2-4.4, the Appendix and Section 5. `survtmle` `method="mean"` implements it. The wide path with post-baseline $L_t$, and cross-fitting, use Díaz et al. (2023) Definition 1 with the **identity policy** $d_t(a_t,h_t)=a_t$ at nodes $t\ge2$ (ratio exactly 1), plus Theorems 1 and 3. These are the shipped longitudinal bases |
| held node | an **identity node**. Its plan value is the observed node-1 value on rows still in the study, and never a regimen value. Its factor is exactly 1 in the numerator and in the denominator, and it fits no model. It is never a policy or MTP node. It adds no block to any mechanism or outcome design: there is one block per *decision*. The follower mask code is unchanged |
| part (a) build | from the baseline column, with no separate recursion. Regimens resolve with `n_times=1` (2.2) |
| step 1 identification | without $L_t$, Benkeser et al. (2018) Section 2.3 applies directly. With $L_t$, Díaz et al. (2023) Theorem 1 applies, with identity policies at the later nodes |
| step 2 EIF | the shipped telescoping EIF. Its weight is $H_t=1\{A^d=A\}\,(q_1/g_1)\prod_{s\le t}1\{C_s=1\}/c_s$. For a static arm or a rule, $q_1/g_1=1/g_1(d\mid W)$. That is Benkeser et al. (2018) $H_k$, and `tmle_mean.R` lines 158-190. F1 gives $q_1/g_1$. X12 gives the node-1 ratio |
| step 3 multi-arm | an indicator reduction, using the shipped categorical nodes |
| step 4 competing causes | the shipped recursion. Benkeser et al. (2018) Section 2.1 has two competing endpoints |
| step 5 end-of-study (D5) | the same held design, with the shipped end-of-study recursion. Without $L_t$ it equals point TMLE with `delta=` and $\Delta=C_K$, as an indicator and missing-outcome reduction |
| step 6 long format | a data transformation under the visit structure of Benkeser et al. (2018) Section 2.1. An event at $T>0$ goes to node $k$ with $g_{k-1}<T\le g_k$. A censoring time must be a grid value or later than $g_K$ (R11). Then $C_k=1\{C\ge g_k\}$ is known for every unit, so the coarsening is exact for $P(T^a\le g_k)$ |
| step 7 grid RMST | linearity. $\mathrm{RMST}^{\text{grid}}(g_m)=\sum_{k\le m}(g_k-g_{k-1})S(g_{k-1})=E[\min(\tilde T,g_m)]$, where $\tilde T$ is the grid ceiling of $T$ (2.4) |
| no-censoring node | the fixed factor 1 and no learner (2.3). This is the `survtmle` behaviour: `G_dC[t==1]=1` and `noCens` |
| inherited conditions | (i) no unmeasured confounding of $A$, and coarsening at random of censoring given $(A,W,\bar L_t)$, as in Section 2.3. (ii) positivity of the node-1 mechanism, or of the policy or MTP ratio, and of the cumulative censoring survival. `g_bounds` stays the shipped heuristic, and an MTP keeps the X12 contract. (iii) the shipped second-order remainder condition, with Donsker classes or cross-fitting. (iv) a grid fixed before the sample (R2). (v) for an MTP, Díaz et al. (2023) Assumption 4 at $\tau=1$ |
| estimand | $P(T^d\le g_k, J^d=j)$ under the node-1 intervention $d$ (an arm, a known rule, an F1 policy, or an X12 MTP) with no censoring. Also the survival view, $E[Y^d]$ under D5, contrasts, log-scale ratios, grid RMST and RMTL, and the joint band |

### 1.4 Definition of done

- No new target name, so `test_registry.py` does not change.
- Three new `evidence.md` longitudinal rows: point-treatment survival; the held end-of-study design,
  covered by the shipped study and the exact identities; and held policies and MTPs.
- A pre-fit test pins each refusal in 2.7.
- The witnesses and mutation controls in 3.2 exist.
- `architecture-invariants.md` gains two rules. The held-node rule: no model, factor exactly 1, one
  block per decision, regimens resolved on decisions. The no-censoring-node rule.
- Studies A, B and C are published, with red cells routed.
- The docs, the prose ledger and the roadmap are updated, all local checks pass, and CI is green.

### 1.5 Parity table

| feature | `survtmle` | MOSS | `concrete` | `lmtp` (`trt` length 1) | `cleverly` after X13 |
| --- | --- | --- | --- | --- | --- |
| `ftime`/`ftype` input | yes | `T_tilde`, `Delta` | `time`, `status` | wide | **`TimeToEvent`** |
| a baseline treatment on wide nodes | no | no | no | yes | **`treatment="A"`** |
| integer grid `1..max` | yes | yes | continuous | node columns | yes (the default) |
| declared grid, off-grid events, visit censoring | no | no | n/a | node columns | **yes** (off-grid censoring is refused, R11) |
| iterated-mean TMLE | yes | no | no | yes | yes |
| hazard TMLE, one-step, monotone | `method="hazard"` | yes | yes | isotonic | X14 |
| continuous time | no | no | yes | no | X6 |
| more than two arms | refused | no | no | yes | **yes** |
| known baseline rule | no | no | yes | yes | **yes** |
| stochastic baseline policy | no | no | through intervention probabilities (X6 verifies) | yes | **yes** (F1 at node 1) |
| MTP on a baseline dose | no | no | no | `shift` | **yes** (X12 at node 1) |
| competing risks | yes | no | yes | yes | yes |
| end-of-study outcome after multi-node censoring | no | no | no | yes | **yes** (D5) |
| post-baseline $L_t$ | no | no | no | yes | yes (the wide path) |
| RD, RR, survival ratio | RD | RD | RD, RR | yes | yes |
| RMST, RMTL | no | no | no | no | yes (the grid definition) |
| simultaneous band | no | yes | yes | no | yes |
| cross-fitting | no | no | no | training-fold fluctuation | yes (pooled) |
| weights, clusters | no | no | no | yes | yes |
| `bounds=` | yes | no | no | no | X22 (D4) |
| `Gcomp=TRUE` | yes | - | - | no | not reported |

---

## 2. Design

### 2.1 Entry points and container

1. **Wide path.** A `str` value of `treatment` declares one baseline decision held over every node.
   The keyword is the same on `from_frame`, `LTMLE.fit` and `LongitudinalTreatment`. The node count
   $K$ comes from the survival outcome. For an end-of-study outcome (D5), $K$ comes from
   `censoring=`, else from `time_varying=`, else $K=1$. A count mismatch is refused (R6).
   `LongitudinalTreatment.__post_init__` keeps a `str` and converts only a sequence to a tuple.
2. **Long path.** `LongitudinalData.from_time_to_event(frame, *, time, event, treatment, baseline,
   grid=None, causes=None, id=None, weights=None, weights_type="probability",
   weights_estimated=False)`, plus the design `TimeToEvent(...)`, exported from `cleverly`. Both are
   survival-only. `to_time_to_event()` returns **grid values**:

   | unit | returned pair |
   | --- | --- |
   | an event at node $k$ | $(g_k, j)$ |
   | a censored unit | its last observed grid value, with code 0 |
   | an administratively event-free unit | $(g_K, 0)$ |

Container fields:

| field | value |
| --- | --- |
| `treatment_held: bool` | `False` by default |
| `treatment_names` | one entry per **decision**: `(name,)` when held |
| `n_decisions` | a property |
| `decision_name(time)` | a helper |
| `time_grid` | `None` on the wide path |
| `time_name`, `event_name` | the long path only |

Each new field goes into `_ROW_FIELDS` or `_SHARED_FIELDS`. The treatment matrix stays `(n, K)`:
nodes $2..K$ carry the observed node-1 value on rows still in the study, so the mask code does not
change. Continuous node-1 storage follows the X12 representation (A2).

These readers change to `decision_name` or `n_decisions`:

- `_check_categorical_fold_support` and its fold messages;
- `preflight_mechanism_support`;
- the nuisance-row names in `validation/longitudinal.py`;
- the `encode_assignment` errors;
- `_check_prepared`, which gains the new roles;
- `study.py` `_identify_longitudinal`. A held design has one decision, with adjustment set `baseline`
  plus $L_1$, and `BackdoorMeanContrast(treatment=(name,))`;
- `summary()`, which prints "one baseline decision held over K nodes", $K$ and the grid.

The implementer greps `treatment_names[` and `n_times`, and lists every site found in the progress
file.

### 2.2 Mapping onto the shipped recursion

| engine site | held design |
| --- | --- |
| `_build` | encodes node 1 with `_encode_node_treatment`, or with the X12 continuous path. It copies the observed value forward on at-risk rows |
| `history_design`, `outcome_design` | one treatment block, for node 1, in each mechanism design. Held nodes add no block. The outcome regressions use `covariate_history`, which does not change. An MTP's dose column appears once, where X12 places it |
| `fit_mechanism` | node 1 takes the shipped, F1 or X12 path. A held node runs no learner. Its fields are `treatment[t][label]=ones`, slabs of ones, `treatment_observed[t]=None` (not one-hot), and an empty diagnostics tuple |
| `preflight_mechanism_support` | skips held nodes |
| regimen resolution | `resolve_regimens(spec, n_times=1)` evaluates node 1 once, on `history_frame(1)`. At a held node the plan value is the observed node-1 value. Static and rule plans therefore follow when the unit's arm equals $d(W)$. A policy or MTP uses the F1 or X12 follower logic at node 1 only. A held design never re-evaluates a plan on a later history, which replaces the `_nodes` broadcast |
| R9 (rewritten) | refuses only a multi-node `Regimen` with different arms, or an explicit multi-node `DynamicRegimen`, policy or MTP |
| the pseudo-outcome, the clever covariate, targeting, pooled cross-fitting, the IC, bands, MSM, replay and bootstrap | no change |
| `bootstrap_design_kind` (`estimator.py:3220` at X25, not `msm.py:_design_kind`) | returns `None` for a held design, so the bootstrap is a diagnostic print |
| `_longitudinal_nuisances` | a held node, and a no-censoring node, emit a `LongitudinalNuisanceOmission` with the reason `HELD_DECISION_OMISSION` or `NO_CENSORING_OMISSION`, in place of a model row. The positivity lines in `summary()` skip held treatment factors |

### 2.3 No-censoring censoring node (defect fix for every longitudinal fit)

| case | rule |
| --- | --- |
| no unit is censored at a node | the eligible sample is the at-risk rows with positive weight before the node's censoring. When every eligible row is retained, the node factor is exactly 1 for each plan and fold, no learner runs, and the report shows an omission row |
| cross-fitted, and one training fold has no censoring among its eligible rows | that fold's retention prediction is the training-fold empirical rate, exactly 1.0. This is the one-class maximum-likelihood value, which `CellMeans` and the `survtmle` `noCens` branch also give. The fit records an omission, "no censoring in training fold k" |

The eligible-sample test runs first. Refusal is not an option, because $C_1\equiv1$ on every default
integer grid.

The fix moves no number, because the new branch fires only where the engine crashed. Step 3 confirms
that no registered law has a constant censoring node and that the smoke runs stay bit-identical.

Tests:

- the default grid with `LogisticRegression` fits;
- a wide survival fit with an all-ones `C1` fits;
- a cross-fit with one training fold that has no censoring fits, with the omission recorded;
- a monkeypatched forced learner on the constant node raises again (a mutation control that names
  the defect).

### 2.4 Discretization and grid rules (part (b))

**Grid.** $0=g_0<g_1<\dots<g_K$ is declared. By default $g_k=k$, up to the largest event time, when
every time is a positive integer. This is the `survtmle` `t0` convention. `tmle3` uses
`max(T_tilde)`, which is noted for X14.

**Events.** Cause $j$ at time $T$ sets $Y^{(j)}_k=1$ where $g_{k-1}<T\le g_k$. An off-grid event is
coarsened to its interval.

**Censoring.** A censoring time must be a grid value, or later than $g_K$ (R11). Then
$C_k=1\{C\ge g_k\}$: a unit censored at $g_k$ is observed through node $k$. Every integer time on the
default grid satisfies this rule.

A censoring strictly inside an interval with events cannot be ordered against those events. This is
the roadmap's tie that the grid cannot order. The reviewer's probe found that both conventions are
biased by about 0.02 at 4,000,000 draws, so such a time is refused. No approximate mode exists.

**Ties at $g_k$.** The event is counted at node $k$, and the censored unit is observed through node
$k$. Events precede censoring, as in `survtmle`, `tmle3` and MOSS.

**D7, times beyond the grid.** An event time or a censoring time greater than $g_K$ ends the unit's
follow-up: the unit is event-free and observed through node $K$. This follows the `survtmle` `t0`
semantics. `makeDataList.R` builds prediction rows for `1:t0`, and an `ftime` past `t0` adds no event
by `t0`. "Outside the grid" therefore means R1 (a time at or below 0) or R11. The PR body rewords the
acceptance.

**Cost.** Each regimen and cause costs $K(K+1)/2$ regressions unless `horizons=` limits them. The
`TimeToEvent` and `from_time_to_event` docstrings state this beside the default grid, and `summary()`
prints $K$. No refusal applies to $K$.

**Horizons.** On a gridded fit, horizons are grid times. A value off the grid is refused (R7).
Parameter names keep the node index (D2). `curve()` and `to_frame()` gain a `time` column that holds
$g_k$.

**Grid RMST and RMTL.**

- $\mathrm{RMST}(g_m)=\sum_{k\le m}(g_k-g_{k-1})S(g_{k-1})$, with influence curve
  $-\sum_{k=2}^m(g_k-g_{k-1})IC_{F(g_{k-1})}$. `rmtl` is analogous.
- On a declared grid, $\tau$ takes the values $g_2..g_K$. A value beyond $g_K$ is refused (R7).
- On the default integer grid, $\tau=K+1$ is also accepted, for parity with the wide path. A
  unit-grid test pins grid `rmst(g_k)` to wide `rmst(k)`.
- The name carries $m$, and `to_frame()` shows $g_m$.
- The docs state that for a continuous $T$ this is the RMST of the discretized time. It overstates
  $\int_0^{g_m}S$.

**Causes.** With `causes=None` and codes in $\{0,1\}$, the fit is survival. Otherwise it is
competing risks, with labels `str(code)` or the `causes=` map. A map with one cause still declares
competing risks.

### 2.5 API

```python
from cleverly import CausalStudy, RegimeContrast, TimeToEvent

design = TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["age", "stage"],
                     grid=[30, 60, 90, 180], causes={1: "relapse", 2: "death"})
result = CausalStudy(frame, design=design).identify(
    RegimeContrast(regimens={"treated": 1, "control": 0}, reference="control", horizons=[90, 180])
).estimate(outcome_learner=..., treatment_learner=..., censoring_learner=..., random_state=0)
```

The same works with `LTMLE(...).fit(LongitudinalData.from_time_to_event(...))`, or on the wide
layout with `treatment="A"`.

- An F1 policy or an X12 MTP is declared as a one-node spec, in the form those rows define.
- The `CausalStudy` dispatch and the `methods.py` capability rows accept `TimeToEvent`.
- `TimeToEvent` and `from_time_to_event` join `EXAMPLE_TARGETS`, with runnable examples that use
  explicit learners.

### 2.6 Dataset

`make_point_survival(n, seed, *, arms=2, causes=1, censoring=True, time_varying=False,
continuous_event_time=False, dose=None, layout="long"|"wide")` returns `(frame, truth)`.

- $W_1$ is Bernoulli(0.5). $W_2$ is uniform on $\{0,1,2,3\}$, so each truth is an exact finite sum.
- $A$ is logistic or a three-arm multinomial, with probabilities in $[0.25,0.75]$.
- The discrete cause hazards depend on $(A,W)$. The visit dropout depends on $(A,W)$ and is at most
  0.12.
- $L_t$ is optional, on the wide layout only.
- `continuous_event_time=True` draws an exponential $T$ with visit dropout at each $g_k$. The closed
  form truth is then exact.
- `dose="discrete"` gives a coarse ordered dose for the MTP cells. Its support follows X12.

### 2.7 Refusals (pre-fit; the messages are starting text)

| id | trigger | type | message |
| --- | --- | --- | --- |
| R1 | a time that is missing, not finite, or `<= 0` | `DataError` | `"time column {name!r} has {k} value(s) that are missing, not finite, or at or below zero, for example {v!r}. A time is measured from the baseline treatment, so every time must be a positive number"` |
| R2 | `grid=None` with a non-integer time | `DataError` | `"time column {name!r} holds non-integer times, for example {v!r}, so there is no default grid. Declare grid=[g1, g2, ...] at the visit times. A grid read off the observed times would change with the sample, and the curve would have no fixed horizons"` |
| R3 | a bad `grid` | `ValueError` | `"grid must be a strictly increasing sequence of positive finite times; got {grid!r}"` |
| R4 | an event code that is `NaN`, negative, non-integer or unnamed; or a cause with no event by $g_K$ | `DataError` | `"event column {name!r} has {k} missing value(s)"` / `"... holds code(s) {codes} that causes= does not name. Name every nonzero code, or recode a code as 0 if it means censored"` / `"cause {label!r} has no event at or before the last grid time {gK}; its incidence would be zero at every horizon"` |
| R5 | a missing treatment or baseline value | `DataError` | the shipped messages |
| R6 | held wide node counts that disagree | `DataError` | `"treatment={name!r} is one baseline decision held over every node, and the nodes are counted from the other columns: outcome gives {k1}, censoring= gives {k2}, time_varying= gives {k3}. Give every per-node argument the same length"` |
| R7 | a horizon or `tau` off the grid, or past $g_K$ on a declared grid | `ValueError` | `"horizon {h!r} is not a reported grid time; this fit's grid is {grid}"`, plus the `tau` range for `rmst` |
| R8 | `time_varying=` on `TimeToEvent` | `TypeError` | `"TimeToEvent reads one row per unit, so it has no covariate measured after baseline. Use LongitudinalTreatment(treatment='A', time_varying=...) on the wide layout"` |
| R9 | a multi-node spec on a held design | `ValueError`, before any learner | `"regimen {label!r} declares {k} nodes, but this design has one treatment decision, at baseline, held over every node. Declare one arm, or a one-node rule, policy or modified treatment policy; the later nodes keep the baseline value"` |
| R10 | a container from the other path | `DataError` | the `_check_prepared` text with the new roles |
| R11 | a censoring time in $(0,g_K]$ that is not on the grid | `DataError` | `"time column {name!r} has {k} censoring time(s) between grid points, for example {v!r}. A censoring that falls inside an interval cannot be ordered against that interval's events, so the risk at the grid times is not identified from these rows. Declare the grid at the visit times when follow-up is checked, so that every censoring time is a grid value or later than the last grid time"` |

The shipped refusals stay. The R6 of revision 1, which refused an end-of-study outcome, is deleted.

### 2.8 Inherited surfaces

| surface | held design | evidence |
| --- | --- | --- |
| `n_folds>1` | pooled, as shipped | study B |
| `id=` | cluster-as-unit, as shipped. Re-read the statuses after the merge: `few_cluster_plugin` exists at X25, and `unequal_cluster_plugin` does not | study A, one cell with 40 clusters of 50 |
| weights | the tilted law | study A, one cell |
| `msm=` | as shipped (X27 adds cross-fitting) | an exact-law test; the evidence row declares the gap |
| band | as shipped | the joint cells of studies A and B |
| bootstrap | a diagnostic print | none |
| `truncation_curve` | the shipped replay | the replay tests on a held fit |
| an F1 policy or an X12 MTP at node 1 | 2.2 | 3.1 and study C |

### 2.9 Files touched

`longitudinal/{data,sequential,regimen,estimator}.py`, `validation/longitudinal.py`, `study.py`,
`__init__.py`, `methods.py`, `datasets/{__init__,survival_point}.py`,
`docs/architecture-invariants.md`, and the tests and docs below.

### 2.10 How X14 extends this

X14(a) uses `survtmle` `method="hazard"`. X14(b) uses MOSS and `tmle3` at `ed72f8a`, and its pairing
must pass the same grid. Both start from the held container and from `TimeToEvent`, which already
carry per-node indicators, masks, censoring and the grid. The `survtmle` runner takes `method=`, so
X14 needs no new image.

---

## 3. Evidence

### 3.1 Exact-law tests

Two new laws:

- `tests/discrete_law_point_survival.py`. $W$ is binary. $A\in\{0,1,2\}$, fitted with
  `CellProbabilities` from `discrete_law_longitudinal_multivalue.py`. Three $C_k\to Y_k$ nodes, with
  a two-cause variant. An $L_2$ node. Every conditional is a multiple of 1/4 in $[0.25,0.75]$, and
  censoring depends on $W$ and $A$.
- `tests/discrete_law_point_end_of_study.py`. A held treatment, two censoring nodes, an end-of-study
  outcome, and an $L_2$ variant.

| test | assertion |
| --- | --- |
| estimate = g-formula | holds to 1e-12 for every parameter |
| IC = Gateaux derivative | holds to 1e-12. A mutation that multiplies by $g_1$ again at a held node moves the IC and leaves the estimate unchanged, so this test is the held-factor witness |
| held = copied-column fit | at `n_folds=1` only, with cell-mean learners. It compares the estimates, the ICs and the cumulative product **on follower rows only**. The check is bit-exact locally and uses `rtol=1e-12` in CI. It is not claimed at `n_folds>1`, because a fold can miss a cell |
| D5 (a) | the held end-of-study fit equals the copied-column end-of-study fit, in estimate and IC |
| D5 (b) | without $L_t$, the held end-of-study fit equals `TMLE(..., delta=...)` with $\Delta=C_K$, in estimate and IC, to 1e-12 |
| reductions | a one-cause map equals survival. An event at the last node only equals the held end-of-study fit |
| mask identity | `at_risk(t+1) == following(t) & event-free at t` |
| F1 at node 1 | a point-mass policy equals the held rule fit, bit for bit (F1 T6a); a stochastic-policy Gateaux test with censoring |
| X12 at node 1 | a held MTP on a discrete dose equals the copied-column fit with identity policies at the later nodes; an MTP Gateaux test with censoring |

### 3.2 Witnesses and mutation controls

All controls are monkeypatches. No source file is mutated.

| component | witness |
| --- | --- |
| held factor = 1 | a penalized misspecified learner: the held fit differs from the copied fit, and the held cumulative product is the node-1 factor times the censoring factors |
| a held node is never a policy node | a mutation that makes held nodes policy nodes (numerator $q^K$) fails the F1 and MTP Gateaux tests |
| one-node resolution | a rule that reads $L_2$ is evaluated once. Per-node re-evaluation moves the estimate |
| no-censoring node | the 2.3 tests and their mutation |
| censoring map | the off-by-one map misses the exact truth with on-grid censoring |
| event binning | (a) the R11 refusal; (b) a hand table with on-grid censoring and off-grid events gives the truth; (c) a floor-binning mutation misses (b) |
| ties at $g_k$ | the censor-first convention misses the hand table |
| cause map | a code swap fails the asymmetric law |
| arm map | a mutation of the third-arm probability |
| grid RMST | the enumeration truth on an unequal grid; unit spacing misses it; on the unit grid, grid `rmst` = wide `rmst` |
| round trip | on the integer grid and on an unequal grid, with censoring on the grid: the input returns in grid values, the container equals the hand-built one, and the two fits are bit-identical |
| nuisance report | held and no-censoring nodes give omission rows, checked in e2e |
| targeting witness | the paired cells use misspecified outcome GLMs; $|\hat\psi^*-\hat\psi_{\text{init}}|>0$ on both sides |

One test per refusal, R1 to R11, pins the type and the message before any learner runs. The test uses
a learner that raises on `fit`.

### 3.3 Fast-suite modules

- `test_point_survival_law.py`
- `test_point_end_of_study_law.py`
- `test_time_to_event_input.py`
- `test_point_survival_mutations.py`
- `test_no_censoring_node.py`
- `test_point_policy_mtp.py`
- additions to `test_contrast_conveniences.py`
- `e2e/test_point_survival.py`, which covers the study path, multi-arm, competing risks, weights,
  clusters, `n_folds=2`, MSM, replay, the bootstrap diagnostic and the omissions
- `test_point_survival_method_study.py`, which covers the study gates and the R-input transcription

### 3.4 Comparators

| candidate | verdict |
| --- | --- |
| `survtmle` 1.1.1 `method="mean"` | **study A**. It is the source's own implementation. New `tests/canonical/survtmle/Dockerfile` on the shared rocker 4.5.2 digest, with `install2.r` for Matrix, speedglm, SuperLearner, plyr, dplyr, tidyr, stringr, ggplot2 and ggsci. The CRAN archive tarball is checked by sha256 `d2867992...ce23d0`, then a version check runs. Fallback: GitHub `f973bcabdcc01d09f1e32fe98fb27346dde5d472`, checked by sha256. The glm path is safe on R 4.2 and later (review) |
| `lmtp` 1.5.4 at `f04a2b47` (pinned), `trt` length 1 | **study C**, which covers held policies and MTPs. It receives exact density ratios, as `lmtp_point_adapter.R` supplies them, on ordinary fits |
| `tmle3` `tmle_survival` | X14(b) |
| `ltmle`, MOSS, `concrete` | not used here: `ltmle` adds no point-treatment witness, and MOSS and `concrete` belong to X14 and X6 |

How study A matches the two packages:

- **Treatment.** A `glm` on `W1 + W2`.
- **Censoring.** `glm.ctime` uses numeric indicators, `I(t==1)*(trt+W1+W2)` through
  `I(t==K-1)*(trt+W1+W2)`. It does not use `factor(t)`, because the prediction runs at `t-1`. The
  runner asserts that every grid time has estimation rows. On the first replicate it refits the
  model per node and checks that the fits are equal.
- **Outcome.** `glm.ftime = "trt*(W1 + W2)"`, misspecified on purpose.
- **Initial estimate.** A second call with `Gcomp=TRUE` supplies it.
- **Horizons.** Each horizon is one `t0`. S1 fits horizons 1 to 5 and reports $\{1,3,5\}$.
- **RMST.** The RMST rows are property-only, because `survtmle` has no RMST.
- **Bounds.** The runner records the number of bound hits for `gtol` and `g_bounds`. The count must
  be zero.
- **Declared unmatched setting.** The two packages use different submodels: a clever covariate
  against a weighted intercept. The arms have disjoint support, so the score separates by arm.

### 3.5 Registered studies

**Seeds.** The seed scheme is declared before any smoke run:

- Study A uses `SEED` 20261010, study B 20261011 and study C 20261012.
- Each replicate is drawn by `seeds.draw_replicate(record, sampler, scenario, n, replicate)`, a
  `SeedSequence` keyed by study, scenario and replicate.
- The property cells use the record's property stream.
- Smoke runs use a seed offset that is never published.

**Study A `point-treatment-survival`** (ordinary, `reporting`):

| scenario | law | paired | reported |
| --- | --- | --- | --- |
| S1: survival, binary, $K=5$ | `make_point_survival()` | `survtmle` | risks at $\{1,3,5\}$ (fitted 1-5), contrasts; RMST at 5, unpaired |
| S2: competing risks, $K=4$ | `causes=2` | `survtmle` | CIFs at $\{2,4\}$, contrasts |
| S3: three arms plus $L_t$, wide | `arms=3, time_varying=True` | none | risks at $\{1,3\}$, two contrasts |
| S4: continuous event time, grid `[0.5,1,2,3]` | `continuous_event_time=True`, visit censoring on the grid | none | risks at the grid times; exact truth; the binning witness |
| S5: held end-of-study (D5), two censoring nodes, no $L_t$ | wide | none | `ey_regimen` and the contrast, one interval-calibration cell |

Each scenario runs at n = 2,000 with 1,600 replicates. Property cells, with the registry `Margins`
unchanged:

| family | cells and replicates |
| --- | --- |
| `interval_calibration` | a correct cell-mean specification plus noise and shrunken-SE controls, 9,600 replicates; S5 at 1,600 |
| `double_robustness` | 4 cells × 1,200 |
| `power` | n = 4,000, 800 |
| `root_n` | n = 1k/2k/8k, 800 |
| `simultaneous_coverage` | as above |
| S1 weighted | 1,600 |
| S1 clustered | 40 clusters of 50, 1,600 |

Paired rules: the mean paired difference stays within 0.15 SD, the RMSE is non-inferior at 1.10, the
SE ratio passes the sanity check, and both sides pass the targeting witness.

**Study B `point-treatment-survival-crossfit`** (`reporting`). It runs S1 and S3 with
`n_folds=5`. It is properties-only, with an empty equivalence file. It measures interval calibration,
double robustness and simultaneous coverage, at 1,600 and 9,600 replicates.

**Study C `point-treatment-survival-policies`** (ordinary, `reporting`, paired with `lmtp`). It has
two scenarios: S6, an F1 stochastic policy on the S1 law; and S7, an X12 MTP on the discrete baseline
dose, with the policy that X12 settles. Each runs at n = 2,000 with 1,600 replicates, plus one
interval-calibration cell at 1,600. Both sides receive exact ratios.

**Truth.** Exact sums for S1-S3 and S5-S7, and a closed form for S4. No Monte Carlo truth.

**Budget.** The declared estimates are:

| study | CPU-h |
| --- | --- |
| A | about 16 (Python) + 3 (R) |
| B | about 16 |
| C | about 6 + 1 (R) |
| total | about 42 |

Replacement rule. Before the declared run, a smoke runs at 20 replicates per cell. Its time ×
declared replicates × 1.25 is recorded in the progress file. If a study exceeds 1.5 times its
estimate, report to the orchestrator before the run. Never cut replicates after the declaration.

Python and R phases never run concurrently, and the fast suite never runs beside a study. One heavy
run uses the machine at a time.

**Red-cell policy.** It is declared in the module docstrings and in the progress file before the
run. All studies use `reporting`.

| red cell | owner |
| --- | --- |
| a band cell | `band-finite-sample` |
| a clustered cell | the X24/X25 cluster owner that applies |
| a paired `lmtp` row in study C | the X12 owner of that comparator |
| any other red cell | a new owner, `X13-finite-sample`. It closes when a re-declared cell (law, size or bounds declared before its run) passes |

No re-run with more replicates, wider margins or a new law. A failed replicate fails the run.

---

## 4. Ordered checklist

1. After X12 merges: merge `origin/main`, check `cleverly.__file__` in the worktree venv, and run a
   baseline fast suite.
2. A-steps:
   - A2: re-read the merged `fit_mechanism`, `history_design`, `resolve_regimens`,
     `bootstrap_design_kind` and `_REFUSED`, and the F1 and X12 node types and storage. List the 2.1
     reader sites.
   - A3: build the `survtmle` image, with the fallback if needed, and run one S1 replicate. Record the
     digest and the sha256.
   - A4: time one fit per scenario.
3. Defect fix (2.3) and its tests. Run the fast suite, and confirm that no registered study moves.
4. Engine: the fields and readers, identity held nodes, one-node resolution and R9, designs with one
   block per decision, the omission rows, `bootstrap_design_kind`, the summary, D5, and F1 and X12 at
   node 1.
5. Converter and design: R1-R11, D7, the `time` column, grid RMST and RMTL, the `TimeToEvent` dispatch
   and the capability rows.
6. The dataset.
7. The tests in 3.1-3.3, then ruff, mypy and the fast suite.
8. Studies A, B and C: the runners, the `survtmle` container, reuse of the `lmtp` adapter, the
   `StudyRecord`s after `CANONICAL_LTMLE_COMPETING_CROSSFIT`, and the seeds. Run the smokes, then
   apply the budget rule.
9. Docs, under the STE rules:
   - `longitudinal-tmle.md`: the contract, the visit rule, D7, the identity, grid RMST, the
     no-censoring rule, and policies and MTPs at node 1;
   - `user-guide/longitudinal.md`;
   - the three `evidence.md` rows, and the RMST row restated;
   - the index;
   - three method-evidence pages;
   - `scope-and-refusals.md` (R1-R11);
   - `references.md`;
   - the survival comparator survey in `method-benchmarking.md`;
   - `architecture-invariants.md`;
   - the API pages.

   No notebook (D6).
10. Roadmap edits:
    - Delete the X13 row and section.
    - X14: the dependency becomes "the shipped point-treatment survival design". Add `tmle3` at
      `ed72f8a` as a part (b) candidate, with the same-grid note.
    - X6: replace the X13 link, and note that `concrete` stochastic interventions map to a held
      design plus F1.
    - X22: add `survtmle` `bounds=` (D4).
    - Add a red-cell owner only for a red cell.
    - Grep for `X13` and `#x13-` and fix each hit.
11. `python -m tests.prose`: judge the findings, run `--update`, and record each `accepted:` reason.
    Then run `nox -s docs`, ruff, mypy and the fast suite.
12. Push `agent/beta-x13`. Record the policy and the budget in the progress file. Run A, B and C one
    after another.
13. Post-run: `claims.py` quotes, the red-cell ledger, the fast suite, and the PR body, with the D7
    and D1 acceptance rewording.

## 5. Decisions and remaining risks

| id | decision |
| --- | --- |
| D1 | `survtmle` mean replaces `tmle3` in study A. `tmle3` moves to X14(b). `lmtp` pairs study C. The acceptance changes in this PR |
| D2 | names carry the node index. The `time` column carries $g_k$, and `horizons` and `tau` take grid times |
| D3 | **inverted**: an off-grid censoring time is the tie that the grid cannot order. R11 refuses it, with no approximate mode |
| D4 | `bounds=` goes to X22 |
| D5 | **reversed**: a held end-of-study design is supported. R6 now checks lengths only |
| D6 | no notebook |
| D7 | a time beyond $g_K$ is the administrative end (`survtmle` `t0`). R1 and R11 are the "outside the grid" refusals |
| D8 | held nodes are identity nodes, and regimens resolve on one node |
| D9 | the no-censoring-node fix applies to every longitudinal fit as a defect fix, and moves no study (step 3 checks) |
| risk | the X12 continuous storage or MTP node type may not fit node-1 use. A2 decides. If support is impossible, refuse explicitly with a named reason and add a roadmap row before any study runs |
| risk | `survtmle` fails on R 4.5.2. Use the GitHub fallback |
| risk | paired differences from the two targeting paths. Use the declared 0.15 SD margin |
| risk | red band cells. Route them to `band-finite-sample`, with no tuning |

## 6. Review disposition

| finding | disposition |
| --- | --- |
| 1 (critical) | adopted: contract step 6, 2.4, R11, D3 inverted, S4 redesigned, witnesses (a)-(c), no approximate mode |
| 2 (high) | adopted as D9 and 2.3: the eligible-sample rule, the fold rule, the tests and mutation, and `survtmle` parity |
| 3 (high) | adopted: R6 is now a length check, D5 tests (a) and (b), the evidence row, cell S5. `TimeToEvent` stays survival-only |
| 4 (high) | adopted: D8, one-node resolution, R9 rewritten, F1 and X12 at node 1 with tests, a mutation and study C, and the refusal-plus-row fallback |
| 5 (medium) | adopted: the 2.1 fields, the reader list, `decision_name`, the identification history, and the invariant |
| 6 (medium) | adopted: omission rows with reason constants, an e2e test, and the summary lines |
| 7 (medium) | adopted: the numeric-indicator formula, the row assertion, `Gcomp=TRUE`, horizons 1-5, and RMST unpaired |
| 8 (medium) | adopted: the discretized-time definition, the $\tau$ range, the unit-grid parity test, and the naming |
| 9 (medium) | adopted: D7 with the `makeDataList.R` citation, and the PR rewording |
| 10 (medium) | adopted: grid values and two round-trip grids |
| 11 (low) | adopted: the Benkeser citation in step 1, and Díaz Definition 1 with identity policies |
| 12 (low) | adopted: `bootstrap_design_kind`, statuses re-read after the merge, 40 clusters of 50 |
| 13 (low) | adopted: `CellProbabilities`, the `n_folds=1` scope, and follower-row comparison |
| 14 (low) | adopted: the seeds, the replacement rule (study B at 16 CPU-h), the R4 `NaN` and per-cause refusals, and $K$ in the docstrings and in `summary()` |
| 15 (info) | recorded in 1.5, 2.10 and checklist step 10 |

No finding is rejected.
