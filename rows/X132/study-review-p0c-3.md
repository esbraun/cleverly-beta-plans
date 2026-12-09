# Study design review 3: pilot P0-C (X132 Part C), at tmle 18870f2a

**Verdict: queue as is.** There are 0 blockers, 4 should-fix findings and 3 nits. Both blockers
of review 2 are fixed, and the fixes hold. The new step set is right for every weight the two
engines divide by. The oracle record matches the engine's step set. The shipped-family band stop
gate and the CL share condition have sound pass probabilities. No gate is vacuous. The gaps are
in the tests and the brief, not in the gates. None of the fixes changes a result, a seed or a
threshold. They are cheap, so land them before `COMMIT` is pinned in the brief. S4 (the brief's
stale expected CL outcome) should land in any case.

What I read: the diff 24984088..18870f2a without `family_regen.py`; `_censoring_steps.py`,
`_step_runs.py` (`RunRecorder._steps`), `engine.py` (`_last_target`, the grid at :1497, the
weight `pi * retention_before` at :1833-1846), `longitudinal.py` (`run` grid at :1862-1871,
the slot weight at :1085-1091, `_step_runs`, `kept_visits`, `segments`); the law module's
`oracle_record`; the pilot's `_band_gates`, the CL gate and `cl_nulls`; plan C rev C7 2.2, 2.4,
5.2 and its remediation table; and `brief-p0c.md`. The probes were mutation runs and binomial
and Monte Carlo gate sums, under `/tmp/claude-0/p0c-review3`. They are deleted.

## Review-2 findings

| finding | fix in 18870f2a | holds? |
| --- | --- | --- |
| B1 the day-30 step decides the CL cell | `stop`/`end` in both recorders; `_last_target()`; CL passes `horizons[-1]`; witnesses | **holds** (see "Step set" below); its engine wiring has no witness (S1) |
| B2 band `all` gate vacuous | `family-wise shipped`: per key, the stored p-values of confounding plus gated kinds, finding at `0.05/count` | **holds**: the gate is real (pass 1.000 at rate 0.05, 0.94 at 0.065, 0.33 at 0.07, 0.009 at 0.075). Its planted test does not pin the level (S2) |
| S1 CL mean hides a regime | `share_above <= 0.10` added to the gate | holds; the condition has no planted test (S3) |
| S2 timing step hazard | `max_hazard` in `timing_record`; `timing max hazard` recorded | holds |
| S3 per-row rate at `0.05/m` | `_row_rates` records both levels | holds |
| n1 chi-square `None` | counted as a rejection, `missing` recorded | holds |
| n2 skip-redraw decision | dropped | holds |
| n3 two-law and stop-path tests | added | the two-law test holds; the stop-path test does not pin the level (S2) |
| n4 timing first | brief: runner D runs `timing` first | holds |

## Step set: "strictly before the last target time"

The step set is right for every weight the engines divide by:

- **Survival.** The weight is `1/max(pi * S_c(u-), floor)` on the grid (`engine.py:1833-1839`).
  The grid is the observed times up to `last = max(horizons[-1], restricted[-1])` (:1496-1497).
  A step at grid time `u_k` is a factor of the weights at `u > u_k`. A target `t` (risk or
  restricted mean) reads weights at `u <= t`. So the steps that enter some weight are exactly
  those with `u_k < max target`, which is what `_last_target()` gives. The record's
  `retention_before` at a target and `retention_at_time` (the band, `_balance_time_ipcw`) are
  also `S_c(.-)`. `retention_through_time` feeds a diagnostic only (`diagnostics.py:675`).
- **Intermediate targets.** A step between two targets enters the later target's weights and
  stays in the set. That is right.
- **Off-grid stop.** `searchsorted(..., side="left")` drops a step only when it lies at or after
  `stop`. Neither engine's grid reaches past the stop, and the CL grid contains the horizons.
- **CL.** The slot weight is `factor * S_c(u-)`, zero at `grid <= entry` (`longitudinal.py:1085-1091`).
  So the weight at `tau` reads `S_c(tau-)`, and the steps that enter a weight are those with
  `u < horizons[-1]`. CL has no restricted horizons.
- **CL decision visits.** `kept_visits` (`visit_time < last` or visit 0) and `segments(data, cap,
  last)` drop every visit at or after the last target time before the node bases are built. So
  no decision step lies at or after it, and a visit there does not split the final segment. A
  visit at a time `v < last` opens a segment whose jump at `v` is closed at the entry. That
  segment holds the step at `v`, which first enters the weight at the next grid time. The
  recorder's `first`/`last` follow the same rule.
- **Labels.**
  - In survival, a row censored at `T >= stop` has no label-0 step (`censored` requires
    `T < stop`). All its steps before `stop` carry label 1, which is right because it was not
    censored there.
  - In CL, the same holds through `censored & (stop < end)`, with `last` clipped to
    `inside - 1`.
  - The CL contradiction rule (`at_last & censored`) cannot misfire on the dropped step. That
    step lies outside `followed`, so `first_broken` never reaches it.

**Oracle versus engine (cs-ties, cs-heavy).**

- `oracle_record` passes `HORIZONS[-1]` = 2.32 to `StepRecorder`, and its grid is the cells up
  to the last cell. The engine's grid is the observed times up to 2.32, and it would pass 2.32
  (no restricted horizons).
- All three horizons lie exactly on the cell lattice: `_cells(TIMES) * CELL == TIMES` is true
  for 0.46, 1.12 and 2.32. So no float edge puts a step at "2.32 minus epsilon".
- The oracle's `retention_before` at a target is `keep^(target cell - 1)`, the same steps
  strictly before the target.
- The survival laws have no administrative end. The one dropped step (cell 116) is an ordinary
  small-hazard step. The `cs-ties` reference gate (exact skip redraw) and the `cs-heavy` level
  are unaffected, and so is the law's calibration (the 99th percentile of `1/(pi S_c)` before
  2.32).
- No committed study reads these recorders (only the pilot does), so the change moves no
  committed artifact.

## Gate pass probabilities

**Band `family-wise shipped`** (R = 10,000, 99% Clopper-Pearson upper bound at most 0.075, so
at most 688 rejections):

| true family-wise rate | 0.05 | 0.06 | 0.065 | 0.07 | 0.075 | 0.10 |
| --- | --- | --- | --- | --- | --- | --- |
| pass | 1.0000 | 0.9999 | 0.940 | 0.328 | 0.009 | 0.000 |

- **Expected outcome.** In the expected outcome both kinds are descriptive, and the gate reads
  the 3 confounding rows at 0.05/3, a nominal rate of at most 0.05. The gate passes when they
  are valid and fails from about 1.4x.
- **Gated kinds.** With a gated kind, the kind's per-row level moves from 0.05/30 to 0.05/m'.
  The gate then holds the shipped family at its own nominal 0.05.
- **Wrong-reason failures.** It can fail only on the shipped rows' own rate. The one difference
  from the shipped table is `e_min`, which is computed in the full family. Review 2 asked for a
  note on this; see nit 2.
- **Labels and counts.** The row labels match `balance_time.DIAGNOSTICS`, so `shipped` selects
  real rows. `len(ps)` counts the rows with a p-value, which is the tested count of the shipped
  family.

**CL share condition** (200 fits x 3 regimes = 600 regimes; m = 16, level 0.003125, 30,000
draws per null). A regime's measured size combines two Monte Carlo errors, the endpoint
quantile and the exact tail. About 94 exact draws fall in the tail, so the relative sd is about
0.144 at a correct size. I simulated the measured ratio to level:

| true size / level, every regime | 1.0 | 1.1 | 1.2 | 1.3 | 1.35 |
| --- | --- | --- | --- | --- | --- |
| share of regimes measured above 1.5 | 0.0017 | 0.011 | 0.052 | 0.154 | 0.222 |

| mixture | 90% at 1.0, 10% at 2.0 | 85% at 1.0, 15% at 2.0 |
| --- | --- | --- |
| share above 1.5 | 0.098 | 0.151 |

- **At a correct size.** P(more than 60 of 600 above) is about 0. The re-smoke's spread of
  0.83-1.31x is what the noise alone gives at about 1.0-1.05x. So the condition passes with
  probability near 1 at the expected outcome.
- **What it detects.** It catches one whole regime label (33% of regimes) at 1.6x or more. A
  share of 10% of regimes at 2x is the coin-flip point.
- **Effective bound.** For uniform inflation, the share condition binds at about 1.25x, before
  the mean bound at 1.5x, because the threshold reads the noisy per-regime estimate. That is
  stricter than the plan's wording, not looser, so a failure there is never a pass for the wrong
  reason. Nit 3 asks to state it.

## Should-fix

- **S1. Neither engine's stop wiring has a witness.**
  - I ran mutations in a pytest plugin loaded into each xdist worker. A sanity mutation
    (`_last_index` ignoring `stop`) fails `test_no_step_lies_at_or_after_the_last_target_time`,
    so the plugin reaches the workers.
  - Three mutations survive. They are `_last_target() -> inf` (the B1 bug back in survival),
    `_last_target() -> horizons[-1]` (the restricted horizon ignored) and the CL `RunRecorder`
    given `end = inf`. Each passes `test_weight_calibration_survival.py` or
    `test_weight_calibration_cl.py` together with the families design test (24 and 22 passed).
  - The new witnesses test the recorders alone.
  - The pilot's `cl-ref` and timing fits run through this wiring. It is right at 18870f2a: I
    read it, and the re-smoke's largest hazard is 0.018-0.035. Nothing would catch a
    regression, and the restricted-horizon branch, which ships, has never run under a test.
  - Fix:
    - Add one fast engine-level test per engine on a law with an administrative end at the last
      horizon. Assert that `max_hazard` is well below 1 and that no step lies at or after the
      last target.
    - For survival, add a fit with `restricted_horizons` past `horizons[-1]` whose step count
      exceeds the count at `horizons[-1]`.
    - The CLAUDE.md rule on vanishing components covers both tests.
- **S2. The shipped-family stop-path test does not pin the level.**
  - `test_the_shipped_family_stop_gate_reads_the_confounding_rows_alone` plants p = 0.0005.
    That value is below both 0.05/3 and 0.05/30, so a gate still at review 2's wrong level
    (0.05/30) also stops.
  - Fix: plant the confounding hit at p = 0.01, between 0.05/30 and 0.05/3. Then a gate at
    0.05/30 would pass while the correct gate stops.
  - Add the converse too: a gated kind's hit planted between 0.05/30 and 0.05/21 counts only
    when censoring alone is gated.
- **S3. The CL share condition has no planted test.**
  - Every `_cl` case has one regime, so `share_above` is 0 or 1. Each case that fails the share
    also fails the mean.
  - Fix: plant 10 regimes, 8 at 0.9x and 2 at 2.0x of the level. The mean is 1.12x, which
    passes, and the share is 0.2, which fails. The endpoint must then fall to the chi-square.
- **S4. The brief's declared expectation is stale.**
  - `brief-p0c.md` still says "rev C6", and the reviews it lists stop at review 2. It states
    "the smoke already shows the CL endpoint redraw far too conservative ... so
    `longitudinal above the cap: no_p_value` is the expected CL decision."
  - The re-smoke at 18870f2a shows the endpoint size at 0.0026-0.0041 against 0.0031, and the
    expected decision is now `endpoint`.
  - The brief declares the outcome before the run, so a wrong prediction weakens that
    declaration.
  - Fix: rev C7, review 3, and expected CL decision `endpoint`, with the chi-square also within
    bounds.

## Nits

1. Plan C 2.2 has two stale passages:
   - The tie-convention paragraph still lists a censored row's steps as `u_k <= C_i`, which now
     holds only when `C_i` is before the last target time.
   - "Why a censored row's last step is in the member" needs the same qualifier.
2. Plan C 5.2 has stale wording and a missing note:
   - "Gate roles" still says "each band law's family-wise gate over the gated kinds", and the
     table row says "family-wise over the gated rows". Both should name the shipped family
     (confounding plus gated kinds).
   - Review 2 B2 asked for a note that `e_min` depends on the family size. It is not in 5.2.
3. The pilot's CL comment "about 400 regimes" should read 600 (200 x 3). The plan or the
   comment should also say that the share condition reads per-regime estimates with a relative
   sd near 0.14. It therefore binds at about 1.25x under uniform inflation. Also record
   `share_above` per regime label, so a single bad label is visible.
