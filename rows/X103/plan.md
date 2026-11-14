# X103 plan: covariate balance over time

Rev 2, 2026-11-14 (rev 1 reviewed in `plan-review.md`: amend then implement; every finding adopted, see the changelog at the end), cloud thread "Add covariate balance over time". Base: cleverly-tmle `main` at
`619ce112` (all `file:line` anchors below are at that commit). Source file: `rows/X103/sources.md`
(first-hand read of Jackson 2016; cited below as "S" with its section number). **[derivation]**
marks this plan's own reasoning, never the paper's claim.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Jackson JW (2016), "Diagnostics for confounding of time-varying and other joint exposures", *Epidemiology* 27(6):859-869, doi:10.1097/EDE.0000000000000547, read as the author's accepted manuscript (PMC5308856) | Table 1 (Diagnostics 1, 2a, 2b, 3 and footnote a), Table 2 (the general time-specific metric, weighted person-time `N`, and the three `N`-weighted summaries), the sections "Diagnostic Framework", "Estimating time-specific and summary diagnostics", the censoring subsection, Figures 2, 4, 5, 6 (S 2 to 5, 7) | the three diagnostics, their weights, the unweighted within-history pooled SD for the optional standardized scale, the `N`-weighted averaging over history, time and distance, the treatment of censoring (Diagnostics 1 and 3 among the uncensored; censoring checked as a second exposure; Diagnostic 2 with a cumulative censoring weight whose numerator ignores prior exposure), and the trellis display |
| the same paper's eAppendix, video abstract and the author's R code | not obtained (S 0, S 6) | nothing here rests on them. The plan uses only what the main text says about censoring as a second exposure (S 4, "check A(t) first and S(t) second within uncensored exposure history, in the study population and after joint inverse probability weights"), and refuses the regime-specific and bias-metric variants it defers there |

The shipped point-treatment balance is the house reference for wording and scale:
`src/cleverly/sensitivity/balance.py:335` (`covariate_balance`), `:256` (weighted moments), `:271`
(categorical covariate columns), and the Love plot `src/cleverly/plotting/_weights.py:625`.

## 1. Scope

### What ships

One public entry point keeps its name: `cleverly.sensitivity.covariate_balance(result)` returns
the existing `CovariateBalance` for a point-treatment fit, and a new **`BalanceOverTime`** for a
fit over time: every `LongitudinalResult` whose treatment nodes are categorical and whose fit
estimates or declares a treatment mechanism (LTMLE, SDR, IPSI, collaborative, the hazard engine,
working-model fits), and `ContinuousSurvivalResult`. `cleverly.plotting.balance` draws either.
Every refusal that names X103 today (`balance.py:564-610`; the `"balance": "X103"` cells of
`tests/unit/test_plotting_result_matrix.py`) draws, or turns into a refusal with a different,
stated reason (continuous or mixed treatment nodes, below).

`BalanceOverTime` holds three diagnostics, each a covariate mean difference between an arm `a′`
and the reference arm `a″` within a stratum, reported unweighted and weighted, on the raw and the
standardized scale, per stratum and as `N`-weighted averages:

| name in the API | Jackson | compares | within | rows | weights (weighted column) |
| --- | --- | --- | --- | --- | --- |
| `"confounding"` | Diagnostic 1 (unweighted column) and Diagnostic 3 (weighted column) | each covariate measured at or before node `t` (`W` and `L_1..L_t`) across the treatment `A_t` | the observed treatment history `Ā_{t-1}` | units at risk before `A_t`: uncensored through `t − 1` and, on a survival fit, event-free through `t − 1` | the fit's inverse probability of the unit's own path through `A_t`: treatment factors `1..t` (Jackson's `W_a(t)`) and **[derivation]** retention factors `1..t − 1`, cumulative prefix bounded by `g_bounds` as the fit bounds it. Jackson's Diagnostic 3 reweights treatment only, among the uncensored; the retention factors make the reference population the one with no censoring, which is the population the fit's estimand is defined in. They do not change whether the expected difference is zero (section 2, "Pre-exposure factors") |
| `"feedback"` | Diagnostic 2a | each covariate block `L_t` measured after node `s < t` across the earlier treatment `A_s` | `Ā_{s-1}` | units at risk before node `t` (so `L_t` is recorded) | the inverse probability of `A_s` alone (one factor, not cumulative), times the cumulative inverse retention through `t − 1` (Table 1, `W_{as(t−k)} = W_{a(t−k)} × W_{s(t)}`). The retention factors after `A_s` are the ones that move the expectation, since censoring after `A_s` selects on it |
| `"censoring"` | censoring as a second exposure (S 4, main text) | each covariate measured at or before node `t` across "stayed under observation after `t`" vs "censored at `t`" | `Ā_t` (the history through the current treatment) | units at risk before the censoring node `t` | the fit's inverse probability of the path through `A_t` (as in `"confounding"`, now including treatment factor `t`) times the inverse probability of the unit's own censoring outcome at `t` (retention or one minus it) |

**Fits that eliminate competing causes (`eliminate=`).** There `data.uncensored` is the composite
"passed the censoring node and had no eliminated event", `data.retained` is the censoring node
alone (`data.py:436-446`), `Mechanism.censoring_observed[t]` is the product of the censoring and
competing factors, and the two parts are `censoring_factor_observed` and `competing_observed`
(`sequential.py:413-418`, `:1655-1660`). The prefix factors in every weight are the composite
`censoring_observed`, and the risk set is the composite `uncensored`. Each removal mechanism is its
own exposure (S 4 applied to each): a `"censoring"` row at node `t` reads `retained[:, t]` with
`censoring_factor_observed[t]`, among the units at risk before the node; a row with exposure
`"eliminated <cause> at t"` (same diagnostic name, `"censoring"`) reads "no eliminated event at
`t`" with `competing_observed[t]`, among the units that passed the censoring node at `t`, with
the censoring factor of `t` added to the prefix. A test pins the pairing (section 4, test 4b).

The unweighted column of `"feedback"` is reported too (the raw difference), and documented as a
mix of confounding and feedback; the paper defines only the weighted one.

A **continuous-time survival fit** has one baseline treatment, baseline covariates only, and a
censoring hazard in continuous time. Its report holds three diagnostics:

- `"confounding"` at the baseline treatment (exposure node 1, covariates `W`, no history, every
  unit): Diagnostics 1 and 3 with the fit's `π̂(a | L)` (the record's `p1`), the point-treatment
  ATE weights.
- `"joint"` at each target time `t_k` **[derivation]**: the treated-versus-reference mean
  difference of each baseline covariate among the units whose status at `t_k` is known, unweighted
  and weighted by `1 / max(π̂(A | L) Ŝ_c(min(T̃, t_k)^- | A, L), weight_floor)`. "Status known" is
  an event of any cause at `T̃ ≤ t_k`, or `T̃ ≥ t_k` (inclusive: a unit administratively censored
  at `t_k` is known event-free there). For continuous all-cause `T`,
  `E[I(known) / S_c(min(T̃, t_k)^-) | A, L] = P(T ≤ t_k | A, L) + P(T ≥ t_k | A, L) = 1`, so under
  correct models the weighted arm means of `f(W)` both equal `E[f(W)]` and the difference is zero.
  This is the weighted population the fit's risk at `t_k` stands on. It is not Jackson's censoring
  diagnostic: it is an `A` contrast, and it cannot see a censoring-model error that shifts both
  arms alike (review finding 4: -0.001 under a wrong model against -0.002 under the true one).
  Event-free and uncensored units alone are not the reference set, because the event itself
  depends on `A` and `W`.
- `"censoring"` at each target time `t_k` and each arm `a` **[derivation]**: the difference
  between the `1/Ŝ_c(min(T̃, t_k)^- | a, L)`-weighted mean of each baseline covariate among the
  arm's status-known units and its observation-weighted mean in the whole arm, on the raw scale
  and divided by the arm's unweighted standard deviation. By the same identity it is zero under a
  correct censoring model; it is the censored-versus-not contrast at the level a continuous-time
  fit has (no censoring nodes), read in the spirit of S 4's censoring-as-exposure check. Its
  unweighted column is the plain status-known mean against the arm mean (the selection censoring
  makes). Its `contrast` reads `"known at t_k vs all, A = a"`; `history` is empty. Review sim C:
  [-0.0004, 0.0008] under the true model, [-0.167, -0.179] under one that ignores `W`.

Units followed past `t_k` read `record.retention_before[a, i, k]` (already stored, `S_c(t_k^-)`);
only units with an event at `T̃ < t_k` read the new `record.retention_at_time[i]`
(`S_c(T̃_i^-)`). A result with `data is None` (built by hand, `survival/result.py:656-657`) is
refused (refusal 6).

### What is refused, with which text

All refusals raise from `covariate_balance` (and so from `plotting.balance`). Reason codes are
the shipped `RefusalReason` members.

1. Continuous or mixed treatment node at any node the diagnostics read (MTP on a dose,
   `ltmle_mtp_censored`, `sdr_mtp_censored`): `DataError`, `DIFFERENT_ESTIMAND`:
   "`{node}` is a continuous treatment, so there are no treatment groups to compare at that
   node and the balance has no rows to fill." Alternative: "Check the density ratio of the policy
   with diagnostics.support()." (mirrors the point refusal at `balance.py:434-440`; Jackson's
   regression form for continuous exposures carries "extrapolations that are hard to justify",
   S 3, and is not offered).
2. g-computation and parametric g-formula fits: unchanged (`balance.py:571-580`,
   `INVALID_DECLARATION`).
3. `estimand=` passed with a fit over time: `ValueError`: "estimand= chooses the point-treatment
   weights (ate, att, atc); a fit over time is weighted by its treatment and censoring models
   at each node, so leave it out."
4. `"feedback"` on a survival-family fit (discrete time with an absorbing event): no rows, and
   the report's `omitted` field says why: "the covariates after a treatment are recorded only on
   units still free of the event, so a difference across that treatment mixes its effect on the
   covariate with its effect on survival" **[derivation]**. Jackson's Diagnostic 2 with censoring
   weights handles censoring, not truncation by an absorbing event. `diagnostic="feedback"`
   passed explicitly to the plot, or `average(diagnostic="feedback")`, on such a report raises
   `CapabilityError`, `DIFFERENT_ESTIMAND`, with that text.
5. A declared treatment factor that is a policy's own probability or an odds tilt does not change
   anything: the diagnostics read the **fitted treatment model at the observed history**
   (`Mechanism.treatment_observed`, `src/cleverly/longitudinal/sequential.py:359`), which every
   categorical node has whatever the regimen. Balance is a property of the treatment and
   censoring models, not of the regimen. The roadmap text says "among the units still following
   the regimen"; the plan uses every observed history, as Jackson does, and the delivered line
   records that choice.
6. A `ContinuousSurvivalResult` with `data is None`: `CapabilityError`, `INVALID_DECLARATION`:
   "covariate_balance reads the rows the fit read; this continuous-time survival result was built
   by hand and holds none."
7. Collaborative fits are not refused, but `summary()` and `plotting.notes` say: "The treatment
   model is the collaborative selection for each arm at horizon {h}; covariates the selection left
   out are not expected to balance." (`collaborative.py:2063-2098`.)

### Out of scope, with the reason

- Diagnostic 2b (propensity-score strata): it answers the same feedback question as 2a by
  conditioning on propensity-score strata instead of reweighting within history; the weighted form uses the fit's own models, which is
  what the report is about. Not refused (no call asks for it); recorded in the docs.
- Regime-specific diagnostics and the bias metrics weighted by covariate-outcome association:
  the paper defers both to the unread eAppendix (S 6). Not offered.
- Regression summaries (S 3): the standardization form "does not require a correctly specified
  model for covariate measurements"; the regression form is not offered.
- Balance across arms of more than two levels pooled into one number per covariate: rows stay
  per contrast; the summaries pool over the non-reference arms only as Jackson's footnote c says
  (below).

## 2. Theory

This is a descriptive report: no estimand of a causal effect, no interval, no test. The
linear-remainder check does not apply (no interval ships).

### The time-specific metric (Table 2, S 3)

For a diagnostic, an exposure node `τ`, a covariate node `τ_c`, distance `k = |τ − τ_c|`, a
history stratum `h` and a covariate `C`:

`Q_{h,τ,k} = M_{a′} − M_{a″}`, with `M_a = Σ_i w_i I(A_iτ = a, H_i = h) C_i / Σ_i w_i I(A_iτ = a, H_i = h)`

over the rows of the diagnostic, where `w_i` is the observation weight `b_i` (unweighted column)
or `b_i × W_i` (weighted column). Jackson writes the contrast as `E[W I(A = a′) C | H] −
E[W I(A = a″) C | H]` and calls it a mean difference in the weighted population; the normalized
(ratio) form is that mean difference **[derivation]**: with stabilized weights
`E[W I(A = a) | H] = P(A = a | H)`, so dividing by it is what makes each term a mean.

**Stabilization cancels inside a cell [derivation].** Jackson's stabilized weights have numerators
`Π P(A_s = a_s | Ā_{s-1})` that depend only on the treatment history. Within a cell
`(H = h, A_τ = a)` that history is fixed for Diagnostics 1 and 3 (and for 2a the numerator is the
single factor `P(A_s = a | Ā_{s-1})`, fixed in the cell), so the cell means are the same with
stabilized or unstabilized weights, and the report computes them with the unstabilized inverse
probabilities. The censoring numerator `P(S = 0 | S̄ = 0)` of Diagnostic 2 is a constant per node
and cancels likewise. Stabilization matters only for `N` (below), where the report uses
stabilized weights.

### Standardized scale (Table 1, footnote a)

`SMD = Q / s_h`, with `s_h` the **unweighted** pooled standard deviation within the stratum:
`s_h = sqrt((v_{a′,h} + v_{a″,h}) / 2)`, each `v` the observation-weighted sample variance of `C`
in that arm and stratum (`_weighted_moments`, `balance.py:256`). Both columns divide by the same
`s_h`, as the point report does. `s_h = 0` or a cell with fewer than two rows gives `nan` on the
standardized scale and the raw difference stays. The footnote calls the standardized scale an
option; the report gives both, and the plot draws the standardized one by default, because it
"places metrics for binary and continuous covariates on the same scale" and keeps the 0.1
threshold meaningful, as the point Love plot does.

### Weighted person-time and the summaries (Table 2)

`N_{h,τ,k} = Σ_i w̃_i I(A_iτ = a′, H_i = h) + Σ_i w̃_i I(A_iτ = a″, H_i = h)` with `w̃ = b`
(unweighted) or `w̃ = b × W^{stab}` (weighted), the stabilized weight whose numerator is the
empirical observation-weighted frequency `P_n(A_s = a_s | Ā_{s-1})` among the units at risk before
node `s` (and for censoring, the empirical retention among those at risk). Summaries, in Jackson's
order:

- over the non-reference arms within `(h, τ, k)` when the treatment has more than two levels
  (footnote c: "the person-time contributing to this metric is the sum over all exposure levels");
- `Q̄_{τ,k} = Σ_h Q N / Σ_h N` (over history);
- `Q̄_k = Σ_{h,τ} Q N / Σ_{h,τ} N` (over history and time);
- `Q̄ = Σ_{h,τ,k} Q N / Σ N` (over everything), and over declared ranges of distance (footnote d).

The same `N` weights average the standardized differences (each stratum's SMD uses its own `s_h`).
The unweighted and weighted columns average with their own `N`. A stratum whose SMD is `nan`
(`s_h = 0`, or fewer than two rows in an arm) leaves both the numerator and `Σ N` of the SMD
average, stays in the raw-difference average, and is counted in `dropped`. Averages are of the
**signed** differences, as Table 2 defines them; the plot draws the absolute value of the signed
average and a whisker over the strata's range, so strata of opposite sign stay visible (the
failure S 2 holds against the mean-weight check).

### Pre-exposure factors

For a contrast across `A_t` within `Ā_{t−1}`, any weight factor fixed before `A_t` (each `g_s`,
`c_s` with `s < t`) multiplies both arms' cell means alike once `1/g_t` makes `A_t` independent of
the past: `E[f I(A_t = a) C / g_t | h] / E[f I(A_t = a) / g_t | h] = E[f C | h] / E[f | h]` for
both arms. Those factors set the reference population (the uncensored population as a whole,
rather than the uncensored rows as they are) but not whether the expected difference is zero.
The same holds for the prefix of the censoring contrast. In the feedback diagnostic the
retention factors after `A_s` select on `A_s`, and there they do move the expectation (review
sim B2). Section 4 places the witnesses accordingly.

### Strata with no contrast

"Diagnostics need only be estimated at times when there is exposure variation given exposure
history" (S 7). A stratum where either arm has no row contributes nothing; the report counts the
strata and units dropped per `(diagnostic, τ)`, and the summary carries it. A node where no
stratum has both arms has no rows; this is reported, not raised.

### Which rows, which weights, exactly (discrete time)

Indices follow `LongitudinalData` (`src/cleverly/longitudinal/data.py:389`): nodes
`W, L_1, A_1, C_1, (Y_1), L_2, …`, `C_t` = still observed after `t`.

- At risk before `A_t`: `uncensored_through(t − 1) & event_free_through(t − 1)`
  (`data.py:3054`, `:3161`); the same rows the node's treatment model is fitted on
  (`sequential.py:1346-1358`).
- Treatment factor at node `s` for unit `i`: `treatment_observed[s − 1][i, code_is]`, the
  out-of-fold probability of the observed arm at the observed history (`sequential.py:357-359`);
  retention factor `censoring_observed[s − 1][i]` (`:360-362`), 1 when the fit has no censoring
  node.
- Confounding weight at `A_t`: `1 / bound(Π_{s ≤ t} g_s × Π_{s < t} c_s)`; censoring weight at
  `C_t`: `1 / (bound(Π_{s ≤ t} g_s × Π_{s < t} c_s) × p(C_t = observed))`, with
  `p = c_t` or `1 − c_t`. Feedback weight for `(A_s, L_t)`: `1 / (g_s × bound(Π_{u < t} c_u))`.
  `bound` clips into `g_bounds` (`config.g_bounds`, lower bound in practice), the prefix
  convention of `Mechanism.cumulative` (`sequential.py:443-462`) **[derivation]**: the fit bounds
  prefixes that include `c_t`, the diagnostic bounds the prefix it uses. The summary states the
  bound and the share of rows it moved.
- A node with a held treatment (`data.treatment_held`, identity nodes 2..T) is not an exposure:
  only node 1 is. An odds-tilt or policy node is an exposure like any categorical node.
- A repeated outcome's earlier `Y_s` sits in block `s + 1` of `time_varying` and is a covariate
  like any other there.
- First repeat only, as the point report (`balance.py:444`); `n_repeats` recorded.
- Covariate columns: the baseline block (`baseline_names`, covariate node 0) and each
  time-varying block (`time_varying_names[t − 1]`, covariate node `t`), as stored.
  `LongitudinalData` holds float columns with no categorical encodings, so a categorical
  covariate shows as the indicator columns the user passed.

## 3. Code

New and changed files (cleverly-tmle branch `claude/project-thread-oa3wlu`):

1. **`src/cleverly/sensitivity/balance_time.py`** (new):
   - `TimeBalanceRow` (frozen dataclass): `diagnostic`, `exposure` (node name, or
     `"censoring at t"`), `exposure_node` (int; 1-based; target-time index for the continuous
     censoring rows), `exposure_time` (float, grid or target time, else the node index),
     `covariate`, `covariate_node` (0 for baseline), `distance`, `history` (label such as
     `"A1 = 1, A2 = 0"`, `""` when none), `contrast`, `n_units` (rows in the two arms),
     `mean_group`, `mean_rest`, `mean_group_weighted`, `mean_rest_weighted`, `spread`,
     `difference_unweighted`, `difference_weighted`, `smd_unweighted`, `smd_weighted`,
     `person_time_unweighted`, `person_time_weighted`.
   - `BalanceOverTime` (frozen dataclass): `rows`, `treatments`, `diagnostics` (present),
     `omitted` (diagnostic → reason), `dropped` (per diagnostic and exposure: strata, units),
     `threshold`, `n`, `n_repeats`, `cross_fitted`, `limits`, `bounded_share`, `weighted_data`,
     `family` (`"longitudinal"` or `"continuous_survival"`); methods `to_frame(backend=)`,
     `average(over="history" | "time" | "all", *, scale="smd" | "difference", diagnostic=None,
     distances=None)` returning a frame of `N`-weighted averages (and `distances=` a sequence of
     `(low, high)` ranges for footnote d), `summary(detail=)`, `plot(**kwargs)`.
   - `balance_over_time(result, *, threshold)` (private, called from `covariate_balance`): the
     two readers `_longitudinal_cells(data, mechanism, g_bounds, ...)` and
     `_continuous_cells(data, p1, retention_before, retention_at_time, weight_floor, horizons,
     ...)`, written as functions of those inputs (not of a result) so the witnesses can pass true
     probabilities, one `_cells(...)` that groups rows by `(history, arm)` with `np.unique` on a
     history code matrix and computes the moments, and `_stabilized(...)` for `N`. The observed
     path prefix reuses the logic of `_observed_cumulative` (`estimator.py:3663-3685`), extended to
     stop before the node's own censoring factor.
   - Families the dispatch reaches: LTMLE, SDR, IPSI, collaborative, the hazard engine,
     working-model (MSM) fits, longitudinal IPW (`estimator.py:9289`), `SurvivalDRTMLE`
     (`drift.py:1836`), learned-regimen and separable fits. Cross-fitted SDR and IPSI read
     `result.mechanism` (the out-of-fold fit), not `fold_mechanisms`.
2. **`src/cleverly/sensitivity/balance.py`**: `covariate_balance` dispatches to
   `balance_over_time` for a `LongitudinalResult` (non-g-computation) or a
   `ContinuousSurvivalResult` before the point checks; `_refuse_sequential` (`:564-610`) keeps
   only the g-computation and non-mechanism branches (the `IMPLEMENTATION_GAP` / `X103` branch is
   deleted). Return annotation `CovariateBalance | BalanceOverTime`. `estimand=` with a fit over
   time raises (refusal 3).
3. **`src/cleverly/sensitivity/__init__.py`**: export `BalanceOverTime`, `TimeBalanceRow`.
4. **`src/cleverly/survival/engine.py`**: add `ContinuousSurvivalRecord.retention_at_time`
   (`(n,)`, `Ŝ_c(min(T̃_i, grid_end)^- | A_i, L_i)` at each row's received arm, predicted as `p1`
   is, before any bound), computed next to `retention_at_targets` (`engine.py:781-791`) from the
   local `(2, n, M)` `retention_before` array before it is released, read at
   `searchsorted(grid, T̃_i, side="left")` (the product strictly before `T̃_i`, the same side as
   the targets read), and copied into the record
   (`:904`). Storage only; no estimate reads it (result-neutral, no study rerun).
5. **`src/cleverly/plotting/_balance_time.py`** (new) and **`_weights.py`**: `_balance_object`
   (`_weights.py:582`) passes either report type through and returns a `BalanceOverTime` for a
   fit over time, and `balance` hands it to
   `_balance_time.draw(...)`. New keyword arguments on `balance` (ignored, with a `ValueError`,
   on a point fit when given a non-default): `diagnostic="confounding" | "feedback" |
   "censoring" | "joint"`, `view="summary" | "panels"`, `nodes=None`.
   - `view="summary"` (default): one panel per exposure node (up to three across), covariates on
     the y axis grouped by covariate node, the absolute value of the history-averaged signed SMD
     with a whisker over the strata's range, hollow marker unweighted and filled marker weighted, the dashed threshold line: the point Love plot's
     visual language, so a reader who knows one reads the other.
   - `view="panels"`: Jackson's trellis (Figures 2 and 4): rows are exposure nodes, columns
     covariate nodes (swapped for `"feedback"`, as Figure 4 swaps them), signed weighted SMD on
     x, one small dot per history pattern sized by `N`, and the `N`-weighted average as a larger
     marker. Capped at the nodes passed in `nodes=` (default: all when `T ≤ 4`, else the last four
     exposure nodes; the notes name the cap).
   - Continuous-survival `"joint"` and `"censoring"`: one panel per target time (and per arm for
     `"censoring"`).
   - No note text on the figure (`assert_no_note_text`); `plotting.notes(fig)` names the weights,
     the bound, the dropped strata and the covariates not drawn. Short title
     ("Covariate balance over time"), one-line subtitle.
6. **`src/cleverly/_summary/_balance_time.py`** (new): the printed summary (short: per
   diagnostic and exposure node, the history-averaged weighted and unweighted SMD of each
   covariate above the threshold, and the count under; full: every averaged row and the dropped
   strata).

## 4. Tests

Two layers. The **witnesses** call the cell function directly, `_longitudinal_cells(data,
mechanism, g_bounds, ...)` and `_continuous_cells(data, p1, retention_before,
retention_at_time, weight_floor, horizons, ...)`, with a `LongitudinalData` built from a simulated
frame and a hand-built `Mechanism` (or arrays) holding the **true** probabilities, so no learner
noise enters and a fit's preflight cannot refuse. The **integration** tests run real small fits.
All witnesses use numpy's `default_rng(seed)` with a fixed seed (stable across numpy versions),
and each threshold sits between the pass and mutation values with a margin of at least 4 Monte
Carlo SDs on both sides, computed in the sizing runs below (n = 400,000 for the population value,
30 to 40 replicates at the test's n for the SD; scripts in this row's scratch, quoted numbers).

### Laws (all binary treatments, `expit` = logistic)

- **Law L** (discrete, two or three nodes): `L1 ~ N(0, 1)`, `A1 ~ Bern(expit(0.8 L1))`, retention
  after node 1 `c1 = expit(1 + A1 − L1)`, `L2 ~ N(0.8 A1 + 0.5 L1, 1)`,
  `A2 ~ Bern(expit(0.3 A1 + 1.2 L2))`, `L3 ~ N(0.4 A1 + 1.2 A2 + 0.5 L2, 1)`.
- **Law L′** (feedback retention witness): law L with `c1 = expit(0.5 + 1.5 A1 − 1.5 L1)`.
- **Law H** (history witness): `A1 ~ Bern(0.5)`, `L2 ~ N(A1, 1)`, `A2 ~ Bern(expit(−0.5 + 1.5 A1))`.
- **Law K** (continuous time): `W ~ N(0, 1)`, `A ~ Bern(expit(0.5 W))`, event hazard
  `0.5 exp(0.3 A + 0.8 W)`, censoring hazard `0.4 exp(0.8 W + 0.8 A W)` (depends on `W`
  differently by arm), `t_k = 1`; about 71% of units have a known status at `t_k`.

### Witnesses (population value; SD at the test's n)

| # | what | n | pass value | mutation | threshold |
| --- | --- | --- | --- | --- | --- |
| 2 | history stratification: D1 of `L2` across `A2` within `A1`, law H | 50,000 | −0.002 (SD 0.011) | drop the stratification: 0.332 (SD 0.008) | pass `|·| < 0.1`, mutation `> 0.2` |
| 3 | D3 weight: SMD of `L2` across `A2` within `A1`, among retained, law L, weight `1/(g1 c1 g2)` | 50,000 | 0.007 (SD 0.041) | drop `g2`: 1.18 (SD 0.017); unweighted 1.14 | pass `|·| < 0.2`, mutation `> 0.6` |
| 4 | censoring diagnostic at `C1`: `L1` across retained/censored within `A1`, law L, weight `1/(g1 p(C1))` | 50,000 | −0.016 (SD 0.040) | drop the `C1` factor: −0.98 (SD 0.014); unweighted −0.87 | pass `|·| < 0.2`, mutation `< −0.5` |
| 5a | feedback retention: 2a of `L2` across `A1` among retained, law L′, weight `1/(g1 c1)`; truth `0.726` | 100,000 | 0.735 (SD ≈ 0.011) | drop `c1`: 0.841 (SD ≈ 0.008) | pass `|· − 0.726| < 0.053`, mutation outside it |
| 5b | feedback not cumulative: 2a of `L3` across `A1` among retained, law L, weight `1/(g1 c1)` | 50,000 | 0.773 (SD 0.013) | cumulative `1/(g1 c1 g2)`: 0.583 (SD 0.017) | pass `> 0.68`, mutation `< 0.68` |
| 10a | continuous `"joint"`: `W` across `A` among status-known at `t_k`, law K, weight `1/(π S_c)` | 200,000 | −0.014 (SD ≈ 0.019) | drop `S_c`: −0.165 (SD ≈ 0.006); unweighted 0.31 | pass `|·| < 0.08`, mutation `< −0.12` |
| 10b | continuous `"censoring"`, arm 1: status-known `1/S_c`-weighted mean of `W` vs arm mean, law K | 200,000 | −0.015 (SD ≈ 0.021) | `S_c` from a per-arm constant hazard (ignores `W`): −0.39 (SD ≈ 0.003) | pass `|·| < 0.15`, mutation `< −0.25` |
| 10c | the same, arm 0 | 200,000 | 0.003 (SD ≈ 0.002) | −0.166 (SD ≈ 0.002) | pass `|·| < 0.08`, mutation `< −0.12` |

SDs marked ≈ are scaled from the 50,000-row runs by `sqrt(50,000 / n)`. The implementation
re-runs the sizing at the test's n before fixing the thresholds and records the numbers in the
test module's docstring.

**Pre-exposure factors carry no witness, by design (review finding 1).** For a contrast across
`A_t` within `Ā_{t−1}`, every factor fixed before `A_t` (each `g_s`, `c_s`, `s < t`) multiplies both
arms' weighted means alike once `1/g_t` makes `A_t` independent of the past, so its expected
difference stays zero with or without it (review sim A: 0.0039 with `c1`, −0.0038 without). The
same holds for the prefix in the censoring contrast. Test 1 pins those factors exactly on a hand
calculation instead.

### The other tests

1. **Hand-computed cells.** A ten-unit, two-node panel, a hand-built `Mechanism` and `g_bounds`;
   every `M_a`, `Q`, `s_h`, `SMD`, `N` (stabilized) and each summary of one diagnostic of each kind,
   against numbers written out in the test. Pins the pre-exposure factors and the prefix bound.
4b. **Eliminated competing cause.** On an `eliminate=` fit (small `make_longitudinal_survival` with
   two causes, in sample, explicit learners): the `"censoring"` row at node 1 reads `retained` with
   `censoring_factor_observed`, and the `"eliminated <cause> at 1"` row reads the competing
   indicator with `competing_observed`. A mutation that pairs `retained` with the composite
   `censoring_observed` changes the weighted means (asserted unequal to the shipped values by more
   than 1e-3, on a fixed fit).
6. **Stabilization.** Cell means equal under stabilized and unstabilized weights (to 1e-12); the
   `N`-weighted averages differ, and match the stabilized hand values of test 1.
7. **Bound.** A unit whose prefix falls below `g_bounds[0]` gets weight `1 / g_bounds[0]`;
   `bounded_share` counts it.
8. **Survival family.** On `make_longitudinal_survival`, rows exclude units with the event before
   the node; `"feedback"` is in `omitted` with its text; the plot with `diagnostic="feedback"` and
   `average(diagnostic="feedback")` refuse with `DIFFERENT_ESTIMAND` and that text.
9. **Held treatment.** On a `TimeToEvent` LTMLE fit only node 1 is an exposure; censoring rows
   exist at every censoring node.
10d. **Engine field.** On one small continuous-time fit: `retention_at_time` equals the
   `(2, n, M)` retention-before array read at each unit's own grid index and received arm (checked
   through a test hook that recomputes it from the record's hazards on the same grid, or, if the
   array is not reachable, against `retention_before[:, :, k]` for units whose `T̃` equals a target
   time); the field draws nothing from the RNG (two fits with the same seed, with and without
   reading the field, give equal estimates and `off_grid_share`). Neutrality against `main` is
   shown once in the PR description (same fit on both commits, estimates printed), not asserted
   with literal numbers.
11. **Refusals.** Continuous node (DataError text), mixed node, g-computation (unchanged),
   `estimand=` with a fit over time (ValueError text), `data is None` on a hand-built continuous
   result (refusal 6), point-only keyword misuse in `balance`.
12. **Every family the dispatch reaches** builds a report, with one numeric check each (the rows'
   `n_units` at node 1 sum to the at-risk count): LTMLE, SDR (cross-fitted), IPSI, collaborative
   (and its note text, refusal 7), hazard engine (`hazard_multinode`, `hazard_time_varying`,
   `hazard_mtp` with three arms), working-model (`hazard_msm`), longitudinal IPW
   (`estimator.py:9289`), `SurvivalDRTMLE` (`time_to_event_drtmle`), learned-regimen and separable
   fits, a repeated outcome, a vector node.

Plot tests, in `tests/unit/test_plotting_balance_time.py`: structural tests that read the artists
(marker x positions against `average(...)` values, whisker ends against the strata range, panel
titles against exposure nodes, dot counts against history patterns), a `BalanceOverTime` passed
directly, `assert_short_title`, `assert_no_note_text`, the notes text, and a render check per view,
per diagnostic and per family.

Matrix: `tests/unit/test_plotting_result_matrix.py` cells move from `"X103"` to `"draws"` for 19
families (including `hazard_mtp`, a three-arm categorical policy on a held design), and to the
continuous-node refusal text for `ltmle_mtp_censored` and `sdr_mtp_censored`.

Meta tests that cover report classes (review finding 6): a summary fixture
`tests/unit/summary_fixtures/balance_time.py` (one longitudinal and one continuous-survival report,
with a `read_balance_time` reader that `test_summary_contract.py` checks every printed number
against), `test_summary_coverage.py` then sees the class built, `BACKEND_ROUTES` entries in
`test_estimator_contract.py` for `BalanceOverTime.to_frame` and `average`, any new note codes, and
`docs/api/object-index.rst` entries (`test_documentation_api.py`).

Docstring examples: `BalanceOverTime` and the longitudinal path of `covariate_balance` get an
`Examples` section on `make_longitudinal(n=200)` with explicit `LogisticRegression` learners.

## 5. Studies

None. The report is a descriptive function of the fit's stored nuisances and the data: no
interval, no coverage claim, no default that moves an estimate. The engine change (item 4 of
section 3) is storage-only and leaves every registered continuous-survival study's numbers
unchanged; test 10d pins that it draws nothing from the RNG, and the PR description shows the
same fit's estimates on `main` and on the branch. Correctness is shown by exact hand-computed cells
and by large-n deterministic witnesses with mutation controls (section 4), which is what the
roadmap's acceptance asks ("the estimand is stated from the source, the refusals that name this
item draw, and a structural test reads the figure against the report's numbers").

## 6. Plots and assessment

No new estimator, engine, target family, estimand or support key. One new result class,
`BalanceOverTime` (a report, not a fit), and one new record field.

| operation | on `LongitudinalResult` (categorical nodes) | on `ContinuousSurvivalResult` |
| --- | --- | --- |
| `plotting.balance` | supported, test_plotting_balance_time + matrix cells | supported, same |
| `plotting.forest, curve, overlap, weights, learners, calibration, targeting, influence, repeats, bootstrap, confounding, sensitivity, zipper` | unchanged: nothing they read changes (the record field is new, and only `balance` reads it) | unchanged, same reason |
| `sensitivity.covariate_balance` | supported (returns `BalanceOverTime`) | supported |
| diagnostics, refutation, validation and sensitivity facades (`result.diagnostics`, `refute`, `sensitivity`) | unchanged: `covariate_balance` is a free function and is not a facade row today (grep at `619ce112`: no `balance` row in `_support_rows.py`, `assessment.py`) | unchanged |

`KINDS` (`tests/unit/_capability_sweep_support.py`): no kind added, since the row adds no method,
engine, target or estimand that `tests/unit/test_sweep_coverage.py` counts. The plot matrix gains
no family and no `OTHER_INPUTS` entry (that dict lists public `cleverly.plotting` names, and none
is added); `BalanceOverTime` is a report like `CovariateBalance`, which the matrix covers through
the fits. The report-class meta tests (summary coverage and contract, `BACKEND_ROUTES`,
`object-index.rst`) are in section 4.

## 7. Docs

- `docs/api/sensitivity-validation.md`: `BalanceOverTime`, `TimeBalanceRow`, and the
  longitudinal path of `covariate_balance` (new code fence → `PRELUDES` entry in
  `tests/unit/test_documentation_runtime.py`).
- `docs/api/plotting.md`: the `balance` section gains the fit-over-time views; rewrite the refusal
  sentence at `:114-116` ("Covariate balance over time is not drawn for any fit over time") and
  the `CovariateBalance.plot()` mention at `:65` to name both report types.
- `docs/api/object-index.rst`: `BalanceOverTime`, `TimeBalanceRow`.
- `docs/user-guide/results-assessment.md`: the page has no balance subsection today (balance appears
  only at `:74` and `:1137`), so add a "Covariate balance" section under "Diagnostics" (`:277`)
  that covers the point report in two sentences and then balance over time, for the
  data-scientist reader: what a weighted difference near zero means at a
  later treatment, which units count (still observed and, for survival, event-free), that the
  history strata are the earlier treatments, that it is descriptive.
- `docs/technical-reference/`: the exact definitions (section 2 of this plan, with Jackson's
  Table 1 and 2 locators and the [derivation] points stated as the package's choices) on the page
  that owns longitudinal diagnostics (`longitudinal-tmle.md`, a "Covariate balance over time"
  section), and the continuous-time rows (`"confounding"`, `"joint"`, `"censoring"`, with their
identity) in `docs/technical-reference/continuous-time-survival.md`.
- `docs/references.md`: Jackson (2016) entry (DOI; read as the accepted manuscript).
- `docs/examples/plots.ipynb`: one cell drawing `balance` on the longitudinal fit the notebook
  already makes (X100 added such fits), re-executed; slow tier run for that notebook.
- Roadmap: X103 leaves `docs/roadmap.md` (table row `:165` and section `:1940`) and joins
  `docs/roadmap-delivered.md`; the X100 delivered line's "moved to X103" stays. The delivered line
records that the report uses every observed history, as Jackson does, where the roadmap text said
"among the units still following the regimen".
- Prose ledger: `python -m tests.prose`, judge, `--update`, record reasons.

## 8. Order of work and dependencies

One cleverly-tmle PR. No dependency on an open row. X101 (assessment of continuous-time survival
fits) touches `ContinuousSurvivalResult` facades, not `ContinuousSurvivalRecord`; X6 PR C touches
the engine's targets. The record field goes at the end of the dataclass to avoid a conflict with
either. Main is frozen until the 0.2.6 release PR #673 merges; the branch is built meanwhile and
merges main right before it merges (it edits plot-matrix cells).

1. engine field + test 10d;
2. `balance_time.py` readers and cells, tests 1-12;
3. dispatch and refusals in `balance.py`;
4. plot module and plot tests, matrix cells;
5. summary text;
6. docs, notebook, roadmap, prose ledger.

## 9. Open questions, with recommendations

1. **Censoring diagnostic for a continuous-time fit.** Settled in rev 2 by the review: the
   status-known `A` contrast stays as `"joint"`, and a per-arm `"censoring"` row (status-known
   `1/Ŝ_c`-weighted mean against the whole arm) is added; the interval form is not needed.
2. **Feedback on survival-family fits.** Omit with the reason (refusal 4); review agreed.
3. **Default plot view.** The history-averaged summary (absolute value of the signed average,
   with a whisker over the strata), with Jackson's trellis as `view="panels"`; review agreed.
4. **Return type of `covariate_balance`.** One function returning either class; its Returns
   section names both; review agreed.

## Changelog

- Rev 2 (review `plan-review.md`, 3 blockers, 2 majors, 9 minors, 3 nits, all adopted):
  witnesses moved onto the cell function with true probabilities, with laws, population values,
  SDs and thresholds (findings 1 to 3, 12); the pre-exposure-factor argument stated and the
  retention witness moved to feedback (1); "not cumulative" pinned on `(A1, L3)` (2); a dedicated
  continuous law (3); the continuous `A` contrast renamed `"joint"` and a per-arm `"censoring"`
  row added (4); eliminated competing causes paired explicitly, each removal mechanism its own
  exposure, test 4b (5); report-class meta tests (6); retention factors in D3 marked
  [derivation] (7); status-known definition, stored-field reading and `data is None` refusal (8);
  signed averages, whisker, `nan` strata (9); docs list (10); collaborative note (11); full family
  list and `_balance_object` passthrough (13); categorical restoration dropped (14); 2b wording
  (15); refusal line (16).
