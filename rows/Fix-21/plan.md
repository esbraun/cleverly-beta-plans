# Fix-21: fit the continuous-time hazards on the window the targets read

Rev 1, 2026-12-07

Bug found by X131 Part C's P0 pilot (thread "Resume X131 Parts B and C"). Code branch
cleverly-tmle `claude/project-thread-u176r5`, base main b6eec15a. Anchors below are at b6eec15a.

## 0. Sources

No paper is needed: the fix is a property of the partial likelihood. Under proportional hazards
$d\Lambda_c(t \mid x) = d\Lambda_{c,0}(t)\, e^{\beta x}$, an administrative end at time $E$ puts
$d\Lambda_c(E \mid x) = 1$ for every unit at risk, which no $(\Lambda_{c,0}, \beta)$ with
$\beta \ne 0$ can carry. Breslow's (or Efron's) score term at $E$ is
$\sum_{i \in R(E)} x_i - |R(E)|\, \bar x_\beta(E)$, nonzero for $\beta \ne 0$, so the mass pulls
$\hat\beta$ toward 0 by an amount that grows with the share of units still at risk at $E$.

## 1. Scope

What the estimators read. Every continuous-time target reads the cause hazards on $[0, \tau]$ and
the censoring retention strictly before each time, $\hat S_c(u^-)$ for $u \le \tau$, with $\tau$
the last target time (or the last restricted horizon, when later):
`src/cleverly/survival/engine.py:1690-1700` (retention just before a target time),
`engine.py:2170-2177` (`_product`: the walk's weights use `retention_before`), and the
longitudinal slot weight `src/cleverly/survival/longitudinal.py:1080-1083`
(`censoring_before(retention)`). No estimate reads the censoring jump at $\tau$ itself, nor any
hazard after $\tau$.

What the fits use today.

- `ContinuousSurvivalTMLE._initial` (`engine.py:1566-1568`, `fit_job` `engine.py:1625-1642`) fits
  every cause hazard on $(T, 1\{D = j\})$ and the censoring hazard on
  $(T - \text{shift}\cdot 1\{D>0\}, 1\{D = 0\})$ over all follow-up.
- `ContinuousLongitudinalTMLE._Fit._fit_cap` (`longitudinal.py:1343-1426`): segments drop visits at
  or after $\tau$ (`_longitudinal_nuisance.py:128-180`), but a unit's last segment runs to its own
  exit time, so cause, visit and censoring fits all read follow-up after $\tau$.
- The simulated-confounding replay (`sensitivity/_simulated_confounding_continuous.py:263-304`)
  fits its own Cox censoring model on all censorings, administrative ones at the end of
  follow-up included, and also replays the end of follow-up separately (`:759`).

Witness (scratch run, n = 4000, censoring $\propto e^{0.6 L}$, death $\propto e^{0.3A+0.3L}$,
end at 30, `CoxHazard("main")` for both). Fitted censoring coefficient of `ContinuousSurvivalTMLE`:

| seed | main, τ=15 | main, τ=30 | fix, τ=15 | fix, τ=30 |
| --- | --- | --- | --- | --- |
| 1 | 0.305 | 0.305 | 0.524 | 0.534 |
| 2 | 0.347 | 0.347 | 0.593 | 0.584 |
| 3 | 0.325 | 0.325 | 0.571 | 0.567 |

The cause-hazard coefficient (truth 0.3 on L) reads 0.29 to 0.33 either way. The longitudinal
engine on X131's frame gives 0.36 on main, 0.52 (seed 1; 0.60, 0.57, 0.60 on seeds 2-4) with the
fix, and 0.31 at τ = 30 under an inclusive cut (below).

What ships.

1. **Window cut, all hazards, both engines.** Let $\tau$ be the last target time, or the last
   restricted horizon when later. A row (survival) or segment (longitudinal) whose exit is after
   $\tau$ ends at $\tau$ with no event of any kind: cause, visit or censoring. Everything after $\tau$
   enters no fit.
2. **The censoring fit stops short of $\tau$.** A censoring at exactly $\tau$ is not an event of the
   censoring fit. Reason: the targets read $\hat S_c(u^-)$, never the jump at $\tau$, and with the
   end of follow-up at $\tau$ (the registered `continuous_time_longitudinal` law: end 30, last target
   30) an inclusive cut leaves the whole administrative mass in the fit (0.31 against 0.52 above).
   Cause events at $\tau$ stay in: $F_j(\tau)$ reads $d\Lambda_j(\tau)$. (Visits at or after
   $\tau$ are already dropped by `kept_visits`.)
3. **The censored PIT's censoring run follows the window.** `_pit._intervals`
   (`survival/_pit.py:230-266`) treats a censoring at the grid end as an observed occurrence. After
   item 2 the fit says nothing about the censoring jump at $\tau$, so a censoring at $\tau$ is read as
   past the cut, like a row after it: interval $[0, \hat G(\tau)]$ with $\hat G(\tau) = \hat G(\tau^-)$.
   `pit_reading` gains the last time (`diagnostics._last`, `diagnostics.py:635`); the censoring run's
   `past` becomes `time >= last`; the survival run is unchanged. Without this, every censoring at
   $\tau$ gets a zero-width interval at $\hat G(\tau^-)$, a point mass the test would flag.
4. **The replay's censoring model leaves out the end of follow-up.** In
   `fit_replay_models` the censoring Cox fit takes $1\{D = 0,\ T < E\}$ with $E = \max T$, since the
   replay draws the end of follow-up itself (`end_of_study`, `:759`), and `_on_jump` already draws a
   level past $\Lambda_0(E)$ when the model has no atom at $E$ (`:416-423`). `check_models`
   (`:346-354`) skips censored rows at $E$. When every censoring is at $E$ the replay has no
   censoring model (`censoring=None`, as today with no censoring at all). The replay keeps its fit
   over all follow-up: it regenerates the full data, the refit reads only the window, and the
   censoring in $(\tau, E)$ is ordinary censoring.

Out of scope: staggered administrative censoring inside the window (that is learner
misspecification, which the user's learner must carry; the nuisance policy is the user's). The
propensity is a baseline (survival) or visit (longitudinal, visits at or after $\tau$ already
dropped) model and reads no follow-up time.

Nothing is refused: the change narrows the data each fit reads to what the estimand needs.

## 2. Theory

Estimands, identification, influence curves and remainders are unchanged. The nuisances needed are
$\Lambda_j$ on $[0, \tau]$ and $\Lambda_c$ on $[0, \tau)$; fitting them on that window only drops
data the parameter does not depend on. Double robustness and the remainder's product form
(Rytgaard, Eriksson and van der Laan 2023, Lemma 1, as cited at
`validation/_learner_families.py:530`) need each learner consistent on the window; reading
follow-up past it can only add a requirement (that the learner also fit there). Linear-remainder
verdict: unchanged; no interval's support moves.

## 3. Code

- `survival/engine.py` `_initial` (`:1566-1642`): `last = max(horizons, restricted)`,
  `beyond = T > last`; cause fits on `(min(T, last), (D == j) & ~beyond)`; censoring on
  `(where(beyond, last, where(D > 0, T - shift, T)), (D == 0) & (T < last))`. The time a row
  "beyond" carries is `last` in both engines, so `test_reduces_to_the_baseline_engine` holds.
- `survival/longitudinal.py` `_fit_cap` (`:1343-1426`): X131's patch (branch
  `claude/ct-window-patch`, dea5b195, cherry-picked): `beyond = seg.stop > last`, stop cut to
  `last`, exit code `_NO_EXIT = -2`. Plus item 2: censoring status
  `(exit == 0) & (stop < last)`, and the censoring stop is not shifted for `_NO_EXIT` rows.
- `survival/_pit.py` `pit_reading`, `_intervals`: a keyword `last` (default `grid_end`, so the unit
  tests' direct calls keep their meaning); censoring run `past = time >= last`.
  `survival/diagnostics.py:676` passes `_last(result)`.
- `sensitivity/_simulated_confounding_continuous.py` item 4.
- Record docstrings that describe the censoring fit or `retention_through_time`
  (`engine.py:343-370`) say the censoring hazard is fitted on $[0, \tau)$, so
  $\hat S_c(\tau) = \hat S_c(\tau^-)$ for any learner whose cumulative hazard is flat off its
  event times (the shipped `CoxHazard`, `StratifiedNelsonAalen`).

## 4. Tests

In `tests/unit/test_continuous_longitudinal.py` (X131's test, reworked) and
`tests/unit/test_continuous_survival*.py` (the engine's unit module):

- T1 witness, both engines: the law above at n = 4000, seed fixed. Censoring coefficient within
  0.12 of 0.6 at τ = 15 and at τ = 30 (end inside and at the window). Mutation controls in the same
  test: refit through the end of follow-up (main's behaviour, via a monkeypatched last time of
  +inf on the fit's window helper) reads below 0.42, and the inclusive cut (censoring at τ kept)
  at τ = 30 reads below 0.42. Each control fails if its component is removed.
- T2 the cause hazard: a death law with hazard ratio 2.0 on L before τ and 1.0 after; the fix
  reads within 0.12 of log 2 on the window, a fit through all follow-up does not.
- T3 `test_reduces_to_the_baseline_engine` gains a case with τ before the end of follow-up and an
  administrative end at the last target, so the equality covers both cuts.
- T4 PIT: a hand-built row set with censorings at `last` gives intervals `[0, through]` in the
  censoring run and observed occurrences in the survival run; a censoring before `last` is
  unchanged. Mutation: `past = time > grid_end` puts a point mass at `before`.
- T5 replay: a law with an end-of-follow-up mass; the replay censoring coefficient is within 0.12
  of truth, `check_models` passes, and an all-at-end censoring law gives `censoring is None`.
- Existing pinned-number tests that move get their new values with a one-line reason each in the
  PR body (none is a threshold).

## 5. Studies

The change is result-determining for every registered study that fits either engine with
follow-up past its last target time, or with censorings at it. From X131's list and the item 2
finding:

`continuous_survival`, `continuous_survival_bootstrap`, `_bootstrap_cross_fitted`,
`_bootstrap_screen`, `_causes`, `_concrete`, `_early_interval`, `_functionals`, `_variance`,
`refuter_calibration_continuous_survival`, `survival_calibration_continuous` (X131 Part A),
`survival_calibration_local` (X131 Part B, running on pin 4e179ed7; X131 decides its rerun after
the merge), `_learner_assessment_families_laws` studies, and `continuous_time_longitudinal`
(moves under item 2: end 30 equals its last target).

These are regenerations of registered studies under unchanged declarations, laws, seeds and
gates; no study design changes, so no new design review is needed beyond confirming that. Per
project rules a row's PR merges once its Python studies pass, so the order is: (a) finish code and
review; (b) a study inventory (step 5.1) that records, per study, whether its law's follow-up
passes the last target or has censorings at it, which decides "moves" versus "unchanged by
construction" (a law where every fit's follow-up ends before τ is unmoved); (c) one runner brief
per study that moves, on Sonnet medium, placed by guide/studies.md "Where a study runs";
(d) registration on this branch; (e) the PR.

Open question 9.1 asks whether the code may merge first with the reruns following as
verdict-enabling PRs, as X82 did.

## 6. Plots and assessment

No new estimator, engine, target, option, result class, estimand or support key. Every plot and
every refutation, validation and sensitivity operation on `ContinuousSurvivalResult` and
`ContinuousLongitudinalResult` is unchanged in what it reads except: the censored PIT (item 3,
T4) and simulated confounding on a continuous-time fit (item 4, T5). Refutations and bootstrap
refit through `_initial`, so they take the window with no change of their own. No sweep kinds or
plot matrix entries change.

## 7. Docs

`docs/` pages that describe the continuous-time nuisance fits or the censored PIT's censoring
run (`python -m tests.docs_impact` lists them); the record docstrings above; the study pages of
the studies that move, regenerated with them. No roadmap item opens or closes.

## 8. Order

1. Plan review (Opus medium), remediation.
2. Implementation (items 1-4, tests T1-T5), targeted tests, implementation review.
3. Study inventory, then runner briefs, runs, registration, coordinated with X131 for Parts A and B.
4. Docs review, PR, admin merge on green, tell the coordinator.

## 9. Open questions

9.1 Merge the code before the reruns land? The rule is that a row merges once its Python studies
pass. Recommended: follow the rule, but the reruns are regenerations; if the inventory shows
more than about 20 CPU-hours, ask Eric whether the X82 exception applies (code first, reruns as
verdict-enabling PRs), because main keeps the biased fits until then.

9.2 Cut the event hazards too, or only censoring? Recommended: all hazards. The estimand reads
them only on the window, and a fit through later follow-up adds the assumption that the learner is
right there too (T2). X131's patch already cuts all three processes in the longitudinal engine.

9.3 Item 2 versus an inclusive cut (X131's patch). Recommended: strict for censoring, inclusive
for causes, for the reason in item 2.
