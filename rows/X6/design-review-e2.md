# Design review: `continuous-time-longitudinal` (X6 part (e), step E2)

Reviewer: independent study-design review, before the pilot.
Tree: `/home/user/x6-e2`, branch `claude/x6-part-e2`, head `6fbd2074`.
Plan: `rows/X6/plan.md` rev 7.1, sections 3.5.2, 3.5.3, 3.5.9, 5 (preface), 5.7, 7.3.

## Verdict: READY WITH FIXES

The declaration is faithful to plan 5.7 in its law, cells, rows, rules, sizes and red-cell
readings, and the gates are read by code. The truths are correct for the estimand the plan
names. One blocking defect sits in the pilot's acceptance rules: the shrunk-SE power refusal
is evaluated at the pilot's noisy point SE ratio and refuses a perfectly calibrated estimator
about 60% of the time, with no declared remedy, and the same control can void the declared run
under the conservative SE ratio the plan expects (B1). Fix B1, and the pilot-row additions in
S3, before the pilot runs. They are code-only changes, and making them after the pilot has been
read would look post hoc. The other S findings must land before the declared run.

What I ran: the design tests (16 passed in 11.6 s); `tests/unit/test_documentation_prose.py`
(25 passed); `python -m tests.prose`; `regenerate.pilot_refusals()` on the committed pilot rows
(four "pilot holds 0 draws" refusals, as expected); and five small Monte Carlo scripts in the
scratchpad: the capped-regime risks $\psi^{(K)}$, the distribution of $K^*$ at $n = 1{,}000$, the
9-node panel's estimand, the feasibility percentile on two fresh $10^6$ draws, and the pilot's
acceptance probabilities. I ran no fit of the engine and no part of the pilot.

## Findings

### Blocking

**B1. The shrunk-SE power refusal fails by chance, and the shrunk control contradicts the
declared conservative exception.**
`tests/canonical/continuous_time_longitudinal/regenerate.py:104` (`SHRUNK_POWER = 0.999`) and
`:172-174`, `tests/studies/continuous_time_longitudinal_pilot.py:493-501`,
`tests/studies/continuous_time_longitudinal_readings.py:169`, `regenerate.py:63-68` and `:78-79`.

- The pilot check computes `calibration_control_probability` at 0.85 times the pilot's point
  SE ratio. At $R = 2{,}400$ it passes 0.999 only if the pilot ratio is at most 1.011. A 400-draw
  SE ratio has a relative SD of $1/\sqrt{798} = 0.035$. So with a true ratio of exactly 1.00,
  each calibration row refuses with probability 0.37 (0.33 on an 800-draw extension). The pair
  refuses with probability about 0.6. No remedy is declared: no rung raises the threshold enough
  (it is 1.022 at 3,200 and 1.034 at 4,800), and a pilot is never redrawn.
- In the declared run, the shrunk control "passes" only when its 99% SE-ratio interval lies below
  0.93 (`readings.py:169`). If the row's true ratio is 1.05, the control fails with probability
  0.37. At 1.07 it fails with 0.85, and at 1.08 with 0.95. `regenerate.py:78-79` declares a shrunk
  control that stays in the band an instrument failure that voids the run. But plan 5.7 (review
  S6), and `regenerate.py:63-68`, declare an SE ratio above 1 as the expected direction, and a row
  red only above 1.07 as conservative. Under that declared scenario, the run is voided by its own
  control.
- Fix, before the pilot:
  1. Evaluate the pilot's shrunk power at the at-target ratio 1.0, as the plan's section 5 preface
     states it ("detected with probability 1.000"). Alternatively, use the lower 99% bound of the
     pilot ratio. Keep the point-estimate value in the diagnosis as a report, not a refusal.
  2. Declare, in `regenerate.py` and `pilot-diagnosis.md`, how the shrunk control reads when its
     calibration row reads conservative under the S6 exception. Read it relative to the row: it
     passes when its SE-ratio interval lies wholly below the row's own interval. It is not an
     instrument failure in that case.
  3. Keep the factor at 0.85, since plan 5.7 fixes it. A test of the new rule should include a
     synthetic run at ratio 1.08 (conservative) that does not void.

### Should fix

**S1. The visit cap: the gates compare with the full risk; instrument the gap and declare its
reading.** `tests/studies/continuous_time_longitudinal_law.py:463-525`,
`tests/studies/continuous_time_longitudinal.py:308-334` and `:344-378`, `regenerate.py:69-72`.
This is the main question of the brief. See the section "The visit-cap question" below for the
numbers. The gate choice (the full risk $\psi_r$) is correct and faithful to plan 3.5.3. But the
record cannot tell a cap gap from an engine bias, and the diagnosis route does not name the cap.
Fix, before the run:

- Add `capped_risks(law, regime, K)` to the law module. It should draw on the `truth` stream with
  labels `("truth_capped", law, regime, K)`, for $K = 2, \dots, 7$. Each $\psi^{(K)}$ is a fixed law
  quantity: the regime at baseline and at the first $K$ visits, and natural treatment after.
  Commit those values beside `TRUTH_RISKS`.
- Add a nonzero witness to the design test. $\psi^{(K)}$ should equal $\psi$ within Monte Carlo
  error at $K \ge 12$, and should differ from it by more than 0.006 at $K = 2$ for never, cause 1,
  day 30. That gap is about −0.009.
- Record each regime's own $K^*_r$ per row (`record.caps[position]`, and the reference's cap for an
  RD) in place of only `largest_cap`, the maximum over regimes (`continuous_time_longitudinal.py:319`).
  Attach `capped_truth` $= \psi^{(K^*_r)}$ to each row.
- Have `targeting-readings.csv` or a new table report the bias against both truths and the
  distribution of $K^*_r$. The gate stays $\psi_r$.
- Add a line to the red-cell readings: "a red bias at a day-30 row of never, or at an RD against
  never, is first read against the capped truth at the fit's $K^*_r$; a row green against it is a
  cap red, which the share condition of 3.5.9 governs, not an engine defect suspect."
- Add the cap to the evidence page draft. The truth is the full-regime risk, the fit targets the
  capped risk, and the measured bias includes the gap.

**S2. `counts()` can choose a `mechanism_correct` count above the primary count, which the
design cannot run.** `continuous_time_longitudinal_pilot.py:447-457`;
`tests/unit/test_continuous_longitudinal_design.py:30` and `:63`.
`mechanism_correct` runs inside `day_cf`'s replicates (`continuous_time_longitudinal.py:504`), so
it can hold at most `PRIMARY_REPLICATES` fits. `itertools.product(PRIMARY_RUNGS, MECHANISM_RUNGS)`
includes (2,400, 3,200). That pair is also cheaper than (3,200, 1,600), by 3.3 CPU-h against
26.8. If the `mechanism_correct` rows need 3,200, which is plausible since X70's `outcome_correct`
needed 2,800, `counts()` returns a pair that the design test forbids
(`min(PRIMARY_RUNGS) >= MECHANISM_REPLICATES`) and the run would truncate silently. Fix: filter the
product to `mechanism <= primary`. In the design test, replace `min(PRIMARY_RUNGS)` with
`PRIMARY_REPLICATES`, and add a test that `counts()` never returns `mechanism > primary`.

**S3. The pilot rows record no visit-cap readings.** `continuous_time_longitudinal_pilot.py:129-164`.
The pilot is the only pre-declaration chance to measure $K^*_r$ and the past-cap share at scale.
The smoke's 0.093 is not recorded in any committed file: `pilot-diagnosis.md` has no cap line.
Fix, before the pilot (a rerun costs 15.6 CPU-h): add `cap` (per regime, plus the reference's for
an RD), `past_cap_share`, `followers_at_last`, `variance_rel_sd` and `bounded_share` to each
primary pilot row. Add a "Visit cap" section to `pilot-diagnosis.md` that states the $K^*$
distribution and the expected cap gap from S1's $\psi^{(K)}$ table.

**S4. The calibration extension rule fires by chance and then demands a diagnosis.**
`regenerate.py:151-164`, `continuous_time_longitudinal_pilot.py:474-490`.
A plug-in pass of at least 0.90 at 2,400 needs a pilot SE ratio inside [0.985, 1.013]. With a
true ratio of 1.00, a 400-draw pilot lands there with probability 0.31. An 800-draw extension
lands there with probability 0.43. So even a perfectly calibrated estimator extends a row with
probability 0.69, and needs a committed diagnosis with probability 0.57 per row (0.82 for at
least one of the two). Plan 5.7 asks for a diagnosis of a "confirmed departure". Fix: after the
extension, require a diagnosis only when the extended pilot's 99% SE-ratio interval excludes 1,
or its coverage interval excludes 0.95. Otherwise, record the row as a chance reading in
`pilot-diagnosis.md`. The `continuous-survival-bootstrap` pilot diagnosis is the precedent:
11 of its 12 rows were below 0.90 by chance. State these probabilities in the diagnosis now.

**S5. The 9-node panel's estimand is not $\psi_r$, so "paired on the same estimand" is false and
the diagnosis trigger is partly spent by design.**
`continuous_time_longitudinal.py:42-45`, `regenerate.py:44-47`,
`docs/technical-reference/method-evidence/continuous-time-longitudinal.md:85-86`,
`continuous_time_longitudinal_readings.py:321`.

- A daily panel reproduces law CT-day exactly. A 3- or 4-day node does not. A visit inside a
  node changes $L$ and, naturally, $A$, and the panel sees neither until the next node. The
  panel's g-formula then sets $A$ to the regime at each node start.
- Under the Markov law, it identifies a "reset" quantity: natural treatment at visits inside a
  node, and the regime at node boundaries. I simulated it on $4 \times 10^6$ units per regime
  (Monte Carlo SE about 0.00024). Against $\psi$ the gaps are:

  | row | gap |
  | --- | --- |
  | never, cause 1, days 10, 20, 30 | −0.0022, −0.0039, −0.0051 |
  | always, cause 1, days 10, 20, 30 | +0.0014, +0.0024, +0.0031 |
  | never, cause 2, day 30 | +0.0020 |
  | always, cause 2, day 30 | −0.0010 |
  | RD always − never, cause 1, day 30 | +0.0082 |

- The RD gap is at least 0.16 true-weight IPW SDs, which is likely 0.25 to 0.4 of the continuous
  engine's SE. It therefore uses up much of the 0.5-SE `diagnose` trigger before X70's own
  learner bias is added. X70 is fitted here with L2-penalized `LogisticRegression` at C = 1 on
  unscaled columns (`continuous_time_longitudinal.py:469-473`).
- Fix:
  1. Compute $\psi_{\text{panel}}$ by simulation on the `truth` stream, and commit it.
  2. In `ltmle-pairing.csv`, report X70's bias against it, and the expected difference
     $\psi_{\text{panel}} - \psi$.
  3. Apply `diagnose` to the mean difference minus that expected difference.
  4. Correct the "same estimand" claim in the module docstring, the driver and the evidence page:
     the target days agree, and the estimands differ by the coarsening.
  5. Record the planner's acceptance of the deviation in `progress.md`. Plan 5.7 says a projection
     above 200 CPU-h "holds the run and reports", and here the implementer redesigned instead.

**S6. Secondary fits swallow every exception.** `continuous_time_longitudinal.py:523-524`.
`except Exception` records any error, including a `TypeError` or `KeyError` from a code defect,
as a failed fit, and keeps no error class. The shared harness re-raises non-recordable errors
(`tests/studies/evidence/replication.py:358-359`, `cleverly.validation._failures.recordable`). For
the reported cells, `outcome_correct`, `both_wrong` and `ltmle_daily`, a systematic bug would
publish empty tables and the run would pass. Fix: re-raise unless `recordable(error)`, and store
the error class in a `<cell>_error` column, as the pilot's `refusal` column does.

**S7. Part (e)'s support floors are not declared.** `continuous_time_longitudinal.py:179-211`,
`continuous_time_longitudinal_readings.py:327-379`; plan 3.5.9 and 7.5.
Plan 3.5.9 reads `LONGITUDINAL_REL_SD` from "E2's committed floors file: the largest median rung
at which every gated primary row at or below it passes". The other constants are the event-share
window, the fewest followers at the last target and the largest past-cap share. The record has no
floors artifact and no declared computation. `targeting-readings.csv` gives only the maxima and
minima over all rows, red rows included. The precedent declares its floors before the run
(`continuous_survival_variance_readings.py:427-470`, `floors.csv`). Fix: add a `floors()` reading
and a `floors.csv` extra artifact, with the rung rule and the window rules written down, and a
synthetic test. Every input is already in `longitudinal-rows.csv.gz`, so the gates are untouched.

### Minor

**m1.** `continuous_time_longitudinal_readings.py:313`: the pairing's `se_ratio` divides X70's
mean SE over non-refused draws by the continuous engine's mean SE over all pairs. Take both over
the same non-refused draws, and report the refused share beside it.

**m2.** `continuous_time_longitudinal_readings.py:285`: `plug_in_standardized_bias` is always NaN.
Fill it from `initial`, which is what plan 5.7's "the pilot's bias is stated" needs for
`outcome_correct`, or drop the column.

**m3.** `pilot-diagnosis.md:16-17` says the percentile is "of the baseline followers". The code
reads the followers to their exit (`continuous_time_longitudinal_law.py:650`). Match the text to
the code. Consider also reporting the percentile among the followers at risk at day 30. I measured
about 27 for never, against 19.3 for the declared metric. This is a report only: the plan's bound
does not name the population, and the law stays.

**m4.** `tests/unit/test_continuous_longitudinal_design.py:141-160`: the IPW witness mutates only
the censoring factor, and checks only never. Add a treatment-factor mutation, for example `log_pi`
set to zero. Add always too, which carries the 0.53 separation.

**m5.** `continuous_time_longitudinal_law.py:85-88`: `HAZARD_L = 3` and `TREATMENT_L = 2` are
assumed, not tested against the engine. Add a wiring witness in which
`_longitudinal_nuisance.design` and `treatment_design` on a two-unit frame put $L$ at those
columns.

**m6.** `regenerate.py:103`: the plug-in control power floor is 0.80, while plan 5.7 claims
"above 0.999". State the floor's reason, or align it with the plan.

**m7.** Deviation 5 lists the `EXEMPT_STUDIES` and `UNCOMMITTED_MODULES` entries, the
asymmetric-screen row and the toctree entry. Registration also touches the registry import and
`descriptions.py` (plan 7.3), and the precedent touched `tests/canonical/interval-audit-screen.csv`,
`clause-bindings.csv` and `asymmetric-audit-screen.csv`, plus an `asymmetric-refit/<slug>/capture.json`.
List them in the deferral note. `UNCOMMITTED_MODULES` holds property modules with declared cells.
This study declares none, so it needs no entry.

**m8.** In the evidence page draft, at about two visits per unit the plan's "about three visits a
unit" no longer holds, so state the new rate. Also state that W2 (share above 0.05) fires on most
default fits of this law.

**m9.** For the planner, not the code: the past-cap share (0.093) bounds the cap gap by 0.093,
while the realised gap is about 0.0016 (S1 section). A support constant of "the largest share
E2's gated rows saw" is a maximum over about 12,000 regime-fits (7,200 in `day_cf`, 4,800 in `cont_cf`), and it guarantees nothing for a
user law with another gap-to-share ratio. Consider a quantile, and words that do not present the
share as the bias.

**m10.** The brief's "72 gated primary rows (60 without rules)" is rev 6's count (plan line 82).
Rev 7 (review B3) moved `outcome_correct` to reported. The code's 60 gated primary rows, 48 of
them static (30 + 18 + 12, with 12 rule rows), matches rev 7 and §5.7's sizing text.

## What checks out

- **Law and truths.** `Coefficients` equals plan 5.7's table except for the two adjusted values.
  The samplers follow the stated orders: CT by competing exponentials; CT-day by death, then visit
  ($L$, then $A$), then censoring, with no visit or censoring on day 30. The regime simulators
  remove censoring and set $A$ at baseline and at every visit. The truths are the full-regime risk
  $\psi_r$ on $10^7$ units, and they match the committed pilot's truth rows exactly.
- **Gates read by code.** The primary rule gates `day_cf` (30 rows) and `cont_cf` (18 rows)
  through the shared framework (`publication_policy == "gated"`). The `scientific_failures` hook
  gates four things:
  - `mechanism_correct`'s 12 rows by the primary rule, with its failure bound;
  - the plug-in control, where any one of the four day-30 risks must establish a bias beyond
    0.2 SD of its own spread;
  - the two calibration rows (RD always − never, cause 1, day 20, in each cell);
  - the two shrunk-SE controls.

  `account_failures` charges a lost `day_cf` replicate to the secondary gates. `sparse_calibration`,
  `outcome_correct`, `both_wrong` and the pairing are reported. The red-cell readings repeat plan
  5.7 nearly word for word.
- **Sizing.** `row_pass` multiplies the coverage-floor, SE-band and bias-equivalence
  probabilities. The family covers the 60 gated rows. The rungs are (2,400, 3,200, 4,800) and
  (1,600, 2,400, 3,200). `binding_rows` moves rows below 0.925 to reported when no pair carries
  the family. `at_target_pass(2400)` is 0.9539. The plan's arithmetic is reproduced by the design
  test, and I recomputed it: 12 rows at 0.925 pass with 0.594 at 2,400 and 0.998 at 4,800, and
  the bias clause passes with 0.9995 at 0.08 SD. The 800-draw extension is mechanically coherent
  (`--draws 800 --cells <cell> --resume`, and `seconds()` reads the first 400 draws), but see S4.
- **Seeds.** `SEED` 2026112571 and `RESAMPLING_SEED` 2026112572 occur nowhere else in `tests/`
  or `src/`. The design test scans every 7-or-more-digit literal, which covers every other study's
  `PILOT_SEED`. The study has no `PILOT_SEED`: pilot draws come from `stream_seed(STUDY, "pilot",
  cell, r)`, so they share no stream with the replicate seeds. Streams are hashed labels under
  `SeedSequence`, and the design test checks that all of them are distinct, with the pairing
  reusing `day_cf`'s draws by design. One base seed with named streams stands in for the plan's
  "one integer per cell", which is equivalent here.
- **Driver guards.** `declared_run.declared` accepts only `--output`, `--jobs` and `--fresh`. It
  refuses an `--output` inside the repository or a non-empty one, and it refuses unless the tree
  is clean, `HEAD` equals its upstream and every thread variable is 1. `refuse_undeclared()` runs
  `pilot_refusals()` before any declared run. Only `--replicates` smoke runs bypass it, and the
  harness refuses a smoke run at the declared count.
- **Artifacts.** `publish_run` copies every `ARTIFACT_NAMES` file, all seven `extra_artifacts`,
  `manifest.json` and `run.log` into the study directory. The pilot file and `pilot-diagnosis.md`
  are committed by hand, which is normal for a pilot. The manifest's module list covers the
  runner's transitive `tests/` imports (runner, law, readings and properties).
- **Budget.** The smoke projects 92.6 CPU-h at the design counts and 176 at the largest rungs,
  under the 200 hold. `cont_cf`'s 2.1 GB per worker drives the `--jobs` rule.

## The five reported deviations

1. **X70 pairing: 400 draws on a 9-node panel.** The reason is real. A 30-node fit that did not
   finish in 3,000 s would project 1,000 fits to more than 830 CPU-h. Four hundred pairs are
   enough for the 0.5-SE trigger: the mean paired difference has an SE near 0.03 of the
   continuous engine's SE. The rule rows are not paired, which plan 5.7 does not require. But the
   9-node panel changes the estimand (S5), and the claim that each static row is paired on the
   same estimand is wrong. The plan's rule for a projection above 200 CPU-h is to hold and report,
   so the planner's acceptance should be recorded. Acceptable once S5 is fixed.
2. **X70 interval refusals.** Correct as built. The `CapabilityError` from `.ci` or `.std_error`
   is caught per row, the point estimate pairs, and `x70_interval_refused` counts the refusals.
   The smoke refused four of 18 rows in one of two draws, so the X70 SE ratio and coverage are
   read on a selected subset. Report the refused share and fix the subset mismatch (m1). Since the
   pairing gates nothing, this is acceptable.
3. **Feasibility adjustment.** Plan 5.7 allows a truth-only adjustment of "these values" before
   the declaration, reading only simulated counts and weights. The implementer did exactly that,
   and only the visit base rate (0.10 to 0.07) and the visit treatment intercept (−1.0 to −1.5)
   moved. Every other coefficient equals the plan's table, and the coefficients of $L$ were left
   to the separation step, as the plan orders. The margin of 0.74 is enough. The percentile is a
   fixed law quantity: on two fresh $10^6$ draws I read 19.31 and 18.96 against the committed
   19.26, a spread of about 0.2. The metric chosen (followers to their exit) is the lenient
   reading (m3), but the plan does not fix the population.
4. **One replicate count for `day_cf` and `cont_cf`.** Confirmed: `StudyRecord.replicates` is one
   integer, and `reference_replicates` applies only to a reference. Running both cells at the
   larger cell's rung changes no row's target and only raises power, so the family rule over a
   shared count is coherent. The secondary cells on their own streams inside `day_cf`'s
   replicates are sound, but S2's constraint `mechanism <= primary` follows from this choice and
   is not enforced.
5. **Registration deferred.** Coherent. The study is not registered, so no fast-tier test reads
   it, and the roadmap edit says E1 and E2 land in one change once the artifacts are committed.
   Complete the list (m7).

## The visit-cap question

**Which truth.** `TRUTH_RISKS` holds the full-regime risk $\psi_r = P^{G_r}(T \le \tau, J = j)$,
with the regime at baseline and at every visit (`_regime_events_ct`, `_regime_events_day`).
`result_rows` and every secondary fit compare with `laws.TRUTHS`, so every gate compares with
$\psi_r$. The engine targets $\psi^{(K^*_r)}$. Gating against $\psi_r$ is right, and it is what plan
3.5.3 asks for: "the target of inference stays $\psi_r$". The cap's gap is part of the estimator's
finite-sample bias, which the study exists to measure.

**A capped truth cannot be the gate.** $K^*_r$ is data-dependent, so no single fixed capped truth
exists. Each $\psi^{(K)}$ is a fixed law quantity, though, so a per-replicate diagnostic truth
$\psi^{(K^*_r)}$ is well defined. That is what S1 adds, as a reading and not as a gate.

**How big is the gap.**

- *Distribution of $K^*$.* I reimplemented `visit_cap`'s rule (10 random folds, $m = 5$, visits
  before day 30) on 200 CT-day draws and 100 CT draws at $n = 1{,}000$. The engine stratifies its
  folds, so these are approximate.

  | cell | regime | $K^* = 3$ | $K^* = 4$ | $K^* = 5$ |
  | --- | --- | --- | --- | --- |
  | `day_cf` | never | 4% | 91% | 5% |
  | `day_cf` | always | 7.5% | 90% | 2.5% |
  | `day_cf` | rule | 11% | 89% | |
  | `cont_cf` | never | | 81% | 19% |
  | `cont_cf` | always | 1% | 95% | 4% |

- *Gap $\psi^{(K)} - \psi$.* I simulated on CT-day, $2 \times 2 \times 10^6$ units per $K$ and
  regime, with SE about 0.0003.

  | regime | $K$ | gaps |
  | --- | --- | --- |
  | never | 3 | cause 1 day 30 −0.0034, cause 2 day 30 +0.0010 |
  | never | 4 | cause 1 day 30 −0.0016, cause 2 day 30 +0.0008, cause 1 day 20 −0.0005 |
  | never | 5 | cause 1 day 30 −0.0005 |
  | always | 4 | cause 1 day 30 +0.0004, cause 2 day 30 −0.0005 |
  | rule | 4 | below 0.0004 everywhere |

  At day 10, every gap is below 0.0003.
- *RD rows.* At $K^* = 4$ in both regimes, the RD always − never is off by +0.0019 for cause 1
  and −0.0013 for cause 2, at day 30.
- *Against the bias gate.* The true-weight IPW SD at $n = 1{,}000$ is 0.0457 for never, cause 1,
  day 30, and 0.052 for its RD. That SD bounds the TMLE's SD from above. So at the modal $K^* = 4$
  the gap is at least 0.035 SD and, at a TMLE SD of about 0.6 of the IPW SD, about 0.06 SD. At
  $K^* = 3$ it is about 0.07 to 0.13 SD. The mixture is about 0.04 to 0.065 SD on never's cause-1
  day-30 risk and on the cause-1 day-30 RD, in `day_cf`, `cont_cf` and `mechanism_correct`. It is
  near zero elsewhere.
- *Is that material.* The bias clause passes with 0.9995 at a true bias of 0.08 SD, 0.990 at 0.10
  and 0.91 at 0.12. The cap alone does not sink a row. But it uses most of the comfortable bias
  budget on those rows, and any targeting bias of the same sign stacks on it. Its effect on
  coverage is negligible, under 0.002. The pilot's family rule reads the pilot's bias against
  $\psi_r$, so sizing already accounts for it.
- *The share.* At 0.093, the bound $P^{G_r}(N^v(\tau) > K^*)$ is about 60 times the realised gap,
  because past the cap treatment drifts only partly from the regime and has little time to act.
  The share is a valid bound but a poor estimate of the bias (m9).

**Conclusion.** The design compares with the right truth, and the gap at this law and $n$ is small
but not negligible on four row types. It is not blocking. Without S1 and S3, though, a red bias on
never's day-30 rows could not be attributed, and the red-cell route would send it to "the visit
or covariate term" with no instrument to separate the cap from targeting.

## Re-check (commit `24938425`)

### Verdict: READY FOR PILOT

B1 and S1 to S7 are resolved, and no blocker remains. One should-fix item (R1) and three minor
items (R2 to R4) can wait until the declared run, because none of them changes a pilot draw or a
pilot reading.

What I ran: the design tests (25 passed, 61 s); `pilot_refusals()` on the committed pilot file,
which returns only the four refusals for the missing draws; a check that the committed capped and
panel rows equal `CAPPED_RISKS` and `PANEL_RISKS` (48 and 2 tables, each on $10^7$ units); and a
simulation of the nested 400/800-draw extension.

### Status of each finding

| finding | status | evidence |
| --- | --- | --- |
| B1 | resolved | `pilot.shrunken_power(R)` reads a true ratio of 1 (0.99996 at 2,400), and the point-ratio value is now `shrunken_power_at_pilot`, a report. `readings.calibration` reads the control against the row's own interval when that interval lies above 1. A synthetic test at ratio 1.08 voids nothing. The red-cell text in `regenerate.py` says the same. |
| S1 | resolved | `CAPPED_RISKS` covers caps 1 to 8, both laws and all three regimes, on the `truth_capped` stream. Each row carries `cap`, `reference_cap` and `capped_truth`. `visit-cap.csv` reports bias against both truths, and the gates stay on $\psi_r$. The red-cell route and the evidence page name the cap. A nonzero witness checks $K = 2$ and $K = 12$. The committed gap at $K = 4$ (never, cause 1, day 30, CT-day) is −0.0013, which agrees with my −0.0016 ± 0.0003. |
| S2 | resolved | `counts()` filters to `mechanism <= primary`, and a monkeypatched test checks every pair of rungs. |
| S3 | resolved | Pilot rows now carry `bounded_share`, `variance_rel_sd`, `followers_at_last`, `past_cap_share`, `cap`, `reference_cap` and `capped_truth`. See the next subsection. |
| S4 | resolved | `calibration_departure` (99% SE-ratio interval excludes 1, or the coverage interval excludes 0.95) is the only route to a diagnosis. Other rows are recorded as chance readings. |
| S5 | resolved | `PANEL_RISKS` resets the regime at the node starts. My independent simulation agrees: never, cause 1, day 30 is off by −0.0051 against their −0.0054, and the cause-1 day-30 RD by +0.0082 against +0.0085. X70 is read against the panel truth, `diagnose` reads the departure from the expected difference, the "same estimand" claim is gone, and the row lead's acceptance is recorded. |
| S6 | resolved | Secondary and pilot fits re-raise unless `recordable(error)`, and store the class in `<cell>_error` or `refusal`. |
| S7 | resolved | `floors.csv` holds per-row readings. `floor_values` reads the rel-SD rung from the precedent's `rel_sd_floor`, the share window, the fewest followers and the largest share past the cap (with the 99th percentile reported), over the passing static rows. |
| m1 to m5, m7, m8 | resolved | The pairing reads its SE ratio over matched subsets and reports the refused share. The reported cells get their plug-in bias. `weight_p99_day30` is reported (26.4 for never, 23.6 for the rule). The IPW witness mutates both factors for never and always. A wiring witness checks the omitted columns. The registration list is complete. |
| m6 | declined; my judgement is below | |

### Is the B1 rule sound?

Yes, and it removes the run-voiding path the first review found. Two points about it should be
understood, and the second needs a small fix.

- **It is close to a tautology on a conservative row.** The shrunk SEs are the row's own SEs times
  0.85, so the control's ratio is exactly 0.85 times the row's. Only the bootstrap seed of the
  interval differs. Its interval lies below the row's whenever the row's 99% interval has
  high/low under 1/0.85 = 1.176. At $R \ge 2{,}400$ that ratio is about 1.08, so on a conservative
  row the control fails only if the interval is very wide. What it still checks is resolution:
  whether $R$ separates a 15% shortfall from the row. That was already all the band reading checked,
  since it too rescales the same draws, so the rule is acceptable. The record should not describe
  it as more than that.
- **R1 (S, before the declared run): a narrow void window at the switch point.** The relative
  reading starts only when the row's lower bound exceeds 1. Just below that switch point, the band
  reading applies. There the control's upper bound is about $0.85(1+h)/(1-h)$, where $h$ is the
  interval's relative half-width. That bound exceeds 0.93, and so voids the run, when $h > 0.045$.
  Under normal estimates $h \approx 0.037$ at 2,400, so the window is closed. But $h$ grows with
  the kurtosis $\kappa$ of the estimates, as $2.576\sqrt{(\kappa - 1)/(4R)}$. The window opens for
  $\kappa > 3.9$, which is plausible for a weighted day-20 RD, at a true ratio of about 1.04.
  Fix: let the control pass when its interval lies below the band or wholly below the row's
  interval, the union of the two readings, whatever the row reads. `calibration()` changes by one
  line, and the 1.08 test still holds.

### Do the pilot rows carry what the readings need?

Yes. I traced every pilot reading to its columns:

| reading | columns it uses |
| --- | --- |
| `coverage_table` and `family_pass` | `estimate`, `truth`, `std_error`, `covered`, `initial_estimate` |
| `calibration_checks` and `calibration_departure` | the same, plus `replicate` for the extension |
| `control_power` | `initial_estimate` of `mechanism_correct` |
| `failure_refusals` | `refusal` |
| `seconds` and `budget` | `seconds` |
| `peak_mb` | `peak_mb` |
| the diagnosis note's visit-cap section | `cap`, `reference_cap`, `capped_truth`, `past_cap_share`, `followers_at_last` |

`converged`, `bounded_share` and `variance_rel_sd` are also recorded. Some columns are absent from
pilot rows: `event_share`, `jump_bound_share`, the step counts and the grid size. Only the
declared run's `floors.csv` and `targeting-readings.csv` read those, and no pilot reading does.
Nothing I can foresee would force the 15.6 CPU-h pilot to be rerun.

### S4: whose probability is right

The implementer's 0.44 is right, and my 0.57 was wrong. My figure was the marginal probability that
an 800-draw ratio falls outside [0.985, 1.013]. A row reaches the 800-draw stage only after failing
at 400, and the 800 draws contain the first 400.

A nested simulation (40,000 pairs, true ratio 1) gives:
- P(fail at 400) = 0.676;
- P(fail at 800 | failed at 400) = 0.632;
- P(both) = 0.427 per row, or 0.68 for at least one of the pair, not my 0.82.

The difference no longer matters. Under the new rule a calibrated row needs a diagnosis only on a
confirmed departure, which happens with probability at most about 0.02 per row (two 1% tests).

### m6: the decline is not well founded, but it is not blocking

The B1 argument does not carry over. In B1 the null value (ratio 1) sat on the threshold (1.011).
Here the plan's separation puts the plug-in's standardized bias well above the power threshold.

At $R = 1{,}600$ the control's lower bound clears 0.2 only if the estimated bias exceeds about
0.264. That gives power 0.80 at a true bias of 0.285 and 0.999 at 0.341. A 400-draw pilot reads the
bias with an SE of about 0.05.

- **Chance refusal at 0.999:** a true bias of 0.5, which the separation implies (0.58 IPW SDs, and
  likely more in the plug-in's own SD), reads below 0.341 with probability 0.0007. A refusal by
  chance is likely only when the true bias is within about 0.1 of 0.34.
- **The cost of 0.80:** the floor accepts a control with a true power of 0.8, which then voids the
  93 CPU-h run with probability 0.2.

Recommendation (R2, m): set `CONTROL_POWER` to 0.99, or to 0.999 evaluated at the pilot bias minus
one SE. Either version still refuses almost nothing by chance at the expected bias. Not blocking:
the separation (0.58) predicts a power near 1.

### Minor

- **R3.** `readings.floors()` recomputes the primary verdicts with
  `independent_performance_tests` instead of reading `performance-tests.csv`. Add a check in the
  driver, or in a test on the synthetic run, that the two sets of verdicts agree, so the floors can
  never rest on a verdict that differs from the gate's.
- **R4.** The design test now takes 61 s, up from 11.6 s, mostly from three one-million-unit draws
  in the capped and panel witnesses. Check it against the fast-tier budget in
  `docs/development/testing-strategy.md`. Draws of about 300,000 units would keep each witness's
  margin: the $K = 2$ gap is about 0.009 against an SE of about 0.0012. Also, the module docstring
  says the gap is "at most 0.0016" at $K = 4$, but the committed table gives 0.0013.

## Sharding and declaration review (commits `fe1fa15a` and `81b92117`)

### Verdict: not yet READY FOR DECLARED RUN. One blocker (D1), a declaration change.

The sharding (`fe1fa15a`) is sound. The declaration (`81b92117`) has one blocker. Its anchored
check reports a family pass of 0.997, but the real risk of a red row is concentrated in four rows
whose own pass probabilities lie between 0.74 and 0.95. The declaration neither states that risk
nor fixes how those foreseen reds end. The fix is text in `regenerate.py` and
`pilot-diagnosis.md`, plus one test, and needs no new pilot draw. Once D1 is fixed and the
`cont_cf` extension is committed, the study is ready for the declared run.

Shards must start only after both of those commits are pushed. The run key includes `HEAD`, so a
shard started earlier cannot be merged.

What I ran:
- the design, shard and provenance tests (207 passed);
- `pilot_refusals()` on the head, which returns only the `cont_cf` extension request (plug-in pass
  0.603 at 3,200);
- the pass probabilities of every gated row at the declared counts, from the committed second
  pilot (`cae91ae0`).

### Sharding (`fe1fa15a`)

**Does a merged record equal a single run?** Yes, apart from wall-clock columns.
- A replicate's seed depends on its key alone, and a shard runs the same `_replicate` on the same
  key.
- `replication.checkpoint_file` computes the path that `fit_primary` uses: the digest of
  implementation, label, cell and replicate, under `<root>/<implementation>/<label>`.
- A recorded failure is checkpointed too, as an outcome with its record, so "complete" is
  well defined even when a fit fails.
- The merge copies the checkpoints into the scratch the shared driver keys by `run_key`. The key
  holds the declaration hash, the git state, `n`, `replicates` and the package versions, but not
  `--output`, so the shard keys and the merge key agree. The merge then runs the ordinary declared
  run with `--keep-cache` and without `--fresh`. That run reuses every checkpoint and fits nothing:
  the test asserts "reusing 24 checkpointed replicates".
- Rows come out in the unsharded order, because the merged run calls `draw_and_fit` with
  `shard=None`.
- The test compares every published file byte for byte, `manifest.json` included once
  `generated_with.shards` is removed. A recorded failure is in the comparison (`failures.csv`).
- The `seconds` columns carry the shards' own wall times, as the docstring says.
- One limit (minor, SH1): "byte-identical" holds for shards run on the same stack and the same
  machine type. The run key records package versions, not the CPU or BLAS kernel. Three cloud
  machines of different CPU generations could differ at rounding level, which can occasionally
  change a targeting step count. The record would still be valid, but the claim should say "on
  the same machine type". Record the CPU model and `numpy.show_config()`'s BLAS in `shard.json`,
  and warn in the merge on a mismatch.

**Can the guards be bypassed?** No path I found reaches the study directory without them.
- A declared shard runs `_arguments` (`--output`, `--jobs`, `--fresh` only; replicates and `n`
  forced to the declaration), `outside()`, `_guard()` (clean tree, `HEAD` equal to its upstream,
  `cleverly` imported from this tree, thread variables at 1) and `refuse_undeclared()`, the
  pilot's refusals.
- A declared merge runs the same checks, then `merge_refusals`, then `declared_run.declared()`,
  which checks the guards again and refuses an `--output` that is not empty.
- `merge_refusals` refuses:
  - mixed commits, or a commit other than the merge's;
  - another resume key, which covers a dirty tree, another declaration or other versions;
  - a mixed `k`, an overlap or a gap;
  - an incomplete shard, a missing checkpoint, or a key count short of the run's;
  - a smoke shard in a declared merge, or the reverse.
- A smoke shard or a smoke merge (`--replicates`) skips the declared guards, but it writes only
  to a scratch `--output` outside the repository. The shared driver also refuses a smoke run at
  the declared count.
- A hand-edited `shard.json` cannot fake completeness: the merge checks each checkpoint file
  itself. Hand-copied checkpoint contents are not verified, which is the same trust level as any
  declared scratch.

**Is any other study affected?** No.
- `replication.checkpoint_file` is a new pure function.
- `manifest.merged_shards` sets a module global only inside its context, and `write_manifest`
  adds `generated_with.shards` only then.
- `refuse_undeclared(argv)` changed its signature only in this study's driver. The other
  studies' drivers and design tests call their own zero-argument versions.
- `test_study_provenance` passes. The driver is not a runner module, so its new imports do not
  enter the manifest's module list.

**Minor (sharding).**
- **SH2.** `fit_primary` builds the same ident inline. Make it call `checkpoint_file` so the
  formula has one source. Today a divergence would fail loudly, as a "misses the checkpoint"
  refusal, but it would cost a merge.
- **SH3.** The code refuses a smoke shard in a declared merge, but no test covers it. Call
  `merge_refusals(..., declared=True)` on smoke shard outputs in a test.
- **SH4.** Each shard's `run.log`, `failures.csv` and `shard.json` are audit material, and the
  record keeps only `generated_with.shards`. State in the driver docstring, and in the runner
  brief, that shard outputs are kept until the PR merges, as declared scratch is.
- **SH5.** The run key's `versions` require the three machines and the merge machine to share
  one package set. Say so in the runner brief.

### Declaration (`81b92117`)

**Counts and the 0.925 remedy.** Fixing the counts at 3,200 and 2,400 by Eric's choice, with all
60 rows gated and the plan's move of rows below 0.925 coverage to reported not applied, is
declared plainly in the module, the driver and the diagnosis. That is an owner's deviation from
plan 5.7, recorded as one. 2,400 ≤ 3,200 satisfies S2. The budget is 159.5 CPU-h, under the hold;
`cont_cf` now costs 143 s per fit, and four workers at 2.2 GB fit a 15 GB machine.

**Is the anchored reading defensible?** For coverage and the SE ratio, yes. For bias, no, as
built. Two problems:

1. **It averages signed biases.** `pooled_table` takes the mean of the signed standardized biases
   per group, so opposite biases cancel. `mechanism_correct` is the live case. Its rows include
   never, cause 1, day 30 at −0.112 and the cause-1 day-30 RD at +0.134, yet the group's pooled
   bias is +0.022. These are exactly the visit-cap rows of S1. Against the capped truth they read
   −0.076 and +0.094, so about 0.04 SD of each is the cap gap, as S1 predicted.
2. **Bias is not exchangeable across rows.** Coverage and the SE ratio plausibly share a group
   value up to pilot noise. Bias is a property of each estimand. In `day_cf` rule, the three
   cause-1 risks read +0.132, +0.132 and +0.124, while the cause-2 risks read +0.087, +0.079 and
   +0.081. The first diagnosis measured the cause-1 deficit on separate fits, so it is not pilot
   noise. A naive test that treats rows as independent finds the spread consistent with noise
   (SE 0.05). But rows of one cell share their fits, so their errors are positively correlated,
   and that test understates real heterogeneity.

The text also cites the `continuous-survival-bootstrap` pilot as its precedent ("as the ...
pilot did"). That pilot anchored each row's SE ratio to the 6,000-fit `v4_in_sample` study, row by
row. It pooled nothing across rows and read no bias. The citation is not accurate.

**Each row's own pass at the declared counts.** Read at the row's own pilot bias with its
group's pooled coverage and SE ratio:

| row | pilot standardized bias | bias against the capped truth | own pass |
| --- | ---: | ---: | ---: |
| `day_cf` rule, cause 1, day 10 | +0.132 | +0.132 | 0.899 |
| `day_cf` rule, cause 1, day 20 | +0.132 | +0.130 | 0.899 |
| `day_cf` rule, cause 1, day 30 | +0.124 | +0.119 | 0.955 |
| `mechanism_correct` RD always − never, cause 1, day 30 (2,400 fits) | +0.134 | +0.094 | 0.744 |
| `mechanism_correct` never, cause 1, day 30 (2,400 fits) | −0.112 | −0.076 | 0.959 |
| every other gated row | | | above 0.99 |

The bias clause alone gives 0.917 at 0.13 SD and 0.877 at 0.134 SD at 3,200. At 2,400 those
values are 0.80 and 0.745.

The family at different readings:

| reading | `day_cf` rule group | `mechanism_correct` group | all 60 rows |
| --- | ---: | ---: | ---: |
| declared (signed pooled bias) | | | 0.997 |
| pooled mean absolute bias | | | 0.997 |
| own bias, pooled coverage and SE ratio | 0.77 | 0.71 | 0.54 |
| own coverage, SE ratio and bias (row-level) | | | about 0.03 |

The three rule cause-1 rows share fits and so are strongly correlated. Their joint pass is
probably about 0.85 to 0.88, not the product 0.77.

My central reading: the declared run has about a 15% chance of a red rule cause-1 row from the
known finite-sample bias. It has a 5% to 25% chance of a red `mechanism_correct` cause-1 day-30 row
against $\psi_r$, part of it the visit cap, where 25% is the point reading and less applies if
some of the 0.134 is pilot noise. In all, it has roughly a 20% to 40% chance of at least one red
gated row.

**Is that acceptable?** It is acceptable as a scientific choice: Eric chose to gate the rule rows,
and a measured red is information. It is not acceptable to declare it as a 0.997 pass with no
stated end state for these foreseen reds. Under `publication_policy == "gated"`, any red primary
row fails the run. The declared readings allow an owner row only for a finite-sample calibration
red. For other reds they say "defect suspect", and the visit-cap bullet calls a cap red "governed
by the share condition" without saying how the record then lands. A foreseen red on a 160 CPU-h
run would thus be resolved after the verdict is seen.

**D1 (blocking; text and one test).** Fix before the shards start.

- **(a) Read bias per row.** Keep the anchored pooling for coverage and the SE ratio, but read
  each row's bias clause at its own pilot bias, or at least at the group's mean absolute bias.
  Report the readings above in `pilot-diagnosis.md`: the declared value, own bias with pooled
  coverage and SE ratio, and row-level. Name the four exposed rows with their own pass. Eric's
  choice stands, so the refusal threshold can stay where it is. But the 0.997 must not be the
  only number the declaration shows. Correct the bootstrap-precedent sentence in the driver, the
  pilot module and the diagnosis.
- **(b) Declare the end state of the two foreseen red modes** in `regenerate.py` and
  `pilot-diagnosis.md`:
  1. A `day_cf` rule row red on bias or coverage alone, with its SE-ratio interval inside
     (0.8, 1.2) and its bias near the pilot's (for example, the bias interval inside (0, 0.3) SD).
     This reads as the rule regime's known finite-sample deficit at n = 1,000, which the first
     diagnosis measured. Rules stay experimental, static labels follow their own rows, and the row
     goes to the Red-cell owners table with that reason. Say whether the record then counts as
     passing for E2's merge.
  2. A red never or never-referenced day-30 row (in `day_cf`, `cont_cf` or `mechanism_correct`)
     that passes against the capped truth in `visit-cap.csv`. This is a cap red. It goes to an
     owner row whose reason names the share condition of 3.5.9, and no engine diagnosis starts.

  Any other red stays a defect suspect.
- **(c) Add a test** that a group with rows at +0.15 and −0.15 SD fails the check under the new
  bias reading. That case passes under the signed mean. The current `_coverage` stand-in spreads
  rows symmetrically, so it never tests cancellation.

**The tests.**
- The design test pins (3,200, 2,400) and checks the pooled arithmetic, the
  `mechanism_correct` count's separate factor, a failing pooled bias of 0.15, and S2 on the
  report.
- `test_the_regeneration_refuses_a_failing_anchored_family` monkeypatches the pass to 0.9 and
  checks the refusal.
- `test_the_regeneration_refuses_until_the_pilot_agrees` now expects exactly the extension
  request. It will expect an empty list once the extension lands, unless the extended
  `cont_cf` row confirms a departure.

These tests are correct for what they test. Their gap is (c).

## D1 re-check (commits `9b7cc2da` and `2c1f5b37`)

### Verdict: READY FOR DECLARED RUN (pending the extension), once one declaration paragraph (R1) lands in the same push as the extension

D1 is resolved. The route is narrow and the code enforces it. The per-row reading and the
55-row remainder check are correct, and the failure modes are honestly declared. SH1 to SH3 and
the precedent sentence are fixed. One gap remains, and it is text only: the declaration says a
routed row "gets an owner row" and "the record registers", but it does not name how the
repository's red-cell ledger will accept a red verdict from a `gated` study (R1). The shards wait
on the extension in any case, because the run key holds HEAD, so R1 costs no time if it goes into
that push. I ran 310 tests (design, shards, provenance, `test_red_cell_ledger.py`,
`test_canonical_regenerate.py`) and all pass. `pilot_refusals()` still returns only the cont_cf
800-draw extension request.

### 1. The route cannot carry a broader red, and no other study is affected

- `readings.routed` (readings.py) routes a row only when all of these hold: the row is in
  `study.EXPOSED_ROWS`, `bias_equivalent` is false, `coverage_valid` and `se_calibrated` are
  true, and, for `mechanism_correct`, the failure bound holds. `routed_performance` applies it
  row by row to the driver's failures. `gates()` removes only the `mechanism_correct` estimands
  that `exposed-rows.csv` marks `routed`. The plug-in, calibration and shrunk-SE gates are
  unchanged.
- `drop_routed` (`tests/canonical/regenerate.py:2267`) adds a second check that does not trust
  the study. Every returned row must be one of the failures and red on the bias clause alone, or
  the run stops with a `RuntimeError`. It can only remove rows. The test
  `test_the_driver_drops_only_a_routed_bias_red` has a witness for this: a hook that returns all
  failures stops the run.
  - Which rows may be routed is checked on the study side only. The shared hook would accept a
    bias-only red outside `EXPOSED_ROWS` if a study returned one. That is acceptable, because
    `readings.routed` checks list membership and its test covers a non-exposed row (`other`).
- `independent_performance_tests` seeds each cell by `(scenario, estimand)`, so `exposed()`
  recomputes the same verdict the driver reached. The test asserts this. `record.reference` is
  None, so no comparator row can share a key with an exposed row.
- No other study is affected. The hook runs only under `hasattr(study, "routed_performance")`,
  and no other study module defines it (grep).
- The failure-accounting gate is untouched, so a lost fit in an exposed cell is still read
  strictly, as declared.

### 2. The per-row reading and the remainder check are correct

I recomputed them from the committed second pilot:

| row | own bias (SD) | own pass |
| --- | ---: | ---: |
| mechanism RD always − never, c1@30 (2,400 fits) | +0.134 | 0.744 |
| rule c1 d10 | +0.132 | 0.899 |
| rule c1 d20 | +0.132 | 0.899 |
| rule c1 d30 | +0.124 | 0.955 |
| mechanism never c1@30 | −0.112 | 0.959 |
| next row: day_cf never c2@10 | +0.108 | 0.996 |

- The rows split cleanly: no row lies between 0.959 and 0.996. Any threshold in that range names
  the same five rows, so the choice of 0.96 does not decide which rows are exposed. The never row
  sits only 0.0013 below the threshold. The cont_cf extension cannot move it, because it touches
  neither the `mechanism_correct` readings nor that group's pooled coverage and SE ratio.
- `pilot.exposed_rows` equals `study.EXPOSED_ROWS`. The remainder is 0.98816, and a manual
  product gives the same figure. The declared 0.988 is right.
- The remainder leaves the exposed rows out entirely, yet they can still fail the record on
  coverage or the SE ratio. That chance is small: their pooled coverage and SE-ratio passes
  multiply to 0.9992. The probability that the record registers is therefore 0.9874, not 0.988.
  The page could say this, but it is not required.
- These are plug-in figures from 400-draw point readings. Each row's bias carries a pilot SE
  near 0.05 SD, so the 0.988 is optimistic for rows such as rule − never c1@30 (+0.107 SD). The
  page states the 0.544 all-row figure and the 0.997 pooled figure beside it, which is the honest
  framing.

### 3. The failure modes are honestly declared, with one sharpening (R2)

- The rule rows' mode says what the evidence supports. The bias is present in the initial
  estimate and targeting does not remove it. The diagnosis excluded the visit cap, the residual
  score and the treatment misfit. CT-day's tie and day-grid approximations are named as
  "suspected, not shown".
- The never row's mode is accurate: −0.112 SD against the full risk and −0.076 against the
  capped truth, so about 0.04 SD is the cap's gap. The rest is about 1.5 pilot SEs from zero.
- The RD row's figures are accurate (+0.134 against the full difference, +0.094 against the
  capped one), and so is "within about 2 pilot SEs" (0.094 / 0.05 = 1.9). Calling the remainder
  "no identified cause" undersells what the pilot shows, though. The arms read always c1@30
  +0.068 SD and never c1@30 −0.112 (−0.076 capped). Their difference is
  (0.068 + 0.076) / √2 ≈ 0.10 SD, which matches the +0.094. The RD's leftover bias is the sum of
  the two arms' own small residuals, not a separate unexplained effect.
- **R2 (minor, text).** Say that the RD's capped +0.09 SD is the always arm's +0.07 plus the never
  arm's −0.08 (capped) residual, each within about 1.5 pilot SEs. Say also that the never route
  and the RD route are therefore correlated: one cause can turn both red. This sharpens the
  declaration and changes no figure.

### 4. SH1 to SH3 and the precedent sentence are done

- **SH1:** `shard.json` records the machine (`machine()`: CPU model from `/proc/cpuinfo`, BLAS
  from threadpoolctl), the manifest carries it per shard, and the merge warns on a mismatch
  rather than refusing. A test covers both the warning and the manifest field. Warning instead of
  refusing is right, because the record stays valid.
- **SH2:** `fit_replicates` and `checkpoint_file` now share `_ident`.
- **SH3:** `test_the_merge_refuses_smoke_shards_for_a_declared_run` checks that both smoke shards
  are refused for a declared merge and accepted for a smoke merge.
- **Precedent:** `regenerate.py`, the pilot module and `pilot-diagnosis.md` now say no earlier
  study pooled across rows, and that the `continuous-survival-bootstrap` pilot anchored SE ratios
  row by row and read no bias. Line 234 of `pilot-diagnosis.md` cites that study for a different
  point, a chance reading, and is fine.
- **D1(c):** `test_opposite_biases_in_a_group_fail_the_per_row_reading` is the cancellation
  test I asked for.

### R1: name the ledger mechanism the route ends in (required text, before shards start)

The route's end state ("the record registers … the row goes to an owner row in the roadmap's
Red-cell owners table") does not match what the repository accepts after a run:

- **A routed `day_cf` rule row** stays red in `performance.csv`. `red_cells.red_rows` reads it,
  and `test_red_cell_ledger.py` refuses a red truth row in a `gated` study unless the row is in
  `ACCEPTED_BY_EXCEPTION` (`red_cells.py:178`). An OWNERS entry alone fails "publish a red verdict
  but are not `reporting`".
  - The mechanism exists for exactly this case. An exception that also has an owner keeps the
    row in the ledger under that owner and lifts only the `reporting` requirement. It needs a
    written owner decision (Eric's 2026-11-25 choice), an `EXCEPTION_DECISIONS` entry, and the
    `replicates_sha256` filled in after the run.
- **A routed `mechanism_correct` row** lives only in the study's `scientific_failures` hook. The
  ledger does not read that hook (`EXCLUDED_HOOKS`). An OWNERS entry for it would fail "has an
  owner but is not red". Its owner row has to be a roadmap entry outside the ledger's map, with
  `exposed-rows.csv` as the record.
- **At registration** the slug must also join `EXCLUDED_HOOKS`, and the evidence page's ledger
  section must name it. Then `test_a_gated_study_hook_reports_nothing` holds, because `gates()`
  removes the routed estimands.

Fix: add one paragraph to the red-cell readings in `regenerate.py`, and its counterpart on the
evidence page. A routed rule row registers through an `ACCEPTED_BY_EXCEPTION` entry with an
owner, granted by the 2026-11-25 decision, whose hash is filled after the run. A routed
`mechanism_correct` row gets a roadmap owner entry that cites `exposed-rows.csv`. This only names
the existing mechanism the declared end state needs, so no code changes. Without it, a routed
outcome would meet a fast-suite refusal the declaration did not foresee, and the route would be
settled after the verdict was seen.

### After the extension lands

Re-read `pilot.exposed_rows` and `remainder_family_pass`. No cont_cf row's own pass is within
0.03 of 0.96, so the exposed list should not change. The cont_cf pooled coverage and SE ratio
will move, and the remainder should stay well above 0.95. Push the extension and R1 together,
then start the shards from that HEAD.
