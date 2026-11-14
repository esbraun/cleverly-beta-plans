# Design review 2: `projection-compositions` and `learned-rule-ep-declared` (P1, rev 2.2)

Reviewed at cleverly-tmle `01efafc` (main checkout, clean, `HEAD` = 01efafc; commits 2dd2249,
05698fa, 01efafc), against the resolution table in `rows/P1/design-review.md` and plan rev 2.2.
Read-only on both repos. Timings are single-thread on this 4-vCPU container, with at most two
processes at once. Scripts and logs are in `r2/` beside this file.

## Verdict: queue (after the pilots, as planned)

Every blocker of review 1 is fixed in code, and both smokes ran end to end through the shared
driver's property step. The fixes leave no gate vacuous, none can pass for the wrong reason, and
no finding forces a rerun. What remains: 0 blockers, 2 should-fix (both cheap, one declaration
number each), 4 nits. The N2 rejection is sound. The every-25th harness verification cannot let a
fold-rule mismatch pass unseen (section "Harness verification").

The pilots still come first. Each design test fails if a pilot's computed R exceeds the budget,
which forces the declaration commit to raise R.

## Resolutions verified

| finding | verified in code and by run |
| --- | --- |
| B1 | Cells are `<group>_<term>__shrunken_se_control` and `__independent_splits_control`, and the 11 positive arms pass as `positive_suffix` (`projection_compositions_properties.py:96`, `:375`). `boot_stacked` takes the diagnostic role, which `calibration_verdicts` now passes with no margin read (`property_verdicts.py:1270-1272`). That is the convention of the two other diagnostic readers (`:903`, `:2014`). The one committed study with diagnostic calibration rows (`hazard_mtp`) passes only its gated subset to this function, so it is unaffected. **Smoke** (`regenerate --property-smoke 3`, smoke streams): all 59 summary rows written, with the injected failure recorded and accounted (`property-failures.csv`, `property-failure-accounting.csv`, witnesses). |
| B2 | `learned_rule_ep_declared_properties.py` holds `summarize_properties` (`positive_suffix=("S","L")`), `PROPERTY_RULES`, `PROPERTY_WITNESS` and `FAILURE_BOUND`. `regenerate.py` carries the readings. **Smoke**: see "Smoke results" below. |
| B3 | `paired_fit` on the same folds, with a mismatch raising a non-recordable `RuntimeError`. `limit_*` columns are on every `S` row and `limit_se_ratio` is in the summary. `oracle_se`, `rule_rows_checked`, `solver_warnings`, `regret` and `harness_verified` are on every row, and `oracle_se_ratio` is in the summary. A timed `S` row carried a paired fit with `limit_std_error` 0.00532 against the cell's SE of 0.00531. |
| B4 | The recorder takes each fold rule from `fit_fold_rule` (`learned_rule_ep_declared.py:229-252`). Every replicate checks each recorded rule against the fit's rule on every validation row (`integrate`). Replicates with `r % 25 == 0`, and every pilot replicate, refit and compare on rows and grid (`verify`). Unit weights are dropped in `ep.final_stage`. **Re-timed at n = 16,000:** `L` 27.4 s (`nonexc`, unverified), 57.4 s (verified), `misspec__L` 30.1 s, `optimal__L` 26.5 s; `S` 2.1 s (with its pair), 3.5 s verified. Review 1 measured `L` at 104 s. |
| S1 | `rep3_sl_2k` and its ensemble are gone: 11 arms, 42 rows (`CALIBRATION_ARMS` recomputed). |
| S2 | Streams are `property_sample`/`fold_partition`, `pilot_sample`/`pilot_fold_partition` and `smoke_*`, with fold seeds per group and cell (`stream_seed(STUDY, <fold label>, group, r)`). `primary_rows` takes `stream_seed(.., "fold_partition", "primary", ..)`. Each study has a pilot driver on the pilot stream through the declared row path. **Disjointness:** see "Seed streams". |
| S3 | `BUDGETED_R = {"S": 4,800, "L": 7,200}`. |
| S4 | `optimal__L` has the diagnostic role, 2,400 replicates, and publishes `regret_mean` and an SE-ratio interval, with no verdict. |
| S5 | `se_ratio_without_displacement_ci_lower`/`_upper` are bootstrapped as `se_ratio` is. On 300 synthetic draws they gave 0.958 to 1.231. The upper end is NaN at 3 replicates in the smoke, as `se_ratio_ci_upper` is, and is finite at the declared R. |
| S6 | `PRIMARY_REPLICATES = 2,000`. |
| S7 | `COST_GATE`, `SMOKE_TIMINGS`, `RUN_FILES` and `CONDITIONAL_RUN_FILES` are in code. The design tests read the committed smoke timings against the declared seconds (`SECONDS` in the EP study, `Group.seconds` in the projection study). The smoke file lists match what the smoke wrote. |
| N1, N4 | Measured seconds are in `Group.seconds` and `SECONDS`, and the three inference modules are in `modules`. |

## Smoke results

**`projection-compositions`** (3 draws per group, smoke stream): it wrote `properties.csv`, the
property rows, the three failure files and `primary-smoke.csv`. Seconds per fit agree with the
declared ones within 10% (`insample_2k` 7.6, `insample_crr_2k` 12.0, `boot_stacked_2k` 35.4,
`mtreat_*` 0.42 to 0.80, `strata_*` 0.69 and 0.77, `rep3_*` 0.70 to 2.08), well inside the 1.5x
gate.

**`learned-rule-ep-declared`** (3 draws per cell, smoke stream): ran end to end. It wrote all 8 summary rows, with the reading columns `regret_mean`, `limit_se_ratio` and `oracle_se_ratio`, and the injected failure was recorded and accounted (three failure files). `optimal__L` came out diagnostic. Seconds per fit, each an average over the cell's fits including one verified fit: `S` 2.1 to 2.9, `L` 32.6 to 35.1, control 0.81. All are inside the 1.5x gate.

## Seed streams

I enumerated every seed a declared run, pilot and primary phase draws (`r2/seeds_check.py`). That
is 178,400 seeds for the projection study and 93,400 for the EP study. No pilot sample or fold
seed equals a declared seed of the same group or cell, so the streams are disjoint as declared.
`stream_seed` returns 32-bit seeds, so a few chance collisions across *different* cells are
expected (about 3.7 and 1.0). I found 1 and 2:
- `strata_4k` r418 = `rep3_obs_4k` r1234;
- `nonexc__S` r830 = the primary `S_misspec_2k` r592;
- a fold seed of `misspec__L` r4689 = one of pilot `nonexc__S` r1287.

Each pair shares its uniform draws (for the first pair, W and A; Y differs) across two cells
that are read independently. One replicate in 6,000 is immaterial (nit N1).

## Pass probabilities and family-wise false red

`repeated_sizing.calibration_pass` and the shared bias, type-I and power functions, at the
declared R:

| cells | rows | R | pass per row at ratio 1 / 0.98 / 1.02 / 0.97 |
| --- | --- | --- | --- |
| projection calibration arms (11) | 42 | 6,000 | 1.000 / 0.9987 / 0.9974 / 0.974 |
| `mtreat_dr_4k` bias (-0.027 / -0.002 own SD) | 2 | 1,000 | 1.000 |
| five bias controls (0.90, -4.18, 4.43, -2.15 own SD) | 4 | 1,000 to 6,000 | 1.000 |
| six SE controls (0.70 and 0.577 times) | 6 | 6,000 | 1.000 |
| type I (size 0.05) / power (0.907 worst case) | 2 | 2,400 / 1,000 | 1.000 / 1.000 |
| EP `__S` | 3 | 4,800 | 1.000 / 0.998 at 0.985 / 0.928 at 0.97 / 0.685 at 0.96 |
| EP `__L` | 2 | 7,200 | 1.000 / 1.000 at 0.985 / 0.991 at 0.97 / 0.880 at 0.96 |
| EP primaries (coverage floor 0.90) | 4 | 2,000 | 0.986 each at coverage 0.930; all four 0.944 (0.669 at 0.925, 0.996 at 0.935) |
| EP shrunken control | 1 | 4,800 | 1.000 |

**Family-wise probability of at least one false red** under a correct estimator:
- **projection-compositions:** 2e-5 when every true ratio is 1, 0.053 when all 42 rows sit at
  0.98, and 0.104 at 1.02.
- **learned-rule-ep-declared:** 0.056 at ratio 1, almost all from the primaries at coverage
  0.930, which the declared reading covers; 0.061 at 0.985; 0.26 if every gated cell sat at
  0.97. On calibration alone, at the shipped T51 ratios for `S` and 0.97 for `L`, it is 0.020.

## Harness verification: can a mismatch pass unseen?

No. Two different things are checked, and only one is sampled.
1. **That the truth integrates the rule the fit used.** This runs on every replicate.
   `integrate` evaluates each recorded rule at its fold's validation rows and raises
   `HarnessMismatch` on any disagreement with `rule_of(result)`. Rules recorded in another fold's
   order, or mutated after recording, fail there. `HarnessMismatch` subclasses `RuntimeError`, so
   `recordable` returns False (`type(error)` is not `RuntimeError` itself) and the run stops; it
   is never booked as a lost replicate under the 1% bound. A missing, unnamed or repeated fold
   also raises.
2. **That each rule is reproducible from its training rows with its recorded seed.** This is
   the fold-locality and seed check that the refit adds, and it runs on every 25th replicate and
   every pilot replicate. A systematic defect shows at replicate 0 and in all 7,000 pilot
   replicates. A data-dependent intermittent defect is caught with probability 1/25 per
   occurrence in the run, but the pilots verify every draw of the same code on the same laws.
   Even unseen, such a defect cannot bias the truth (item 1 holds every replicate). A leaked rule
   would show as a coverage failure in the gated cells, and the fold-leak control shows the
   instrument resolves one.

The sampling therefore weakens no gate. The perturbed-rule witness
(`test_a_perturbed_recorded_rule_stops_the_harness`) covers item 1.

## N2 rejection: agreed

The control's purpose is to show the study sees the `pi_A` factor, and the intercept row does
that at -4.18 own SD (power 1.000). A `W1` row (-0.85 own SD) would add a second witness, but no
new detection, and it guards no claim that the intercept row leaves open.

## Cost and budget (measured, 16 cores)

| study | implementer | this review | wall on 16 cores |
| --- | --- | --- | --- |
| `projection-compositions` run + pilot | 58 + 25 CPU-h | 58 + 25 (smoke within 10%) | about 5 h |
| `learned-rule-ep-declared` run + pilot | 206 + 49 CPU-h | about 167 + 49 | 14 to 16 h |

The implementer's `L` figure (38.5 s) averages one verified fit in three, so the run budget is
about 20% conservative. Its pilot factor of 1.5 for a verified `L` fit is low (measured 2.1x),
but it is applied to the same overstated 38.5 s, so the pilot total (about 45 CPU-h for `L`)
still matches.

## Findings

### Should-fix

**S-a. The EP pilot rule sizes each arm at family pass 0.95 separately.** Declaration change:
yes, if R moves. `learned_rule_ep_declared_pilot.declared_replicates` calls
`calibration_replicates` once per arm with the default 0.95, so the two-arm family is sized to
about 0.90 (0.95 x 0.95). `guide/studies.md` "Sizing" asks for 0.95 over every gated
calibration row. *Fix:* pass `family_pass=0.975` to each arm (sqrt 0.95), or search the two R
jointly for a product of at least 0.95.

**S-b. Budget `S` at 7,200 as well.** Declaration change: yes (budget). `S` costs 2.1 s, so the
extra 2,400 replicates of 3 cells cost about 4 CPU-h. At a true ratio of 0.97, `S` passes with
probability 0.928 at 4,800 against 0.991 at 7,200. The shipped sibling's sieve-curve
misspecified cell needed 7,200. The pilot rule would raise `S` anyway if its ratio came in low,
but a 4,800 budget invites a second budget step for no saving.

### Nits

**N1.** `stream_seed` returns 32-bit seeds, which produced 3 chance collisions across different
cells (above). They are immaterial. A 64-bit `generate_state(2)` would remove them, but it would
change every registered study's seeds, so leave it.
**N2.** The projection smoke's primary draws use the declared primary fold seeds (replicates 0
and 1; `primary_rows`, `projection_compositions.py:852`) on smoke samples. This is harmless,
because the data differ, but it is not a disjoint fold stream.
**N3.** `run_cpu_hours` counts a verified `L` replicate as +0.5 of a fit (measured +1.1) and the
pilot as 1.5x (measured 2.1x). Both are offset by the overstated base, as shown under "Cost and
budget".
**N4.** The provenance note for 2dd2249 rests on equal bin edges with and without unit weights
in the installed scikit-learn (1.9.1). Say so in the note, since versions float. On another
version the change is still statistically neutral but may not be bit-identical.

## Resolution (implementer, 2026-11-14)

| finding | resolution |
| --- | --- |
| S-a EP pilot arms sized separately at 0.95 | fixed, d2684149: `ARM_FAMILY_PASS = 0.95 ** (1/2)` passed to each arm's `calibration_replicates`; test spies the calls and asserts the product reaches 0.95 (fails at 0.9025 with the argument removed) |
| S-b budget `S` at 7,200 | fixed, d2684149: `BUDGETED_R = {"S": 7_200, "L": 7_200}`; test asserts each arm passes a cell at ratio 0.97 with probability at least 0.99 (fails at 0.928 with `S` at 4,800). Run 211 CPU-h (was 206) |
| N1 32-bit seed collisions | no change, as the review advises: a 64-bit seed would move every registered study's seeds |
