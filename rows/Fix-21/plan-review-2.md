# Fix-21 plan review 2 (rev 2)

Reviewer: narrow repeat review, 2026-12-07. This review checks only the rev 2 changes
(`git diff fc813ca 57c98eb -- rows/Fix-21/plan.md`) against the findings of `plan-review.md`.
Code was read at main b6eec15a. The scratch script is
`/tmp/claude-0/-home-user/1737229f-7d5f-5e10-99be-c4999ac72ccc/scratchpad/review2/flat.py`.

**Verdict: implement.** Every blocker and major from review 1 is fixed. Fold the three minors
and two nits below into the implementation. None of them changes the design.

## Fixes that hold (no finding)

- **Item 3's reading rule against `_pit._intervals` (review 1 findings 3 and 2).**
  - `grid_end` is the largest observed time at or before `last` (`engine.py:374-376`, 1987), so
    `grid_end <= last`.
  - When `grid_end < last`, no observed time lies in `(grid_end, last]`. Then
    `time >= last` is the same set of rows as `time > grid_end`, and `through` is the old
    reading. The new rule is bit-identical to the old one.
  - When `grid_end == last`, every row with `T >= tau` reads `[0, G(tau^-)] = [0, before]`.
    `before` and `through` are evaluated at `min(T, u_M)`, as `_intervals` expects.
  - The rule is exact on the finite law under the true G (7.9e-16).
  - The default `last=None` leaves `test_every_bin_mean_is_its_width_on_the_finite_law[censoring]`
    as it is.
  - The other mutations still hold. `past_as_event` is tested only on the survival run
    (`test_censored_pit.py:154`). `censoring_through` touches only rows that are not past.
    Part A uses only `no_spreading` (`survival_calibration_continuous.py:275`).
- **Scope axis (`_interpretation.py:694`).** "A censoring counts only when T < tau" matches
  `observed = occurred & ~past` in the new `_intervals` in both branches. `censored_share` and
  `events` in `diagnostics._reading` (`:714-715`) derive from `reading.observed`, so they follow
  the rule automatically. The licensing range is unaffected because Part A's laws have no
  censoring at t80.
- **Part A's fit and oracle paths.** `oracle_arrays` takes `grid_end` as the largest
  `T <= TARGET_TIME[law]` (`:583-596`). Passing `last = TARGET_TIME[law]` (or `_last(result)` on
  the fit path, the same value) therefore puts both paths in the `grid_end < last` branch: the
  readings are bit-identical and consistent with each other. Part A gives no evidence for the new
  branch, so the evidence rests on the unit witness (T4), as plan item 3 says.
- **Section 5.** These parts are adequate:
  - Part A is a design change owned by X131: switch module on the window, size search for
    NPH, NPHc, CW and CWc, design review, and scope sentences.
  - Exploratory modules are removed from the list.
  - The "unmoved" rule is stated.
  - Other studies get a design check for power cells whose alternative lies after tau.
  - The P0 pilot (`survival_calibration_continuous_pilot.py`) "confirms the switch sizes". It
    falls under Part A's redesign.
- **T5 (b) and (c).** `censoring_redrawn_share` is `None` exactly when `models.censoring is None`
  (`_simulated_confounding_continuous.py:769`). The preflight is at `:1068-1079`. Both are as
  specified.

## Findings

### 1. minor: T4's "X131's ask" clause is wrong as written, and mutation (f) must name its `last`

On the finite law of `test_censored_pit.py`, the true G jumps at CUT, so **the old reading
passes**. That law is not a case where "the old reading fails". The failing case is the window
fit, whose G is flat at the cut (`G(CUT) = G(CUT^-)` on rows at or past it):

```
$ python .../review2/flat.py
true G, old rule              7.6e-16
flat G, old rule              0.0364   <- X131's ask: old fails
flat G, new rule (before)     7.9e-16  <- new passes
true G, new rule (before)     7.9e-16
true G, inclusive (through)   0.0400   <- T4's mutation control
flat G, inclusive (through)   7.9e-16  <- control is blind on flat G
```

Remedy:
- T4 adds a flat-at-cut variant of the finite law. The old rule must fail on it (about 0.036)
  and the new rule must pass. Keep the true-G case as the place where the inclusive-reading
  control fails (0.040), because that control is blind on flat G.
- The redefined mutation (f) `past_before` on the censoring run must run with `last=CUT`. With
  `last=None`, past rows already read `through`, so "read `[0, G(tau)]` at the cut" would be a
  no-op and the control would fail to fail.

### 2. minor: plan section 5 conflicts with 9.1's recommended option for Part A

Section 5 says "the Part A rerun registers here", and its order puts the Part A redesign (c)
before the PR (f). 9.1 recommends merging the code first and withholding the verdict rows until
a later verdict-enabling PR.

Under that option, main would carry two problems until X131's redesign lands:
- `tests/studies/survival_calibration_continuous_switch.py` and the design test still recompute
  sizes with all-follow-up fits, so the test stays green for a fit the engine no longer makes
  (review 1, finding 1).
- The scope sentences at `_interpretation.py:1646-1663` still describe the old detection rates.

Remedy: state section 5 for both outcomes of 9.1. Under merge-first:
- the PR withholds the censored-PIT rows;
- it either moves the switch module to the window or marks its design test as describing the
  registered (pre-fix) run;
- Part A registers in X131's later PR.

### 3. minor: user-facing PIT texts in `src/` state the old censoring-run rule

When `grid_end == last`, the following texts describe the old rule:
- `CensoredPIT` field docstrings, `diagnostics.py:268-277`:
  - `grid_end`: "a row followed past it is read as censored there in both runs";
  - `censored_share`: "censored before grid_end ... or followed past it";
  - `events`: "observed occurrences at or before grid_end".
- `PIT_CAVEATS`, `diagnostics.py:215-217`: "tests the fitted curves on [0, last]". The censoring
  curve is now tested on `[0, last)`.
- The plot note, `plotting/_continuous.py:600-602`.
- The `censored_pit_configuration` docstring, `_interpretation.py:650-651`.

Plan section 3 names only the record docstrings, and section 7 names only `docs/` pages.
Remedy: add these texts to section 3.

### 4. nit: T2 and T5 laws are not fully pinned

T2 names the hazard ratio, tau, the end and n. The margins it quotes (0.692 ± 0.032, control max
0.538 against 0.573) come from the review-1 law, which also had these parameters:
- baseline death hazard 0.02;
- censoring Exp(rate 0.02), independent of L;
- A Bernoulli(0.5) with no effect;
- the survival engine.

State them. The longitudinal cause cut then rests on T3's reduction equality, which is
adequate. T5 (a) names no law and no n: use T1's law (censoring `∝ e^{0.6L}`, end 30), whose
all-follow-up fit reads 0.31 to 0.35 against the 0.48 band edge.

### 5. nit: `_intervals` with `last` should guard `last >= grid_end`

The censoring run's `past = time >= last` is correct only for engine-consistent inputs. A
direct call with `last < grid_end`, or with rows in `(grid_end, last)`, would mislabel rows.
Either define `past` as `(time > grid_end) | (time >= last)` or refuse `last < grid_end`.
