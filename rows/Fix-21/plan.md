# Fix-21: fit the continuous-time hazards on the window the targets read

Rev 2.1, 2026-12-07 (remediates `plan-review.md` and the minors of `plan-review-2.md`; tables at the end)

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
   item 2 the fit says nothing about the censoring jump at $\tau$, so the censoring run coarsens
   every row with $T \ge \tau$ to "$C \ge \tau$" and reads it on $[0, \hat G(\tau^-)]$: that
   is `before` when `grid_end == last` and `through` otherwise (no grid time lies in
   $(\text{grid\_end}, \tau]$). The rule holds for any learner, flat at $\tau$ or not, and is
   exact on the finite law of `tests/unit/test_censored_pit.py` (review finding 3: max
   $|{\rm mass} - 1/B|$ 7.9e-16). `pit_reading` and `_intervals` gain a keyword `last`
   (default `None`: the old rule, so existing direct calls keep their meaning);
   `diagnostics._reading` (`diagnostics.py:677-685`) passes `_last(result)` and so does Part A's
   fit path (`tests/studies/survival_calibration_continuous.py:567-576`; its oracle path
   `:608-616` reads the true $G$, and passes `last` too so both read the same coarsening). The
   survival run is unchanged. The PIT scope axis follows the same rule:
   `censored_pit_configuration` (`validation/_interpretation.py:694`) counts a censoring as an
   observed occurrence only when $T < \tau$ (and an event when $T \le$ grid end, as now), so a
   verdict is never licensed on censorings the run does not observe. The `past_before` mutation
   of the censoring run is redefined as "read $[0, \hat G(\tau)]$ at the cut" (the inclusive
   reading), since reading `before` is now the correct rule there.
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
- `survival/_pit.py` `pit_reading`, `_intervals`: keyword `last=None` (old rule); with `last`,
  the censoring run reads every row with `time >= last` as past the cut on
  `before if grid_end == last else through`. `survival/diagnostics.py:677-685` passes
  `_last(result)`. `validation/_interpretation.py:694` scope axis as item 3.
- `sensitivity/_simulated_confounding_continuous.py` item 4.
- User-facing PIT texts that state the censoring run's rule: the `CensoredPIT` docstring
  (`diagnostics.py:268-277`), `PIT_CAVEATS` (`:215-217`), the plot note
  (`plotting/_continuous.py:600-602`) and the `censored_pit_configuration` docstring.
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
- T2 the cause hazard (survival engine): death rate 0.03 e^{(log 2) L} before τ = 15 and 0.03
  after, censoring 0.02 e^{0.6 L}, A Bernoulli(0.5), end 30, n = 4000, seed fixed. The window fit reads within 0.12 of log 2 (review: mean 0.692, sd 0.032 over 20
  seeds); control, the fit through all follow-up, reads below log 2 - 0.12 (mean 0.488, sd 0.028,
  max 0.538).
- T3 `test_reduces_to_the_baseline_engine` gains a case with τ before the end of follow-up and an
  administrative end at the last target, so the equality covers both cuts.
- T4 PIT (unit, `test_censored_pit.py`): on the exact finite law with `last = CUT`, every bin
  mean of the censoring run is its width (max deviation below 1e-12) under the new reading;
  mutation control: reading `through` at the cut (the inclusive rule) moves a bin mean by
  about 0.04 and fails. The scope axis: a hand-built result with a censoring mass at `last`
  gives an `observed_share` that leaves those rows out (mutation: counting them changes it).
  X131's ask, a curve where the old reading fails and the new one passes: the same law with $G$
  flat at the cut (as the window fit is, $G(\tau) = G(\tau^-)$); the old reading moves a bin
  mean, the new one is exact. The inclusive-reading control stays on the true curve, where it
  can fail; mutation (f) runs with `last = CUT`.
- T5 replay: T1's law (n = 4000, one cause, end 30). (a) The replay's censoring coefficient is within
  0.12 of the truth, and a pinned mutation control (the end mass kept in the fit) reads below the
  band. (b) `check_models` passes and the zero-strength preflight
  (`_simulated_confounding_continuous.py:1068-1079`) reproduces the data. (c) A law whose every
  censoring is at the end gives `censoring is None` and `censoring_redrawn_share is None`.
- Existing pinned-number tests that move get their new values with a one-line reason each in the
  PR body (none is a threshold).

## 5. Studies

Result-determining for every registered study that fits either engine on data with a row past
its last time $\tau = \max(\text{horizons}, \text{restricted horizons})$ or a censoring at
exactly $\tau$. A study is unmoved only when neither holds in any of its draws.

Registered studies to inventory: `continuous_survival`, `continuous_survival_bootstrap`,
`_bootstrap_cross_fitted`, `_causes`, `_concrete`, `_early_interval`, `_functionals`,
`_variance`, `refuter_calibration_continuous_survival`, `survival_calibration_continuous`
(X131 Part A), `survival_calibration_local` (X131 Part B, running on pin 4e179ed7), the
`_learner_assessment_families_laws` studies (X130/X132 slope cells, laws S and CS), and
`continuous_time_longitudinal` (moves under item 2: end 30 equals its last target).
`_bootstrap_screen`, `_bootstrap_ties` and the `*_replay` modules are exploratory, not studies.

Design artifacts computed outside the engine are inventoried too. Part A's switch sizes
(`tests/studies/survival_calibration_continuous_switch.py:107-135`) come from limit Cox fits on
all follow-up. On the window the NPH and CW alternatives lose most of their noncentrality (review
finding 1: NPH 23.2 to 12.7, CW 21.4 to 2.4, target 20), so D1 and D3 would fail their power
gates. **Part A needs a design change, not a regeneration**: the switch module takes the
engine's window, the size search reruns for NPH, NPHc, CW and CWc (CW may need its switch moved
inside $[0, t_{80}]$), X131's study design review checks it, and the shipped scope sentences
(`validation/_interpretation.py:1646-1663`, "detected ... 88% to 94%", "93% to 97%") are
rewritten from the rerun. X131 owns Part A's design; this row asks it to do that redesign on
this branch (or on a branch built on it), and the Part A rerun registers here.

Other studies keep their declarations, laws, seeds and gates: their results are regenerated,
with a study design check (Opus medium) that each still measures what it claims under the window
fit (a power cell whose alternative lives after $\tau$ would show the same failure as Part A).
Under 9.1's code-first option, the code PR withholds the censored-PIT verdict rows (Part A's
registry rows read "rerun pending", so no verdict is licensed on the old switch design) and
labels the other moved studies' evidence as from the pre-fix fit until each regeneration lands
as a verdict-enabling PR; the switch design test and the scope sentences change with Part A's
redesign PR. Under the hold option all of it lands in this row's PR.
Order: (a) code and implementation review; (b) the inventory, each study marked moves or
unmoved by the rule above, with the check of design artifacts; (c) Part A redesign with X131;
(d) runner briefs (Sonnet medium) placed by guide/studies.md "Where a study runs"; (e)
registration; (f) the PR. Plan 9.1 records the merge order.

## 6. Plots and assessment

No new estimator, engine, target, option, result class, estimand or support key. Every plot and
every refutation, validation and sensitivity operation on `ContinuousSurvivalResult` and
`ContinuousLongitudinalResult` is unchanged in what it reads except: the censored PIT (item 3,
T4) and simulated confounding on a continuous-time fit (item 4, T5). Refutations and bootstrap
refit through `_initial`, so they take the window with no change of their own. No sweep kinds or
plot matrix entries change.

## 7. Docs

- `docs/technical-reference/continuous-time-survival.md:38-52` (initial fits) and `:645-652`
  (rows past $u_M$ in both PIT runs).
- `docs/technical-reference/continuous-time-longitudinal.md:152-154` (nuisance rows table).
- `docs/technical-reference/validation-methods.md:3069-3073, 3095-3098` (the replay's censoring
  fit leaves out the end of follow-up).
- The scope sentences in `validation/_interpretation.py:1646-1663` (from Part A's rerun).
- The method-evidence pages of every study that moves, regenerated with it.
- Whatever else `python -m tests.docs_impact --worktree` lists. No roadmap item opens or closes.

## 8. Order

1. Plan review (Opus medium), remediation.
2. Implementation (items 1-4, tests T1-T5), targeted tests, implementation review.
3. Study inventory, then runner briefs, runs, registration, coordinated with X131 for Parts A and B.
4. Docs review, PR, admin merge on green, tell the coordinator.

## 9. Open questions

9.1 Merge the code before the reruns land? Eric chose code first (2026-12-07, decision card): the code merges with the moved studies listed in `tests/canonical/reruns-pending.md`, and each rerun lands as its own verdict-enabling PR. The rule
is that a row merges once its Python studies pass; Part A now needs a redesign, so that wait is
long while main keeps the biased fit. Recommended: merge the code first (bugs first), with the
censored-PIT verdict rows and every verdict row whose study moves withheld or labelled "rerun
pending" until its regeneration lands as a verdict-enabling PR, as X82 did. Otherwise follow
the rule.

9.2 Cut the event hazards too, or only censoring? Recommended: all hazards. The estimand reads
them only on the window, and a fit through later follow-up adds the assumption that the learner is
right there too (T2). X131's patch already cuts all three processes in the longitudinal engine.

9.3 Item 2 versus an inclusive cut (X131's patch). Settled (review agrees; X131 agrees): strict for censoring, inclusive
for causes, for the reason in item 2.

## Remediation of plan-review.md (rev 1)

| finding | severity | remedy |
| --- | --- | --- |
| 1 Part A power design | blocker | Section 5: Part A is a design change (switch module on the window, size search, X131 design review, scope sentences); every other study gets a design check under the window fit |
| 2 PIT scope axis | blocker | Item 3 and section 3: `_interpretation.py:694` uses the same rule; T4 tests it with a mutation |
| 3 PIT default and reading | major | Item 3: `last=None` keeps the old rule; censoring run reads $[0, \hat G(\tau^-)]$ for $T \ge \tau$; diagnostics and Part A pass `last`; `past_before` redefined; T4 is the exact finite-law witness with the inclusive reading as control |
| 4 inventory | major | Section 5: design artifacts inventoried; exploratory modules removed; "unmoved" rule stated |
| 5 T2 law | minor | T2 pins the law and margins |
| 6 T5 | minor | T5 (a)-(c) |
| 7 docs | minor | Section 7 names the pages |

## Remediation of plan-review-2.md (rev 2)

| finding | severity | remedy |
| --- | --- | --- |
| 1 T4 witness | minor | T4: flat-at-the-cut curve as the witness; control on the true curve; (f) with `last = CUT` |
| 2 Part A under 9.1 | minor | Section 5 states both options |
| 3 user-facing PIT texts | minor | Section 3 lists them |
| 4 T2/T5 laws | nit | Laws stated |
| 5 `last < grid_end` | nit | `past = (time > grid_end) | (time >= last)` as implemented |

Plan loop ends: review 2 has no blocker or major.
