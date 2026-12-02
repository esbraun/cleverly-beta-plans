# X131 Part A plan review 3 (rev 3)

**Verdict: amend then implement.**

Read: plans commit `64c1071` (`rows/X131/plan.md` rev 3), code at cleverly-tmle `86ae852d`. This is
a narrow repeat review (guide/process.md, "Repeating a review"). It covers review 2's findings
R1-R7 and N5-N7, its remediation table, and `git diff 5776402 64c1071 -- rows/X131/plan.md`.
Unchanged sections were not re-reviewed, and what reviews 1 and 2 settled is not raised again.
Reviewer: adversarial statistician and code review, 2026-12-02.

Counts: **0 blocker, 2 major, 4 minor, 2 nit.**

Both majors are in the verdict registration (section 1 item 6 and section 5 "Registration"). Neither
touches storage, `_pit.py`, the witnesses or the cells, so implementation of those can start, as
after review 2.

Scratch: `/tmp/claude-0/x131-review3/containment.py` feeds the section 5 literal and stand-in F and D
cell configurations through `check_scope_containment` and `resolve`. It was run with
`/home/user/cleverly-tmle/.venv/bin/python`. The new `observed_share` field does not exist yet, so the
script leaves it out.

## Previous findings

| finding | resolved | note |
| --- | --- | --- |
| R1 scope axes, reader | **not resolved** | The reader, `observed_share`, `coarsened=False`, "ten-fold" and the O-cells-out decision are right, and `resolve` takes the new configuration for a curve reading unchanged. But the literal fails `check_scope_containment` and `_share_axis_problems` as written (N1). The event-count axis also cancels the Ch coverage that the share axis was added for (N2). |
| R2 P0 resolution, C/Cc | resolved | 20,000 oracle draws per law, C and Cc read, and a declared stop if they exceed 0.055 at every `m`. The family-wise assumption is stated. The power-to-λ mapping it relies on is wrong (N3). |
| R3 oracle entry point | resolved | `pit_reading(before, through, time, status, grid_end, curve, bins, m)` takes arrays and data, so the oracle reaches the past-cut selection, the intervals, the merge and the Wald through shipped code. The oracle builds its own `before` and `through` from the true curves, which mirrors the engine's clamp at `u_M`. That clamp is the engine's job, and item 2's witness checks it. Section 5 still names the old path (N7). |
| R4 out-of-fold witness | resolved | All four arrays, `T̃_i < u_M`, and the `u_M` row left unchanged. |
| R5 refusal codes, `horizon=` | partly | `NO_ALTERNATIVE` is right. `horizon=` is now an index, and an out-of-range index refuses, but no test in section 4 exercises that refusal (N6). |
| R6 Q5 alternative | resolved | Correct against `_interpretation.py:2623-2625`. |
| R7 CW strength | resolved, with N3 | λ ≈ 7 is gone, `b` starts at 1.1, and the median of four pairs is required. The stated target "power 0.95 (λ ≥ 20 at df 9)" is internally wrong (N3). |
| N5 `[0, last]` | resolved | |
| N6 group count | resolved | |
| N7 `grid_end` round trip | resolved | |

## Findings

### N1 (major). The section 5 scope literal fails `check_scope_containment`, so neither row can register as written

Evidence. `containment.py` builds stand-in cells for the survival rule: F1, F3 (`survival`,
1 cause), F2 (`competing_risks`, 2 causes) as size cells, and D1 and D4 as power cells. Every
recorded axis is set as `censored_pit_configuration` would record it. The literal from plan
`:493-499` (with `min_event_count_min` at the size cells' smallest count) returns:

```
axis replicates is unrestricted          (size and power)
axis event_share_range is unrestricted   (size and power)
event-count bound below the power cells  (N2)
```

Three separate defects:

1. **`replicates=None` is "unrestricted".** `check_scope_containment` puts `replicates` among the
   axes that must be restricted (`_interpretation.py:2582`, loop `:2595-2598`). The reading records
   `replicates=None`, so the axis must be `frozenset({None})`, written the way `nodes={None}`
   already is. With that change the "unrestricted" message goes away. The ten-axis product check
   then passes, with both families covered in each kind.
2. **`_share_axis_problems` still demands `event_share_range`.** For any row whose `methods`
   include `ContinuousSurvivalTMLE`, `:2665-2672` require `variances`, `causes` *and*
   `event_share_range` to be restricted. The plan leaves `event_share` as `None` in the reader.
   Restricting `event_share_range` would therefore put every fit outside the scope (`mismatches`,
   `:833-836`, calls `_within(None, ...)`, which is `False`). Leaving it unrestricted fails
   containment. The plan's list of `_interpretation.py` changes (`:320`, item 6 `:103-106`)
   names `mismatches`, `plain_mismatches` and `check_scope_containment` entries, but not
   `_share_axis_problems`. That function is where the requirement sits. The existing X101 test
   `test_a_wider_row_fails_containment[event_share_range-None]`
   (`tests/unit/test_refuter_calibration_continuous_survival_registry.py:170-188`) must keep
   failing for the estimator rows, so a blanket removal is not an option either.
3. **No cell field carries the observed shares.** Containment checks the event-share range against
   `CalibrationCell.event_shares` (`:2527-2532`, `:2675-2686`). The plan's
   `observed_share_range=<the range ... over the passing F cells' fits>` needs the same per-cell
   minimum and maximum. One `CalibrationCell.configuration` holds a single value, so containment
   cannot see a range from it. The plan does not add such a field.

`resolve` itself is no obstacle. `resolve("censored_pit", "survival", fit)` licenses an in-scope
stand-in configuration with the corrected literal and no other change (`containment.py`, "resolve on
in-scope fit: True"). The only registry test that iterates every row and would read the new rows is
`test_refutation_gate.py:518-523` (the `coarsened=False` check against a point fit with missing
data). It passes, because the new rows set `coarsened=False`.

Remediation.
- Write `replicates={None}` in the literal.
- In section 1 item 6 and the file table, state the `_share_axis_problems` change. For a row whose
  `estimand_kinds` is `{"continuous:censored_pit"}` (or whose instrument is `censored_pit`), require
  `observed_share_range` in place of `event_share_range`, and read it against a new
  `CalibrationCell.observed_shares: tuple[float, float] | None` for the size cells, with the same
  `EVENT_SHARE_STEP` rounding. Every other `ContinuousSurvivalTMLE` row keeps requiring
  `event_share_range`.
- Add the matching registry tests to section 4: the row lies inside its cells, each axis widened
  fails, and `observed_share_range=None` fails. These are the analogues of the X101 module's
  `test_each_row_lies_inside_its_passing_cells` and `test_a_wider_row_fails_containment`.

### N2 (major). The event-count axis is checked against the power cells too, which removes the heavy-censoring coverage that F3 and `observed_share_range` are meant to license

Evidence. The loop at `:2633-2643` runs once per kind. For each kind it requires
`min_event_count_min >= min(min_event_count of that kind's passing cells)`, so the bound must reach
the larger of the size cells' minimum and the power cells' minimum. The plan sets
`min_event_count` to "the run's observed occurrences before the cut" (item 6 `:96-98`) and the bound
to "the smallest observed count among passing cells" (`:497-498`). The power laws NPH/NPHc
(survival rule) and CW/CWc (censoring rule) carry C's censoring, not Ch's:

- the survival run has about 0.45 × 2000 = 900 events before the cut in the power laws, against
  about 400 in Ch;
- the script reproduces the resulting failure: "event-count bound below the power cells".

The implementer has two choices, and both are wrong:

- To pass containment, raise `min_event_count_min` to the power cells' floor. Ch-like fits (share
  about 0.20) then fall outside the scope, so F3 licenses nothing. The docs would state a share
  range that the event-count axis silently narrows.
- Keep the plan's value, and the rows do not register.

At fixed `n_min = 2000`, `min_event_count` here equals `observed_share × n`. It duplicates the new
axis. It also gives `FitConfiguration.min_event_count` a third meaning (its docstring, `:157-159`,
says "smallest count of events, or of non-events, in any arm").

Remediation. Pick one, and state it in item 6 and section 5:

- (recommended) The reader records `min_event_count=None` and the literal sets
  `min_event_count_min=None`. The check at `:2633-2643` skips an empty list, and the burden is
  bounded by `observed_share_range` alone, read against the size cells.
- Or add a power cell on a Ch-burden law for each rule, so the power cells' floor reaches Ch's.
  This costs about 2,000 fits.

### N3 (minor). "Power of at least 0.95 (`λ ≥ 20` at df 9)" is wrong: λ = 20 gives 0.90

Evidence. Noncentral χ² with df 9 at α = 0.05: λ = 18 gives 0.863, λ = 20 gives 0.903, λ = 21
gives 0.919 and λ = 23 gives 0.944. Power 0.95 needs λ ≈ 23.6, and power 0.85 needs λ ≈ 17.4. The
error comes from review 2's R7 remediation ("power at least 0.95, which needs λ ≥ about 20"). The
plan copied it at `:421-422` and in the family-wise sentence `:464-466` ("which the 0.95 power
target above rules out"). Review 2 measured `b = 1.1` at λ between 18.9 and 27.5, so the median may
fall either side of 23.6. `b = 1.2` raised a Cox `ConvergenceWarning` on the 30,000-row limit fit.

The gate is not at risk. A median λ ≥ 20 with a spread of about ±2 still keeps true power at or
above about 0.85, where `P(Wilson lower ≥ 0.75)` exceeds 0.9999. Only the stated numbers are wrong.

Remediation.
- Either state the target as "power at least 0.90 (λ ≥ 20)", which is enough for the family-wise
  assumption of 0.85, or keep 0.95 and write `λ ≥ 24`.
- Say how the design test treats a `ConvergenceWarning` on a limit fit when `b` rises past 1.1
  (reject that pair and redraw, or cap `b`).
- Say whether the design test also measures NPHc and CWc, since D4 and D6 are gated as D1 and D3.

### N4 (minor). The red-cell rule "a power row below its gate: the rule registers for size" cannot pass containment, and the rows' `study` tuples are not named

Evidence. `check_scope_containment` requires at least one passing power cell, and every combination
in the categorical product, per kind (`:2568-2571`, `:2611-2623`). With D4 red, the script reports
"the combination [... 'competing_risks' ...] has no passing power cell" and "axis causes has a value
no passing power cell ran". With D1 and D4 both red, it reports "no passing power cell". The plan
says only "against the passing F and D cells". It does not list each row's `study` tuple: for
example, does the survival rule name D3/D6, whose survival size is a reading, not a gate? This text
is unchanged, but R1's full literal now makes it binding. The probability is small at the power
target, but the outcome is pre-declared and must be implementable.

Remediation.
- List each row's `study` tuple: survival = F1, F2, F3 (size), D1, D4 (power); censoring = F1, F2,
  F3 (size), D3, D6 (power). Leave D-cell size readings out.
- Restate the red-cell power rule as the code allows it. A red D4 narrows that rule's scope to
  `outcome_families={"survival"}` and `causes={1}`. Two red power cells for a rule leave that rule
  descriptive, with the measured rates documented.

### N5 (minor). Printed scope text says "no missing or censored data" on a censoring diagnostic

Evidence. With `coarsened=False`, `CalibrationScope.describe` (`:900-901`) and `plain_scope`
(`:2398-2399`) both print "no missing or censored data". A descriptive censored-PIT reading would
then say "The nearest fits studied: ... no missing or censored data". That is false for a study
whose subject is censoring, and Ch has heavy censoring. The X101 rows print the same phrase today,
but this instrument makes it plainly misleading.

Remediation. In this row, skip the coarsened clause in `describe` and `plain_scope` when the scope's
methods lie in `_SHARE_METHODS` (where `coarsened=False` is the family's convention, `:206-211`).
Add a witness on the descriptive text.

### N6 (minor). The out-of-range `horizon=` refusal has no test

Evidence. Item 4 (`:75-77`) now says an out-of-range index refuses with `INVALID_DECLARATION`. Section
4 item 5 (`:375`) tests only "`horizon=` draws the time-t table; `regimen=` refuses". R5 asked for a
test of a value that is not a target time.

Remediation. Add the refusal of `horizon=len(result.horizons)` to item 5. Add a non-integer value too
if the drawer does not type-check it.

### N7 (nit). Section 5's oracle paragraph still names `_pit.censored_pit`

`:433-434` says that the oracle draws are "read through the shipped `_pit.censored_pit` path". After
R3 that path takes a record. Write `_pit.pit_reading`, as in section 3.

### N8 (nit). `inference="censored_pit"` prints as "inference censored_pit"

`_plain_inference` (`:2353-2360`) falls through to `f"inference {value}"` for an unknown tag. A
summary would print "inference censored_pit". Either add a plain phrase, for example "a censored
PIT reading", or accept the phrase knowingly.

## Checks

1. **R1 axes against the code.** All of these are accepted with no change to the containment code:
   `methods`, `estimand_kinds`, `outcome_families` {survival, competing_risks}, `treatment_kinds`,
   `cross_fitting` {folds=10}, `inference`, `known_mechanism` {False}, `arms`, `nodes` {None},
   `n_min = 2000`, `n_max=None`, `covariates_per_row_max` (if every cell has the same columns),
   `clusters_min=None`, `causes` {1, 2}, `variances` {None} and `in_sample_adaptive=False`.
   `variances={None}` passes `_share_axis_problems`, because `{None} ⊆ {None}` and `mismatches`
   skips a `None` variance. Still rejected: `replicates` and `event_share_range` (N1), and the event
   count (N2). `placebo_draws`, `rule_learners`, `weighted`, `targeting_schemes` and `strength_max`
   stay `None`, as they may.
2. **Verdict lookup.** `resolve(instrument, rule, fit)` takes any `FitConfiguration`, so
   `censored_pit_configuration(result, curve)` feeds it directly, one rule per curve. No finding.
3. **R3 signature and the oracle.** Covered (table). No finding beyond N7.
4. **R7 CW plan.** The procedure is sound. The λ-to-power mapping is in N3.
5. **R2 stop rule.** Consistent with the 0.27 family-wise figure at size 0.06. No finding.

## Remediation (plan rev 4)

| finding | adopted / rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| N1 | adopted | 1 item 6 (`observed_shares` on `CalibrationCell`, `_share_axis_problems` change, X101 rows unchanged); 4 item 4 registry tests; 5 literal (`replicates={None}`, `event_share_range=None`) | - |
| N2 | adopted | 1 item 6 (`min_event_count=None`; burden by `observed_share` contained against size cells only, with the reason); 5 literal | - |
| N3 | adopted | 5 laws (target 0.90 at λ ≥ 20; convergence cap; NPHc and CWc measured too) | - |
| N4 | adopted | 5 red-cell rule and `study` tuples | - |
| N5 | adopted | 1 item 6 (describe and plain_scope skip the clause for the family); 4 item 4 | - |
| N6 | adopted | 4 item 5 | - |
| N7 | adopted | 5 oracle paragraph | - |
| N8 | adopted | 1 item 6 (plain phrase for the tag) | - |
