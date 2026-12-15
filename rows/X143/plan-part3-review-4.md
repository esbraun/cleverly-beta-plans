# X143 part 3 plan review, round 4 (adversarial)

Plan: `rows/X143/plan-part3.md` rev 4 (plans branch `claude/x143-part3-plan`, `3856d46bca2`; gate
evidence `08990d3efc8`). Code: cleverly-tmle `claude/x143-part3` @ `d66d2c42`, against main
`5535a74b` (`scratchpad/p3base`). Read-only. Nothing above n = 20,000 was run.

What I ran:

- The targeted balance modules on head: `test_balance_point_scale`, `test_balance_time_scale`,
  `test_covariate_balance_bands`, `test_balance_bands_designs`, `test_balance_redraw_pass`
  (`-n 4`). Result: **292 passed in 28 s**.
- `test_test_tiers.py` and `test_docs_map.py`: 17 passed.
- `pytest --collect-only tests/unit/test_balance_point_scale.py`: 71 tests. 48 of them are oracle
  cells, which is 16 fits x 3 calls.
- `diff` of `tests/unit/_balance_frozen_point/{balance,_balance_bands}.py` against `p3base`'s
  `src/cleverly/sensitivity/`. Only the header and the import lines differ. No live module
  imports the balance modules back (`grep` of `src/cleverly`), so the frozen copy is
  self-contained.
- Gate checks:
  - `sha256sum` of `evidence/part3/p3_gate.py` and of `scratchpad/p3g/{p3_gate.py,*.pkl}`
    against `gate3.out`;
  - the medians recomputed by hand from `gate3.out`;
  - `git diff 3856d46bca2..HEAD -- rows/X143/plan-part3.md`, which is empty;
  - `git diff 65be955c200 3856d46bca2`, and rev 2's section 5.
- `validation/refute.py` on main, read for the C11 and C12 cells. TRACKER on `origin/main`,
  read for X179-F1.

**Verdict: REVISE** (1 major, 4 minor, 5 nit).

Part 3 itself is ready:

- The code is bitwise.
- The review 3 code items are done.
- The gate was run honestly and passes as written.

The major is in section 7's part 5 cell for C11. That rule is "fixed now", so a later run cannot
re-read it under a new rule. As written, it judges a call that refits by the audit's no-refit
line, and its call does not select the pre-treatment control kind it describes. It is a short
text fix.

## (1) Review 3, row by row

| # | done? |
| --- | --- |
| MA1 | Yes, in the plan text (section 5, lines 167-171), in the probe (`p3_gate.py:71-79`) and in the run. Every one of the 30 records has `"hwm_reset_above_MB": 0`, so the reset takes `VmHWM` down to the pre-call RSS. psutil and `VmHWM` agree within 1 MB in every run (`gate3.out:9-67`). |
| MA2 | Mostly. The C13 row cites X179-F1, names X179 as the owner, and records the chokepoint as open (line 211). The fix-table entry is real: TRACKER `origin/main` row 9u, "Owner: X179". But `rows/X179/fixes/F1/` does not exist yet (`ls rows/X179` shows no `fixes/`), and the row's closing sentence (line 239) does not carry the exception (mi2). |
| mi1 | Yes. `balance.py:456-459` now divides after the means, and `test_degenerate_groups_read_as_before` checks both raises (`ZeroDivisionError`, and `RuntimeWarning` under `simplefilter("error")`) in both modes and in the frozen copy. The warning-count wording is slightly off (nit 1). |
| mi2 | Yes: `treatment="multi"` (`p3_gate.py:26`). |
| mi3 | Partly. C11 now names a call and a line, but the line does not fit the call (MA1 here). C12 names the families of sites and gives a mapping procedure, not the mapping (mi3 here). |
| mi4 | Yes. `_REFILLS` has the seven fits with the true counts (`test_balance_point_scale.py:432-468`). `2arm-weighted-att` and `3arm-weighted-ate` are fitted with `weights="w"` (lines 115-131, 145-146). |
| nits | Items are renumbered 1-8. The history names `972f31a5`, `cb1dea1f` and `d66d2c42`. `plugin300.out` has its header. The `replace` caveat is in the field docstring (`_balance_bands.py:177-178`). The `assert` is replaced by an explicit check (`balance.py:997-999`). The tier line now gives the runtime (but see nit 3). The declared-function input is stated as moot. Review 2's table did already have mi5 and mi6: review 3 was wrong there. The probes are in `evidence/part3/review3/`. |

## (2) The gate: run honestly, passes as written

- **Fixed before the run.** The pass thresholds date from rev 2 (`73c9108fb69`, lines 12 and
  119-120: 1.25 copies, time no worse than main). The 8 GB p = 100 line dates from rev 3. Rev 4
  changed only:
  - the second reading;
  - the three-arm construction;
  - the probe.

  Rev 4 was committed at 18:32:58. The gate started at 18:33:15. The plan is unchanged since
  (`git diff 3856d46bca2..HEAD -- rows/X143/plan-part3.md` is empty). No rule was re-read.
- **Pinned inputs.**
  - Both checkouts were clean at the pinned commits, before and after the run (`gate3.out:2-3`,
    `68-69`).
  - The probe's sha256 `f78d05fd...` matches the committed `evidence/part3/p3_gate.py` and the
    scratch copy.
  - The three pickles' hashes match.
- **Medians.** Recomputed from `gate3.out`:

  | cell | main median | head median |
  | --- | ---: | ---: |
  | 300 x 2 | 16.69 s (2,626 MB, 3.04 copies) | 10.87 s (914 MB, 1.06 copies) |
  | 300 x 3 | 40.02 s (2,628 MB) | 28.14 s (925 MB, 1.07 copies) |
  | 100 x 2 | 5.74 s (893 MB) | 3.89 s (320 MB, 1.10 copies) |

  - Each median is the third of five, interleaved.
  - The `VmHWM` medians are 915 and 926 MB. They agree with psutil within 0.01 copies.
  - 10 x 320 MB is 3.2 GB, under 8 GB. Main reads 8.9 GB.
  - Every figure in `evidence/part3/README.md` matches.
- **Digests.** In each cell, all 10 runs give one hash, the same on both commits.
- **Against the audit lines, beyond the row's own gate.** At R0 (100k x 100) the head's call is
  0.32 GB (3 GB line) and 1.10 copies (8-copy line). Its 3.9 s is under the no-refit diagnostic
  line, max(60 s, 0.5 x fit). The p-growth of the head's time is about 0.94 (3.89 s to 10.87 s
  for 2.96x the columns), under 1.5.

So the gate passes. The closing claim of part 3 holds: one copy, faster, bitwise at the same
thread setting, under the 8 GB line at 1M x 100. One record-keeping caveat is mi1.

## Major

**MA1. The C11 cell judges a refitting call by the no-refit line, and its call is not the
pre-treatment kind it describes.**

- The plan (lines 219-227) gives the cell as
  `result.refute(tests=("negative_control_outcome",), negative_control_outcome=W)`. It says this
  "runs the pre-treatment control check twice". It also says "It is a check with no refit, so its
  time line is the audit's diagnostic line: at most max(60 s, 0.5 x the fit's wall time)".
- **The call refits.** On main, `refute.py:7417-7445`, the `negative_control_outcome` test
  replaces the outcome (`data.with_outcome`) and runs `control_estimator.refit(...)`, a full
  estimator refit. The degeneracy checks are request rules (`_REQUEST_RULES`,
  `refute.py:2270-2300`) that run before that refit.
- So the call's wall time is a check plus a refit, and the plan judges it by a line for
  analyses with no refit. A refit at R0 alone is about one fit, which already exceeds
  0.5 x the fit. Only the 60 s floor keeps L0 under the line.
- The audit's own lines (README section 4 thresholds) split the two:
  - the check is "a diagnostic ... with no refit";
  - the control refit is "an analysis with refits: per-refit cost > 1.3 x the fit's cost".

  As written, the verdict is either vacuous (the floor) or a false alarm that would then have to
  be "re-read under a new rule".
- **Wrong kind.** The call passes no `negative_control_kind`, so it takes the default kind. That
  runs `_refuse_degenerate_control` (`refute.py:1599-1630`, threshold
  `_DEGENERATE_CONTROL_SHARE`), not the pre-treatment rule `_refuse_negative_control_design`
  (`refute.py:1479-1515`). The pre-treatment rule only runs with
  `negative_control_kind="pre_treatment"` (line 1495).
- Both kinds read `_matching_column` and `_control_residual_reason` on `matrix[rows]`, so the
  copy is exercised either way. But the scaling review names "pre-treatment negative-control
  checks", and the plan calls `W` a pre-treatment control, so the cell should run that kind (or
  both).
- **Fix:**
  - pass `negative_control_kind="pre_treatment"`;
  - time the request rules (the two check passes) separately from the control refit, with the
    audit's stage markers or a `plan_only`-style split;
  - judge the checks by the diagnostic line and the refit by the 1.3x per-refit line, with memory
    as written;
  - say whether the default-kind rule is also measured or is bounded by the same helpers.

## Minor

- **mi1. The plan's status lines are stale, and one was false when committed.**
  - The header (line 24) says "no head has been measured against it yet". The progress note
    committed 22 s later (`40946910937`) reports "one head reading 10.7 s, +0.91 GB (1.06
    copies)". By the file times, that reading came after the 100k pickles (18:26-18:27) and
    before rev 4's commit (18:32:58).
  - The thresholds did not move after it (they date from rev 2 and rev 3), so there is no gaming.
    But the sentence is untrue and now also stale: the gate has passed.
  - `progress.md` still says "Running jobs: part 3 gate".
  - Fix: replace line 24 with the gate result (citing `evidence/part3/README.md`), disclose the
    single pre-gate reading, and update `progress.md`.
- **mi2. The row's closing sentence omits C13.**
  - Line 239 reads "The row closes when parts 3 and 4 merge and the part 5 cells pass". With C13
    open under X179-F1, add "with C13 open under X179-F1 (TRACKER 9u, owner X179)" so the close
    cannot read as every scope chokepoint passing.
  - Cite TRACKER 9u rather than `rows/X179/fixes/F1/`, which does not exist yet.
  - Also, X179 feeds X143 (audit README section 7), yet `rows/X143/audit-evidence-X179.md` does
    not exist. Say that X179-F1 is the C13 evidence in its place.
- **mi3. C12's cells are a procedure, not cells.**
  - Review 3 asked to name the calls. The plan says part 5's first step "maps each site".
  - I mapped the sites on main:
    - `refute.py:3587` is in `_policy_laws` (line 3565);
    - `refute.py:5958` and `5998` are in `_band_extremes_check` (line 5925);
    - `_band_placebo.py:415`, `455` and `540` are the placebo band's builders;
    - `_simulated_confounding_request.py:968` is in `_validate_continuous_policy_state`
      (line 871).
  - Write this map and the public `refute(tests=...)` and `simulated_confounding(...)` call for
    each now, so the "fixed now" rule names its cells before they run.
- **mi4. Gate measurement against the audit protocol is not stated.**
  - The audit's measurement rules (README section 4) want warm medians with threads fixed. The
    gate uses default threads and a cold first call in a fresh process.
  - That is fine for head against main, since both commits are treated alike, and bitwise holds
    at a fixed thread setting. But the 8 GB reading is the audit's line. Add one sentence that
    memory does not depend on BLAS threads here, and that the call is timed cold on both commits.

## Nits

1. **Warning count wording.** Item 7 says "once per block rather than once per column". On a zero
   total the per-column call raised at the first column, so main warned once. The head warns once
   per block and then raises. State it that way.
2. **Fit count.** The header says the oracle module has "17 fits by three calls". It has 16 (48
   oracle cells, from `--collect-only`).
3. **Budget wording.** Section 4 says "inside its `tests/ci-budget.json` group". The module has no
   xdist group. The budget is `unit_seconds: 1500` per ungrouped test, so say "each test under
   the per-unit cap".
4. **Docs row.** The `validation-methods.md` witness row says "one table refill for each arm". It
   should say "for each spread arm", since an ATT or ATC refills fewer. It also omits the
   `weights=` fits.
5. **Cell size.** The README's p = 100 cell is the R0 cell itself. Say so, since that is the
   audit's verdict size for the 3 GB line (0.32 GB).

## What to change for round 5

1. Section 7, C11: use the pre-treatment kind, split the check time from the refit time, and
   judge each part by its audit line (MA1). C12: write the site-to-call map now (mi3).
2. The header and the closing sentence: the gate result, the pre-gate reading, and C13's
   exception citing TRACKER 9u (mi1, mi2). Update `progress.md`.
3. Section 5: one sentence on threads and the cold call (mi4).
4. Nits.

## Remediation (rev 5; code `58d1416c`)

| # | change |
| --- | --- |
| MA1 | C11 passes `negative_control_kind="pre_treatment"`; the checks and the control refit are timed apart and judged by the diagnostic and per-refit lines. |
| mi1 | Header gives the gate result and discloses the pre-commit head reading; progress note updated. |
| mi2 | Closing sentence: C13 open under X179-F1 (TRACKER 9u); the C13 row cites TRACKER and notes no fixes folder or evidence file yet. |
| mi3 | C12: the site-to-call map on main written now, three cells, each with its time line. |
| mi4 | Section 5 states cold timing on both commits, thread-independence of the memory readings, and the reference cell. |
| nits | Warning wording (main warned once then raised); 16 fits, 48 cells; budget wording; the docs row says one refill per spread arm and names the `weights=` fits; p = 100 is the reference cell. |
