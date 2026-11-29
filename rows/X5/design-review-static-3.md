# Design review 3: `mediation-static` (row X5), at 6dd2ec9

**Verdict: queue after fixes.** Counts: 2 blockers, 1 should-fix, 6 nits.

Most of the static-2 remediation is correct. S1, S2, S3, N1, N2 and N4 are sound, and every
declared number recomputes. Two gaps remain in the new path after the extended pilot:

- B1: the rule that decides a row after the extended pilot lets through rows that the run's own
  reading will call defect suspects;
- B2: any extended-pilot CSV clears the "owed" gate, whatever its size.

Both fixes are in the pilot driver and its declaration text. The estimator, the learners, the
cells, the seeds and every R stay as they are. **Neither fix invalidates the running engine
pilot** (eab8eed). Its raw output still feeds `classify`.

Probes, all single-process, are in this directory:

- `recompute.py`: the declared tables, the effect of noise in ĉ on R, and how often `ready()`
  passes on the extended pilot;
- `twostage.py`: the B1 fix compared with the current rule.

## Verified

- **CALIBRATION_DESIGNED_PASS**, recomputed independently with `scipy.integrate.quad` and not
  the module's Hermite nodes:
  - τ = 0, 0.01, 0.015, 0.02, 0.03 give 0.9721, 0.7234, 0.3227, 0.0727, 0.0010, which match the
    declared 0.972 / 0.723 / 0.323 / 0.073 / 0.001.
  - The per-row table also matches: 0.999, 0.993, 0.946, 0.882, 0.779, 0.473, 0.183, 0.041, and
    0.041 at 1.06.
  - The test's tolerance (abs 0.0015) is adequate. It recomputes at `CALIBRATION_REPLICATES`, so
    a change of R would force the table to be redeclared.
- **Calibration R from ∏ᵢ pass(R, max(C_PLAN, ĉᵢ)) (S3 of static-2).** The code matches the
  rule, and the one-sided max errs conservative. With iid noise of SD 0.015 or 0.03 in ĉ (the
  extended pilot's scale), R = 4,000 in 100% of 300 trials. At SD 0.05 (the scale of a pilot with
  R_p = 1,000), R = 4,400 in 8% of trials. The declared-counts test then forces the declaration
  to state it. The test with a dispersed row (c = 2.0 raises R) is a real witness.
- **over_limit (S1 of static-2).**
  - Engine truth rows enter as `law/truth` from the table rows; `pilot_cells` puts "truth" first
    for all four laws.
  - Extended robustness rows enter as before.
  - Extended calibration rows enter from `refused = len(fits) − len(kept)`.
  - The `share` of the consistent family still reads the robustness cells only.
  - The synthetic test (10 refusals in 1,010 draws on S/truth) is a nonzero witness.
- **S iie SE/eff declaration (S2 of static-2).**
  - The docstring states that `root_n_and_efficiency` claims root-n behaviour and SE
    calibration, not the bound.
  - It declares the 0.92 to 0.94 reading and its cause, the correct parametric g, q and b
    against the inconsistent additive h and r, which agrees with review 2's probe.
  - Plan 5.6 still owes this text (N3 is with the coordinator).
- **DIAGNOSED gate (N4 of static-2).**
  - The keys are `(law, cell, effect)`, the same tuples `classify` appends to `flagged`.
  - `ready()` refuses a flagged row that has no entry.
  - The test covers refusal and acceptance, using monkeypatch.
- **Extended truth-cell pilot mode.**
  - It runs on its own stream, `x5s-calpilot`, with the `-fit` suffix and bootstrap tag
    `x5s-calpilot-bootstrap`. The stream is distinct from the run's streams: the seed test now
    counts 28 distinct seeds.
  - `_calibration_rows` reuses the ratio log-scale handling (B1 of static-2) for both pilots.
  - The cost of 7,720 CPU-s follows from the stated per-fit rates.
- **Screen mechanics.**
  - Rows are never pooled.
  - Bonferroni z = 3.56 gives thresholds of 0.0426 on the extended SD of 0.0120.
  - The 0.90 bar sits at |ρ̂ − 1| = 0.0239.
  - The 1.06 test now asserts `below` with red 0.959, and 1 − 0.041 recomputes.
- **N1, N2.**
  - SPLINE_C's text now says the class projection and cites the shift of at most 0.025.
  - The penalty test patches `SplineLogistic.fit` inside a real `law.fit`. It checks C = 1, a
    binary interacted column, and 5 columns for h.

## Blockers

### B1. After the extended pilot, the "reported" route passes rows the run will read as defect suspects

After the extension, `ready()` stops a row only beyond the Bonferroni band, |ρ̂ − 1| > 0.0426.
Every other row below the 0.90 bar goes to `CALIBRATION_REPORTED` with "red probability"
1 − pass(ρ̂). That covers deviations from 0.024 to 0.043, a plug-in red of 0.10 to 0.61. No
bound applies to that red, to the number of reported rows, or to the family product.

The extended pilot reads each row with the same SD as the run (0.012 at 4,000 draws). Its
plug-in therefore cannot tell noise from departure. Simulated with within-law correlation 0.5
(`recompute.py`, `twostage.py`):

| truth | P(ready passes) | run family pass | mean reported rows | P(any reported) |
| --- | --- | --- | --- | --- |
| all rows 1.00 | 0.990 | 0.972 | 1.24 | 0.60 |
| one row 0.97 | 0.847 | 0.758 | 1.87 | 0.89 |
| one row 0.96 | 0.582 | 0.461 | 2.08 | 0.97 |
| one row 0.95 | 0.263 | 0.178 | 2.19 | 1.00 |
| iid τ = 0.015 | 0.505 | 0.325 | — | — |

Joint probability of passing `ready()` and then a red run: 0.31 at τ = 0.015 and 0.15 at
τ = 0.02.

The table supports two conclusions:

- **The pilot can predict a red family and still pass `ready()`.** Take a row at 0.96. The
  pilot reads it at 3.3 run-SDs from 1, and `ready()` passes 58% of the time. At the run, its
  per-row 99% interval then excludes 1 with probability of about 0.77. The guide's "Red cells"
  calls that a defect suspect, not a finite-sample red. The suspect must be diagnosed, and if a
  learner change follows, the run is repeated. S iie is a live candidate: it read 0.943 ± 0.036
  on 400 draws.
- **Timing is not the problem.** The rule was written before the engine pilot's output was
  read. But it is not the guide's rule. "Sizing" says to extend, then to diagnose a confirmed
  departure, and offers no third state. "Red cells" asks for the *designed* chance of a red row,
  which is the τ table. A plug-in at a noisy estimate is not that chance. A row in the zone where
  its 99% interval excludes 1 but its Bonferroni interval does not (0.031 to 0.043) is neither
  confirmed nor cleared, and the rule declares it anyway.

**Smallest fix**, a pre-declared second stage that stays inside the guide's "extend, then
diagnose":

1. After the extension, any row whose per-row 99% interval excludes 1 (|ρ̂ − 1| > 2.576 SD,
   about 0.031) owes a second extension of its law's truth cell.
   - That is 12,000 more draws on `x5s-calpilot`, replicates 4,000 to 15,999, about 1.8 CPU-h
     for S.
   - The row is re-read at 16,000 pooled draws, with SD 0.006 and Bonferroni threshold 0.021.
   - A row whose interval still excludes 1 there is to diagnose. Otherwise it is cleared.
2. Drop "red probability" from `CALIBRATION_REPORTED`, or rename it to a plug-in reading that
   carries no gate. The declaration's designed chance is `CALIBRATION_DESIGNED_PASS`.
3. Declare the run reading for any row that the extension left below the bar, which is the
   guide's reading unchanged:
   - a red row with its 99% interval containing 1 is a finite-sample red and gets an owner row;
   - a red row whose interval excludes 1 is a defect suspect.

Effect (`twostage.py`):

| truth | P(ready passes) now | P(ready passes) with the fix |
| --- | --- | --- |
| all rows 1.00 | 0.990 | 0.987 |
| one row 0.97 | 0.847 | 0.511 |
| one row 0.96 | 0.582 | 0.204 |
| one row 0.95 | 0.263 | 0.046 |

The second stage triggers on 19% of clean pilots.

- **Declaration:** this changes the pre-declaration rule (the `classify` / `ready` path and the
  docstring) and adds a conditional pilot stage. The estimator, the cells and every R are
  unchanged.
- **Engine pilot:** not invalidated.

### B2. An extended calibration CSV of any size clears "owed"

- `classify` sets `calibration_owed = []` whenever `calibration_extended` is given.
- `main` loads `CALIBRATION_EXTENDED_CSV` whenever the file exists.
- `summarize_calibration` counts only the records it finds. Absent draws are neither draws nor
  refusals.

So the gate passes in three cases where it should not:

- a missing shard;
- a partial run;
- a `--draws 3` smoke whose summary was written to `tests/studies/`. The remediation's smoke
  ran exactly that.

The engine pilot has the matching check, `draws + refused == PILOT_DRAWS` in
`test_the_pilot_covers_every_cell_at_its_size`. The extension has none.

- Fix: in `classify`, keep a law's row as owed unless `draws + refused ==
  CALIBRATION_PILOT_DRAWS` for every row of the four laws. Add the same assert to the
  needs-pilot coverage test, guarded on the CSV existing. If B1's stage 2 runs, the expected
  count is 16,000 on its laws.
- Declaration: no. Engine pilot: not invalidated.

## Should-fix

- **S1. Clean pilots get alarming declarations.** With the current labels, a perfectly
  calibrated family reports at least one row with "red probability" 0.10 to 0.61 in 60% of
  extended pilots (1.24 rows on average). The declared-counts test then pins those noise values
  into `CALIBRATION_REPORTED`. If B1 item 2 is not taken, at least say in the docstring that the
  value is a plug-in at the pilot estimate, which is upward-biased for a calibrated row and not
  a designed probability.
  - Declaration: text only. Engine pilot: not invalidated.

## Nits

- **N1. Make the extension unconditional.** The case where nothing is owed after R_p = 1,000
  needs all 27 rows within 0.024 at SD 0.024, which almost never happens. It is the only path on
  which the declaration rests on SD 0.024 alone. Running the extension always removes that path
  and simplifies `classify`.
- **N2. A calibration row to diagnose has no stated exit.** It has no `DIAGNOSED`-like route.
  State what follows a diagnosis that finds no code defect: redesign or a learner change under a
  fresh pilot, since by "Red cells" it cannot end as an owner row.
- **N3. `DIAGNOSED` accepts entries that should fail.** It takes an empty string, and it keeps
  stale keys that the pilot no longer flags. Require a non-empty value and keys that are a
  subset of `flagged`.
- **N4. `calibration_replicates_of` can return None silently.** When it returns None, the screen
  falls back to 4,000 and `ready()` does not object. The declared-counts test catches the
  mismatch, but `ready()` should refuse on its own.
- **N5. One line is too long, and one cost may be understated.**
  - `_mediation_static_law.py` line 509 is 129 characters (the SPLINE_C docstring); the limit is
    100. Rewrap it.
  - The pilot docstring's rates are Sv 0.6 and S_cont 0.5 s a fit, from the 3-draw smoke.
    Progress.md's runner rates are 0.92 and 0.85. At those rates the extension costs about
    10,600 CPU-s (about 3 CPU-h), not 7,700.
- **N6. One routing is untested.** No test feeds refusals from the extended calibration pilot
  into `over_limit`; only engine truth refusals are tested. Add a one-line case to
  `test_classify_sees_truth_refusals_and_owes_the_extended_truth_pilot`.

## Remediation (2026-11-29, commit 9058ca0, x5-design2 worktree fast-forwarded onto the branch)

| item | resolution | where |
| --- | --- | --- |
| B1 post-extension rule | Adopted: your two-stage rule, declared now. On the 4,000-draw extended pilot, a row beyond the family-wise bound (3.56 SD) is confirmed at once. A row in the zone between 2.576 and 3.56 SD sends its law to `calibration-followup`, which runs replicates 4,000 to 15,999 of `x5s-calpilot` (bootstrap tag `x5s-calpilot-bootstrap-16k`). All of that law's rows are re-read on the 16,000 pooled draws, and a family-wise departure there is confirmed while anything else is cleared. A confirmed departure needs a DIAGNOSED note keyed `(law, "truth", label)`. `CALIBRATION_REPORTED` and the "red probability" label are removed. A cleared row below the plug-in bar is listed only (`calibration_below`, no gate), and the docstring declares the guide's run reading for it. The rule is one function, `sizing.calibration_decision`, used by `classify`. The design test simulates it at within-law correlation 0.5 with the real label layout, 20,000 sims each: 0.989 clean, 0.506 / 0.200 / 0.044 with S iie at 0.97 / 0.96 / 0.95, within 0.01 of your 0.987 / 0.511 / 0.204 / 0.046 | `mediation_static_sizing.{departures, followup_laws, calibration_decision}`, `mediation_static_pilot._calibration_outcome`, `test_ready_passes_at_the_reviewed_rates_on_the_two_stage_rule`, `test_the_two_stage_rule_follows_up_the_zone_and_confirms_beyond_the_family_bound` |
| B2 any-size CSV | Adopted. A stage counts only when every label of each of its laws has `draws + refused` equal to 4,000 (stage 1) or 16,000 (stage 2). Otherwise the law is owed. Tested on a `--draws 3` smoke table, a missing row, and a 9,000-draw follow-up. A guarded coverage test reads the CSV when it exists | `_complete`, `test_an_incomplete_extended_pilot_does_not_clear_the_gate`, `test_the_follow_up_is_owed_complete_and_read_on_its_pooled_draws`, `test_the_extended_truth_cell_pilot_covers_every_row_at_its_size` |
| S1 alarming labels | Resolved by dropping the label (B1 item 2) | — |
| N1 unconditional extension | Adopted. Without the extended table, `calibration_owed` is always non-empty | `_calibration_outcome` |
| N2 exit after a diagnosis | Adopted, in the docstring. A code defect is fixed and the pilots re-run. No defect means the learners change under a fresh declaration and pilot, never an owner row, and the stale note then has to go | `mediation_static` docstring |
| N3 DIAGNOSED hygiene | Adopted. `ready()` refuses an empty note, or a key that is neither in `flagged` nor a confirmed calibration departure | `ready`; tested |
| N4 R None | Adopted. `ready()` refuses when the calibration R is None | `ready`; tested |
| N5 line and cost | Line 509 is rewrapped, along with three other lines over 100 characters. The cost is now about 10,600 CPU-s at the runner rates (S 0.6, Sv 0.92, S0 0.29, S_cont 0.85). A follow-up costs about 2.0 / 3.1 / 1.0 / 2.8 CPU-h for S / Sv / S0 / S_cont | pilot docstring |
| N6 extended refusals | Adopted. A test with 30 refusals on Sv stage 1 shows them reaching `over_limit` | `test_extended_pilot_refusals_reach_the_refusal_limit` |

Checks: design test, provenance, docs map, line endings and seed roots: 1,482 passed, 3 skipped while the pilots are absent. Both stages were smoked on one core (3 draws per law, then 2 follow-up draws on S): stage 1 gives 27 rows, stage 2 gives 9 rows for S. The engine pilot's tree was not touched.
