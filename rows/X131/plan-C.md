# X131 plan, Part C: calibration of the longitudinal and continuous-time longitudinal hazards

Rev 4, 2026-12-06 (rev 2: plan review 1, `plan-C-review.md`; rev 3: plan review 2,
`plan-C-review-2.md`; rev 4: plan review 3, `plan-C-review-3.md`; every finding adopted, the tables
at the end of each review file map them; plan loop closed)

Code anchors are at cleverly-tmle main `7fec4e78` (the longitudinal files are unchanged at
`4e179ed7`). Scope: `rows/X131/scope.md`, Part C. Part A (`rows/X131/plan.md`, merged in #991 and
#1000) gives the interval form of the censored PIT and its Wald test. Part B
(`rows/X131/plan-B.md`, rev 5) gives the sample-split studentized test. This part adds the
path form of the interval and a per-step form of the split test. Checks:
`rows/X131/pilot-c/` (`seqpit_check.py`, the review's `reduction.py`, `residual_split.py`,
`frailty.py`).

## 0. Sources read

| source | locator | what it gives this part |
| --- | --- | --- |
| Brown, Barbieri, Ventura, Kass and Frank, "The time-rescaling theorem and its application to neural spike train data analysis", *Neural Computation* 14(2), 325-346, 2002 (author copy, `sources-4.md` section 1) | statement and eq (2.8), p. 329; proof, eqs (2.9)-(2.15), pp. 329-330 (the last gap censored, eq (2.11)); Section 2.2, eqs (2.16)-(2.18) | for one point process with a continuous conditional intensity given its history, the compensator at the event times is a unit-rate Poisson process: the rescaled gaps are i.i.d. Exp(1) and the gap open at the end of observation is censored. No censoring by another process, no discrete or step compensator, no pooling of subjects |
| Czado, Gneiting and Held, "Predictive model assessment for count data", *Biometrics* 65, 2009, read as the 2007 manuscript (archived `rows/X130/sources-local.md` section 7, plans `48ba2db^`) | Section 2.1, eqs (1)-(5), pp. 4-6; Appendix B, eq (B.1), pp. 23-24 | the randomized PIT `P(x−) + v(P(x) − P(x−))` is uniform for a discrete forecast; its expectation over `v` is the interval form |
| Kim and Ramdas (2024), arXiv 2011.05068v7 (`sources-4.md` section 2) | Section 2.2, Lemma 2.1, Remark 2.4 | the studentized split mean is N(0, 1) under the null given the learning half, even when the learned function shrinks to zero |
| Zhao, Dalmasso, Izbicki and Lee (2021), arXiv 2102.10473v6 (Part B plan, section 0) | Theorem 1 | a PIT test passes any model equal to the true law given a reduction of the covariates; section 2.1 below is its sequential form |
| Parts A and B | `plan.md` section 2.1, `plan-B.md` sections 2.1-2.3 | the interval contribution's mean is the bin widths; the split test's null law |

**Read locally (`sources-5.md`, plans #1455):** Haslinger, Pipa and Brown (2010), "Discrete time
rescaling theorem", *Neural Computation* 22(10), 2477-2506, section 2.4, eqs (23)-(25). For a clock
that fires it is the randomized PIT that section 2.1 writes, with the clock's own past and external
covariates. It treats no censoring or stopping and no general filtration, so the stopped clock's
interval and the filtration condition are this plan's own derivation. The docs and `path_intervals`
cite it for the fired clock only (cleverly-tmle 3031e525).

## 1. Scope

**Ships** (one cleverly-tmle PR):

1. `censored_pit(result)` and `local_calibration(result)` accept a `longitudinal` fit (survival,
   competing-risk, end-of-study or repeated outcome) and a `continuous_longitudinal` fit. The
   `IMPLEMENTATION_GAP` refusals that name Part C (`survival/diagnostics.py:776`) go.
2. Two readings per clock:
   - **global**: the censored PIT of each unit's path (section 2.1), through Part A's Wald test;
   - **per-step**: a split test of the step residuals against the step's history (section 2.3),
     through `local_calibration`. On these families `local_calibration` runs the per-step test;
     on `continuous_survival` it stays Part B's test.
3. Clocks, with a fixed key set per family. A clock the fit does not model is present in the
   mapping, withheld, with its reason, so indexing never raises `KeyError`.

   | family | keys | `"survival"` reads | `"censoring"` reads | `"visit"` reads |
   | --- | --- | --- | --- | --- |
   | `continuous_survival` | `survival`, `censoring` | Part A, unchanged | Part A, unchanged | absent |
   | `longitudinal` | `survival`, `censoring` | the all-cause hazard on a fit whose record holds `initial_hazards` (`LTMLE(survival_model="hazard")` with any regimen, `msm=`, separable and learned regimens included, `estimator.py:1705`, `:3429`; `SurvivalCTMLE`; `SurvivalDRTMLE`); withheld ("the fit models no event hazard") on iterated-mean `LTMLE`, `SDR`, `IPSI`, and on an end-of-study or repeated outcome ("the outcome is not a time to event") | the retention model on every TMLE of the family | absent |
   | `continuous_longitudinal` | `survival`, `censoring`, `visit` | the all-cause death intensity | the censoring intensity | the visit intensity, up to the cap; withheld at `K* = 0` ("no visit is modelled before the last target time") |

   The survival clock keeps Part A's key, `"survival"`, in every family (it is the all-cause
   survival curve's clock; the text calls it the survival clock, not a death clock). A fit with no
censoring in the data withholds `"censoring"` ("no unit is censored").
4. The return type changes from a pair to `dict[str, CensoredPIT]` and `dict[str,
   LocalCalibration]`. `cleverly` keeps no backward compatibility, so Part A's and Part B's
   callers, tests, docs and plot paths change in the same PR. `CensoredPIT.curve` and
   `LocalCalibration.curve` (typed `str`, `diagnostics.py:306`, `:945`) take `"visit"`, and
   `_pit.Curve` (`_pit.py:73`) widens its `Literal`; `_local_seed` keys the curve by index
   (`diagnostics.py:1041`), so `"visit"` takes index 2. `LocalCalibration` gains
   `form: Literal["baseline", "per_step"]`. New instruments for `resolve(...)`, one per family,
   reading and clock that the study registers, join `evidence.md`.
5. Storage. The `longitudinal` record already holds what the clocks need (section 4): the
   out-of-fold initial hazards at each unit's path and the out-of-fold retention at the observed
   history. The `continuous_longitudinal` record keeps no per-row intensity at the observed
   design, so this part adds a prediction pass and `ContinuousLongitudinalRecord.clocks`
   (section 4).
6. A registered study, `longitudinal-calibration` (section 6), with verdict rows per family,
   clock and reading.

**Out of scope.** A per-cause reading (refused, as in Part A, until a source defines a
cause-specific censored PIT). The treatment model at each node or visit: `learners()` reads its
calibration (X105, X130). The continuations of the hazard path with covariates after baseline:
regressions of soft pseudo-outcomes, listed by `nuisance_models()` as
`LONGITUDINAL_CONTINUATION_NOT_SCORED`. An eliminated competing event (`D_t`,
`longitudinal-tmle.md:334`): both clocks refused with `IMPLEMENTATION_GAP` (section 2.6). Non-TMLE
estimators: sequential g-computation, IPW and the parametric g-formula refuse with
`API_REDIRECTION`, as in Part A.

## 2. Theory

### 2.1 The path PIT and what it can see

Take one unit and one clock, observed on ordered steps `s = 1, 2, ...` (the nodes of a
`longitudinal` fit, the grid times of a `continuous_longitudinal` fit). Let `F_s` be a filtration
that holds the clock's own history and the stop indicators, `λ_s = P(fire at s | F_s, at risk)`,
`μ_s = −log(1 − λ_s)` and `M_s = Σ_{r ≤ s} μ_r`.

**Coupling [derivation].** Let `N` be a unit-rate Poisson process independent of everything, and
let the clock fire at the first step `s` with a point of `N` in `(M_{s−1}, M_s]`. Given `F_s` and
no point in `(0, M_{s−1}]`, the residual process is unit-rate Poisson, and `M_s` is a function of
`F_s`, so the clock fires at `s` with probability `λ_s`. Every other variable, the stops included,
is drawn from its conditional law given the observed past, which does not read `N`. The coupled
process has the law of the observed data. With `τ` the first point of `N` and `U = 1 − e^{−τ}`
uniform:

- a clock that fires at `s` has `U` uniform on `[1 − e^{−M_{s−1}}, 1 − e^{−M_s}]`, Czado's
  randomized PIT with `F(s) = 1 − Π_{r ≤ s}(1 − λ_r)`;
- a clock stopped after `s` without firing has `U` uniform on `[1 − e^{−M_s}, 1]`.

So the unit's contribution `c` is Part A's interval with `before = Π_{r < s}(1 − λ_r)` and
`through = Π_{r ≤ s}(1 − λ_r)`, the product of the hazards along the unit's observed path, and
`E[c | F_0] = w` bin by bin. Part A's Wald test applies unchanged.

**What this does and does not need.**

- It holds for **any** filtration containing the clock's history and the stops. The coarse
  filtration `(W, A, C̄, Ȳ)` with its own hazard `P(Y_t | W, A, at risk, C_t = 1)` satisfies it.
  A fitted hazard that omits a covariate measured after baseline estimates that coarse hazard,
  so it is calibrated on the path PIT, globally and on any baseline regressor. That is Zhao et
  al.'s Theorem 1 in sequential form. Review run R1 (`pilot-c/reduction.py`, 300 draws, `n =
  2000`): coarse fits without `L_k`, flexible or main-term, of the hazard or of the retention,
  reject 0.03 to 0.07 on every global and baseline-local column. The rev 1 claim of 100% power
  read a plug-in (`base_lam`) that is no fit; it is withdrawn.
- It does **not** need coarsening at random. The stops are drawn from their observed-data
  conditionals in the coupling, so the reading tests the fitted hazard against the observed-data
  hazard on the fit's own at-risk rows (`uncensored through t`, `hazard.py:1349-1350`,
  `sequential.py:1537`). Coarsening at random is what makes that hazard the full-data hazard. So
  the reading keeps its level when coarsening at random fails, and cannot detect that failure.
- It does need: the hazard read at `F_s` (predictable: no value measured at or after the step),
  trained on the clock's own at-risk set, and out of fold.

The global reading therefore sees errors that no filtration can explain: a wrong time shape, a
wrong functional form in a covariate the model does read, a wrong link, and a history window that
forgets older history the law reads (`markov_order=`, the continuous-time window `x_k`, the frozen
window past the cap). A window is not a filtration, since the steps' conditioning sets are not
nested: review 2's run V3 rejects at 1.00 a fit exact given `(W, A, L_k)` on a law that also reads
`L_{k−1}`. It is blind to a covariate omitted **at every step**, which leaves a nested coarser
filtration (0.07 in the same run), and to the failure of coarsening at random. The per-step test
(section 2.3) is the instrument for omissions.

### 2.2 The `longitudinal` clocks

The node order is `L_t, A_t, C_t, Y_t` (`longitudinal-tmle.md:54`, `:347`): censoring at node `t` is
decided given `(H_t, A_t)`, before the event.

| clock | at risk at node `t` | fires at `t` | stopped after `t` without firing | hazard at `t` |
| --- | --- | --- | --- | --- |
| survival (all causes) | uncensored through `t`, event-free before `t` | an event of any cause at `t` | censored at `t + 1`; reaching the last node event-free | `Σ_l λ_l(t)` (`hazard.py:1374-1376`), the initial hazards at the unit's observed path: `InitialHazards.observed` where it is set (a continuous or mixed baseline node, a treatment at several nodes), else the observed level of `.hazards` |
| censoring | uncensored before `t`, event-free before `t` | `C_t = 0` | an event at `t`; reaching the last node uncensored | `1 − c_t`, `c_t = Mechanism.censoring_observed[t]` |

- **Declared retention.** At a node with a divided declared retention, `censoring_observed`
  holds the declared probability (`sequential.py:1664-1668`); units are censored there and the
  clock is not modelled. The censoring clock is not at risk there: a censoring at such a node
  stops the clock before `t` (`[0, G(t − 1)]` in the PIT's orientation), and a unit passing it
  carries on with no factor. Valid by section 2.1, since the stop is decided from the observed
  past. A tilted declaration is estimated from the sample (`known_mechanism.py:559-581`,
  `sequential.py:1691-1712`) and is read as fitted. A node with no censoring
  (`no_censoring_nodes`) adds nothing. A fit whose every node is declared withholds the clock
  ("no censoring model was fitted").
- **Every estimator reads `mechanism.censoring_observed`**, the out-of-fold fit that held-out
  rows divide by. `fold_mechanisms` are refits for the training rows (`estimator.py:9192-9208`,
  `sdr.py:433-446`) and are not read.
- **End-of-study and repeated outcomes.** The censoring clock is read with the end of follow-up
  as its only other stop (an end-of-study outcome has no event; a repeated outcome's events do
  not stop censoring). The survival clock is withheld.
- **`TimeToEvent` grid.** Node `t` is `(g_{t−1}, g_t]`; a censoring at `g_t` sits at node `t + 1`
  (`longitudinal-tmle.md:1066`); the table reads it as is.
- **Repeats.** With `repeats > 1` both readings use the first draw (`result.repeats[0]`), each of
  whose nuisances is out of fold; the reading says so.
- **`SurvivalCTMLE`.** The survival clock reads `fit_hazards`' Super Learner initial hazard
  (`collaborative.py:2036-2042`). The censoring model is the last horizon's collaborative
  selection of `g2`, chosen by the outcome's penalized risk (`collaborative.py:2406-2476`), which
  may omit censoring covariates that do not drive the outcome. The reading runs and its text
  names the selection ("the last horizon's collaboratively selected censoring model; a selection
  that drops a censoring covariate the outcome does not need is rejected by design"); it carries
  no verdict (section 6).

### 2.3 The per-step split test

Restart the clock at each step: for unit `i` and step `s`, the step residual is
`e_is = R_is (dN_is − λ̂_is)`, with `R_is` the clock's at-risk indicator. On a
`continuous_longitudinal` fit the step is a segment `k` and the residual is the segment's
martingale residual `e_ik = Σ_{u ∈ segment k} R_iu (dN_iu − dΛ̂_iu)`, with section 2.5's tie rules.
Under the null `E[e_is | F_s] = 0` (a martingale difference; for a segment, a sum of them, with
`F_s` the segment's start).

On the restarted one-step clock the interval contribution satisfies `c_is − w = (Y_is − λ_is)
(u1 − u0)(λ_is)`: the bin vector is a known function of the hazard times the residual, so the PIT
bins add nothing at a node over the residual, and one regression replaces ten.

**Test.** Split the units (the clusters under `id=`) in half with the recorded seed (Part B's
rule). On the training half, regress `e_is` on `X_is = (s, H_s)` over the at-risk unit-steps with
the default regressor (Part B's `HistGradientBoostingRegressor`). On the test half,
`f_i = Σ_s e_is ĥ(X_is)`, summed by unit (by cluster under `id=`), and
`t = √m f̄ / s_f`, `p = 1 − Φ(t)` (one-sided, Kim and Ramdas Lemma 2.1, Part B section 2.3).
`E[f_i | training half] = 0` under the null, the `f_i` are i.i.d. given the training half, and
Part B's argument holds.

**Regressors, one rule for both families.** `H_s` is the full observed history at the step, not
only what the fitted model reads: `W`, every earlier and current `L`, every earlier and current
`A` (both clocks read `A_t`, decided before `C_t` and `Y_t`), the step index, and on
`continuous_longitudinal` the step's time `s_k`, up to the cap's `K*` visits. So the test can see
a `markov_order=` restriction and the continuous-time window restriction, on which that fit's
identification rests. A per-step rejection on `continuous_longitudinal` can be a window too
short, an omitted covariate or a form error, and the reading's text names all three. The design
is built from `data.with_markov_order(None)`, not the node designs, which apply `markov_order=`
(`longitudinal/data.py:1398`). The regressors of a segment are read at its start; the jump at a
visit time `s_{k+1}` belongs to segment `k` for death and visit and to segment `k + 1` for
censoring (section 2.5). **Layout:** one pooled regression over the at-risk unit-steps, with the columns of a
history not yet measured at that step filled with 0. The step index is a column, and which columns
are unmeasured is a function of it, so the fill loses nothing and any regressor works. The "where"
table averages each history column over the rows where it is measured. A declared censoring node's rows are not at-risk rows of the
censoring clock's design.

**Weights.** Observation weights are one value per unit by construction (`data.py:662-663`). The
regression is unweighted; the test studentizes `ω_i f_i`, which has mean zero for weights fixed
at baseline, and the global Wald reads `ω_i Σ_g (c_ig − w)` with the weighted covariance.

**Unit sums.** Within a unit, `E[e_is e_is' ĥ ĥ'] = 0` for `s < s'` (the later residual has mean zero
given `F_s'`, which fixes the earlier terms), so a row-studentized test is also asymptotically
sized; review run R3 (`frailty.py`) shows the same for pooled visit gaps under a strong frailty
(0.033 pooled, 0.030 unit sums). The plan studentizes unit (or cluster) sums because clusters
require it and it is robust to a fitted, slightly wrong hazard; it has no mutation control, and
the plan says so rather than register one that cannot fail.

Review run R2 (`pilot-c/residual_split.py`, 300 draws, `n = 2000`, a linear `ĥ` on `(t, W, A,
L_t)`): true hazard 0.053, hazard without `L_k` (R1's main-term coarse fit) 1.00.

The baseline local test of Part B is not offered on these families: the per-step test at the
first step reads the same baseline regressors, and its later steps add the history.

### 2.4 Fitted hazards: in sample and bounds

Out of fold the hazards are fixed functions of each unit's past given the training folds, so
sections 2.1 and 2.3 hold for the fitted ones as a hypothesis. In sample both readings are
withheld, as Part A's is. As in Part B (its section 2.4, item 1), a correct out-of-fold fit makes
both tests conservative: review 2's run V2 reads 0.000 to 0.020 per step and 0.013 to 0.018
globally. A fitted size cell therefore cannot show an anti-conservative statistic; the oracle
cells LO1 and CO1 are the binding size checks. A fold whose training rows hold no censoring
predicts retention 1 (`sequential.py:1683`, `:1691`, `:1717`); a held-out unit censored there fires
at hazard 0, a real misfit, and the reading's text names it. The readings read the initial hazards, not the targeted ones clipped by
`alpha=` or `node_bounds=`. A hazard of 0 or 1 is read as it is.

### 2.5 The `continuous_longitudinal` clocks and tie rules

The steps are the fit's grid times up to the last target time. The jumps are the fitted
`dΛ̂(u | window)` of each process, each bounded as the fit bounds that process: the combined death
jumps (bounded below one at `JUMP_BOUND`; the record's `jump_bound_share` reports the share), the censoring jumps clipped to `[0, 1]`
(`_longitudinal_stream.retained`, `survival/longitudinal.py:1082`), the visit jumps at their own
bound (the record's `visit_bound_share` reports the share); the product is `Π(1 − dΛ̂)`, as the fit uses. The fit's
at-risk sets carry δ-shifts (`survival/longitudinal.py:1366`, `:1384-1391`): a visit at-risk set
stops at `stop − δ` on a death exit; a censoring at-risk set stops at `stop − δ` on a death or
visit exit and enters at `entry − δ`; the death at-risk set is unshifted. The clocks follow them:

| clock | stop | `before` / `through` at the stop time `u` | window of the jump at a visit time `s_{k+1}` |
| --- | --- | --- | --- |
| survival | censored at `u` | through `u` (a censoring at `u` follows the deaths at `u`) | pre-visit `x_k` |
| survival | follow-up past the last target time | through the last target time | |
| censoring | death at `u` | before `u` | |
| censoring | follow-up past the last target time | through the last target time | |
| censoring | visit at `u` | not a stop: the clock continues into segment `k + 1` | post-visit `x_{k+1}` (`jumps(..., closed=True)`, `_longitudinal_stream.py:151-152`) |
| visit | death at `u` | before `u` | pre-visit `x_k` |
| visit | censored at `u` | through `u` (the fit keeps a unit censored at `u` at risk of a visit at `u`) | |
| visit | the cap, the last target time | through that time | |

**The visit clock** is a recurrent process: each visit restarts it, and a unit gives one interval
per gap. Gap contributions are uncorrelated martingale differences, not independent; the Wald
test and the per-step test use unit sums of `c_ig − w` and of `f_ig`. The global Wald statistic
tests `Σ_i Σ_g (c_ig − w) = 0` against the covariance of the unit sums (`pit_reading(groups=)`).

**The cap.** The reading uses the largest cap `K*`'s fits (as `record.treatment_rows` does,
`survival/longitudinal.py:2022`). The visit clock reads the gaps starting in segments `0` to
`K* − 1`; no gap starts in segment `K*`. The survival and censoring clocks run past the cap on
segment `K*`'s window, as the fit does. When the regimes' caps differ, the caveat says the
reading describes the largest cap's fits, which only the regimes at that cap used.

### 2.6 What is refused or withheld

| case | outcome | reason |
| --- | --- | --- |
| a per-cause reading | refused, `IMPLEMENTATION_GAP` | as Part A |
| an eliminated competing event (`D_t`) | refused, `IMPLEMENTATION_GAP`, both clocks | the composite at-risk set `{C_t = 1, D_t = 0}` makes the censoring target a composite (`longitudinal-tmle.md:361`); which clock reads `D_t` is a later plan's |
| iterated-mean `LTMLE`, `SDR`, `IPSI`; an end-of-study or repeated outcome | survival clock withheld | no event hazard is fitted, or no time to event |
| every censoring node declared or empty | censoring clock withheld | no model |
| an in-sample fit | both readings withheld | as Part A |
| clusters (`id=`) | read: cluster sums in the covariance, the split by cluster | |
| observation weights | read (per unit by construction; section 2.3) | |
| non-TMLE estimators | refused, `API_REDIRECTION` | as Part A |

### 2.7 What it cannot show

Part A's caveats, except that its coarsening-at-random sentence ("the test reads only under the
estimator's own coarsening-at-random assumption") is replaced on these families by: "the reading
tests the fitted hazard against the observed-data hazard; coarsening at random is what makes that
the full-data hazard, and the reading cannot check it". Plus: each clock tests its own model only;
the global reading cannot see a covariate omitted at every step (section 2.1), and it can reject
a fit that is correct given its own window (`markov_order=`, `x_k`, the frozen window past the
cap), which the reading's text says; the per-step test sees
omissions only inside the observed history, and on `continuous_longitudinal` only up to the cap; the event clock reads the hazards at the observed history, not under the
regimen; past the visit cap the visit clock is not read; the continuations are not read.

## 3. Code

- `survival/_pit.py`: `path_intervals(hazards, at_risk, fires, stops, ...)`: a unit-by-step
  hazard array and the masks to `(before, through, status, unit)` per unit or gap; `groups=` on
  `pit_reading` (unit sums before the covariance); `step_reading(residual, design, unit, seed,
  regressor, weights)` for section 2.3; `weights=` on all three. Pure numpy and scikit-learn.
- `longitudinal`: `_clock_arrays(result, clock)` beside the family's `nuisance_models()`, reading
  `initial_hazards` and `mechanism.censoring_observed` of `result.repeats[0]` and the data's node
  masks; the per-step designs from the node designs.
- `continuous_longitudinal`: a new prediction pass after the fit (section 4), filling
  `ClockRows` (frozen dataclass: `unit`, `clock`, `gap`, `segment`, `before`, `through`,
  `status`, `residual`, `window`).
- `censored_pit` and `local_calibration` dispatch on the family and return the fixed key sets.
  Verdict licences through `resolve(...)` with the new instruments.

## 4. Storage and cost

- **`longitudinal`.** Verified by the review: `InitialHazards.observed` and the observed level of
  `.hazards` are out of fold and at each unit's own path, on the baseline path (`fit_hazards`,
  `estimator.py:8912`) and the covariate path (`hazard_backward.fold_hazards`, `:1204-1283`, which
  stitches `observed` per fold). Pooled hazards (`hazard.py:1694-1704`), pooled censoring
  (`sequential.py:1524-1529`, `:1683-1689`) and `joint_learner=` censoring
  (`estimator.py:9153-9167`) are further paths; each gets a witness test (section 5). No new
  storage.
- **`continuous_longitudinal`.** The node sources cannot be reused: they are per regime, hold
  only that regime's followers, and evaluate death and censoring at the regime's slot design
  (`survival/longitudinal.py:1496-1520`). The new pass predicts each cap-`K*` fold model
  (`_CapFits.hazards`, `.visit`, `.censoring`, `:1343-1439`) for its own held-out units at the
  observed design `nuisance.design(data, coded, seg.visit)` (the design `_fit_cap` trains on,
  `:1347`), over every segment, on the grid up to the last target time. Time `O(rows · M)` per
  process, the order of one targeting pass; memory bounded by blocks, as `_NodeSource` does, with
  only `ClockRows`' `O(rows + gaps)` floats kept. The family's predicted peak behind
  `check_longitudinal_memory` (`survival/longitudinal.py:612`, `:1850`) adds the pass.

## 5. Tests

- **Construction.** `path_intervals` against a hand loop on three units (fires, stopped, end); the
  per-step design's missing columns on a three-node fit;
  the law of `seqpit_check.py` with true hazards at `n = 20,000`: bin masses within 4 SE of `1/B`;
  the per-step residuals' mean within 4 SE of 0.
- **Witnesses** ("change one stored value, the reading changes"), one per storage path: baseline
  hazard path, covariate path, `SurvivalCTMLE`, `SurvivalDRTMLE`, iterated-mean `LTMLE`, a repeated
  outcome's censoring clock, `markov_order=0` (the per-step design still holds the full history),
  weights, an `msm=` fit, the V6 law of review 2 (a fit exact given its window, which the global
  reading rejects), `SDR`,
  `IPSI`, pooled hazards, pooled censoring, `joint_learner=` censoring, a multi-node treatment's
  `observed`, a `TimeToEvent` grid, competing risks, clusters.
- **Mutations**, each with a control on which it vanishes:
  - the survival clock read at a regime's level of `.hazards` instead of the observed level, on a
    law with a treatment effect on the hazard (control: no effect);
  - an off-by-one node in the at-risk mask (censoring at `t` stopping the survival clock after
    `t` instead of `t − 1`);
  - a declared node read as `c_t = 1` (retention 0.7; control: declared 1);
  - the censoring window off by one segment, and the visit clock read through `u` on a death at
    `u`, each on a law with ties at visit times (controls: no ties);
  - the visit clock's gaps not reset.
- **Tie rules.** A unit test that rebuilds the fit's own at-risk masks for the three processes
  from `ClockRows` and matches them.
- **Non-follower.** A `continuous_longitudinal` unit that deviates from every regime: its
  survival product differs between the slot design and the observed design, and `ClockRows`
  holds the observed one.
- **Refusals and withholds** of section 2.6, one each; the fixed key sets.
- **Return type.** Part A's and Part B's tests, docs examples and plot paths on the mapping.

## 6. Studies

One registered study, `longitudinal-calibration`, gated as Parts A and B: size, Wilson upper at
most 0.075; power, Wilson lower at least 0.75; a mutation, Wilson lower at least 0.90. Each fit
gives both readings of each clock it models. A reading that a cell is not built for is recorded as
a descriptive rate beside it.

Laws. **LD**: six nodes, binary `A` held, `W`, a binary-or-normal `L_k` after baseline that drives
the hazard and the censoring (`seqpit_check.py`'s law, with its constants fixed in P0). **LDq**: LD
with a quadratic term in `L_k` in the hazard and in the retention. **LT**: competing risks on a
`TimeToEvent` grid, baseline covariates only, covariate-dependent censoring. **CT**: the
registered continuous-time study's law (`tests/canonical/continuous_time_longitudinal`), with its
visits stopped by design after a number `V` below every fold's cap at `n = 2000` (P0 sets `V` and
checks `K* ≥ V`), so that no cell reads a past-cap misfit (review 3's `cap.py`: 1 to 3.5% of
person-time past the cap on the registered law). **CTn**: CT with a non-proportional
(time-varying) effect of `L` on the death and censoring intensities.

Each power cell reads its own law variant (`LD-h`, `LD-c`, `LDq-h`, `LDq-c`, `CT-d`, `CT-c`,
`CT-v`, `CTn`), equal to the size law except for the one coefficient P0 tunes. The size and oracle
cells read the size laws (LD, LT, CT), which P0 does not move.

| cell | estimator | law | nuisances | gated reading |
| --- | --- | --- | --- | --- |
| LF1 | `LTMLE(hazard, one_step)`, 10 folds | LD | correct logistic hazards and retention | size: global and per-step, both clocks |
| LF2 | same | LD-h | hazard without `L_k` | per-step survival power (global: descriptive, about α) |
| LF3 | same | LD-c | retention without `L_k` | per-step censoring power (global: descriptive) |
| LF4 | same | LDq-h and LDq-c | hazard, then retention, linear in `L_k` | global power, both clocks (per-step: descriptive) |
| LF5 | `LTMLE(hazard)`, baseline path | LT | correct | size, both readings, both clocks |
| LF6 | `SurvivalCTMLE` | LT, one cause | correct library | survival clock size, both readings; censoring descriptive (section 2.2) |
| LF7 | iterated-mean `LTMLE`, end-of-study outcome | LD's covariates, an end-of-study `Y` | correct retention | censoring size, both readings |
| LO1 | oracle | LD | true hazards and retention | size of each statistic |
| CF1 | `ContinuousLongitudinalTMLE`, 10 folds | CT | `CoxHazard("main")` for every intensity (the default library holds `CoxHazard("treatment")`, which omits `L`) | size: both readings, three clocks |
| CF2 | same | CT-d | death intensity without `L` | per-step survival power |
| CF3 | same | CT-c | censoring without `L` | per-step censoring power |
| CF4 | same | CT-v | visit intensity without `L` | per-step visit power |
| CF5 | same | CTn | `CoxHazard("main")` (proportional) | global power, survival and censoring |
| CO1 | oracle | CT | the true continuous compensator at each unit's own times (the interval degenerates to the point PIT) | size of each statistic |
| M1 | mutation | LD (its treatment effect on the hazard, −0.5; review 3: global 0.995, per-step 0.863) | the survival clock at a regime's level | global survival reading must reject (per-step descriptive) |
| M2 | mutation | CT | visit gaps not reset | global visit reading must reject |
| M3 | mutation | LF1's and CF1's fits (correct) | the per-step regression fitted and tested on the same half (`same_half`) | per-step must reject on every clock, the CT visit clock included (review 3: 600 of 600 on correct fits) |
| M4 | control | LF2's, LF3's and CF2 to CF4's fits | the per-step regressor restricted to baseline `(s, W, A)`, and separately with its rows permuted | per-step rejection at most 0.20 (Wilson upper), 500 replicates each. Red narrows that power cell's claim to "detects a misfit", not "an omitted history covariate"; it does not block |
| LC | reading | LD with a shared cluster frailty under `id=` | the hazard given the unit's own history averaged over the frailty (as `pilot-c/frailty.py`), not given the frailty | size with cluster sums; the unclustered statistic is recorded beside it, and if it is not above the size gate the reading says clustering is not shown to matter on this law |
| L1 | reading | LD and CT at `n = 8000` | as LF1, CF1 | size readings at the larger `n` |

**Red-cell readings** (declared now, as Part B's): an oracle cell above its gate is a blocker for
that statistic; a fitted size cell above its gate with its oracle green narrows the rule to the
compositions that passed; a power cell below its gate narrows that reading's rule to the law
families that passed, or leaves it descriptive; a mutation cell outside its gate is a
blocker until diagnosed; M4 red narrows as its row says. No threshold, count, law, effect size, learner or seed moves after a
verdict is seen.

`SDR`, `IPSI` and `SurvivalDRTMLE` read the same `censoring_observed` and initial hazards as LF1,
LF5 and LF7, which the witnesses check. `n = 2000` primary. Replicates: 1,000 per fit cell, 3,000 per
oracle cell, 500 per mutation and per L1 law. A P0 pilot (as Part B's) fixes the effect sizes of
LF2 to LF4 and CF2 to CF5 at a rejection near 0.9 on their gated reading, and times a fit of each
family; LF4's two coefficients (hazard, retention) are tuned separately, starting near 0.4 each
(review 2's V4: 0.875 and 0.933 there), and CF5's drift near ±0.6 to 0.8 (V5). The budget and the
brief follow "Where a study runs". An Opus study design review comes
before the declaration.

## 7. Order of work

1. The plan loop is closed at rev 4.
2. Code: `_pit` helpers, the `longitudinal` clocks, the `continuous_longitudinal` pass and
   `ClockRows`, the per-step test, dispatch and return type; tests; docs (the two longitudinal
   technical pages, `continuous-time-survival.md`'s calibration sections for the return type,
   `nuisance-learners.md`, `validation-methods.md`, the user-guide diagnostics section).
3. Implementation review; the study driver, P0, design review, declared run; registration; PR.

## 8. Open questions

None. Rev 1's two (the return type, the visit clock's regressors) are settled in sections 1 and
2.3.
