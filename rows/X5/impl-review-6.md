# X5 implementation review 6: narrow repeat of review 5 (cleverly-tmle 979564446)

Scope: `git diff ef6cd823d..979564446` on `claude/project-thread-6opwy9`, the remediation of
`impl-review-5.md`. I checked each review-5 finding against the diff and plan rev 8.4. I also
checked whether the fixes add a blocker or a major. Nit n4's choice is accepted, as briefed: the
spline rate reading is the published ladder, and no spline slope is published.

**Verdict: pass, go to the pilot.** All 3 majors, 7 minors and 3 open nits of review 5 are
fixed. The fixes add no blocker and no major. Two minors and three nits are new. None of them
changes a verdict or a gate. Fix them in passing, before or in the declaration commit.

## Review-5 findings

| finding | status | evidence |
| --- | --- | --- |
| M1 regrouping per cell | fixed | `property_verdicts.py:400` builds `cell_groups(rows, "interval_calibration")` once. `calibration_reading_verdicts` (1333-1336) builds it once per family. `ratio_columns` takes the cell's `group` and has no other callers. The change is result-neutral. I did not re-time it; the implementer measured 120.6 s against 113 s memoized. |
| M2 coverage-leg witness | fixed | `test_the_coverage_leg_of_the_refusal_has_its_own_witness` holds the SE ratio at exactly 1, so only the coverage leg can refuse. It covers: refuse at 0.912; no refusal at 0.918; at stage 2, refuse at 0.92 and no refusal at 0.925. A `classify` case (`coverages={"S_iie": 0.912}`) ends in `calibration_refused`. Dropping the leg fails the first assertion. |
| M3 n = 500 gated rung | fixed | `mediation_static_pilot.py`: `tasks` appends `("rung", "S", r)` after the pilot tasks, so the pilot shards' indices do not change. `one_rung` fits `CORRECT_HR` at `RUNG_N = 500` on its own tag `truth_correct_n500`. It runs R_p = `PILOT_DRAWS` = 1,000, on a fourth bootstrap tag. `summarize_rung` writes SE ratio, c, coverage and `se_over_efficient`. `classify` owes the rung until it is complete, and its refusals enter `over_limit`. `ready` refuses while the rung is owed. If every rung draw is refused, the table is empty and the rung stays owed, so the rule fails closed. The study docstring names `RUNG_CSV` as the `__n_500` prediction. |
| m1 register the module | fixed | The module is in `UNCOMMITTED_MODULES` (`test_method_evidence.py:5030`) and `SYNTHETIC_MODULES` (`property_differential.py:106`). It has `declared_cells`, `synthetic_scale`, `DIFFERENTIAL_BUDGET = 1_000` and `differential_cells()`. There are 19 witnesses in `clause-bindings.csv`, and one `fixed at size` reason. The differential for this module passes. |
| shared-code risk of the budget change | none | The relaxed cell check (`mediation_static_properties.py:482-494`) and the label filter for `calibration_controls` (468-475) are local to this module. The relaxation applies only when `budget is not None`. The declared run passes no budget, keeps the exact `found != expected` check, and still raises on a missing positive. The shared `property_differential.py` change is the one tuple entry. `declared_subset` and `synthetic_rows` already implemented the `DIFFERENTIAL_BUDGET` protocol. No other module's differential changes. |
| m2 reading predictions | fixed (see new m2) | `READING_PREDICTIONS` (`mediation_static.py:408-454`) covers all 27 `__spline` cells and 18 `__n_8000_*` cells. I checked each value against `review9_state.json`: `study` for the spline arm, `param` for the correct arm, and `S8000` at n = 8000. All 45 match to three decimals. A design test checks that the keys equal the `calibration_reading` cells. |
| m3 survivors-only reading | fixed (see new m1) | `least_favourable_reading` (`property_verdicts.py:1352-1385`) reads the Clopper-Pearson interval at both extreme splits over survivors plus lost draws, and returns the later reading. The unit case at 7,920 survivors and 80 lost reads conservative at 0 and defect suspect at 80. |
| m4 inside-band calibrated | fixed | Both cases were added: `(1.01, 1.06)` and `(0.94, 0.99)`, each with `(0.93, 0.97)`. |
| m5 raised-R refusal | fixed | `test_a_raised_r_reads_the_refusals_at_the_run_s_r`: at c = 1.5, R = 10,000, and the lower end 1.1031 lies between 1.1015 and 1.1053. It refuses at the run's R and not at 8,000. The arithmetic checks out. |
| m6 removed screen bar | fixed | `SCREEN_PASS`, `CalibrationScreen`, `calibration_screen` and `calibration_below` are gone. `classify` calls `sizing.departures` directly. A grep finds no remaining reference; the one hit is an unrelated hazard-study test name. |
| m7 engine TrueLogit witness | fixed | `test_the_engine_s_true_logit_sees_the_true_logit` records each fold's `h` and `r` slope through `law.fit(..., hr=CORRECT_HR)` and requires 0.85 to 1.15. A reversed-column `_feature` mutant must leave that range. |
| n1 absolute cost | fixed | The docstring says "about 3.1 CPU-h a law at the rate of plan 5.3". |
| n2 every law's gated key | fixed | `test_each_property_group_fits_its_h_and_r_arm` now covers every calibration law in both arms. It accepts `mediated_intermediate_learner is None` for S0. |
| n3 reading on reading rows | fixed | Reading rows get `None`. The test asserts it, and the study docstring states it. |
| n4 spline rate | accepted | The study docstring states that the ladder is the reading. |

## Checks run

- `ruff check` and `ruff format --check` on the 8 changed Python files: clean.
- `tests/unit/test_mediation_static_design.py` and `tests/unit/test_property_failures.py`:
  522 passed, 3 skipped (the pilot-gated skips).
- `tests/unit/test_method_evidence.py -k "DeclaredRules or PropertyDifferential or
  every_verdict_writer"`: 10 passed. That includes
  `test_every_verdict_writer_is_read_by_a_property_module`, which had been red since 8d49f7a8b.
- `tests/canonical/property_differential.py -k mediation_static`: 85 passed. That covers the
  perturbation agreement, every binding witness, and the `fixed at size` reason.
- Not run, as briefed: the fast suite, the full suite and the study runs.

## New minors

### m1: the lost-draw wiring of `calibration_reading_verdicts` has no witness

**Where:** `tests/studies/evidence/property_verdicts.py:1341-1348`;
`tests/unit/test_mediation_static_design.py:553-583`.

`test_a_lost_draw_cannot_move_a_row_to_a_more_convenient_reading` calls
`least_favourable_reading` directly. The only summary-level case,
`test_the_summary_reads_the_gated_rows_and_the_readings`, has no lost draws. So a mutant that
passes `lost=0`, or reads `replicates` for `failed_replicates`, survives the suite. Review 5's
m3 was about exactly that pass. This is the guard-without-witness case of CLAUDE.md
"Scientific changes".

**Fix.** In the summary test, stamp `failed_replicates` on one gated row. For example, use
k = 80 on 7,920 survivors, with coverage as in the unit case. Assert that
`summary["calibration_reading"]` reads `defect_suspect` there and `conservative` at k = 0.

### m2: the n = 8000 predictions use the pooled state, but plan 5.1 says the paired draws

**Where:** `tests/studies/mediation_static.py:403-407` and `436-453`; plan rev 8.4 5.1
(plan.md:1064-1068).

Plan 5.1 says: law S at n = 8000 is "predicted from the paired draws at an SE ratio of about
1.00 to 1.02 and coverage about 0.95 in both arms on iie, θ(1,0) and iie_rr". Those figures
match `paired_read.txt`'s 600 paired n = 8000 draws: iie is 1.024 / 0.952 under the spline and
1.020 / 0.953 under the correct h and r.

The code instead uses `review9_state.json`'s pooled `S8000`: 2,000 spline draws and 1,000
correct draws. That pool includes `s8000_state.json`'s 1,000 unpaired draws, on which the plan
says arms are not compared. The pooled values differ materially from what the plan states:

| row | prediction in the code |
| --- | --- |
| spline iie | 0.955 / 0.938 |
| spline iie_rr | 0.957 / 0.938 |
| spline θ(1,0) | 0.981 |
| correct iie | 0.978 / 0.943 |

The pooled state is the larger and arguably better prediction. Each arm is predicted alone, so
no arms are compared. But the declared prediction and the plan sentence now disagree, and the
reading is "read against its prediction".

**Fix.** The coordinator chooses one source before the declaration:

- reword 5.1 to name the pooled `S8000` state and its figures, which keeps the code;
- or set the 18 `__n_8000_*` entries from `paired_read.txt`.

Either way, the comment at 403-407 should name the source that 5.1 names.

## New nits

- n1: The `least_favourable_reading` docstring (`property_verdicts.py:1355-1357`) says "The
  reading is monotone in the covered count". It is not: as coverage rises, a row with its ratio
  interval inside the band reads defect suspect, then calibrated, then finite-sample or
  conservative. The conclusion still holds. Each reading's region is an interval of the count
  (conservative and finite-sample are upward-closed, calibrated is a middle interval), so the
  `CALIBRATION_READINGS` index is largest at an end, and the two extremes bound every split.
  Reword to say that.
- n2: The new `clause-binding-reasons.csv` row has the bare code `fixed at size`. The hazard
  precedents state why. Add the reason, for example: "the n = 500 rate rung's Clopper-Pearson
  interval at R = 1,000 is narrower than the gap between the coverage floor and nominal".
- n3: The `differential_cells` docstring (`mediation_static_properties.py:506-511`) has a stray
  line break after "the witness pair,". Reflow it.

## Note

The plans worktree could not merge `origin/main` before this commit: the merge was refused in
this session. This file is committed on the worktree's current branch, and the merge is still
owed.
