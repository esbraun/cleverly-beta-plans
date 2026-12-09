# Fix-21 plan review (rev 1)

Reviewer: adversarial statistics and code review, 2026-12-07. Code read at main b6eec15a and at the
WIP branch head 291640f8. Scratch scripts cited below are in
`/tmp/claude-0/-home-user/1737229f-7d5f-5e10-99be-c4999ac72ccc/scratchpad/review/`.

**Verdict: remediate.** Items 1, 2 and 4 hold as designed. Two blockers remain. The window fit
leaves X131 Part A's power cells underpowered, so that study cannot be "regenerated under
unchanged declarations". Item 3 also changes what the PIT counts as an occurrence, but the PIT
verdict's scope axis does not follow that change. Two majors also need fixing: item 3's default
and its reading rule, and the inventory.

## Findings

### 1. blocker: the window fit breaks Part A's power design, and its design test passes for the wrong reason

`tests/studies/survival_calibration_continuous_switch.py:120-121` sizes the wrong laws' switches
(`SWITCH`, `_survival_calibration_laws.py:64`: NPH 0.9, CW 1.3). It uses limit Cox fits on
**all** follow-up: `_fit(X, time, (status == j))` and `_fit(X, time, (status == 0))`. After
item 1, the engine fits on the window up to t80. The NPH switch sits at the event median and the
CW switch at the censoring median. On the window, a proportional fit absorbs much of each switch.
To test this, I re-ran `pair_lambda` with the limit fits cut at t80 (rows past t80 end there with
no event):

```
$ PYTHONPATH=. python .../review/switch.py NPH 0   ->  NPH size 0.9 survival  lambda all-follow-up 23.2  window 12.7
$ PYTHONPATH=. python .../review/switch.py CW 0    ->  CW size 1.3 censoring  lambda all-follow-up 21.4  window 2.4
$ ... NPH 1  ->  all-follow-up 23.9  window 12.4
$ ... CW 1   ->  all-follow-up 25.3  window 3.3
$ python -c "from scipy import stats; c=stats.chi2.ppf(.95,9); [print(l, round(stats.ncx2.sf(c,9,l),3)) for l in (2.4,3.3,12.4,12.7,20)]"
2.4 0.144 / 3.3 0.188 / 12.4 0.679 / 12.7 0.692 / 20 0.903
```

The design targets lambda >= 20 (power about 0.90). The D1/D3 gate is a Wilson lower limit
>= 0.75 at R = 1000 (`survival_calibration_continuous.py:39-42`). After the fix, D1 would read
about 0.68 and D3 about 0.15-0.19, so both fail. D4/D6 (NPHc, CWc) are probably affected the
same way; this review did not measure them. The design test still recomputes with all-follow-up
fits, so it stays green for a fit the engine no longer makes.

Remedy:
- Make the switch module's limit fits take the engine's window.
- Re-run the search for NPH, NPHc, CW and CWc. CW may need a redesign so that its switch lies
  inside [0, t80].
- Treat the result as a design change that needs X131's design review. Plan section 5 ("no study
  design changes") must say so.
- Update the shipped scope sentences "detected ... 88% to 94%" and "93% to 97%"
  (`src/cleverly/validation/_interpretation.py:1646-1663`) from the rerun.

### 2. blocker: the PIT scope axis still counts censorings at the cut as occurrences

`censored_pit_configuration` computes `observed_share = mean(occurred & (grid_end >= T))`
(`_interpretation.py:694`). For the censoring run, that counts every censoring at the grid end as
an observed occurrence. After item 3, a censoring at `last` is read as past the cut, not as an
occurrence. A fit with an administrative mass at tau would therefore enter the licensing range
(0.236, 0.6375) (`_interpretation.py:1656`) on censorings the run does not observe. The gate can
license a verdict for the wrong reason.

Remedy: for the censoring run, use the same `past` rule as `_intervals`, and add a unit test with
a mass at `last`. This is a one-line fix plus a test.

### 3. major: item 3's default changes direct calls, and its reading is right only for learners flat at tau

The plan gives `last` a default of `grid_end` and uses `past = time >= last`, claiming the direct
calls "keep their meaning". They do not: rows at exactly `grid_end` become past. On the exact
finite law of `tests/unit/test_censored_pit.py`, which has atoms of T and C at the cut, the test
`test_every_bin_mean_is_its_width_on_the_finite_law[censoring]` breaks:

```
$ PYTHONPATH=. python .../review/pitdef.py
current max|mass-1/B|: 7.63e-16
plan default max|mass-1/B|: 0.0400
```

Part A's fit and oracle paths also call `pit_reading` directly without `last`
(`survival_calibration_continuous.py:567-576, 608-616`), so they would diverge from
`diagnostics._reading`.

The learner-agnostic rule: in the censoring run, every row with T >= last reads [0, G(last^-)].
That value is `before` when `grid_end == last` and `through` otherwise. The rule holds under any
truth because it coarsens the data to C >= last, and it is exact on the finite law:

```
$ PYTHONPATH=. python .../review/pitalt.py
alt (G(cut-) for T>=cut) max|mass-1/B|: 7.91e-16
```

Remedy:
- The default (`last=None`) keeps the old rule.
- `diagnostics` and Part A's fit path both pass `last`.
- T4 becomes this exact finite-law witness at `last = CUT`. The plan's literal rule (`through`)
  becomes its mutation control (moves 0.040).
- Mutation (f) `past_before` on the censoring run must be redefined, because it is the correct
  reading when `grid_end == last`.

Item 3 does not game Part A. Its laws are continuous, and t80 is a fixed constant
(`survival_calibration_continuous.py:153-164`) that no draw hits, so the branch is inert there.
The same fact means Part A gives no evidence for this branch, so the unit witness carries it.

### 4. major: study inventory and list

- Add design artifacts computed outside the engine to step 5.1 (finding 1). The switch artifact
  is not a fit of either estimator, so the plan's grep criterion misses it.
- `_bootstrap_screen` is listed as a registered study. It is "Exploratory, not a study"
  (`tests/studies/continuous_survival_bootstrap_screen.py:3`), as are `_bootstrap_ties` and the
  three `*_replay` modules. Remove it from the list.
- The inventory's "unmoved" criterion must be stated as: no row with T > last **and** no
  censoring at exactly last, with last = max(horizons, restricted horizons).

### 5. minor: T2 law unspecified

I checked one law: HR 2 on L before tau = 15 and 1 after, end 30, n = 4000, 20 seeds:

```
$ python .../review/t2.py
log2=0.693 window mean 0.692 sd 0.032 min 0.617; all mean 0.488 sd 0.028 max 0.538
```

The witness and the control both clear the 0.12 band, the control by 3 sd. Fix this law in the
plan.

### 6. minor: T5 is incomplete

T5 should assert:
- the preflight passes (zero-strength reproduction, `_simulated_confounding_continuous.py:1068-1079`)
  on a law with an end-of-follow-up mass;
- a pinned mutation control: keeping the mass at E reads below the threshold;
- `censoring_redrawn_share is None` in the all-at-E case.

Also update the replay's description (`docs/technical-reference/validation-methods.md:3069-3073`)
to say the censoring fit leaves out the end of follow-up.

### 7. minor: docs page list not named

Name these pages in plan section 7:
- `docs/technical-reference/continuous-time-survival.md:38-52` (Initial fits) and `:645-652`
  (rows past u_M in both runs);
- `docs/technical-reference/continuous-time-longitudinal.md:152-154` (nuisance rows table);
- `docs/technical-reference/validation-methods.md:3069-3073, 3095-3098` (replay);
- the scope sentences in `_interpretation.py:1646-1663`;
- the method-evidence pages of the moved studies.

## Checks with no finding

- **Code anchors.** Every cited file:line matches at b6eec15a: `engine.py:1568, 1623-1642, 1695,
  2170-2177, 343-370`, `longitudinal.py:1083, 1343-1426`, `_longitudinal_nuisance.py:128-180`,
  `_simulated_confounding_continuous.py:263-304, 346-354, 416-423, 759`, `diagnostics.py:635`.
  `diagnostics.py:676` is the line before the call at 677-685 (nit). The WIP diff implements
  items 1 and 2 as written in both engines.
- **Theory (check 2).** The following read only S_c(u^-) for u <= tau:
  - `retention_at_targets` (index `before`, strictly before);
  - the walk's `_product`;
  - `last_time_floor_share` (`product[..., -1]` is pi S_c(u_M^-));
  - `retention_at_time`;
  - the risk table (G(T^-));
  - balance over time (`balance_time.py:1266`);
  - the plots;
  - the longitudinal slot weight (`censoring_before`);
  - `retained` in `_past_cap` (end = visit time < tau).

  `_prefix` calls `retained` with end = inf for a unit's last segment. That factor is computed
  but never multiplied into any prefix (main `longitudinal.py:1474-1477`: prefix set before
  `running *= factor`). The only reader of the jump at tau is `retention_through_time`, through
  the censored PIT, which item 3 covers. Cause events at tau stay in, so F_j(tau) and restricted
  means are intact.
- **Strict cut, ties and learners (check 3).** The tie shift moves events at tau to tau - shift,
  which is not a censoring event either way. A censoring within shift of tau cannot occur, since
  shift is half the smallest gap. Breslow (`CoxHazard`) and `StratifiedNelsonAalen` jumps occur
  only at censoring event times, so S_c(tau) = S_c(tau^-). For a smooth user learner, the grid
  jump at tau is (u_{M-1}, tau], which the targets also exclude. The PIT reading becomes
  learner-agnostic under finding 3. A fit with no censoring before tau still runs:
  `select_hazard` with zero events returns a zero hazard for one member and for the default
  library (`.../review/zero.py`: "ok ... [[0. 0.] [0. 0.]]").
- **Item 4 (check 5).** The change is coherent:
  - Without an atom at E, `_on_jump` draws a censored-at-E unit past Lambda_0(E) (`:417-424`).
    `inverse` then gives inf, and `end = min(inf, E)` replays E.
  - The zero-strength preflight still holds.
  - The `tau` argument of `replay_cell` is never passed, so E = max T on both sides.
  - The grouped/atomic and non-atomic paths are both fine.
  - `check_models` must skip censored rows at E, as planned.
  - The all-at-E case gives `censoring=None`.
  - No registered study runs `simulated_confounding` on a continuous fit.
- **Other nuisances (check 6).** `src/` fits continuous-time hazards only in `engine._initial`,
  `longitudinal._Fit._fit_cap` (through `_longitudinal_nuisance.fit_hazard`) and the replay's
  `_fit_cox`. Refutations, the bootstrap, learner checks and the truncation curve all refit
  through `_initial`. `_planned_fit_data` only counts fits. The one missed fit is in tests
  (finding 1).
- **Witness margins (check 7).** I ran T1 directly with Cox on the windowed data over 40 seeds
  (`.../review/direct.py`):

  ```
  15.0 first3 [0.524 0.593 0.571] mean 0.598 sd 0.029 min 0.524 max 0.671 |dev|>0.12: 0/40
  30.0 first3 [0.534 0.584 0.567] mean 0.598 sd 0.028 min 0.534 max 0.656 |dev|>0.12: 0/40
  ```

  The engine on the WIP reproduces the plan's table exactly (`python .../scratchpad/surv.py`:
  seed 1 `(15.0, 0.524, 0.32), (30.0, 0.534, 0.324)`; seed 2 0.593/0.584; seed 3 0.571/0.567).
  Main reads 0.305 to 0.347, so the 0.42 control holds with a margin of about 3 sd. The fix is
  unbiased, and the 0.12 band is about 4 sd.

## Open questions

- **9.1.** Follow the rule. The X82 exception does not fit as posed, because Part A needs a
  redesign (finding 1), not a regeneration. If the code merges first, that PR must withhold the
  censored-PIT verdict rows (and any verdict row whose study moves) until the reruns land.
  Otherwise main licenses verdicts on evidence from a fit it no longer makes.
- **9.2.** Cut all hazards. T2's law separates the two fits by 0.2 (finding 5). A cause fit past
  tau only adds the assumption that the learner is also right there.
- **9.3.** Use a strict cut for censoring and an inclusive cut for causes, as recommended. With
  finding 3's G(last^-) reading, the PIT no longer depends on the learner being flat at tau.
