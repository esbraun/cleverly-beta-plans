# X5 implementation review 5: the calibration route of plan rev 8.4 (cleverly-tmle ef6cd823d)

Scope: `git diff 3dbe7311b..ef6cd823d` on `claude/project-thread-6opwy9`, the calibration route
Eric chose, implemented as PR 1 step 5. It has these parts:

- correctly specified h and r (`TrueLogit`) gating calibration (R = 8,000, n = 2000), the rate
  family and the efficiency family;
- the spline arm and law S at n = 8000 as readings;
- the revised screen, with refusal bounds 0.952 / 1.092 / 0.9279;
- `ready()` requiring `DIAGNOSED` entries for confirmed departures;
- the four-way run reading;
- impl-review-4's lost-draw fix.

I checked it against plan rev 8.4 sections 5.1-5.3, 5.6 and 8 (PR 1 step 5).

**Verdict: remediate, then pilot.** 0 blockers, 3 majors, 7 minors, 4 nits. None of the
majors is a wrong verdict on data the study can produce today. Each one should be fixed before
step 7 runs:

- a shared-code slowdown that the fast suite pays;
- a refusal leg with no witness;
- a plan-required pilot reading that no code produces.

## Verified (no finding)

1. **The run reading matches 5.1** (`property_verdicts.py:1260-1298`). The order is
   calibrated → conservative → finite-sample → defect suspect. "Conservative" means
   `1 < ratio.low <= 1.07` and `coverage.low >= 0.92`. "Finite-sample" means the ratio interval
   contains 1 and `coverage.high >= 0.95`. The gated row's `passed` stays the band rule's
   (`apply_shared_verdicts`), and the reading is written beside it.
2. **The refusal region matches 5.1** (`mediation_static_sizing.py:363-391`):
   `0.93 + 2.5758 sqrt(c/R)`, `1.07 + 2.5758 sqrt(c/R)`, and the exact Clopper-Pearson point.
   At c = 0.572 and R = 8,000 these give 0.952, 1.092 and 0.9279, which the test pins with the
   CP property on both sides of the point. Each confirmed row is read at the stage that confirmed
   it. A stage-1 confirmation is never re-read, as in "A row confirmed at stage 1 never reaches
   stage 2". The refusal set is a subset of the confirmed set, and every confirmed row
   (refusing or not) goes into `calibration_flags`. So `ready()` asks a `DIAGNOSED` entry of
   both, and a stale-entry check covers both (`mediation_static_pilot.py:733-740`).
3. **The operating characteristic is recomputed through `calibration_decision`**
   (`screen_rates`, `test_the_screen_and_the_run_reproduce_the_plan_s_operating_characteristic`).
   The values match 5.1's table and `screen_exact82.txt`, and the designed readings
   (`CALIBRATION_READINGS`) match `ready_predict8_r8000.txt`.
4. **Arms and pairing.** Calibration and the rate ladder fit `TrueLogit`; the spline refits,
   type I and power fit the spline. A spline refit takes its gated group's stream for both the
   sample and the fit seed (`mediation_static_properties.py:112-121`), so the two arms are paired
   on the same draws and folds. Rate rows still derive from `root_n_and_efficiency` only. The
   reading families are excluded from scoring (`DIAGNOSTIC_ROLE`) and published by
   `reported_verdicts`.
5. **`TrueLogit` inside the engine.** I fitted one draw of each of S, Sv, S0 and S_cont through
   `law.engine(..., hr=CORRECT_HR)` (scratch probe). All four fit. S0 correctly has no `r`
   learner. The fitted slopes average 0.987 for h and 1.039 for r over the ten folds (S0 h:
   0.975), so the engine passes the columns `Oracle` expects.
6. **The impl-review-4 minor is closed.** The witness rule's below-shipped clause now crosses
   both extremes of the shipped arm's split with every split of the control's. That is enough
   because the comparison is monotone in the shipped arm's split. A shipped-loss case is tested.
7. **Checks.**
   - `ruff check` and `ruff format --check` are clean on the 7 files.
   - `tests/unit/test_mediation_static_design.py`: 118 passed, 3 skipped.
   - `tests/unit/test_property_failures.py`: 397 passed.
   - mypy on these test files reports errors in `SimpleNamespace` stubs and imported modules. It
     is not a configured gate (the project runs mypy on `src`), and the diff touches no `src`.

## Majors

### M1: `ratio_columns` regroups every row once per cell (shared-code slowdown)

**Where:** `tests/studies/evidence/property_verdicts.py:1224`, called from the
`interval_calibration` loop at 399 and from `calibration_reading_verdicts` at 1328.

**What is wrong.** The old loop called `cell_groups(rows, "interval_calibration")` once. Each
`ratio_columns` call now runs `cell_groups(rows, family)[cell]`, a full mask and a groupby, so the
cost is cells × rows. That is the cost which `cell_groups`' own docstring says it removed
(`properties.py:694-695`). `apply_shared_verdicts` is shared by every study, and the fast suite
recomputes every published summary
(`test_method_evidence.py::test_published_summaries_are_recomputed_from_the_replication_rows`).

**Measured** on the committed `fold_evaluated_strata` (184 calibration cells, 1.69M rows),
`summarize_properties` takes 217 s at ef6cd823d, against 113 s with `cell_groups` memoized. That
is about 105 s extra on one study. `structural_nested_mean_study` adds about 50 s.

**Fix.** Let `ratio_columns` take the cell's `group` (or a precomputed groups dict). Build
`cell_groups(rows, family)` once per family in both callers. This is result-neutral.

### M2: the coverage leg of the refusal has no witness

**Where:** `mediation_static_sizing.py:388-390` (`cover_high < cover`).

**What is wrong.** No test exercises the coverage leg of `refuses`. In the operating-characteristic
rows, coverage is 2Φ(1.96 r) − 1, which is at least 0.922 at r ≥ 0.90. So the stage-1 coverage
interval never lies wholly below 0.9279, and every refusal in the tests comes from the SE leg. I
ran a scratch plugin that replaced `refuses` with a copy without the coverage leg. All 16
calibration, ready, screen, classify and follow-up tests of the design file still pass. Directly,
a row at SE ratio 1 with coverage 0.912 at 4,000 draws refuses at HEAD.

This is the CLAUDE.md "Scientific changes" case: a guard that can vanish without a failing test.

**Fix.** Add `decide`-style cases on the coverage leg:

- refuses at stage 1 (SE ratio 1, coverage 0.912 at 4,000: 0.912 + 0.0123 < 0.9279);
- does not refuse just above the point (0.918);
- refuses at stage 2 on a followed-up law (16,000 draws).

Add one `classify`-level case that ends in `calibration_refused`.

### M3: the engine pilot has no gated n = 500 rate rung

**Where:** `mediation_static_pilot.py:194-201` (`tasks`: n = 2000 cells only).

**What is wrong.** Plan 5.3, `root_n_rate`, says: "Paired draws of the gated arm exist only at
n = 2000 and 8000, and its heavy tail may be worse at n = 500, so the engine pilot's reading of
the n = 500 rung gives that rung's prediction." The pilot runs the robustness cells and truth
cells at n = 2000 with the spline h and r, plus the extended truth-cell pilot at n = 2000 with
correct h and r. No mode fits `TrueLogit` at n = 500. So step 7 cannot produce the prediction
that 5.3 and the `root_n_and_efficiency` reading rule (`mediation_static.py`, "A red rung … at
n = 500 alone") rely on.

**Fix.** Add the rung to the engine pilot: law S, truth cell, `CORRECT_HR`, n = 500,
R_p = 1,000, on `x5s-pilot` under its own tag. Have `summarize` write the rung's SE ratio,
coverage and SE/eff. Name it in the declaration's prediction for the `__n_500` rows. It costs
about 1,000 n = 500 fits, a quarter of an n = 2000 equivalent each.

## Minors

### m1: register `mediation_static_properties` now, not at registration

`test_every_verdict_writer_is_read_by_a_property_module` has failed on this branch since
8d49f7a8b (the declaration). The fast suite is the handoff gate, so the branch cannot hand off red.
Registering the module is also the only way the rule checks see it. With a scratch plugin that
adds the module to `UNCOMMITTED_MODULES`, all four `TestDeclaredRules` tests pass. That includes
"every verdict family resolves to a rule" over the new families and the witness rule.

`UNCOMMITTED_MODULES` must be a subset of `property_differential.SYNTHETIC_MODULES`
(`test_method_evidence.py:5159`). So the fix means:

- adding `declared_cells()` (and `fit_properties` if missing);
- listing the module in both tuples.

This buys a check this diff lacks: no test runs `summarize_properties` end to end, so a
summary-time error in the new reading families would first appear after the 50 CPU-hour run. The
synthetic differential exercises exactly that path. **Must be fixed now**, in this remediation
and before the step-7 declaration commit. Waiting for registration is not acceptable.

### m2: the readings have no declared predictions

Plan 5.1 says "Readings, with no colour and each with a prediction (5.6)". The spline arm is
predicted from the "study" arm of `review9_state.json`. Law S at n = 8000 is predicted from the
paired draws. S iie and iie_rr coverage at n = 2000 are read against 0.936 to 0.940. None of these
is in `mediation_static.py`. The robustness readings keep theirs in `LIMITS`.

**Fix.** Add a `READING_PREDICTIONS` mapping, cell to (SE ratio, coverage), from those files for
all 27 `__spline` rows and the 18 `__n_8000_*` rows. Add a design-test check that every
`calibration_reading` cell has one. This can land before or in the declaration commit, but it
must exist before the run.

### m3: `calibration_reading` is read on survivors only

The band verdict of a gated row is covered by the failure accounting (every split of the lost
draws). The four-way reading is not. At `FAILURE_BOUND` 0.01 a row can lose up to 80 of 8,000
draws, so coverage can move by up to 0.01. A row that reads "conservative" on its survivors can
read "defect suspect" at the least favourable split. That is the convenient direction: it is the
reading that turns a red into an owner row instead of a block.

**Fix.** In `calibration_reading_verdicts`, take the coverage interval at both extreme splits
(hits + 0 and hits + k over survivors + k). Publish the least favourable of the two readings in
`CALIBRATION_READINGS` order, or publish "conservative" only when both extremes read it. Add a
unit case with lost draws.

### m4: the band-edge test misses the plan-named "inside the band reads calibrated" case

Plan 8 step 5 asks for "a row inside the band reads calibrated, not conservative" and "an interval
wholly below 1 keeps the band test". Both calibrated cases in
`test_the_run_reads_a_gated_row_at_its_band_edges` (`test_mediation_static_design.py:497-519`)
contain 1. A scratch mutant that swaps the calibrated and conservative checks passes all 11 edge
cases. The operating-characteristic test catches it only indirectly: at a true 1.03 the mutant
reads calibrated 0.17 against 0.984.

**Fix.** Add `((1.01, 1.06), (0.93, 0.97), "calibrated")` and
`((0.94, 0.99), (0.93, 0.97), "calibrated")`.

### m5: the raised-R refusal path is untested

`mediation_static_pilot.py:668-676` re-reads refusals at the raised R. That is what the plan
requires (see ambiguity 4 below). No test reaches it: `_calibration_table` fixes c = 0.572, so R
never rises. Dropping the block survives the suite.

**Fix.** Add a `classify` case with every row at c = 1.5 (R becomes 10,000, the lower bound
moves from 0.9653 to 0.9615). Put one row where it refuses at 10,000 and not at 8,000, and assert
`calibration_refused`.

### m6: `calibration_screen().below` and `SCREEN_PASS` are a removed rule

Rev 8.4 has no plug-in pass bar. The `SCREEN_PASS` comment (`mediation_static_sizing.py:272-277`)
still states the old finite-sample condition, "coverage is consistent with 0.95". Rev 8.4 says
"the upper end of its coverage interval is at or above 0.95".

CLAUDE.md is explicit: remove the old thing. At R = 8,000 `below` is almost always empty, and no
reader of it exists.

**Fix.** Delete `SCREEN_PASS`, `CalibrationScreen.below` and `calibration_below`, and their
tests. Keep `departures` as the diagnosis trigger, as step 5 says.

### m7: no engine-level witness that `TrueLogit` sees the true logit

`test_the_true_logit_recovers_the_identity_recalibration` fits `TrueLogit` on synthetic columns.
If the engine's h or r design columns diverged from `Oracle`'s convention, the gated arm would
silently become a misspecified two-parameter GLM.

**Fix.** Fit one n = 2000 S draw through `law.engine(..., hr=CORRECT_HR)`. Assert every fold's
h and r slope is within 0.85 to 1.15; my probe read 0.94 to 1.08. A permuted-column mutant should
fail.

## Nits

- n1: `mediation_static_pilot.py:25` describes the follow-up as "about three times a law's
  share". Give the plan's absolute figure, about 3.1 CPU-h a law at 5.3's rate, as stage 1's
  4.1 CPU-h is given; runner briefs copy it.
- n2: `test_each_property_group_fits_its_h_and_r_arm` drives the gated calibration arm on law S
  only. Include one gated key for each of Sv, S0 and S_cont. S0's `r`-less path differs.
- n3: `calibration_reading` writes "defect_suspect" on reading rows, which have no colour. Leave
  the column empty on readings, or document on the evidence page that it is descriptive there.
- n4: 5.3 says of `root_n_rate`: "The spline arm runs on the same draws as a reading." The spline
  ladder is published, but no spline rate slope is. Either derive one as a reading from the
  `root_n_and_efficiency_reading` rows, or have the coordinator note that the ladder is the
  reading.

## The implementer's ambiguities

1. **`red_cells.py` unchanged until a row reads conservative: acceptable.** The ledger refuses
   an owner whose row is not red (`red_cells.py:1488-1495`), so no claim can land before the run.
   The plan's "its reading in `red_cells.py`" (8, step 5) can only mean the `CLAIMS` entry and its
   comment, which 5.6 places in the registering PR. Ask the coordinator to reword step 5. At
   registration, add a design-test check that every `X5-conservative-se` key reads `conservative`
   in `properties.csv`. The precedent is the `declared_route` recomputations of X54.
2. **n = 8000 readings for all 9 S labels: acceptable.** 5.1 says "law S at n = 8000", the S
   rows of the calibration cell, and names iie, θ(1,0) and iie_rr only as the rows with paired
   predictions. `s8000_state.json` has all nine, so m2 can give each a prediction.
3. **Family-wise coverage spread at the binomial SD at 0.95: acceptable, as the plan's own
   computation does it.** `screen_exact82.py` uses `cb1 = sqrt(.95 .05 / 4000)`, the confirmation
   leg's SD. It is narrower than the SD at an under-covering reading (0.0123 against 0.0157 at
   0.915), so refusals reach about 0.9156 rather than 0.912. That is declared, and it is what the
   operating-characteristic table assumes. Keep it.
4. **Refusal region at a raised R: required.** 5.1 reads the region "with the row's c and the
   run's R". A raised R is the run's R, and it narrows the region (0.9653 → 0.9615 at c = 1.5,
   R = 10,000), which is the stricter direction. Test it (m5).
5. **`calibration_screen().below` kept as information: not acceptable as written** (m6). Remove
   it.
6. **Pilot follow-up cost described relatively: acceptable**, but give the absolute figure (n1).
7. **Spline arm as its own key: acceptable and preferable.** It refits the same sample on the
   same folds (same stream and fit seed), so the arms stay paired. A refit that raises costs only
   readings, never gated draws, which keeps the gated failure accounting independent of the
   spline. The cost is what 5.3 budgets (16,000 fits).

## The failing `test_every_verdict_writer_is_read_by_a_property_module`

This is not acceptable until registration. Fix it now (m1). It has failed on every commit since
the declaration, so the branch's fast suite is red. Registering the module in
`UNCOMMITTED_MODULES`, with `SYNTHETIC_MODULES` and `declared_cells()`, fixes it. It also brings
the module under `TestDeclaredRules`, which passes with the module included, and under the
property differential. That differential is the only end-to-end exercise of `summarize_properties`
before the run.
