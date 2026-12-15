# X143 part 3 plan review, round 5 (adversarial)

Plan: `rows/X143/plan-part3.md` rev 5 (plans branch `claude/x143-part3-plan` @ `67f7692badc`).
Code: cleverly-tmle `claude/x143-part3` @ `58d1416c` (gated at `d66d2c42`), against main
`5535a74b`. Read-only. Nothing above n = 20,000 was run.

What I ran:

- `git diff 08990d3efc8..67f7692badc` (plan, progress) and `git -C p3 diff d66d2c42..58d1416c`
  (code).
- The five targeted balance modules on `58d1416c` (`-n 4`): **293 passed in 33 s** (one more
  than round 4: the new clip-order test).
- `ruff check` and `ruff format --check` on `src/cleverly/sensitivity` and the oracle module: clean.
  `mypy src/cleverly/sensitivity/balance.py`: clean.
- Main's `refute.py`, `_band_placebo.py` and `_simulated_confounding_request.py`, read for the C11
  and C12 call map.

**Verdict: APPROVE** (0 blocker, 0 major, 1 minor, 3 nit). Every round 4 row is done. The code
after the gate changes no library behaviour, so the gate reading on `d66d2c42` still stands for
`58d1416c`.

## (1) Round 4, row by row

| # | done? |
| --- | --- |
| MA1 | Yes. C11 (plan lines 239-250) passes `negative_control_kind="pre_treatment"`, so it runs `_refuse_negative_control_design` (main `refute.py:1479`, gated on the kind at `:1495`). It times the control refit apart from the checks. The checks are judged by the diagnostic line and the refit by the 1.3x per-refit line, with memory as before. |
| mi1 | Yes. The header (lines 24-29) discloses the pre-commit head reading, says rev 4 changed no threshold, and gives the gate result. `progress.md` says "Running jobs: none. Part 3 gate PASSED". |
| mi2 | Yes. The closing sentence (lines 273-274) and the C13 row cite TRACKER row 9u, owner X179, and say there is no `fixes/F1/` folder or `audit-evidence-X179.md` yet. |
| mi3 | Yes; I checked each map entry on main (below). |
| mi4 | Yes (lines 180-185): cold timing on both commits, memory independent of the thread count, and p = 100 is the reference cell. |
| nits | Item 7's warning wording; "16 fits by three calls, 48 cells"; the per-test `unit_seconds` cap; the docs row ("one table refill per spread arm", "data weights", the clip check); the reference cell in section 5. All done. |

## (2) The C12 map, checked on main `5535a74b`

- `_policy_laws` (`refute.py:3565`) is called only from `_validate_generated_eligibility`
  (`:3424`). That in turn runs from the request rule `_refuse_generated_eligibility` (`:2137`) and
  from `_refute_fit` (`:6954`): twice per call, as stated. Its tests are the generated-outcome
  ones (`dummy_outcome`, `simulated_outcome`).
- `_band_extremes_check` (`:5925`) is called from `_band_placebo_states` (`:5877`).
  `placebo_bands` (`_band_placebo.py:830`) is called from the placebo rule (`refute.py:1428`) and
  from `_refute_fit` (`:7004`) whenever `"placebo"` is requested.
- `_validate_continuous_policy_state` (`_simulated_confounding_request.py:871`) is reached from
  `_validated_parameter` (`:1896`).
- `simulated_confounding` refits (its cells re-estimate under each scenario), so judging all three
  cells by the per-refit line is right. Rev 4 had pointed it at a nonexistent line of its own.
- The counting probe, run before timing, guards against a call that misses its site.

## (3) Code after the gate (`d66d2c42..58d1416c`)

- **Library.** The only library change is `_refill`'s return annotation: `-> Any` became
  `-> Callable[[FloatArray], None]`. `Callable` was already imported (`balance.py:15`). This moves
  no value.
- **Refill-after-error test.** It now patches `np.square` to raise after the in-place subtract has
  written the table. It asserts both the error and the table's bytes. Because `_balance_bands`
  calls `np.square` through the module attribute, the patch reaches it. The `"refill": True`
  capture shows that the refill path, not the copy path, was exercised.
- **`test_the_clip_check_runs_before_the_moments`.** It patches `balance.check_clipped`, the
  guard's own name. `smd`'s internal check goes through `_balance_bands.check_clipped`, which is
  not patched. So with the guard removed, `_group_moments` runs first and the test fails, as
  implementation review 1 reports.
- **Docs row.** It matches the module's contents.

## Minor

- **mi1. Item 7 overstates the warnings claim.**
  - Rev 5 says: "Values, exception types and which calls warn at all are unchanged."
  - Implementation review 1 (F2) found that the means-only passes no longer form the
    weighted-group variances, so "in principle, that drops an overflow warning that only a
    weighted variance would hit". Only in the probe cases did `smd`'s matmul still warn.
  - So "which calls warn at all" is shown on the cases tried, not in general. Say "in every case
    tried", or drop that clause.
  - It changes no value, and the plan already declares warnings outside the contract. It does not
    block.

## Nits

1. **C12, simulated confounding.** `_validate_continuous_policy_state` runs only for an `ey_policy`
   or `ate_policy` policy key (`_simulated_confounding_request.py:1885-1896`). Name the estimand in
   the cell's call (for example `estimand="ate_policy[...]"` for the two `Shift`s) rather than
   "its default scenarios". The counting probe would catch the miss, but the cell should be named
   in full before it runs.
2. **C11, check time.** "The call's time less the control refit" also counts the rest of the call
   (the data replacement, the Wald test). That is conservative against the diagnostic line, but
   say so.
3. **Evidence README.** `evidence/part3/README.md` does not yet say that the p = 100 cell is the
   reference cell. The plan now does, which is enough. Optional.

## Remediation table for round 6 (none required)

## Remediation (rev 5, text only)

| # | change |
| --- | --- |
| minor | Item 7: "in every case tried", with the means-only overflow caveat. |
| nits | C12 `simulated_confounding` cell names the `ate_policy` key; C11 says the subtraction is conservative; the evidence README names the reference cell. |
