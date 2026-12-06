# X131 plan, Part C: calibration of the longitudinal and continuous-time longitudinal hazards

Rev 1, 2026-12-06

Code anchors are at cleverly-tmle main `7fec4e78`. Scope: `rows/X131/scope.md`, Part C. Part A
(`rows/X131/plan.md`, merged in #991 and #1000) gives the interval form of the censored PIT and its
Wald test. Part B (`rows/X131/plan-B.md`, rev 5) gives the local test. This part reuses both
unchanged and adds one thing: how to build each unit's interval when the hazards read a history
that changes over follow-up. Derivation check: `rows/X131/pilot-c/seqpit_check.py`.

## 0. Sources read

| source | locator | what it gives this part |
| --- | --- | --- |
| Brown, Barbieri, Ventura, Kass and Frank, "The time-rescaling theorem and its application to neural spike train data analysis", *Neural Computation* 14(2), 325-346, 2002 (author copy, read 2026-12-06, `sources-4.md` section 1) | statement and eq (2.8), p. 329; proof, eqs (2.9)-(2.15), pp. 329-330 (the last gap censored at `τ_T`, eq (2.11)); Section 2.2, eqs (2.16)-(2.18) | for one point process with a continuous conditional intensity given its history, the compensator at the event times is a unit-rate Poisson process: the rescaled gaps are i.i.d. Exp(1) and the gap open at the end of observation is censored. The paper covers neither censoring by another process nor discrete or step compensators, and it does not pool subjects |
| Czado, Gneiting and Held, "Predictive model assessment for count data", *Biometrics* 65, 2009, read as the 2007 manuscript (archived `rows/X130/sources-local.md` section 7, plans `48ba2db^`) | Section 2.1, eqs (1)-(5), pp. 4-6; Appendix B, eq (B.1), pp. 23-24 | the randomized PIT `u = P(x−) + v(P(x) − P(x−))` is uniform for a discrete or mixed forecast; its expectation over `v` is the interval form. The X130 read adds the mixed-forecast proof as that session's derivation |
| Part A plan, section 2.1 | `rows/X131/plan.md` | a unit's interval contribution `c_i ∈ [0, 1]^B` has `E[c_ik \| x] = 1/B` under `C ⊥ T \| x`, for any law with steps and ties |
| Part B plan, sections 2.1 to 2.3 | `rows/X131/plan-B.md` | the local test needs only `E[c_i \| x] = w` for the regressors `x`, no censoring model |

**To read before rev 2 (local research thread):** Haslinger, Pipa and Brown, "Discrete time
rescaling theorem: determining goodness of fit for discrete time statistical models of neural
spiking", *Neural Computation* 22(10), 2477-2506, 2010. It states the discrete-time form of the
time-rescaling theorem with a randomized correction, which section 2.1 derives on its own. The
derivation does not depend on it, but a published statement should be cited if one exists, and
the review should check the two agree. The request goes to the coordinator with this plan.

## 1. Scope

**Ships** (one cleverly-tmle PR):

1. `censored_pit(result)` and `local_calibration(result)` accept a `longitudinal` survival or
   competing-risk fit and a `continuous_longitudinal` fit. The `IMPLEMENTATION_GAP` refusals that
   name Part C (`survival/diagnostics.py:776`) go.
2. On a `longitudinal` fit, two clocks (section 2.2): the **event** clock, from the all-cause
   hazard, on a fit that fits a hazard (`LTMLE(survival_model="hazard")`, `SurvivalCTMLE`,
   `SurvivalDRTMLE`), and the **censoring** clock, from the retention model, on every TMLE of the
   family that fits one (those three, iterated-mean `LTMLE`, `SDR`, `IPSI`). An iterated-mean,
   `SDR` or `IPSI` fit has no event clock: its event reading is withheld with the reason "the
   fit models no event hazard". The readings join `nuisance_models()` as Part A's do on a
   `continuous_survival` fit.
3. On a `continuous_longitudinal` fit, three clocks: the all-cause **death** clock, the
   **censoring** clock and the **visit** clock (section 2.4), read at the largest visit cap's fits
   (as `record.treatment_rows` is, `survival/longitudinal.py:2022`).
4. The return type changes from a pair to a mapping, `dict[str, CensoredPIT]` keyed by clock
   (`"survival"`, `"censoring"`, `"visit"`); the same for `local_calibration`. `cleverly` keeps no
   backward compatibility, so Part A's and Part B's callers, tests and docs change in the same PR.
   `CensoredPIT.curve` and `LocalCalibration.curve` take the new value `"visit"`.
5. Storage. The `longitudinal` record already holds what the clocks need (section 3): the
   out-of-fold initial hazards (`InitialHazards.hazards` and `.observed`,
   `longitudinal/hazard.py:522`) and the out-of-fold retention at the observed history
   (`Mechanism.censoring_observed`, `longitudinal/sequential.py:332`; `fold_mechanisms` on a
   cross-fitted `SDR` or `IPSI` fit). The `continuous_longitudinal` record keeps no per-row
   intensity, so this part adds `ContinuousLongitudinalRecord.clocks`, a `ClockRows` of a few
   floats per unit and clock (section 3).
6. A registered study, `longitudinal-calibration` (section 5), with verdict rows per family.

**Out of scope.** A per-cause reading (refused, as in Part A, until a source defines a
cause-specific censored PIT). The treatment model at each node or visit: `learners()` already
reads its calibration (X105, X130). The continuation regressions of the hazard path with
covariates after baseline: they are regressions of soft pseudo-outcomes, not hazards of an
observed event, and `nuisance_models()` lists them as `LONGITUDINAL_CONTINUATION_NOT_SCORED`.
An eliminated competing event (`D_t`, `longitudinal-tmle.md:334`) and a repeated outcome: refused
with `IMPLEMENTATION_GAP` and their reason (section 2.5). Non-TMLE estimators: sequential
g-computation, IPW and the parametric g-formula refuse with `API_REDIRECTION`, as in Part A.

## 2. Theory

### 2.1 The sequential censored PIT along the observed path

Take one unit and one clock, observed on an ordered set of steps `s = 1, 2, ...` (the nodes of a
`longitudinal` fit, the grid times of a `continuous_longitudinal` fit). Let `F_s` be the observed
past just before step `s`, which may hold covariates and treatments measured after baseline, and
`λ_s = P(the clock fires at s | F_s, at risk at s)` its true discrete hazard, a function of `F_s`.
Write `μ_s = −log(1 − λ_s)` and `M_s = Σ_{r ≤ s} μ_r`.

**Coupling [derivation].** Let `N` be a unit-rate Poisson process on `[0, ∞)`, independent of
everything else, and let the clock fire at the first step `s` at which `N` has a point in
`(M_{s−1}, M_s]`. Given `F_s` and no point in `(0, M_{s−1}]`, the residual process on
`(M_{s−1}, ∞)` is still unit-rate Poisson (independent increments), and `M_s` is a function of
`F_s`, so the clock fires at `s` with probability `1 − e^{−μ_s} = λ_s`. Every other variable at
step `s` is drawn from its own conditional law given the observed past, which does not read the
position of `N`'s points. So the coupled process has the law of the data. Let `τ` be `N`'s first
point: `τ ~ Exp(1)` and `U = 1 − e^{−τ}` is uniform. Given the observed data:

- if the clock fires at `s`, `τ` has the law of `M_{s−1} + E` with `E ~ Exp(1)` truncated to
  `(0, μ_s]`, so `U` is uniform on `[1 − e^{−M_{s−1}}, 1 − e^{−M_s}]`, which is Czado's randomized PIT
  `F(s−) + v(F(s) − F(s−))` with `F(s) = 1 − Π_{r ≤ s}(1 − λ_r)`;
- if the clock is stopped after step `s` without firing (censored by another process, by the
  end of follow-up or by the cap), `τ > M_s` and, by memorylessness, `U` is uniform on
  `[1 − e^{−M_s}, 1]`, provided the stopping decision depends on `N` only through `{τ > M_s}`.
  That holds when the stop is decided from the observed past and independent randomness, which
  is the estimator's own coarsening-at-random assumption: censoring at random given the history.

So the unit's contribution `c` is exactly Part A's interval form with `before = Π_{r < s}(1 − λ_r)`
and `through = Π_{r ≤ s}(1 − λ_r)`, the product of the hazards **along the unit's observed path**,
each read at that unit's own history, and `E[c | baseline] = w`, bin by bin. Part A's Wald test and
Part B's local test (on baseline regressors) apply unchanged.

Two points this buys over a curve read at baseline:

- With covariates after baseline, the product along the path is not the unit's survival curve
  given baseline (it reads `L_k`, which a baseline curve integrates out). It does not need to be:
  the coupling never uses one.
- The censoring in the `longitudinal` family is at random given the history, not given baseline
  (`longitudinal-tmle.md:17`). A baseline curve's censored PIT is biased under such censoring even
  when the curve is right; the path form is not, because the stop is a function of `F_s` and the
  argument conditions on it.

**Check** (`rows/X131/pilot-c/seqpit_check.py`, six nodes, `L_k` drives the hazard and the
censoring, true hazards and retention, `n = 2000`, 600 draws through `_pit.pit_reading`): bin masses
0.0995 to 0.1002 in every bin; the event clock's Wald rejected 4.7% and the censoring clock's 5.8%
(SE 0.9%). The hazard read without `L_k` rejected 100% on the event clock and 6% on the censoring
clock (200 draws); the retention read without `L_k` rejected 100% on the censoring clock and 7.5%
on the event clock. The two clocks are read with their own models only; each is blind to the
other's error, as Part A's two runs are.

### 2.2 The `longitudinal` clocks

The node order is `L_t, A_t, C_t, Y_t` (`longitudinal-tmle.md:54`, `:347`): censoring at node `t`
is decided before the event, given `(H_t, A_t)`.

| clock | at risk at node `t` | fires at `t` | stopped after `t` without firing | hazard at `t` |
| --- | --- | --- | --- | --- |
| event (all causes) | uncensored through `t` and event-free before `t` | an event of any cause at `t` | censored at `t + 1` (`C_{t+1} = 0`): stopped after `t`; reaching the last node event-free | `Σ_l λ_l(t)`, the initial hazards at the unit's observed treatment path (`InitialHazards.observed`, or the observed level of `.hazards` on a held categorical node) |
| censoring | uncensored before `t` and event-free before `t` | `C_t = 0` | an event at `t` (the unit survived censoring at `t`); reaching the last node uncensored | `1 − c_t`, with `c_t` the out-of-fold retention at the observed history (`Mechanism.censoring_observed[t]`) |

An event at `t` and a censoring at `t` cannot both happen, since `C_t = 0` removes the unit before
`Y_t`. A node with a declared retention (`known_censoring_nodes`) or no censoring
(`no_censoring_nodes`) has `c_t = 1` for every row; it adds nothing to the censoring clock, and a
reading whose every node is declared is withheld ("no censoring model was fitted"). A
`TimeToEvent` fit's grid makes node `t` the interval `(g_{t−1}, g_t]`; a censoring at grid time
`g_t` sits at node `t + 1` (`longitudinal-tmle.md:1066`), which the table already reads.

On a cross-fitted `SDR` or `IPSI` fit each unit's retention comes from its own held-out fold's
mechanism (`fold_mechanisms`). On a fit with `repeats > 1` the readings use the first draw's
nuisances (`result.repeats[0]`), each of which is out of fold; the reading says so, since the
estimate averages draws whose nuisances differ.

**Competing risks.** The event clock is the all-cause hazard, as Part A's survival run is. The
sequential pseudo-hazards give it as `Σ_l λ_l` (`longitudinal-tmle.md:1281`).

### 2.3 Fitted hazards: steps, in sample and bounds

The construction reads the fitted hazards in place of the true ones. Out of fold, the hazards are
fixed functions of each unit's past given the training folds, and section 2.1 holds for the
fitted ones as a hypothesis: a rejection says the fitted hazards are not the true ones. In sample
the reading is withheld, as Part A's is. The node bounds (`alpha=`, `node_bounds=`) clip the
targeted hazards, not the initial ones, and the reading reads the initial ones; a fitted hazard
of 0 or 1 is read as it is (a 1 ends the product at 0, which the interval form allows).

### 2.4 The `continuous_longitudinal` clocks

The steps are the fit's grid times up to the last target time, and the hazards are the fitted
jumps `dΛ̂(u | x_k)` of each process read at the window `x_k` of the segment the unit is in at `u`
(`continuous-time-longitudinal.md:50`): the product-limit `Π(1 − dΛ̂)` the fit itself uses. Within
one time the order is death, then the visit, then censoring (`continuous-time-longitudinal.md:22`).

| clock | at risk at `u` | fires at `u` | stopped at `u` | jump at `u` |
| --- | --- | --- | --- | --- |
| death (all causes) | in follow-up at `u` | a death of any cause | censored at `u`; follow-up past the last target time | `Σ_l dΛ̂_l(u)`, bounded as the fit bounds it (`jump_bound_share`) |
| censoring | in follow-up at `u`, after the exits at `u` | censored at `u` | a death at `u` (death comes first); follow-up past the last target time | `dΛ̂_c(u)` |
| visit | in follow-up at `u`, alive after the deaths at `u` | a visit at `u` | a death or a censoring at `u`; reaching the cap's segment (below); the last target time | `dΛ̂_v(u)` |

The visit clock is a recurrent process: after each visit its next gap starts at 0, and a unit gives
one interval per gap. Brown et al.'s theorem is this case: the rescaled gaps are i.i.d. Exp(1)
(eqs (2.9)-(2.15)); section 2.1 gives each gap's interval, the next gap's start being a stopping
time. Gaps of one unit are independent under the null, but the units' gaps are pooled through
unit sums: the Wald statistic tests `Σ_i Σ_g (c_ig − w) = 0` with the covariance of the unit sums
`Σ_g (c_ig − w)` (section 3, `pit_reading(groups=)`). The local test regresses each gap's
contribution on the gap's start window `x_k` (not only the baseline), since `E[c_ig | x_k] = w`
holds at the gap's start; the split is by unit, so a unit's gaps fall in one half.

**The visit cap.** At the largest cap `K*`, the visit intensity is fitted on the segments before
the cap; rows after visit `K*` merge into segment `K*`, whose only exits are deaths
(`continuous-time-longitudinal.md:63`). The visit clock reads the gaps that start in segments
`0` to `K* − 1`; a gap ends at the `K*`-th visit or is stopped, and no gap starts in segment `K*`.
The death and censoring clocks run past the cap on segment `K*`'s window, as the fit's hazards do;
the reading's caveat says that past the cap the window is visit `K*`'s, which the fit's history
restriction already names.

**Steps.** The fitted jumps are Breslow-type steps, and Part A's caveat on steps applies: the true
compensator is continuous, so section 2.1 holds for the fitted steps only as an approximation,
which the study's oracle cells (true intensities on the same grid) and size cells measure.

### 2.5 What is refused or withheld

| case | outcome | reason |
| --- | --- | --- |
| a per-cause reading | refused, `IMPLEMENTATION_GAP` | as Part A |
| an eliminated competing event (`D_t`) | refused, `IMPLEMENTATION_GAP` | the separable target's composite at-risk set; the plan of a later part must say which clock it is |
| a repeated outcome | refused, `IMPLEMENTATION_GAP` | the event does not end follow-up, so the event clock is a recurrent process the fit does not model as a hazard |
| an iterated-mean, `SDR` or `IPSI` fit | event clock withheld | no event hazard is fitted |
| a fit with no fitted censoring model (every node declared or empty) | censoring clock withheld | nothing to read |
| an in-sample fit | both withheld | as Part A |
| a fit with clusters (`id=`) | read, with the cluster sums in the covariance | units of one cluster are not independent |
| observation weights | read, with the weighted means and the weighted covariance | as on the fit; Part A's rule if it differs (check at implementation) |
| non-TMLE estimators | refused, `API_REDIRECTION` | as Part A |

### 2.6 What it cannot show

Part A's caveats, plus: each clock tests its own model only; the event clock reads the hazards
at the observed history and cannot see an error that appears only under the regimen (positivity
is not checked); the visit clock past the cap is not read; the continuations of the hazard path
with covariates after baseline are not read.

## 3. Code

- `survival/_pit.py`: `path_intervals(hazards, at_risk, fires, ...)`, which turns a unit-by-step
  hazard array and the event masks into `(before, through, status)` per unit (or per gap), and a
  `groups=` argument of `pit_reading` and of the local test that sums contributions by unit
  before the covariance. Pure numpy.
- `longitudinal`: a `_clock_arrays(result, clock)` beside the family's `nuisance_models()`, which
  reads `initial_hazards`, `mechanism.censoring_observed` (or `fold_mechanisms`) and the data's
  node masks. The audit first confirms, per estimator, that what it stores is out of fold and at
  the observed path (the multi-node `observed` field; `SurvivalCTMLE`'s collaborative selection
  stores the initial hazard, not a selected one, which the audit checks).
- `continuous_longitudinal`: `ClockRows` (frozen dataclass: `unit`, `clock`, `gap`, `before`,
  `through`, `status`, `window` for the local test), filled once at the largest cap's fits from
  the out-of-fold `GridHazards` the node sources already build (`survival/longitudinal.py:916`).
  Cost: one pass over each unit's segments and the grid, `O(n M)` per process, the same order as
  one pass of the fit; memory `O(rows)` kept.
- `censored_pit` and `local_calibration` dispatch on the family. The verdict licence follows
  Part A's `resolve(...)` with one instrument per family and clock.

## 4. Tests

- The coupling: the per-unit intervals of `path_intervals` against a hand loop on three units
  (fires, stopped, end); a law with covariates after baseline and history-dependent censoring
  (`seqpit_check.py`'s), true hazards, `n = 20,000`: bin masses within 4 SE of `1/B`.
- Mutations, each with a control on which it vanishes: the hazard product read at baseline `L`
  (vanishes on a law with no `L_k` effect); the event clock stopped at `t` instead of `t − 1` on
  censoring at `t` (the node order swapped); the censoring clock fired on an event; the visit
  clock's gaps not reset (a cumulative product over visits); gaps pooled without unit sums
  (a size test on a law with a unit frailty in visits).
- Per estimator: the clocks of `LTMLE(hazard)`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `LTMLE`,
  `SDR`, `IPSI` and `ContinuousLongitudinalTMLE` read the stored arrays (a witness that changes
  one stored hazard changes the reading); the refusals and withholds of section 2.5.
- `ClockRows` against a hand product on a three-unit `continuous_longitudinal` fit.
- The return-type change: Part A's and Part B's tests, docs examples and the plot paths.

## 5. Studies

One registered study, `longitudinal-calibration`, gated as Parts A and B (size: Wilson upper at
most 0.075; power: Wilson lower at least 0.75; mutation controls). Every cell reads both the global
Wald test and the local test on the same fits.

| cell | family, estimator | law | nuisances | reads |
| --- | --- | --- | --- | --- |
| LF1 | `longitudinal`, `LTMLE(hazard)` | held binary `A`, `W`, six nodes, `L_k` after baseline driving hazard and censoring | correct logistic hazards and retention, 10 folds | size, both clocks |
| LF2 | same | same | hazard without `L_k` | event power, censoring size |
| LF3 | same | same | retention without `L_k` | censoring power, event size |
| LF4 | same | an omitted `W × A` interaction in the hazard | hazard main terms | local event power (global rate read beside it) |
| LF5 | `SDR`, cross-fitted | LF1's law | correct retention | censoring size through `fold_mechanisms` |
| LF6 | `SurvivalCTMLE` | baseline covariates only (its design) | correct | size, both clocks |
| LO1 | oracle | LF1's law | true hazards and retention | size of the statistic itself |
| CF1 | `continuous_longitudinal` | the registered study's law CT (`tests/canonical/continuous_time_longitudinal`) | default Cox library, 10 folds | size, three clocks |
| CF2 | same | CT | death hazard without `L` | death power |
| CF3 | same | CT | censoring without `L` | censoring power |
| CF4 | same | CT | visit intensity without `L` | visit power |
| CO1 | oracle | CT | true intensities on the grid | size of the statistic itself |
| M1 | mutation | LF1 | the hazard product read at baseline `L` | must reject (Wilson lower at least 0.90) |
| M2 | mutation | CF1 | gaps pooled without unit sums, on a visit-frailty twin of CT | size must exceed the gate (shows the unit sums are needed) |

`IPSI`, iterated-mean `LTMLE` and `SurvivalDRTMLE` read the same stored arrays as LF5 or LF1
(checked by the unit tests); if the audit finds a different storage path for one, it gets a
size cell. Sizes: `n = 2000` primary, one `n = 8000` reading on LF1 and CF1 (as Part B's L1).
Replicates: 1,000 per fit cell, 3,000 per oracle cell, 500 per mutation cell. A P0 pilot (as Part
B's) fixes the effect sizes of LF2 to LF4 and CF2 to CF4 at a rejection of about 0.9, and times a
fit of each family: the budget is set from P0, and the brief follows "Where a study runs".

## 6. Order of work

1. The source request (Haslinger et al. 2010) and plan reviews.
2. Code: `_pit` helpers, the `longitudinal` clocks, `ClockRows`, dispatch, return type; tests;
   docs (the three technical pages and the user-guide diagnostics section).
3. Implementation review; the study driver, P0, design review, declared run; registration; PR.

## 7. Open questions

1. The return type change (item 4 of section 1): a mapping keyed by clock. The alternative keeps
   the pair on `continuous_survival` and returns a triple on `continuous_longitudinal`, which makes
   callers branch on the family. Recommended: the mapping.
2. Whether the visit clock's local test should regress on the gap's window or the baseline only.
   The window is the stronger test and still valid (section 2.4); recommended.
