# X13 plan: point-treatment survival and time-to-event input

Revision 1 (2026-10-03). Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13`, branch `agent/beta-x13`, at `origin/main`
f71548ce. In flight first: X8 -> X24 -> X25 (stacked), then X27, F1, X12. X13 starts by merging
`origin/main` after X12 lands. X25, X27, F1 and X12 all edit the longitudinal engine
(`fit_mechanism`, `history_design`, `resolve_plans`, `_design_kind`, `_REFUSED`), so every line number
below is at f71548ce and will move; search by symbol. X14 extends this design (section 2.9).

Sources read first-hand for this plan:

| source | copy | what was read |
| --- | --- | --- |
| Benkeser, Carone and Gilbert (2018), *Stat Med* 37(2), 280-293, doi 10.1002/sim.7337 | PMC5735003 (author manuscript), `_x13_benkeser2018.txt` | Section 2.1 observed data $O=(B,T,A_1,F_1,G_1,A_2,F_2,G_2)$: baseline treatment $T$, then at each visit $k$ attendance $A_k$ (censoring) *before* the endpoints $F_k,G_k$; Section 2.2 intervention "sets $T=t$ and $A_1=A_2=1$"; Section 2.3 identification (sequential randomization (i)-(iii), positivity of $P(T=1\mid B)$ and of each attendance), iterated means; Section 4.2-4.4 (sequential logistic/quasi-logistic regressions on the at-risk subset with $T=1$, clever covariate $H_k$ = inverse treatment-and-attendance probability, key equations (5)-(7)); Section 5 (properties "the same as those proposed in [17]" = van der Laan and Gruber (2012); double robustness; efficiency under Appendix 18 of van der Laan and Rose (2011)); Appendix "general number of visits" (the $K$-visit iterated-mean TMLE) and "cause-specific hazards" (the hazard form, X14) |
| R `survtmle` 1.1.1 (CRAN archive, archived 2023-02-07 "issues not corrected in time") | `_x13_survtmle/survtmle/` (tarball sha256 `d286799265f35f2ae7631f2f1714936ff2b1866cdd95a2848c252482f9ce23d0`) | `survtmle.R` (API: `ftime`, `ftype` with 0 = censored, `trt` "only two unique values are supported", `adjustVars`, `t0`, `SL.*`/`glm.*`, `method="mean"|"hazard"`, `bounds`, `Gcomp`, `gtol=1e-3`), `checkInputs.R` (line 150 refuses >2 treatment values; refuses `ftime <= 0`), `makeDataList.R` (row $t$ of a unit: `N_j=1` at its failure time, `C=1` at its censoring time), `censoring_estimate.R` (pooled censoring hazard with `t` as covariate, evaluated at `t-1`, `G_dC=1` at `t=1`; failure rows excluded from the censoring risk set at their failure time), `iterated_mean_estimate.R` (Q at $t$ fitted on units not failed and not censored before $t$; arms pooled with `trt` in the formula), `iterated_mean_fluctuate.R` (logistic fluctuation with offset and one clever covariate column per arm, fitted on all at-risk rows), `tmle_mean.R` (per-arm, per-cause estimates; IC-based joint covariance `t(IC) %*% IC / n^2`) |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | `_x18_diaz.txt` | pages 849-850, the survival encoding after Theorem 1: $A_t=(A_{1,t},A_{2,t})$, $A_{2,t}$ = uncensored at $t+1$; time-to-event via $Y_t$; "$m_t=1$ for $h_t$ such that $y_s=1$"; Section 5.2 / Theorem 3 (pooled cross-fitted TMLE, already the shipped `n_folds>1` contract) |
| R `lmtp` 1.5.4 source | `_x12_lmtp_src/` | `R/checks.R` 35-51 (`trt` of length 1 or tau: native point-treatment survival); `R/density_ratios.R` `stack_data` (at `time > 1` with `length(trt)==1` only the censoring column is shifted, so the treatment factor at later nodes is exactly one); `R/lmtp_survival.R` (isotonic monotone curve, X14) |
| R `tmle3` at `ed72f8a` (already pinned in `tests/canonical/tmle3/Dockerfile`) | `_x13_tmle3_*.R` | `tmle3_Spec_survival.R` (long transform `T_tilde`, `Delta`, `k_grid <- 1:max(T_tilde)`; `N`, `A_c`, `pre_failure`; only binary, "TODO: support multi-level treatments"; one `Param_survival` for the treatment level only), `tmle3_Update_survival.R` (hazard-scale update by glmnet-constrained small steps, `delta_epsilon=1e-4`, `cvtmle=TRUE`): this is the one-step whole-curve construction of X14(b), not the iterated-mean TMLE |
| code | worktree | `longitudinal/data.py` (module docstring node order `L_t, A_t, C_t, Y_t`; `from_frame` 225-410; `_build`; `_encode_node_treatment`; `_refuse_duplicates`; `history_design` 933-), `longitudinal/sequential.py` (`Mechanism`, `fit_mechanism` 659-790, `seed_carried`), `longitudinal/estimator.py` (`_REFUSED` 179-, `LTMLE` 2257-2700, `LICENSED_BOOTSTRAP_DESIGNS` 299, `_design_kind` ~3150-3193, `HORIZON_INFIX` 272, `rmst`/`rmtl`/`curve`/`ratio`/`incidence_total`), `longitudinal/regimen.py` `resolve_plans`; `study.py` `LongitudinalTreatment` 569-736 and its dispatch at 2249, 2387, 2440-2488; `docs/technical-reference/longitudinal-tmle.md` (survival section, functionals table); `docs/development/method-benchmarking.md` (comparator rules, "one comparator per study is the framework limit today"); `tests/studies/canonical_ltmle_survival*.py`; `tests/studies/evidence/registry.py` `Margins`; `tests/discrete_law_survival.py`; `tests/canonical/{tmle3,ltmle,lmtp_crossfit}/Dockerfile` |

Not read first-hand: Stitelman, De Gruttola and van der Laan (2012) and van der Laan and Gruber
(2012) (bepress copies sit behind a bot wall from this machine). Both are already cited bases of the
shipped survival recursion, and X13 adds no step that depends on them beyond what the shipped
contract states. Moore and van der Laan (2009) and Cai and van der Laan (2020, MOSS) are
hazard-based and whole-curve constructions: they govern X14, not X13. Rytgaard et al. (`concrete`)
is continuous time: X6. The X14 and X6 planners read them.

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

| surface | today | locator |
| --- | --- | --- |
| survival and competing-risk recursion | wide table; one treatment column, one censoring column and one event column (or one per cause) per node; $Z_t=Y_t+(1-Y_t)Q^*_{t+1}$; cause-specific numerator over all-cause survival; pooled cross-fitting; weights; clusters; MSM; bootstrap; bands; `curve`, `ratio`, `rmst`, `rmtl`, `incidence_total` | `longitudinal/estimator.py`, `sequential.py`; `longitudinal-tmle.md` "Survival and competing risks" |
| baseline-only treatment | `treatment=["A"]` with $K>1$ event columns raises `DataError` ("outcome= names K column(s) but there are 1 treatment node(s)"). A str `treatment="A"` is iterated character by character. The only route is to copy `A` into `A1..AK`; the engine then *learns* $g_t(A_t\mid H_t)$ at every later node, a degenerate regression whose fitted value is near, not exactly, one, and the censoring designs carry $K$ copies of one column | `data.py` `from_frame` 290-345; `sequential.py` `fit_mechanism` |
| long-format input | none | - |

### 1.2 The row (roadmap text at f71548ce, lines 401-429)

Part (a): a point-treatment survival or cumulative-incidence curve as a design of its own,
intervening on the baseline treatment and censoring only; the contract states whether it builds the
treatment nodes from the baseline column or fits a separate recursion; a test pins that the two give
the same estimate on one law. Part (b): a converter from the `ftime`/`ftype` layout to the node
layout at a declared grid; refuses an event time outside the grid and a tie the grid cannot order;
states how it bins a continuous time; round-trips on a law whose times sit on the grid.
Acceptance: exact-law witnesses with a nonzero censoring mechanism; a registered ordinary study
against the pinned `tmle3`; a converter test for each refusal. Note: the acceptance names `tmle3`;
section 3.4 proposes `survtmle` instead (decision D1).

### 1.3 Contract

| item | contract |
| --- | --- |
| base result | Benkeser, Carone and Gilbert (2018): Section 2.1 (data structure: baseline $T$, then per visit censoring $A_k$ before endpoints $F_k,G_k$), Section 2.2 (intervention $T=t$, $A_1=\dots=A_K=1$), Section 2.3 (identification under sequential randomization and positivity), Sections 4.2-4.4 and the Appendix "general number of visits" (iterated-mean TMLE, key equations (5)-(7)), Section 5 (asymptotics "the same as" van der Laan and Gruber (2012); double robustness). Its implementation is `survtmle` `method="mean"`. For the multi-node history with time-varying covariates and for cross-fitting: the shipped bases, van der Laan and Gruber (2012) and Díaz et al. (2023) Theorem 3, with the survival encoding of Díaz et al. (2023) pages 849-850 |
| how part (a) is built | **from the baseline column.** The container stores the baseline arm at node 1 and marks nodes $2..K$ as *held*: the arm is the node-1 arm, and the treatment factor of every held node is the exact constant 1 (no learner). The recursion, masks, clever covariate, fluctuation and influence curve are the shipped code. No separate recursion |
| step 1 (identification) | Benkeser et al. (2018) Section 2.3, which is the shipped longitudinal g-formula at a regimen whose treatment nodes after the first are degenerate: $P(A_t=A_1)=1$, so $g_t(d_t\mid H_t)=1\{A_t=d_t\}$ and the factor on followers is 1. Díaz et al. (2023) page 850 states the same reduction for degenerate nodes. No extension step |
| step 2 (EIF) | the shipped telescoping EIF $D=\sum_t H_t(Q_{t+1}-Q_t)+Q_0-\psi$ with $H_t=1\{A=a\}\prod_{s\le t}1\{C_s=1\}/\{g_1(a\mid W)\prod_{s\le t}c_s\}$. This is Benkeser et al. (2018) Section 4.4 $H_k$ and `survtmle` `tmle_mean.R` IC lines 158-190 |
| step 3 (multi-arm) | indicator reduction on $1\{A=a\}$ for a categorical baseline node (shipped categorical nodes) |
| step 4 (competing causes) | shipped cause-specific recursion; Benkeser et al. (2018) Section 2.1 carries two competing endpoints |
| step 5 (long format) | a data transformation, no theory. The binning rule (2.3) is the discrete coarsening $C_k=1\{C\ge g_k\}$, $Y_k=1\{g_{k-1}<T\le g_k\}$; it identifies $P(T^a\le g_k)$ under the stated censoring condition below |
| step 6 (RMST on an unequal grid) | linearity: $\mathrm{RMST}_a(g_m)=\sum_{k=1}^m(g_k-g_{k-1})S_a(g_{k-1})$, a fixed linear functional of the reported curve (X20 standard step) |
| inherited conditions | (i) no unmeasured confounding of $A$ given $W$, and coarsening at random of censoring given $(A,W,\bar L_t)$ (Benkeser et al. 2018 Section 2.3 (i)-(iii)); for long-format input with continuous times, censoring independent of $T$ given $(A,W)$ *within* each grid interval, which makes the binning rule exact; (ii) positivity: $g_1(a\mid W)$ and the cumulative censoring survival bounded away from zero (Section 2.3); `g_bounds` stays the shipped heuristic; (iii) the second-order remainder $\sum_t\|Q_t-Q_{0,t}\|\,\|g/G-g_0/G_0\|=o_p(n^{-1/2})$ and Donsker or cross-fitting (shipped contract; Section 5 refers to van der Laan and Gruber 2012); (iv) a fixed grid that does not depend on the sample (a data-adaptive grid is a growing or random target, refused in 2.3) |
| estimand | $\psi_a(g_k)=P(T^a\le g_k, J^a=j)$ under baseline arm or baseline rule $a$ and no censoring; survival $1-\psi$ for one cause; contrasts, ratios (log scale), RMST/RMTL, joint curve band; all through the shipped result methods |

### 1.4 Definition of done (roadmap DoD applied)

- No new target name: the fit reports the shipped `risk_regimen[...]`, `cif_regimen[...]`,
  `ate_regimen[...]` names, so `tests/unit/test_registry.py` is unchanged. An evidence row for the
  point-treatment survival design is added to the longitudinal table of
  `docs/technical-reference/evidence.md` (which instruments see the IC, which mistakes none can see).
- Every refusal in 2.6 has a pre-fit test pinning type and message.
- Nonzero witnesses and mutation controls of 3.2 exist for the held factor, the binning rule, the
  tie rule, the cause map, the grid RMST, and the arm map.
- Architecture invariants: one level set per node, cumulative bounds, the targeted prediction
  carried, the mask identity `at_risk(t+1) == following(t) & event-free at t` (unchanged; re-pinned
  on the held design).
- Registered studies of 3.5 published with manifests; red cells routed by the pre-declared policy.
- Docs, references, prose ledger, roadmap edits of section 4; all local checks; CI green.

### 1.5 Parity table

| feature | `survtmle` 1.1.1 | MOSS (Cai and van der Laan 2020) | `concrete` 1.0.5 | `cleverly` after X13 |
| --- | --- | --- | --- | --- |
| input `ftime`, `ftype` (0 = censored), `trt`, covariates | yes | `T_tilde`, `Delta`, `A`, `W` | `time`, `status`, `trt`, covariates | **X13(b)** `TimeToEvent` / `LongitudinalData.from_time_to_event` |
| wide node input | no | no | no | **X13(a)** `treatment="A"` (one str) on `LongitudinalTreatment` / `LTMLE.fit` |
| discrete integer times, grid `1..max` | yes | yes | continuous | yes (default grid when every time is a positive integer) |
| declared grid with binned continuous time | no | no | n/a (continuous time) | **X13(b)** `grid=` |
| iterated-mean TMLE (`method="mean"`) | yes | no | no | **X13**, shipped recursion |
| hazard TMLE (`method="hazard"`) | yes | hazard one-step | yes (continuous) | X14(a) |
| one-step whole-curve targeting, monotone curve | no | yes | yes | X14(b) |
| continuous-time intensity | no | no | yes | X6 |
| binary treatment | yes | yes | yes | yes |
| more than two arms | refused ("not yet supported") | no | no | **yes** (categorical baseline node) |
| baseline dynamic rule $d(W)$ | no | no | yes (`concrete` static or dynamic) | **yes** (`DynamicRegimen` with one node, `rule_kind="known"`) |
| competing risks, cause-specific incidence | yes | no | yes | yes |
| survival curve at several times | `timepoints()` refits per time | whole curve | whole curve | `horizons=` (per-horizon passes) |
| right censoring depending on covariates | yes (pooled hazard) | yes | yes | yes (one model per node) |
| time-varying covariates after baseline | no | no | no | yes (wide path) |
| risk difference, ratio, survival ratio | difference via IC; no ratio | difference | RD, RR (linear-scale CI) | yes (log-scale ratio, joint IC) |
| RMST / RMTL | no | no | no | yes (X20; unequal grid added here) |
| simultaneous band over the curve | no | yes | yes | yes (multiplier band, shipped) |
| learners | `glm` formulas or SuperLearner | sl3 | Cox/coxnet/SL | sklearn-style learners |
| truncation | `gtol` on $g$ and $G$ separately | - | - | `g_bounds` on the cumulative product |
| bounded iterated means (`bounds=`, Section 4 of the source) | yes | no | no | **not in X13**; proposed for X22 (decision D4) |
| `Gcomp=TRUE` plug-in | yes | - | - | not reported as an estimate (out of scope) |
| cross-fitting | no | no | no | yes (`n_folds>1`, Díaz et al. 2023 Theorem 3) |
| observation weights, clusters | no | no | no | yes (shipped; clustered rules from X24/X25) |
| bootstrap | no | no | no | diagnostic print only for this design kind (2.7) |

---

## 2. Design

### 2.1 Two entry points, one container

1. **Wide path, part (a).** `LongitudinalData.from_frame(..., treatment="A", ...)`, and the same on
   `LTMLE.fit` and `LongitudinalTreatment(treatment="A", ...)`. A `str` declares one baseline
   treatment held over every node; a sequence keeps today's meaning. This follows the existing
   rule that `outcome=` declares the design by its shape (a name, a sequence, a mapping). Node
   count $K$ comes from the survival outcome (or from each cause's list). `time_varying=` and
   `censoring=` keep one entry per node.
2. **Long path, part (b).** `LongitudinalData.from_time_to_event(frame, *, time, event, treatment,
   baseline, grid=None, causes=None, id=None, weights=None, weights_type="probability",
   weights_estimated=False)` and the design class `TimeToEvent(time, event, treatment, baseline,
   grid=None, causes=None, cluster=None, weights=None, ...)`, exported from `cleverly` beside
   `PointTreatment` and `LongitudinalTreatment`. It builds the node arrays and calls the same
   `_build` as the wide path with `treatment_held=True`. The inverse
   `LongitudinalData.to_time_to_event()` returns `(time, event)` in node units for a held survival
   container (used by the round-trip test and the study runner).

Container additions (`data.py`): `treatment_held: bool` (default `False`), `time_grid:
tuple[float, ...] | None` (`None` on the wide path: the unit is the node index), and the source
column names for the long path (`time_name`, `event_name`) for `_check_prepared`. Add each new field
to `_ROW_FIELDS`/`_SHARED_FIELDS` (a test checks coverage). Storage: the treatment matrix stays
`(n, K)` with the baseline code replicated at each node where the unit is at risk, so every mask
(`regimen_masks`, `followed`, `at_risk`) is unchanged code.

### 2.2 Mapping onto the shipped recursion (no new theory)

| engine site | change on `treatment_held` | why it is exact |
| --- | --- | --- |
| `_build` treatment loop | encode node 1 only (`_encode_node_treatment`); copy codes and the level set to nodes $2..K$ on at-risk rows | one level set; nodes cannot disagree |
| `history_design(time, treatment=..., include_current=...)` | emit the treatment block of node 1 once; no block for held nodes | removes $K-1$ duplicate columns from every censoring design. Outcome regressions use `covariate_history` (no treatment columns), so they do not change |
| `fit_mechanism` | node 1: shipped. Held node $t$: no learner; `treatment[t][label] = ones(n)`, `treatment_by_fold` slabs of ones, `treatment_observed[t]` = one-hot of the observed code, empty diagnostics tuple. Censoring at every node: shipped | factor $1\{A_t=d_t\}$ is carried by the follower mask; Benkeser et al. (2018) $H_k$ has no later treatment factor; `lmtp` `stack_data` does the same |
| `preflight_mechanism_support` | skip held nodes | no model is fitted there |
| `resolve_plans` / `encode_assignment` | a plan on a held design must assign one arm per row, at node 1. Accept: an arm (broadcast), a `Regimen` whose arms are all equal, a `DynamicRegimen` with **one** node (a known rule on the baseline history), broadcast to every node. Refuse anything else (R9) | the intervention is on the baseline treatment only |
| survival seed, `_pseudo_outcome`, `_clever_covariate`, `_fluctuate_node`, pooled cross-fit targeting, IC, bands, MSM, replay, bootstrap | unchanged | they read masks and the cumulative product only |
| `_design_kind` | return `None` for a held design (no study registers its bootstrap); status rows and inference otherwise as shipped | keeps the bootstrap a diagnostic print (2.7) |
| result | `LongitudinalResult` gains nothing structural; `config` records `treatment_held` and `time_grid`; `summary()` prints "baseline treatment held over K nodes" and the grid | reporting |

### 2.3 Discretization rules (part (b))

One rule, stated in the contract and pinned by tests:

- grid $0=g_0<g_1<\dots<g_K$, declared (`grid=[g_1, ..., g_K]`), or by default
  $g_k=k$, $k=1..\max\{T_i: \text{event}_i\ne0\}$ when every time is a positive integer (the
  `survtmle` and `tmle3` convention).
- event of cause $j$ at time $T$: $Y^{(j)}_k=1$ for the $k$ with $g_{k-1}<T\le g_k$; a unit with
  $T>g_K$ is event-free through node $K$.
- censoring at time $C$: the unit is observed at node $k$ iff $C\ge g_k$, so $C_k=1\{C\ge g_k\}$.
  An integer-grid unit censored at $t$ is observed event-free through $t$ and has $C_{t+1}=0$
  (`survtmle` `makeDataList`/`estimateCensoring`; `tmle3` `pre_failure = t <= T_tilde`). A unit
  censored strictly inside $(g_{k-1},g_k)$ has $C_k=0$: it was not observed through the whole
  interval, so it leaves the interval's risk set before that interval's events. Under censoring
  independent of $T$ within the interval this is exact; counting it as observed would bias the
  interval hazard down.
- ties: one row is one unit with one time and one type, so a unit cannot tie with itself. Across
  units the rule orders every pair: an event at $g_k$ and a censoring at $g_k$ fall in node $k$, the
  event is observed and the censored unit is observed through $k$ (event precedes censoring, the
  `survtmle`, `tmle3` and MOSS convention). Decision D3: the roadmap's "tie that the grid cannot
  order" has no instance under this rule, and the docs state why.
- default grid on non-integer times: refused (R2), because the alternative (the sorted unique event
  times) is a sample-dependent grid, a growing target dimension.
- cost: $K$ nodes cost $K(K+1)/2$ outcome regressions per regimen and cause unless `horizons=`
  restricts them. The docs say so beside the default grid. No refusal on $K$.

Horizons: `TimeToEvent` estimands and `LTMLE(horizons=...)` on a gridded container take grid
times; the fit maps them to node indices and refuses a non-grid value (R7). Parameter names keep the
node index (`risk_regimen[treated @ t=2]`), so the engine and its parsers do not change, and
`curve()`/`to_frame()` gain a `time` column holding $g_k$ (decision D2).

RMST/RMTL on a gridded fit: `rmst(d, tau)` takes `tau` as a grid time $g_m$ and returns
$\sum_{k=1}^m (g_k-g_{k-1})S_d(g_{k-1})$ with IC $-\sum_{k=2}^m(g_k-g_{k-1})IC_{F_d(g_{k-1})}$;
`rmtl` likewise. The wide path keeps node units. This closes the evidence page's "calendar time on an
unequal grid" gap.

Causes: `causes=None` and event codes in $\{0,1\}$ give a survival fit (`risk_regimen`). Any other
code set, or a `causes=` mapping `{code: label}`, gives competing risks (`cif_regimen`), one cause per
nonzero code, labels `str(code)` by default. A one-cause mapping is competing risks by declaration,
as on the wide path.

### 2.4 API sketch

```python
from cleverly import CausalStudy, RegimeContrast, TimeToEvent

design = TimeToEvent(
    time="ftime", event="ftype", treatment="arm", baseline=["age", "stage"],
    grid=[30, 60, 90, 180], causes={1: "relapse", 2: "death"},
)
study = CausalStudy(frame, design=design)
result = study.identify(
    RegimeContrast(regimens={"treated": 1, "control": 0}, reference="control", horizons=[90, 180])
).estimate(outcome_learner=..., treatment_learner=..., censoring_learner=..., random_state=0)
result.curve()          # includes the `time` column
```

and the direct form `LTMLE({"treated": 1, "control": 0}).fit(LongitudinalData.from_time_to_event(...))`
or `LTMLE(...).fit(wide, outcome=["Y1", "Y2", "Y3"], treatment="A", baseline=[...],
censoring=["C1", "C2", "C3"])`. `CausalStudy` dispatch: every `isinstance(design,
LongitudinalTreatment)` site in `study.py` (2249, 2387, 2440-2488 at f71548ce) and the capability
rows in `methods.py`/`available_methods()` accept `TimeToEvent` and route to the longitudinal
provider. `TimeToEvent` and `LongitudinalData.from_time_to_event` join `EXAMPLE_TARGETS` with
compact runnable Examples (explicit learners).

### 2.5 Datasets

`cleverly.datasets.make_point_survival(n, seed, *, arms=2, causes=1, censoring=True,
time_varying=False, continuous_time=False, layout="long"|"wide")` returning `(frame, truth)`. Law:
$W_1\sim$ Bernoulli(0.5), $W_2$ uniform on $\{0,1,2,3\}$ (finite support, so the truth is an exact
finite sum); $A$ logistic in $W$ (probabilities in $[0.25,0.75]$; three-arm multinomial when
`arms=3`); discrete cause-specific hazards per node logistic in $(A,W)$; censoring hazard per node
depending on $(A,W)$ (nonzero, $\le 0.12$ per node); optional $L_t$ for the wide unpaired scenario;
`continuous_time=True` draws exponential $T$ and $C$ with $(A,W)$-dependent rates and returns the
closed-form truth $P(T^a\le g_k)$. Truth helpers live beside the generator, as `survival_truth`
does.

### 2.6 Refusals (pre-fit; exact messages are the implementer's starting text)

| id | trigger | type | message |
| --- | --- | --- | --- |
| R1 | a time that is missing, non-finite, or `<= 0` | `DataError` | `"time column {name!r} has {k} value(s) that are missing, not finite, or at or below zero, for example {v!r}. A time is measured from the baseline treatment, so the grid starts after zero and every time must be a positive number"` |
| R2 | `grid=None` and a non-integer time | `DataError` | `"time column {name!r} holds non-integer times, for example {v!r}, so there is no default grid. Declare grid=[g1, g2, ...]: a time t then falls in the node k with g(k-1) < t <= g(k). A grid read off the observed times would change with the sample, and the curve would then have no fixed horizons"` |
| R3 | `grid` empty, not strictly increasing, non-finite, or with a value `<= 0` | `ValueError` | `"grid must be a strictly increasing sequence of positive finite times; got {grid!r}"` |
| R4 | an event code not in `causes`, a negative or non-integer code, or no event at all by the last grid time | `DataError` | `"event column {name!r} holds code(s) {codes} that causes= does not name. Name every nonzero code, or recode a code as 0 if it means censored"` / `"... has no event at or before the last grid time {gK}; the curve would be zero"` |
| R5 | missing treatment or baseline value | `DataError` | the shipped presence messages |
| R6 | single-str `treatment` with an end-of-study (str) outcome | `DataError` | `"treatment={name!r} is one baseline column, which declares a point-treatment survival design and needs one event column per node (outcome=['Y1', 'Y2', ...]) or a cause mapping. A baseline treatment with one end-of-study outcome is a point-treatment fit: use TMLE, with delta= for an outcome that is missing at the end"` (decision D5) |
| R7 | a horizon or `rmst`/`rmtl` `tau` that is not a grid time on a gridded fit | `ValueError` | `"horizon {h!r} is not a grid time; this fit's grid is {grid}"` |
| R8 | `time_varying=` on `TimeToEvent` | `TypeError` | `"TimeToEvent reads one row per unit, so it has no covariate measured after baseline. Use LongitudinalTreatment(treatment='A', time_varying=...) on the wide layout"` |
| R9 | a plan on a held design that assigns different arms at two nodes, or a `DynamicRegimen` with more than one node | `ValueError` (at `fit`, before any learner) | `"regimen {label!r} assigns different arms at nodes {i} and {j}, but this design has one treatment decision, at baseline. Declare one arm, or a DynamicRegimen with one node whose rule reads the baseline covariates"` |
| R10 | `LongitudinalData` built by one path handed to a `TimeToEvent` or `LongitudinalTreatment` design that declares the other | `DataError` | the shipped `_check_prepared` text, extended with `treatment_held`, `time_grid`, `time`, `event` roles |

Shipped refusals stay (`shifts=`, `incremental=`, `delta=`, survival view with two or more causes,
`msm=` with `n_folds>1` unless X27 lifts it). Events beyond the last grid time and censoring beyond
it are not refused: the unit is event-free and observed through node $K$ (administrative end), as
`survtmle` does when `t0 < max(ftime)`.

### 2.7 Inherited surfaces

| surface | behaviour on the held design | evidence |
| --- | --- | --- |
| `n_folds>1` | shipped pooled construction | cross-fitted study 3.5 B |
| `id=` clusters | shipped cluster-as-unit IC; X24/X25 status rules (`unequal_cluster_plugin`, `few_cluster_plugin`) apply unchanged | clustered property cell in study A |
| weights | shipped tilted-law contract | weighted property cell in study A |
| `msm=` over arms and horizons | shipped in-sample (X27 for cross-fit) | exact-law test only; no study cell (declared gap in the evidence row) |
| `simultaneous=True` band | shipped multiplier band | joint-coverage cell in studies A and B |
| bootstrap | runs; `_design_kind` returns `None`, so it prints `bootstrap sd` and a percentile range | diagnostic only |
| `truncation_curve` | shipped replay | existing replay tests rerun on a held fit |

### 2.8 Files touched

`src/cleverly/longitudinal/{data.py,sequential.py,regimen.py,estimator.py}`, `src/cleverly/study.py`,
`src/cleverly/__init__.py`, `src/cleverly/methods.py` (capability rows),
`src/cleverly/datasets/{__init__.py, survival_point.py (new)}`; tests listed in 3; docs in 4.

### 2.9 How X14 extends this

X14(a) (hazard targeting, `survtmle method="hazard"`) and X14(b) (one-step whole curve, MOSS; `tmle3`
`tmle_survival` at `ed72f8a` as a second candidate) start from the same held container and the same
`TimeToEvent` input: per-node event indicators, at-risk masks, the censoring mechanism and the grid
are already there. X14 adds a targeting option on `LTMLE` (or a sibling estimator) that reads them.
Keep `fit_mechanism`'s held-node branch and the converter free of any per-horizon assumption so
X14 can reuse both, and keep the `survtmle` container generic (the runner takes `method=`), so X14
adds `method="hazard"` cells without a new image.

---

## 3. Evidence

### 3.1 Exact-law tests (new `tests/discrete_law_point_survival.py`)

A law that a finite sample realizes exactly (the `discrete_law_survival.py` pattern): $W$ binary,
$A\in\{0,1,2\}$ at baseline, three nodes $C_k\to Y_k$ (and a two-cause variant), an $L_2$ after
node 1, every conditional a multiple of 1/4 in $[0.25,0.75]$, **censoring depending on $W$ and $A$**
(the acceptance's nonzero censoring mechanism). `functional()` states $\psi_a(k)$ and the CIFs
longhand; `gateaux()` by complex step.

| test | asserts |
| --- | --- |
| point estimate = g-formula | every `risk_regimen`/`cif_regimen` at every horizon, every arm, to 1e-12 |
| IC = Gateaux derivative | every reported parameter (1e-12); this is the witness that the held factor is 1 and not $g_1$ again (a mutation that multiplies $g_1$ at held nodes leaves the point estimate at the truth, because targeting is zero there, but moves the IC) |
| identity with the copied-column wide fit (roadmap part (a)) | held design vs `treatment=["A","A2","A3"]` copies, both with `CellMeans` learners: estimates and ICs equal (bit-exact locally; `rtol=1e-12` in CI, per the X23 Linux ULP trap) |
| reductions | one-cause mapping = survival fit; event only at the last node = end-of-study fit (re-pinned on the held design) |
| mask identity | `at_risk(t+1) == following(t) & event-free at t` on the held design |

### 3.2 Nonzero witnesses and mutation controls

Each mutation is applied by monkeypatch in the test (no source mutation, so no backup is needed);
each must change a pinned number by more than its tolerance.

| component | witness |
| --- | --- |
| held factor = exact 1 | finite-sample fit with a misspecified, penalized treatment learner: the held fit differs from the copied-column fit (which learns $g_t\ne1$), and the held fit's cumulative product at node $t$ equals node 1's times censoring only |
| censoring map $C_k=1\{C\ge g_k\}$ | randomized no-covariate law with censoring at grid times: the declared map gives the exact Kaplan-Meier-type truth; the off-by-one map ($C_k=0$ for $C=g_k$) misses it |
| interval binning | continuous-time draw (`continuous_time=True`, n large, fixed seed) plus an exact hand table: censoring inside an interval sets $C_k=0$; the "observed through the interval" alternative is biased in the hand table |
| tie rule | a hand table with an event and a censoring at one grid time: event counted, censored unit observed through $k$; the censor-first alternative changes the estimate |
| cause map | asymmetric two-cause law; swapping codes swaps the labeled CIFs and fails the pinned values |
| arm map | three-arm law; third-arm probability mutation (as the multivalue longitudinal law) |
| grid RMST | unequal grid: `rmst` equals an enumeration truth; unit spacing misses it |
| round trip | `from_time_to_event` then `to_time_to_event` returns the input (integer grid, times on the grid); `from_time_to_event` equals the hand-built wide container field by field; a fit on each is bit-identical |
| targeting witness (study) | in the paired scenarios the outcome regressions are misspecified main-terms GLMs, so $|\hat\psi^*-\hat\psi_{\text{init}}|$ is reported and must be nonzero on both sides |

Refusal tests: one per R1-R10, each pinned to type and message, each raised before any learner
(assert with a learner that raises on `fit`).

### 3.3 Fast-suite modules

`tests/unit/test_point_survival_law.py` (3.1), `tests/unit/test_time_to_event_input.py` (2.3, R1-R8,
round trips), `tests/unit/test_point_survival_mutations.py` (3.2),
`tests/e2e/test_point_survival.py` (CausalStudy path, multi-arm, competing, weights, clusters,
`n_folds=2`, MSM, truncation replay, bootstrap prints diagnostic), additions to
`tests/unit/test_contrast_conveniences.py` (grid RMST/RMTL),
`tests/unit/test_point_survival_method_study.py` (study gates, transcription of the R runner's
inputs, as the existing `test_ltmle_survival_method_study.py`).

### 3.4 Comparator decision (D1)

| candidate | verdict |
| --- | --- |
| R `survtmle` 1.1.1, `method="mean"` | **Used for study A.** It is the implementation the governing source (Benkeser et al. 2018) publishes, and it is the same algorithm (iterated-mean TMLE, per-time logistic regressions on the at-risk set, logistic fluctuation, IC covariance). Same data layout as part (b). New container `tests/canonical/survtmle/Dockerfile`: `rocker/r-ver:4.5.2@sha256:fd4c...` (the shared base), `install2.r` Matrix speedglm SuperLearner plyr dplyr tidyr stringr ggplot2 ggsci, then the CRAN archive tarball `survtmle_1.1.1.tar.gz` checked by sha256 `d286799265f35f2ae7631f2f1714936ff2b1866cdd95a2848c252482f9ce23d0` and `stopifnot(packageVersion('survtmle') == '1.1.1')`. Fallback if 1.1.1 fails on R 4.5.2: GitHub `benkeser/survtmle@f973bcabdcc01d09f1e32fe98fb27346dde5d472` (2023-11-19) by tarball sha256, as the `lmtp` Dockerfile pins its commit. Binary arms only, so the three-arm scenario is unpaired |
| R `tmle3` `tmle_survival` at `ed72f8a` (pinned) | Not used for X13. It targets hazards by constrained small steps over the whole curve (`tmle3_Update_survival`, `cvtmle=TRUE`), the X14(b) construction, and reports the treatment arm only. Reserved for X14(b) beside MOSS. The roadmap acceptance line changes accordingly |
| R `lmtp` 1.5.4 (pinned), `trt` of length 1 | Not used: one comparator per study. A second opinion through a different density-ratio construction; its cross-fit uses the training-fold fluctuation, which the cross-fitted survival audit already rejected |
| R `ltmle` 1.3-0 (pinned) | Not used: its survival row is already the ordinary survival study's comparator; it adds no point-treatment witness beyond `survtmle` |
| MOSS, `concrete` | X14(b) and X6 |

Matching for the pairing (both sides, same realized data, same units): treatment `glm`
`W1 + W2` (correct); censoring per node logistic in `trt + W1 + W2`, which `survtmle` gets as the
fully time-interacted `glm.ctime` formula (separate per-time intercepts and slopes, so the pooled fit
equals per-node fits; the runner asserts it on the first replicate by refitting per node); outcome
regressions main-terms logistic per arm (`survtmle` `glm.ftime = "trt*(W1 + W2)"`, so the pooled fit
equals per-arm fits; misspecified on purpose, the targeting witness). Truncation: the law keeps every
cumulative probability above 0.1, and the runner records that neither `gtol=1e-3` nor `g_bounds`
binds (a count column that must be zero). Declared unmatched setting: the fluctuation submodel
(`survtmle` clever covariate per arm, unweighted; `cleverly` weighted intercept). Both solve the same
score equation, so the paired margin compares two targeting paths; the docs state it.

### 3.5 Registered studies

**Study A `point-treatment-survival` (ordinary, `reporting`).** Runner
`tests/studies/canonical_point_survival.py`, properties `tests/studies/point_survival_properties.py`,
artifacts `tests/canonical/survtmle_point_survival/`, R runner `run_study.R` (generic `method=`).

| scenario | law | paired | estimands |
| --- | --- | --- | --- |
| S1 survival, binary | `make_point_survival(arms=2, causes=1)`, $K=5$ integer grid | `survtmle` mean | `risk_regimen[a @ t=k]` for $a\in\{0,1\}$, $k\in\{1,3,5\}$; `ate_regimen[1 vs 0 @ t=k]`; `rmst(·, 5)` |
| S2 competing, binary | `causes=2`, $K=4$ | `survtmle` mean, `ftypeOfInterest` both | `cif_regimen[a, j @ t=k]`, $k\in\{2,4\}$; contrasts |
| S3 three arms + $L_t$ | `arms=3, time_varying=True`, wide path | none (declared) | three risk curves at $k\in\{1,3\}$, two contrasts |
| S4 continuous time | `continuous_time=True`, grid `[0.5, 1, 2, 3]` | none | risks at the four grid times (witness of the binning rule) |

n = 2,000; primary replicates 1,600 per scenario (MC SE of coverage 0.0054; exact 99% interval
half-width about 0.014 around 0.95, so the 0.90 floor is decisive). Property families (registry
`Margins` defaults, unchanged): `interval_calibration` (correctly specified: cell-mean outcome
learner over the finite $W$ support plus correct mechanisms; noise and shrunken-SE controls; 9,600
replicates, calibration band (0.92, 0.98), SE ratio (0.93, 1.07)), `double_robustness` (four cells,
1,200), `power` (n = 4,000, 800), `root_n_and_efficiency` (n = 1,000/2,000/8,000, 800),
`simultaneous_coverage` (curve band per arm and all-reported band), composition cells on S1:
`weighted` (fixed probability weights, interval calibration, 1,600) and `clustered` (60 equal
clusters, interval calibration, 1,600). Paired rules: mean paired difference within 0.15 pooled SD
(`paired_difference`), RMSE non-inferiority 1.10, SE ratio sanity; the nonzero targeting witness on
both sides. Truth: exact finite sums (S1-S3) and closed form (S4); no Monte Carlo truth.

**Study B `point-treatment-survival-crossfit` (`reporting`).** `n_folds=5`, S1 and S3, properties
only (empty equivalence artifact, as the cross-fitted survival study), interval calibration,
double robustness, simultaneous coverage; 1,600 / 9,600 replicates as above.

Budget (declared before the run; the implementer replaces the estimate with the smoke measurement
in step F4 and records it in the progress file): study A Python about 14 CPU-h, R about 3 CPU-h,
study B about 10 CPU-h. Python and R phases never concurrent; the fast suite never beside a run;
one heavy run on the machine at a time (tracker rule).

Pre-declared red-cell policy (written into the study module docstring and the progress file before
the declared run): both studies publish under `reporting`. A red joint-band cell is routed to the
existing owner `band-finite-sample`. A red cell on the clustered composition goes to the X24/X25
cluster owner that applies after those rows merge. Any other red verdict gets a new red-cell owner
`X13-finite-sample` in the roadmap red-cell table, with the closing condition "a re-declared cell
with its law, size or nuisance bounds declared before its run passes". No re-run with more
replicates, wider margins, or a changed law to buy a pass. A failed replicate fails the run.

---

## 4. Ordered checklist

1. Wait for X12 to merge. In the worktree: `git fetch && git merge origin/main`; confirm
   `.venv/Scripts/python.exe -c "import cleverly; print(cleverly.__file__)"` is under the worktree;
   run the fast suite once as a baseline.
2. A-steps (verify before code): A1 how `fit_mechanism` behaves on a censoring node with no censored
   at-risk unit, and on a survival node with no event among followers (does
   `_check_outcome_varies` or `preflight_terminal_outcomes` refuse?) at the merged HEAD; A2 the
   merged signatures of `history_design`, `fit_mechanism`, `resolve_plans`, `_design_kind`, and the
   X25/X27/F1/X12 additions to `_REFUSED`; A3 build the `survtmle` image (CRAN 1.1.1, fallback
   GitHub `f973bcab`), run the package example and one S1 replicate; record image digest and
   tarball sha256; A4 time one fit of each scenario at n = 2,000.
3. Engine (2.1-2.2): container fields and the str-`treatment` path; `history_design` single block;
   `fit_mechanism` held branch and `preflight` skip; plan broadcasting and R9; `_design_kind`;
   config/summary.
4. Converter and design (2.3-2.4): `from_time_to_event`, `to_time_to_event`, `TimeToEvent`,
   `CausalStudy` dispatch, capability rows, horizon grid mapping (R7), `curve()` `time` column,
   grid RMST/RMTL.
5. Dataset `make_point_survival` with truths (2.5).
6. Tests of 3.1-3.3; then ruff, mypy, fast suite.
7. Studies: R runner, container, study and property modules, `StudyRecord`s in
   `tests/studies/evidence/registry.py` (after `CANONICAL_LTMLE_COMPETING_CROSSFIT`), seeds, fast
   gates. Disposable smoke runs of both studies.
8. Docs (CLAUDE.md STE rules): new section "Point-treatment survival" in
   `docs/technical-reference/longitudinal-tmle.md` (contract table of 1.3, the binning rule, the
   identity, the inherited conditions) and a functionals-table row for the grid RMST;
   `docs/user-guide/longitudinal.md` (a "Time-to-event input" subsection with a runnable example);
   `docs/technical-reference/evidence.md` (new longitudinal row; RMST row drops "calendar time on an
   unequal grid"); `docs/technical-reference/index.md` row; two method-evidence pages (ordinary,
   cross-fitted); `scope-and-refusals.md` rows for R1-R10; `docs/references.md` (add Benkeser,
   Carone and Gilbert 2018 and `survtmle`); `docs/development/method-benchmarking.md` (a survival
   comparator survey table, 3.4); API pages for `TimeToEvent`. No notebook change (decision D6).
9. Roadmap: delete the X13 grid row and the X13 section. X14: dependency column "X13" becomes "the
   shipped point-treatment survival design"; the X14 text says it starts from `TimeToEvent` and the
   held design and adds `tmle3` `tmle_survival` at `ed72f8a` as the part (b) candidate beside MOSS.
   X6: replace the X13 link ("The point-treatment design of X13 ... come first") with a link to the
   shipped section. X22: add "bounded iterated means (`survtmle` `bounds=`, Benkeser et al. 2018
   Section 4)" if D4 is accepted. Red-cell owners: add `X13-finite-sample` only if a cell is red.
   Grep the tree for `X13` and `#x13-` and fix every link.
10. `python -m tests.prose`, judge findings, `--update`, record `accepted:` reasons; `nox -s docs`;
    ruff format/check over the tree; mypy; fast suite.
11. Push `agent/beta-x13` (run guard), write the red-cell policy into the progress file, run study A
    (Python then R), then study B; never concurrent with anything heavy.
12. Post-run: quote measured values through `tests/studies/evidence/claims.py`; red-cell ledger;
    re-run the fast suite; PR body.

## 5. Risks and open questions (proposed decisions)

| id | question | proposed decision |
| --- | --- | --- |
| D1 | comparator: roadmap names `tmle3`; `tmle3` `tmle_survival` is the hazard one-step (X14(b)) and binary-only | pair with `survtmle` 1.1.1 `method="mean"` (governing source's implementation, same algorithm, new pinned container); move `tmle3` to X14(b); edit the roadmap acceptance in this PR |
| D2 | parameter names by node index or by grid time | node index in names; grid time in a `time` column and as the input unit of `horizons`. Alternative (grid time in names) touches every name parser for no estimand change |
| D3 | "a tie that the grid cannot order" | none exists with one row per unit under the stated rule; document the two ordering rules and pin them by tests, no refusal |
| D4 | `survtmle` `bounds=` (bounded model, the source's main contribution) | out of X13; add to X22 as an option that keeps the default bit-identical. It is published (Section 4), so it needs no extension review |
| D5 | baseline treatment + multi-node censoring + end-of-study outcome | refuse (R6) in X13: well-posed and cheap in the engine, but no comparator and no study cell; no roadmap row unless the orchestrator wants one |
| D6 | notebook | no new notebook; user-guide example only. A later notebook may add a long-format step |
| R-a | X25/X27/F1/X12 reshape `fit_mechanism`, `history_design`, `_REFUSED` | A2 re-reads them after the merge; the held branch is a small isolated branch in each |
| R-b | `survtmle` may not run on R 4.5.2 (archived for check issues) | A3 fallback to the GitHub commit; last resort an older pinned `rocker/r-ver` digest declared in the manifest |
| R-c | sparse nodes on the default integer grid (no event or no censoring at some node) | A1 decides; if the engine refuses a constant node regression, the converter docs say to coarsen the grid; the default-grid behaviour must not crash with a non-refusal exception |
| R-d | the fluctuation path differs (clever covariate vs weighted intercept), so paired estimates differ at $o_p(n^{-1/2})$ | paired margin 0.15 SD; declared in the study page as two targeting paths |
| R-e | the band cells may be red, as on the shipped survival study | pre-declared route to `band-finite-sample`; no tuning |

## Orchestrator decisions (2026-10-03)
- D1 accepted: pair with survtmle 1.1.1 (new pinned container); move tmle3 tmle_survival pairing to X14(b).
- D2 accepted. D4 accepted (survtmle bounds= parity goes to X22). D6 accepted.
- D5: the reviewer must challenge the refusal of a baseline treatment with an end-of-study outcome under the generous rule; if it reduces to shipped point-treatment TMLE with censoring (a standard indicator/missing-outcome reduction), support it instead of refusing.
