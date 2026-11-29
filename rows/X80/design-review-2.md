# X80 design review 2: `option-ratio-trim-hazard` (declared at cleverly-tmle 8f1c709)

**Verdict: queue after fixes.** No blockers, 2 should-fixes and 3 nits. S1, S2 and S4 of the first
review are resolved, along with all four nits. S3 is resolved in intent only. The new
control-limit check catches the wrong-sign control it was added for, but its form is a
point-null test in Monte Carlo SE units. That form tightens as R grows, it is the weakest gated
row at any finite-sample offset, and its result never reaches the published verdict. Both
should-fixes change the declaration and should land before the pilot, so no pilot number is seen
before the gate is fixed.

Scope: `git diff c50e270..8f1c709` (c591c04, 8f1c709) and plan section 5. Cells the diff did not
touch were not re-reviewed. Already accepted and not reopened: law LH, R = 1,000, per-regimen
walks, point-only, no comparator, one-step limits at 2e-7.

Probes are in `/tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/dreview2/`:
- `node_one_only.py` applies the committed `node_one_only` mutation to the named witness, for both
  algorithms and both bound pairs.
- `limit_check.py` gives the pass probabilities of the 5-SE check and of an equivalence-about-the-limit
  check, by R and offset, and the family rates.

I also ran the touched design-test cases (11 passed, 1 skipped before the run), the named
witness and its `node_one_only` control (5 passed). I ran neither suite.

## First review's findings

| finding | status | evidence |
| --- | --- | --- |
| S1 finite-sample branch | **resolved** | `regenerate.py` "The outcomes" has two ends. A defect is fixed and rerun under a fresh declaration. Every other red gated row is a defect suspect: it leaves `G65` and returns to plan review, whatever D2 reads, and never takes an owner row. This matches `guide/studies.md` "Red cells" (a finite-sample red is for calibration rows only, and an unfixed defect never takes an owner row) and `gating_findings` (`mtp_study_tools.py:343-372`). A red property row here is `may_be_finite=False`. A red truth row fails `finite_sample` or has no owner, and `test_no_row_of_the_study_has_an_owner` pins that no owner exists. D2 is diagnosis only. The *no bias at 4n* reading is well defined, and its four regions tile the line. The run's mean at 4n is in [-0.0526, 0.0317] for *no bias at 4n* and in [0.0317, 0.1159] for *shrinking*. I reproduced 0.935, 0.060, 0.005 and < 2e-27. The rerun rule matches "Be choosy about reruns". |
| S1 sibling | open, out of scope | Not reviewed. |
| S2 primary truth row | **resolved** | The docstring names `cleverly/LH/risk_regimen[always @ t=3]` (asserted by `test_the_reading_is_declared_before_the_run`). It gives the bias leg alone: `performance.py:234` with `point_only`. The row has its own stream, so the independence bound holds. D1 uses a zero limit. The 13 positives are counted (`gated_positives() == 13`). The sentence that the row could pass the gate's finite-sample branch only with an SE ratio near one is true, and with no owner row it could not pass even then. |
| S3 control sign | **partly resolved**, see S1 and S2 below | The sign leg and the committed-table test catch the +0.04-against--0.0428 case (6.1 SD off: pass probability 0). The pass probabilities quoted are computed right *for the rule as written*: 1 - 5.73e-7 on the limit, 0.99991 at 0.04 SD, and a 0.90 reach of 0.1176 SD. The probe offset of 0.014 SD passes with probability above 1 - 1e-5. The rule itself is the wrong form, and its result is not wired into the verdict. |
| S4 node-2/3 shares | **resolved** | `SHARE_NODES = (1,)`. `PROPERTY_CELLS`, the `descriptions.CELLS` and family text and the README are updated. The cells are 16 + 32 + 9 = 57, and every share cell is `_node1` (asserted). `test_the_trim_binds_at_node_1_only` pins 1/c = 1.0821 < 1.48826 and the 0.672 bound on a fitted c-hat. Nothing references node 2 or 3 any more. Dropping the cells before any pilot or run is not gaming, because no verdict has been seen. **Named witness confirmed.** `TestTheHandConstruction::test_the_held_weights_equal_the_hand_construction` (`check_held`) fails under the committed `node_one_only` mutation at the weight assertion (`_check_held_walk:126`) for all four combinations. At (1e-8, 1) both algorithms have 724 of 2,400 weights off (node-2 entry 1.0844 against 1.0682). At (0.01, 0.9) both have 361 of 2,400 off (1.1378 against 1.1111). The unmutated check passes first. `mutated()` asserts its source string occurs once, outside `pytest.raises`, so a stale mutation cannot pass vacuously. |
| S4 optional mutation | **resolved** | `RULE_MUTATIONS["node_one_only"]` is in place. It runs iterative at (0.01, 0.9) only (see N2). |
| N1 to N4 | **resolved** | D2 is 1.2e-27, asserted to 1%. The plug-in diagnostics are stated. The comment now says "fixed by the package's walk". The trim paragraph gives the 5.5 / 1.8 bracket and the probe's 3.2. |

**Counts.** There are 57 property cells and 17 gated rows (16 cells and the primary truth row). The
family false-red rate is 0.0012 at 0.05 SD and 0.033 at 0.08 SD. I recomputed all three:
1 - 0.99991^13 = 0.00117. Both counts are right. The family figure holds **only with each control
assumed to sit exactly on its limit**; see S1.

## New findings

### S1 (should-fix, changes the declaration): the control-limit check is a point-null test in Monte Carlo SE units, so it tightens with R and is the weakest gated row

**What the check is.** The check passes a control when |bias - limit| <= 5 `bias_se`, where
`bias_se` = sd / sqrt(R) (`simulation.py:358`). It is a test that the control's mean equals its
n = 2,000 limit, with no margin. The project's own bias rule rejects this form:
`tests/studies/evidence/inference.py:176-181` says "`|bias| <= k * bias_se` shrinks the *target*
instead, and fails once the Monte Carlo error drops below the estimator's real second-order
remainder". A W-blind trimmed fit at n = 2,000 has a finite-sample offset from its limit, just as
a positive has one from zero, and the cross-fitted controls likely have a larger offset. The
probe measured 0.014 ± 0.10 SD for one in-sample control only.

**Pass probabilities against the equivalence rule** (`limit_check.py`):

| R | 5-SE check: 0.90 reach | equivalence about the limit (0.25 SD margin, 99%): 0.90 reach | 5-SE fail at 0.08 SD offset | equivalence fail at 0.08 SD offset |
| --- | --- | --- | --- | --- |
| 1,000 | 0.118 | 0.128 | 6.8e-3 | 2.6e-3 |
| 1,600 | 0.093 | 0.154 | 3.6e-2 | 1.2e-5 |
| 2,400 | 0.076 | 0.171 | 0.14 | 4.4e-9 |

**Consequences:**
- **Family rate.** The declared family rate puts the controls at offset 0. At the offsets used
  for the positives, the 5-SE family is **0.0024 at 0.05 SD and 0.059 at 0.08 SD**, not 0.0012
  and 0.033. The "limit checks add about 2e-6" holds only on the limit. An equivalence check
  gives 0.0015 and 0.043.
- **Pre-read floor.** The pre-read `test_each_control_s_pilot_offset_keeps_the_limit_check`
  requires only 0.90 per control. That admits a 4-control joint pass of 0.656, against rule (i)'s
  family 0.95 for the positives and rule (iii)'s 0.9999 per control.
- **The rule (i) scenario.** Rule (i) raises R to 1,600 when the pilot biases sit near 0.08 SD.
  If the controls then sit 0.08 SD off their limits, each passes the pre-read (0.964) and all four
  pass together with 0.864.
- **No exit.** A pre-read miss is declared "a finding before the run", but R may only rise, which
  makes the check stricter, and the tolerance may not move. So the declaration has no way out
  except redesign.
- **The cost of a false red.** A false red here takes the defect-suspect end, which removes the
  composition from `G65`.

**What the check must catch, it still catches with equivalence.** Its job is to catch a control
that is red-free for the wrong reason: a wrong sign (6.1 SD off) or a broken trim's wrong
magnitude. Equivalence about the limit catches both: pass probability 0 at 6.1 SD, 5e-26 at
0.5 SD, 1.6e-5 at 0.3 SD, and 0.16 at 0.2 SD, against 0.09 for the 5-SE check. A 0.2 SD wrong
magnitude (about 0.0027 here) is not a "fails for the wrong reason" case, and D1 already pins
the limit itself to 1e-8 or 2e-7.

**Smallest fix:**
- Replace the 5-SE leg with equivalence about the exact limit at the declared margin. The 99%
  interval of (estimate - truth - `exact_bias`) must lie within ±`bias_margin`. That is, from the
  committed columns, `bias_ci_lower - exact_bias >= -bias_margin` and
  `bias_ci_upper - exact_bias <= bias_margin`, the same instrument as a positive. Keep the sign
  leg.
- Drop `CONTROL_LIMIT_SE`.
- Size the four limit checks inside rule (i): 12 + 4 rows at `family_pass = 0.95`, each at
  least 0.90 at its pilot offset. Recompute the family rate with the controls at the same offset
  as the positives (0.0015 / 0.043 for 17 rows at 0.05 / 0.08 SD).
- Then the pre-read is the existing rule, and raising R loosens the check.

If the 5-SE form is kept instead, the minimum is:
- give the family rate at matched offsets;
- give a joint pre-read floor (four controls at least 0.95 together);
- declare what happens when a raised R fails the pre-read.

### S2 (should-fix, changes the declaration): the control-limit check never reaches the published verdict or the gate

`regenerate.py` says "A failure makes the control red". But:
- a control's `passed` is `bias_discriminated` alone (`summarize_properties` →
  `bias_role_verdicts`, `property_verdicts.py:284`);
- `PROPERTY_RULES` declares only `bias_role_rule`;
- `gating_findings` reads `passed`.

So a control that fails the limit check publishes `passed = True` in `properties.csv`. The
validation grid, which the fast suite recomputes from the committed artifacts, shows it green,
and `gating_findings` does not list it. Only the design test
`test_each_control_reads_its_exact_limit` fails. The declared end of a red control (it leaves
`G65` and returns to plan review) is keyed on a red row that the tables never record.

**Smallest fix.** Make the check a conjunct of the control verdict. In `summarize_properties`,
after `bias_role_verdicts`, AND the control rows' `passed` with the check from S1. Declare a
module `PROPERTY_RULES` entry that adds a "limit equivalent" clause for `roles("control")`. The
`FamilyRule` docstring provides for exactly this: "a module that adds a conjunct ... declares its
own in `PROPERTY_RULES`". Keep the design test as the witness of the committed table.

### N1 (nit, declaration text): D2 for a red control is undefined

D2's readings and sizing are stated for a positive's standardized bias: smallest red 0.1685, and
halves or doubles at 4n. A red control is red either for no discrimination or for missing its
limit, so the quantity D2 should read is the offset (bias - `exact_bias`) / SD at 4n. Its red
threshold is also different: under the current check it is 0.158 SD. State this in one sentence.
D2 is diagnosis only, so nothing gated moves.

### N2 (nit, fast tier, no declaration change): `node_one_only` runs iterative only

`TestMutationControls::test_a_mutated_rule_fails_the_held_hand_check` exercises `iterative` at
(0.01, 0.9). Plan section 5 says the control "fails the check for both algorithms". That is true
(probe above), but the shipped control does not show it. Either parametrize `targeting` for this
mutation or reword the claim to name the probe.

### N3 (nit, plan text only): the node-1 scope is not yet on the `G65` text

Plan section 5 says "The `G65` support row (section 3) states the same scope". Plan section 1's
"Supported rows" (plan.md:55-61) and the section 3 table (plan.md:296) do not say it yet. Add the
sentence "trim binding at node 1; later-node cap rests on the hand witness" where the support row
is written.

## Changes to the declaration

| finding | changes the declaration |
| --- | --- |
| S1 | Yes: the control rule, `CONTROL_LIMIT_SE`, the rule (i) family, the stated pass and family figures in `regenerate.py`, plan 5 and the README |
| S2 | Yes: the control verdict and `PROPERTY_RULES` |
| N1 | Yes, text only (D2 paragraph) |
| N2 | No (fast tier) |
| N3 | No (plan text) |

## Remediation (2026-11-29, cleverly-tmle 9e604b0)

| finding | outcome | where | evidence |
| --- | --- | --- | --- |
| S1 control-limit form | **adopted** | `regenerate.py` (control-limit check, Sizes, pre-read), `option_ratio_trim_hazard_properties.py` (`CONTROL_TARGETS`), design test, plan rev 6 section 5 | The check is now the positives' equivalence instrument about the exact limit: `alternative_target_verdicts` with the truth plus `EXACT_BIAS`, 99% Student interval inside ±0.25 SD. `CONTROL_LIMIT_SE` is gone. A fake-table test shows the interval equals `bias_ci_* - exact_bias` with the same margin, as the review wrote it. The sign leg stays: the design test still reads it from the committed table, and the equivalence implies it, since every limit is at least 1.5 SD from zero. At R = 1,200 a control on its limit fails with probability 1.2e-9. It keeps 0.90 up to 0.139 SD, the same reach as a positive. It catches 6.1 SD (pass 0), 0.5 SD (< 1e-28) and 0.3 SD (8.2e-6). It loosens with R: the fail probability at 0.08 SD falls from 2.6e-3 at R = 1,000 as R rises (asserted). |
| S1 rule (i) sizing | **adopted, with a consequence** | design test `replicate_rule`, `equivalence_checks`; `REPLICATES` and `PRIMARY_REPLICATES` 1,000 → 1,200 | Rule (i) now pools 17 checks: the 12 positives and the primary in the point and necessity groups, with the primary reading its twin's pilot bias, and the 4 control offsets as their own `control_limit` group. An offset from a W-blind limit is not a positive's bias about zero, so it gets its own mean. Rule (ii) applies to all 17, and the new rule (iv) is a joint 0.95 over the 4 controls. Measured: at 0.05 SD with the 1,000-draw pilot, the point group (8 + primary) needs 1,200. Rev 5's 12-positive rule kept 1,000, and adding the controls alone also needs 1,200 (`x80_rule_variants.py` in scratch `dremed2/`). So the declared R became 1,200. No pilot or verdict has been seen. Cost: about 2.4 CPU-h. |
| S1 family rate | **adopted** | design test `test_the_family_false_red`, `regenerate.py`, plan section 5 | With the controls as far off their limits as the positives are off zero, over 17 checks and 4 discriminations: **1.1e-4 at 0.05 SD and 0.0078 at 0.08 SD at R = 1,200**. At R = 1,000 the same computation gives 0.0015 and 0.043, which reproduces the review's figures (both asserted). |
| S1 pre-read floor and exit | **adopted** | design test `TestThePreRead`, `test_the_rule_is_met_up_to_the_pilot_ceiling`; `regenerate.py` pre-read paragraph | The 0.90-per-control pre-read is replaced by rule (iv), a joint 0.95 over the 4 controls (`test_the_controls_pass_their_limit_checks_together`). The old 5-pilot-SE closeness test is replaced by the positives' 0.12 SD ceiling on each control's pilot offset. Exit: below the ceiling the rule only raises R, which loosens every check. It is met by R = 4,600 with every bias and offset at 0.12 SD (asserted). Above the ceiling there is a finding before the run, which takes a red row's end (D1 to D3, then plan review). Neither R nor a tolerance moves. The pilot-rule test now reads `max(planned, rule) == REPLICATES`, so a quiet pilot cannot lower R. The pre-read tests ran on a temporary synthetic pilot summary (offset 0.03 passes; 0.16 is caught), which is not committed. |
| S2 verdict wiring | **adopted** | `summarize_properties`, `_limit_rule()` in `PROPERTY_RULES`, design test `TestTheControlVerdict` | `summarize_properties` ANDs `alternative_bias_equivalent` into each control's `passed`. `PROPERTY_RULES` is the bias role rule's clauses plus `bias_clause("limit equivalent", kind="equivalent", applies=cells(*CONTROL_TARGETS), prefix="alternative_bias", truth=target)`. On a fake table with one control 0.6 SD over, 0.6 SD under, or 6.1 SD off with the wrong sign, three things hold. First, that control is discriminated and red in `passed` and `property_passed`, and every other row stays green. Second, the declared rule's clause conjunction agrees with `passed` on every row. Third, `gating_findings`, run on a record whose artifacts are that table, lists exactly that control as a defect suspect. A 2-replicate real-fit smoke of `summarize_properties` writes the columns on all 4 controls. |
| N1 D2 for a red control | **adopted** | `regenerate.py` D2, plan section 5 D2 | D2 reads a red control's offset `(bias - exact_bias) / SD` at the run and at 4n, with the same smallest red value. At R = 1,200 that is 0.1756. D2's numbers are restated at R = 1,200: shrinking 0.953, no bias at 4n 0.005, chance red no-bias 0.953 and shrinking 0.042, false 2.5e-29. The 2,400 draws keep 0.935 at the floor R = 1,000 (asserted). |
| N2 node_one_only on one algorithm | **adopted** | `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestMutationControls::test_capping_node_1_alone_fails_for_both_algorithms` | The test is parametrized over `iterative` and `one_step` at (0.01, 0.9). Both cases pass: the unmutated check passes and the mutated one raises. Plan section 5 and the README name the new test. |
| N3 node-1 scope on G65 | **adopted** | plan section 1 "Supported rows", section 3 `_support_rows.py` row | Both sections now carry "trim binding at node 1; later-node cap rests on the hand witness". |

Validation at 9e604b0:
- `ruff format --check .` and `ruff check .` are clean. `mypy` is clean (283 files).
- The design, witness and trim-hazard tests, `test_study_provenance`, `test_study_seed_roots`, `test_registry` and `test_docs_map` give 603 passed and 21 skipped (the pilot and post-run readings).
- `test_method_evidence -k "DeclaredRules or PropertyDifferential"`: 10 passed. `test_evidence_property_helpers`: 15 passed.
- A 2-replicate primary smoke into scratch wrote 6 artefacts and a manifest.

Not run: the full or fast suite, `nox -s docs`, the pilot and the run.

Open:
- When the study registers, the property differential needs a clause-binding row for `hazard_trim_necessity`/`limit equivalent` (`tests/canonical/clause-bindings.csv`). The module is not in `_property_modules()` until registration.
