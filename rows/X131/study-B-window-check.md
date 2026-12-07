# Design check: survival-calibration-local rerun (X131 Part B), branch claude/x131b-on21 at 7aa0c192

Reviewer: Opus, medium effort. Read-only. Checks run (all pass): `tests/unit/test_survival_calibration_local_design.py`,
`tests/unit/test_local_calibration.py` (64 passed), `tests/unit/test_study_provenance.py -k "local or module"` (218 passed).
Extra probes: oracle-key reproduction against the recorded declared run (5ecd9043) and two
deliberate mutations of the `last` plumbing in a scratch copy of the tree.

**Verdict: no blocker.** The rerun can be declared once the should-fix items below are in the declared commit.
All of them are text or tests, and none of them changes a result.

## (a) The `last` plumbing

Correct and consistent with the shipped global reading.

- `_intervals` coarsens only when `curve == "censoring"` and `last is not None`. The survival run is
  byte-for-byte unaffected (`coarse` is False, so `past`, `at_cut` and `cut` reduce to the old expressions).
- `contributions`, `local_reading` and `_local_reading` thread `last` exactly as `pit_reading` and `_reading` do.
  `_local_reading` passes `_last(result)`, the same value `_reading` passes.
- Study fit path: `read_fit` passes `_last(result)` to the global reading. The local reading gets it through `_local_reading`.
- Study oracle path: `read_oracle` passes `TARGET_TIME[law]` to both readings. That matches what `_last` returns for a one-target fit.
- **Note (N1): in this study `last` is numerically inert.** The engine's grid is `unique(T[T <= last])`,
  so `grid_end < last` whenever no observed time equals the target time, which holds almost surely for
  these continuous laws. Then `at_cut = through`, as before, and `time >= last` already implies `time > grid_end`.
  Only a time tied exactly at `t80` would read differently.
  - Verified: 16 oracle keys (4 each of O1, O2, O3 and M1) recomputed at 7aa0c192 reproduce the
    recorded run's `grid_end`, statistics, local p and global p exactly (112 of 112 fields).
  - So every difference between the old and new fit-cell results comes from Fix-21's windowed nuisance fits, not from `last`.
  - Remedy: say so in the rerun declaration (see E1).
- **Should-fix (A1): neither plumbing point has a witness.**
  - Removing `last=_last(result)` from `_local_reading` leaves `test_local_calibration.py` green (28 passed).
  - Removing `last=last` from `local_reading`'s call to `contributions` leaves `test_local_calibration.py` and `test_censored_pit.py` green (94 passed).
  - The new unit test exercises `contributions` directly. The witness fixture's target time (1.0) is never an observed time, so its comparison is blind to `last`.
  - CLAUDE.md requires a nonzero witness for a component that can vanish.
  - Remedy: add one test with a fit whose data hold censorings at exactly the target time, such as administrative
    censoring at 1.0, or a swapped record with `grid_end == last`. Assert that the censoring run of
    `_local_reading` equals `local_reading(..., last=_last(fit))` and differs from `last=None`, both in the statistic and in the masses.
    That one test covers both call sites.
  - The test is result-neutral for the study, but put it in before the declared commit so the run's commit carries it.
- **Should-fix (A2): `LOCAL_CAVEATS` (diagnostics.py:866) still says "It tests the fitted curves on [0, last]".**
  - The global `PIT_CAVEATS` was updated to "the censoring curve on [0, last) since its fit stops short of last".
  - Remedy: match it, for example "It tests the fitted curves on [0, last], the censoring curve on [0, last) since its fit stops short of last, at ten bins: ...".
- **Note (N2): the pilot still reads the global test without `last`.** `tests/studies/survival_calibration_local_pilot.py:166` calls `_pit.pit_reading(...)` with no `last`.
  - It is inert here, as N1 explains, so P0's `global` columns are unaffected.
  - Remedy: pass `last=part_a.TARGET_TIME`-style `_last(result)` for consistency, or leave it and note it. It is not result-determining.
- **Note (N3): `past_before` is a no-op in a coarsened censoring run when `grid_end < last`.** In that case both `wrong` and `at_cut` are `through`.
  - Part B does not use it (its mutations are `same_half` and `permute_x`), and Part A's M1 uses `no_spreading`.
  - Only the unit test with `grid_end == CUT` witnesses it. No action is needed for this study.

## (b) INT55 kept at 0.55 without a windowed pilot

Defensible, so this is a note (N4), not a blocker.

- The rule is unchanged: P0's rule as declared never refits INT55 and keeps it on the Part B pilot's 91 of 91.
  Rerunning P0 "under the same rule" therefore correctly leaves INT55 alone, and nothing moved.
- Margin:
  - The D1 gate (Wilson lower >= 0.75 at 1,000 fits) needs about 777 rejections, a true power of about 0.80.
  - Pre-fix evidence: 91/91 in the pilot (Wilson lower about 0.96) and D1 at 0.995.
  - The window moved the rule-relevant neighbours by at most 0.025: INT55c at 0.55 went 0.50 to 0.475, at 0.6 0.69 to 0.67, at 0.7 0.895 to 0.885; CINT 0.97 to 0.975; CINTc 0.925 to 0.915.
  - The misspecification (an omitted time-constant `L1 L2`) is unchanged by the window, and both runs test on [0, t80].
  - A 0.2 drop in power is not plausible.
- Framing:
  - The driver's "Declared state" cites "the pre-fix run's D1 of 0.995" as support. Since that run now stands "as a pilot only", citing it as pilot information is consistent.
  - Lead with the rule, though: INT55 is kept because the declared P0 rule does not refit it. Present D1 only as corroboration, and say that it moved nothing.
- Optional:
  - Running `INT55@0.55` for 200 keys on the `x131b-p0` stream under the same 170/200 rule would make P0's record uniform across the four laws. That costs about 20 CPU-minutes at 6 s a fit.
  - Declare the consequence before running it: below 170 steps per the rule.
  - It is not required: the risk it removes is small and it adds a decision point.

## (c) Text that still describes pre-fix behaviour or the old laws

- **Should-fix (C1): regenerate.py, rerun paragraph.** It says "The switch laws NPH and CW (D5 to D7, readings)". D5 and D5c are INT and INTc, not switch laws.
  - Remedy: "(D6 and D7, readings)".
- **Should-fix (C2): `LOCAL_CAVEATS`**, as A2 above.
- **Note (N5): `LOCAL_CAVEATS` also says "On correctly specified cross-fitted models the test was measured to be conservative".**
  - The only measurement behind it is the pre-fix run (F1 to F3 at 0.025 to 0.030, now a pilot only).
  - Remedy: after the rerun, check the sentence against the new F and L1 readings and keep, soften or drop it accordingly. Add this to the post-run checklist. It is not a pre-run change.
- **Note (N6): driver "Declared state", last sentence.** "The study design review passed with its amendments adopted, so DECLARATION_PENDING is empty" refers to the pre-fix design review.
  - Remedy: add that this rerun's design check (this file) passed, or record its outcome, so the empty `DECLARATION_PENDING` is justified for the rerun.
- Checked and current:
  - Cell table, `GAMMA` comment, `CONFIGURATION["switch_sizes"]` (which reads `laws.SWITCH`, now NPH 0.8 and CW 1.1).
  - `TARGET_TIME` (NPH and CW inherit Part A's new values).
  - Laws docstring (knots).
  - Budget arithmetic. 16,000 times 6 s, plus 9,500 times 1.3 s, plus 500 times 57 s, plus 1,000 times 3 s comes to about 38.8 h. The recorded run's per-key seconds sum to 35.1 h plus the primary phase.
  - Windowed P0 per-fit time is 0 to 25% above the old P0's (5.4 to 8.4 s against 4.3 to 7.1 s; the machine is loaded), so expect 39 to 45 CPU-hours.
  - **Note (N7):** optionally widen the budget line to "about 40 to 45 CPU-hours" or re-time it with a smoke. It is not a gate.

## (d) D5 to D7 against the new laws

They match.

- D5 and D5c are INT and INTc, which are unchanged.
- D6 (NPH, survival broken):
  - Recomputed: `t80(NPH) = 1.146181`, equal to `TARGET_TIME["NPH"]`.
  - Event knot 0.533, inside [0, 1.146]. Size 0.8.
  - Event share 0.493, censored share 0.307.
- D7 (CW, censoring broken):
  - `t80(CW) = 1.081536`, equal to `TARGET_TIME["CW"]`.
  - Censoring knot 0.546, inside the window. Size 1.1.
  - Event share 0.356, censored share 0.444.
- The run roles (D6 survival broken and censoring correct; D7 the reverse) still follow `Cell.null`.
- **Note (N8):** D6 and D7 read different laws from the pre-fix run (knots and sizes moved), so the old D6 and D7 readings (0.983 and 0.996) are not comparable. The declaration should not present them as a baseline.

## (e) Soundness of the rerun declaration

Sound in substance.

- The trigger is a library defect fix (Fix-21), stated as independent of the all-green verdicts.
- Cells, counts, gates, seeds and streams are fixed.
- The only design movements are:
  - P0's rule re-applied on the same seeds, which selected the same sizes, so no movement.
  - Part A's knot and size changes, made by Part A's own pre-declared noncentrality rule and windowed confirmation rule. Neither was informed by Part B's verdicts.
- Nothing was tuned on Part B's old verdicts.

Gaps, all should-fix and text-only:

- **E1. Declare what must reproduce exactly.** Part A's second rerun does this. Part B should add:
  - "O1 to O3 and M1 read no fit, their laws (C, Cc, Ch) did not change, and `last` is inert on continuous draws (grid_end < t80), so their per-key records must reproduce the recorded run's (5ecd9043) exactly. A difference is a defect suspect, diagnosed before anything registers."
  - "F1 to F3, D1 to D7, M2, L1 and the primary read windowed fits and are expected to move."
  - This is a free defect detector. The 16 keys checked here already reproduce.
- **E2. Record P0's provenance.**
  - Neither the P0 JSON nor the commit message names the commit P0 reran at, so "on the windowed fits" cannot be checked from the artifact.
  - Remedy: name the commit, which must be at or after the Fix-21 merge e9108119, in the regenerate rerun paragraph and the driver's "Declared state".
- **E3. Say "This is the only rerun".** Part A's text does. Part B's "What this run reads stands" implies it, but stating it removes the ambiguity.
- **E4. Keep INT55's justification out of the verdict logic.** As in (b): kept by the pre-declared rule, with D1 0.995 as corroboration only.

## (f) Other pre-run items

- No blocker found.
- Before launching:
  - Land A1, A2/C2, C1, E1 and E2 (optionally N2, N6 and N7).
  - Re-run the two design and unit test modules.
  - Launch from a clean tree at that commit.
- `test_study_provenance` passes for the module list. Part B's `modules` already includes `_survival_calibration_laws.py` and `survival_calibration_continuous.py`, whose changes this run inherits.
- **Post-run:** check N5 (the "measured to be conservative" caveat) and the E1 exact-reproduction check before anything registers.

## Severity table

| id | severity | item | remedy |
| --- | --- | --- | --- |
| A1 | should-fix | `last` in `local_reading` and `_local_reading` has no witness: both mutations pass all tests | add a tied-at-target censoring witness through `_local_reading` |
| A2/C2 | should-fix | `LOCAL_CAVEATS` says [0, last] for both curves | match `PIT_CAVEATS`' [0, last) wording for the censoring curve |
| C1 | should-fix | regenerate says switch laws are "D5 to D7" | "D6 and D7" |
| E1 | should-fix | no declared exact-reproduction expectation for O1 to O3 and M1 | add it (verified on 16 keys) |
| E2 | should-fix | P0 rerun commit not recorded | name it in regenerate and the driver |
| E3 | note | "only rerun" not stated | state it |
| N1 | note | `last` inert on these laws | say so in the declaration |
| N2 | note | pilot's global reading lacks `last` | pass it, or note that it is inert |
| N3 | note | `past_before` no-op when grid_end < last | none for this study |
| N4/E4 | note | INT55 kept without windowed pilot: defensible | frame as rule-driven; optional 200-key check |
| N5 | note | "measured to be conservative" rests on the pre-fix run | re-check after the run |
| N6 | note | "design review passed" refers to the pre-fix review | cite this check |
| N7 | note | budget likely 39 to 45 h | widen or re-time |
| N8 | note | old D6 and D7 read other laws | do not use them as a baseline |

## Remediation (2026-12-07, cleverly-tmle `claude/x131b-on21` ef741538, pinned as `claude/x131b-rerun`)

| finding | action |
| --- | --- |
| A1 no test catches the `last` plumbing | `test_the_report_path_hands_the_fit_s_last_time_to_the_masses` records the `last` that `local_calibration` hands `_pit.contributions` for both runs; removing `last=` at either hop fails it. |
| A2 LOCAL_CAVEATS | now says the censoring curve is tested on [0, last). |
| C1 D5 to D7 | regenerate says D6 and D7, and that the old D6 and D7 read other laws. |
| E1 reproduction | regenerate declares O1 to O3 and M1 must reproduce the recorded run per key; fit cells, M2, L1 and the primary move; only rerun. |
| E2 P0 commit | driver names a5216542 (records drawn) and 7aa0c192 (summary committed). |
| notes | INT55 kept by the rule, D1 as support; driver cites this check; budget 39 to 45 CPU-hours noted in the brief. |

Smoke at ef741538 (`--replicates 2`, 2 jobs) ran every cell; the primary gate is red at 2 replicates, as expected.
