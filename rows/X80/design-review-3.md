# X80 design review 3: `option-ratio-trim-hazard` (declared at cleverly-tmle 9e604b0)

**Verdict: queue after fixes.** No blockers, 1 should-fix and 1 nit. Design review 2's S1, S2 and
N1 to N3 are resolved as written: the controls now read equivalence to their exact limits, that
check reaches `passed`, `PROPERTY_RULES` and `gating_findings`, and every figure I recomputed
matches. The one new flaw is in the new pre-read exit. The declaration says the rule "is always
met" below the 0.12 SD ceiling. That holds only when every pilot value is the same. A spread
between cells inside the ceiling can push R into the tens of thousands, or leave the rule with no
count up to 50,000. The fix is one declared clause and must land before the pilot, so that no
pilot number is seen before the exit is fixed.

Scope: `git diff 8f1c709..9e604b0` (one commit, 9e604b0) and plan rev 6 section 5 (plans
60563f86), with sections 1 and 3 for N3. I did not re-review cells the diff did not touch.
Already accepted and not reopened: law LH, per-regimen walks, point-only, no comparator, one-step
limits at 2e-7, and the red-cell reading of design review 1.

Probes are in `/tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/dreview3/`:
- `independent.py` uses closed forms only and no project imports. It gives the family false-red
  rate, the control-limit pass probabilities and the rule (iv) joint.
- `drop_conjunct.py` runs `TestTheControlVerdict::test_a_control_off_its_limit_publishes_red`
  three ways: unmutated, with the AND into `passed` dropped, and with the `limit equivalent`
  clause dropped from `PROPERTY_RULES`.
- `rule_box.py` and `spread.py` run the design test's `replicate_rule` on chosen pilot values
  inside the ceiling.
- `pilot_mc.py` runs the same rule on simulated 1,000-draw pilots, 300 per setting.
- `roundtrip.py` checks that `CONTROL_TARGETS` survives the CSV round trip exactly.

I also ran `TestTheSizes`, `TestTheControlVerdict` (17 passed) and
`test_capping_node_1_alone_fails_for_both_algorithms` (2 passed). I ran neither suite, the pilot
nor the study.

## Design review 2's findings

| finding | status | evidence |
| --- | --- | --- |
| S1 control-limit form | **resolved** | `summarize_properties` calls `alternative_target_verdicts(family="hazard_trim_necessity", alternative_truths=CONTROL_TARGETS)`. That is the positives' `standardized_bias_verdict` about truth + `EXACT_BIAS`, a 99% Student interval inside ±0.25 of the control's own SD (`property_verdicts.py:1593-1605`). `CONTROL_LIMIT_SE` is gone. My independent figures at R = 1,200: fail on the limit 1.17e-9; reach 0.1386 SD at 0.90, the same as a positive's; pass 8.24e-6 at 0.3 SD, 1.4e-29 at 0.5 SD, 0.199 at 0.2 SD and 0 at 6.1 SD. All match the declaration. **Sign check:** every control's limit is 1.80 SD from zero on the efficient curve and 5.55 SD on its own curve, and the pre-read re-checks at least 1.5 SD with the pilot SD. An interval inside ±0.25 SD of the limit therefore has the limit's sign, so the equivalence implies the sign. The design test still reads the sign from the committed table (`test_each_control_reads_its_exact_limit`). `CONTROL_TARGETS` survives the CSV round trip exactly, so that test's `==` on `alternative_truth` is safe. |
| S2 verdict wiring | **resolved** | `alternative_target_verdicts` ANDs the verdict into `passed` (`property_verdicts.py:1606-1608`), and `finish` then defaults `property_passed` to `passed`. `PROPERTY_RULES = (_limit_rule(),)` adds `bias_clause("limit equivalent", kind="equivalent", applies=cells(*CONTROL_TARGETS), prefix="alternative_bias")` to the bias role rule's clauses. `gating_findings` reads `passed` and `property_passed` (`mtp_study_tools.py:360`) and treats a red control as `may_be_finite=False`. **The fake-table test would fail if the conjunct were dropped:** with the AND removed, the 0.6, -0.6 and -6.1 SD cases all fail (`assert not passed`, then the `gating_findings` list). With the clause removed from `PROPERTY_RULES`, all three fail on `passed == rule`. Unmutated, all three pass. `test_the_equivalence_is_the_bias_interval_shifted_by_the_limit` shows that the columns equal `bias_ci_* - exact_bias` with the same margin, which is the form review 2 wrote. |
| S1 rule (i) to (iv) and R = 1,200 | **resolved**, but see S1 below for the exit | I recomputed with the design test's `replicate_rule` at 0.05 SD and a 1,000-draw pilot: R = 1,200, with groups {point 1,200, necessity 1,000, control_limit 1,000}. The point group of 8 + primary binds, and the 12 positives alone keep 1,000. At 0 SD the rule gives 1,000 (the floor). Rule (iv) at 1,200 is 0.99997 at 0.05 SD, 0.998 at 0.08 SD and 0.896 at 0.12 SD. At 0.12 SD it alone needs 1,400, so (iv) is not vacuous. |
| S1 family rate | **resolved** | Independent closed form, 17 checks at the bias and 4 discriminations at a gap of 1.80 SD: 1.14e-4 at 0.05 SD and 0.00781 at 0.08 SD at R = 1,200, and 0.00151 and 0.0426 at R = 1,000. All four match the declaration. |
| S1 pre-read floor and exit | **floor resolved; exit not**, see S1 | The joint 0.95 (iv) replaces 0.90 each. The 0.12 SD ceiling now applies to control offsets (`pilot_offset`). `max(PLANNED, count) == REPLICATES` cannot lower R. Uniform 0.12 SD gives 4,600 (reproduced). The claim that the rule is always met below the ceiling is false (S1). |
| N1 D2 for a red control | **resolved** | `regenerate.py` and plan 5 now say that D2 reads `(bias - exact_bias) / SD` at the run and at 4n. The smallest red value is 0.25 - z/sqrt(1,200) = 0.1756 for both the equivalence and the limit check. The restated D2 figures (0.953, 0.005, 0.953, 0.042, 2.5e-29) are asserted by the design test, which passes. |
| N2 `node_one_only` on both algorithms | **resolved** | `test_capping_node_1_alone_fails_for_both_algorithms` is parametrized over `ALGORITHMS`. It checks that the unmutated hand check passes, then applies the mutation inside `pytest.raises`. Both cases pass. The README and plan 5 name the test. |
| N3 node-1 scope on `G65` | **resolved** | Plan section 1 "Supported rows" (plan.md:58-61) and the section 3 `_support_rows.py` row (plan.md:299) both carry "trim binding at node 1; later-node cap rests on the hand witness". |

## New findings

### S1 (should-fix, changes the declaration): the pre-read exit is not total below the ceiling

**The claim.** Plan 5 and the `regenerate.py` pre-read say: "Below the ceiling the rule only
raises R, and raising R loosens every equivalence check, so the rule is always met: by R = 4,600
with every bias and offset at 0.12 SD." `test_the_rule_is_met_up_to_the_pilot_ceiling` checks only
the uniform corner.

**Why it fails.** `property_bias_replicates` reads each group's pilot mean with the study's
correlation-one noise, and shares one heterogeneity bound τ, read from every group together.
Under correlation one, a difference between two cells of a group cannot be pilot noise, so any
spread goes straight into τ. τ then widens every group's cells, including the control-limit
group, whose "own mean" the remediation gave it. Values that each lie inside 0.12 SD can therefore
need far more than 4,600, or no count at all (`spread.py`, `rule_box.py`):

| pilot values (each inside the ceiling) | τ | rule R |
| --- | --- | --- |
| all 0.12 (the declared corner) | n/a | 4,600 |
| alternating ±0.04 | 0.053 | 3,000 |
| alternating ±0.05 | 0.067 | 18,400 |
| alternating ±0.06, ±0.08 or ±0.12 | ≥ 0.08 | **none up to 50,000** (`ValueError`) |
| always +0.05 and policy -0.05, the rest 0 | 0.056 | 8,400 (control_limit group) |
| always +0.08 and policy -0.08, the rest 0 | n/a | **none** |
| always (and so every control offset) 0.08, the rest 0 | 0.047 | 15,000 (control_limit group) |

A sign split between always-treat and policy is not exotic: the two regimens have different
truths, thresholds (2.13 against 1.49) and trimmed shares (0.50 against 0.16).

**Under realistic pilot noise** (`pilot_mc.py`): 17 readings with equicorrelated noise of SD
1/sqrt(1,000) at ρ = 0.9, 0.7 and 0.5, and 300 pilots each.
- **At a true 0.05 SD everywhere** (the planning value), the rule exceeds 4,600 or has no count
  with probability 0.033, 0.047 and 0.087. It has no count at all in about 0.7% of pilots.
- **At a true zero**, R stays at or below 3,800, but P(R > 1,200) is 0.09 to 0.26.

So a pilot that clears every declared pre-read check can still leave the declaration with no end.
That end can be no R at all (the pre-read test raises `ValueError` rather than reading a
verdict), or an R whose budget is 30 to 90 CPU-h against the declared 2.4. This is the "no exit"
problem of review 2 in a new place. If it is settled after the pilot is seen, it is a fork chosen
on seen numbers.

**Smallest fix** (text and one design-test constant, before the pilot):
- Declare a cap: a rule count above `R_MAX` (4,600 is the natural value, because it is already
  the stated corner and is about 9 CPU-h), or no count, is a finding before the run. It takes
  the same end as a value above the ceiling: D1 to D3, then plan review, and neither R nor a
  tolerance moves.
- Replace "so the rule is always met" with: "met by 4,600 when every value is 0.12 SD; a spread
  between cells inside the ceiling can need more, and the cap applies".
- In the design test, add `R_MAX`. Assert `count <= R_MAX` in
  `test_the_pilot_rule_keeps_the_declared_count`, and catch `ValueError` there as the same
  finding. Pin one witness inside the ceiling that breaks the cap, for example alternating
  ±0.06 raises.

Changing the instrument (pilot-estimated correlations, or a τ per group) would also work, but it
is a larger change to a shared rule and is not needed.

**Changes the declaration:** yes. It changes the pre-read paragraph of `regenerate.py`, plan 5
"Replicates" and the design test. R stays at 1,200, and no gated cell, rule or figure moves.

### N1 (nit, plan text only): carry the registration bindings into plan section 8

The remediation's open item is in `progress.md:181` only. I judge that the clause-bindings row
should **not** be added now:
- **The fast suite would fail.** `test_method_evidence.py::...::test_each_binding_witness_names_what_exists`
  asserts `subject in job.SUBJECTS`. `SUBJECTS` holds only registered studies with a committed
  `property-replicates.parquet` (`property_differential.py:125-132`). An
  `option-ratio-trim-hazard` row added before the run therefore fails the fast suite.
- **The witness is not known yet.** The witness's perturbation is the one under which the clause
  alone decides a verdict on the committed rows. The binding search finds it, and the run's rows
  are what it reads. Adding the row before the run would mean guessing it.

At registration, `test_each_clause_a_subject_uses_has_its_own_binding_witness` needs a witness or
a stated reason for **every** clause the subject uses, not only `limit equivalent`: the bias role
rule's `bias equivalent` and `bias discriminated` as well. **Fix:** add a registration step to
plan section 8: "run the binding search for the subject and commit its `clause-bindings.csv`
rows (every clause used, including `hazard_trim_necessity`/`limit equivalent`) with the
registration". **Changes the declaration:** no.

## Changes to the declaration

| finding | changes the declaration |
| --- | --- |
| S1 | Yes: the pre-read exit (`R_MAX`, or no count, is a finding before the run), the "always met" sentence in `regenerate.py` and plan 5, and the design test's pre-read. R, the rules and every gated figure are unchanged. |
| N1 | No (plan section 8 text) |

## Remediation (2026-11-29, cleverly-tmle f657097)

| finding | resolution | where |
| --- | --- | --- |
| S1 pre-read exit | **Fixed.** The declaration now carries `R_MAX = 4_600`. A bias or offset above the ceiling, a rule count above `R_MAX`, or no count, is a finding before the run, with the same end (D1 to D3, then plan review; neither R nor a tolerance moves). "Always met" is replaced by "met by 4,600 when every value is 0.12 SD; a spread between cells inside the ceiling can need more, and the cap applies" in the `regenerate.py` pre-read, the README's state section and plan section 5. The design test reads `R_MAX` from `regenerate.py`. `replicate_rule` raises `ValueError` past 50,000 rather than looping. `capped_count` returns `None` for a count above the cap or a `ValueError`. `test_the_pilot_rule_keeps_the_declared_count` asserts a count exists within the cap before it compares R. `TestThePreReadCap` builds synthetic pilot tables in memory, never committed: uniform 0.12 SD reads 4,600 (the cap), 0.05 SD reads 1,200, and alternating signs read ±0.04 SD to 3,000 (passes), ±0.05 SD to 18,400 (a finding) and ±0.06 SD to no count (`ValueError`, a finding). Each value is asserted to be inside the ceiling. A scratch run of the pre-read test on CSV tables written to `dremed3/` passed 0.05 SD and failed ±0.06 SD with the cap message. R = 1,200, the rules and every gated figure are unchanged. | `regenerate.py`, `README.md`, `tests/unit/test_option_ratio_trim_hazard_design.py`; plan 5 "Replicates" |
| N1 registration bindings | **Fixed (plan text).** Plan section 8 step 4 now says that registration runs the binding search for the subject and commits its `tests/canonical/clause-bindings.csv` rows with the registration: a witness or a stated reason for every clause the study uses, including `hazard_trim_necessity`/`limit equivalent`, `bias equivalent` and `bias discriminated`. It also says why the rows cannot land before the run. No row is added now. | plan section 8 |

Checks: ruff format and check over the tree clean; mypy clean (283 files); the design, study
provenance and registry tests 452 passed and 21 skipped (the pilot and post-run readings); a
2-replicate primary smoke into scratch wrote 6 artefacts and a manifest. Not run: the fast or
full suite, `nox -s docs`, the pilot and the study. The plan stays at Rev 6 and was rewritten in place.
