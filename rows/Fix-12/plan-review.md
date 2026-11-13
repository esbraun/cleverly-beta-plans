# Fix-12 plan review (rev 1)

**Verdict: amend then implement.** blocker 0, major 1, minor 2, nit 2.

Reviewed against cleverly-tmle `d25c4631` (`git log -1 --format=%h` -> `d25c4631`). The diagnosis
and the remedy hold: patched in at runtime, the plan's `window_arm_start` makes every estimator
exact on the probe law at order 0, and each half of the fix has its own failing witness without
it (section "Runs" below). The major finding is a test-acceptance claim that is false as written.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `markov_restriction` text, `data.py:244-265` | verified (lines 244-266); "the last k + 1 nodes" |
| `is_held_node`, `data.py:2104-2117`; `encode_assignment` copies node 1 to identity nodes, `data.py:3500-3505` | verified |
| `window_start`, `data.py:3183`; `history_design` arm start `data.py:3456`, identity skip `3458-3461` | verified |
| `with_markov_order` docstring `data.py:1286-1296`; `history_design` docstring `3448-3449` | verified |
| held design with no time-varying covariate refused, `data.py:1318` | verified (1317-1323) |
| `_window_outcome_design` `sequential.py:2729-2758`, static node adds nothing `2737-2742`, `_outcome_arm_start` `2761-2768` | verified |
| callers: retention `sequential.py:1631-1646`, treatment mechanism `2048-2055`, `2157`, `2339`, `2411`, `pooled_hazards.py:163`, `baselines.py:453-476`, `hazard.py:907-909` | verified; all call `history_design`, so all inherit. Other outcome-design users (`baselines.py:293-360`, `frequency.py:388`) go through `outcome_design` and inherit too |
| refusals: `estimator.py:8685`, `structural.py:1640`, `learned.py:528`; fold assignments refuse a window `sequential.py:4591` | verified |
| hazard path unreachable with a window on main | verified: `refuse_hazard_design` refuses any time-varying covariate (`hazard.py:2462-2477`), and a held window needs one (`data.py:1318`) |
| treatment mechanism fitted at node 1 only on a held design | verified: `sequential.py:1109`, `1191`, `1406` skip held nodes; `regimen.py:1190` makes identity nodes neither policy nor MTP nodes |
| diagnosis: censoring wrong for every regimen; outcome right at a static plan, wrong at a rule/policy node 1 | verified by the probe (`--cens`, order 0): `SequentialIPW` misses +1.14e-2/+1.29e-2/+1.21e-2/+1.23e-2 (never/always/rule/pol); `SequentialGComputation` exact at never/always (-1.67e-16), misses -7.16e-3/-2.09e-2 at rule/pol |
| remedy makes each windowed nuisance consistent under the restriction | verified on the probe law: with the remedy patched in, every order-0 cell with a correct family is <= 7.45e-13 (Runs, `fix`) |
| on a held design the remedy equals the full-history arm set | verified by reading: without an order `history_design` starts at 1 and skips identity nodes, which is what `window_arm_start = 1` gives on a held design |
| non-held designs bit-for-bit unchanged | verified by construction (`window_arm_start` = old formula when not held); but see finding 1 for the tests that mutate the old formula's source |
| no study moves | verified: only `option-markov-order` sets a window in `tests/studies`/`tests/canonical` (`grep -rn "markov_order=\|with_markov_order" tests/studies tests/canonical`), its law is non-held (`_option_markov_law.py:301`, `treatment=[f"A{t}" ...]`); `canonical_structural_nested_mean.py`'s `MARKOV_ORDERS` is that study's own law parameter; `parity.py:320` (held) sets no order |
| held + window has no support row | verified: `longitudinal_key` writes `("held", *levels)` (`_support.py:968`), G57 keys `("2","2","2","2")` (`_support_rows.py:5720`) |
| pooled censoring inherits | true but vacuous: `refuse_pooled_designs` refuses time-varying covariates (`pooled_hazards.py:85`), so pooled + held window is unreachable |
| no open next-release notes file | verified: `docs/development/` holds notes through 0.2.4 and a template only |

## Runs

Remedy patched in at runtime, no repository edit. Script (scratch, deleted after the review):
it sets `LongitudinalData.window_arm_start` to the plan's formula, recompiles `history_design`
with `first = self.window_arm_start(time)` (mode `fix`, `history_only`) and sets
`sequential._outcome_arm_start = lambda d, t: d.window_arm_start(t)` (mode `fix`,
`outcome_only`), then runs `probe_held_window.py --cens` from `/home/user/cleverly-tmle`.
Command: `.venv/bin/python patched_probe.py <mode> --cens`; all three exited 0. Order-0 rows,
errors never/always/rule/pol:

| estimator, mech/out | main (probe) | `fix` | `outcome_only` | `history_only` |
| --- | --- | --- | --- | --- |
| LTMLE cell/cell | 0, 0, +1.25e-2, +1.33e-2 | all <= 1.7e-16 | all <= 1.7e-16 | all <= 1.9e-14 |
| LTMLE wrong/cell | 0, 0, -7.31e-3, -3.54e-3 | all <= 1.7e-16 | all <= 1.7e-16 | 0, 0, **-7.31e-3, -3.54e-3** |
| LTMLE cell/wrong | +1.14e-2, +1.29e-2, +1.21e-2, +1.23e-2 | all <= 7.5e-13 | **+1.14e-2, +1.29e-2, +1.21e-2, +1.23e-2** | all <= 7.5e-13 |
| SDR wrong/cell | 0, 0, +1.24e-2, +1.27e-2 | all <= 2.2e-16 | all <= 2.2e-16 | 0, 0, **+1.24e-2, +1.27e-2** |
| SDR cell/wrong | +1.13e-2, +1.30e-2, +1.23e-2, +1.27e-2 | all <= 1.7e-16 | **+1.13e-2, +1.30e-2, +1.23e-2, +1.27e-2** | all <= 1.7e-16 |
| SequentialGComputation cell | 0, 0, -7.16e-3, -2.09e-2 | all <= 1.7e-16 | all <= 1.7e-16 | 0, 0, **-7.16e-3, -2.09e-2** |
| SequentialIPW cell | +1.14e-2, +1.29e-2, +1.21e-2, +1.23e-2 | all <= 2.2e-16 | **+1.14e-2, +1.29e-2, +1.21e-2, +1.23e-2** | all <= 2.2e-16 |

So the censoring-arm half (history_design) is witnessed by `SequentialIPW` and by
LTMLE/SDR (cell mechanism, wrong outcome) at every regimen, and the outcome-arm half by
`SequentialGComputation` and LTMLE/SDR (wrong mechanism, cell outcome) at the rule and policy.
Each half alone leaves the other's witnesses red, so check 4 passes for the law.

## Findings

### 1. major: two existing mutation controls break; the plan says they pass untouched

Section 4 item 4 says the existing pins "must pass untouched" and the code moves the arm-start
formula out of `history_design` into `window_arm_start`. Two existing tests mutate the *source
text* of `history_design` and assert that the string is there:

- `tests/unit/test_option_markov_order_witness.py:158-170`
  (`test_mutation_dropping_the_preceding_arm_fails_the_robustness_witness`) calls
  `mutated(LongitudinalData, "history_design", "max(1, self.window_start(time) - 1)", ...)`,
  and `mutated` asserts `source.count(old) == 1` (`:74`).
- `tests/unit/test_option_markov_order_design.py:75-97` (`mutant_bias_over_sd`, used by
  `test_the_shipped_mutation_lands_beyond_the_margin`, `:282-289`) asserts
  `source.count(old) == 1` on the same string.

After the change both raise `AssertionError` before the mutation runs. They fail loud, so the
targeted runs would catch it, but the plan's acceptance claim is false and the plan does not say
how to keep these two controls meaning what they mean today (the G57 study design argument in
`test_option_markov_order_design.py` rests on the second one).

Remediation: amend section 4. Retarget both mutations to `window_arm_start`, replacing its
non-held `max(1, self.window_start(time) - 1)` by `self.window_start(time)` (so the mechanism
arm window starts at `t-k` exactly as today), keep `_outcome_arm_start` unmutated in the
witness-file control so it stays a mechanism-only mutation (patch `_outcome_arm_start` to the
unmutated formula, or mutate a `history_design`-local call), and record that
`mutant_bias_over_sd(EY_NEVER)` returns the same value before and after (state the value in
progress.md). List both files among the shared-test edits.

### 2. minor: the mutation control reverts both halves at once and does not name its witnesses

Test 3 patches `window_arm_start`, which reverts the censoring and the outcome half together,
so it cannot show the plan's claim that "each half of the fix has its own witness". The claim is
true (Runs, `outcome_only` and `history_only`), but the test should show it. Test 2 also calls
all its cells "nonzero witnesses", while several are exact on main (LTMLE cell/cell and
wrong/cell at never/always: -1.67e-16 in the probe output).

Remediation: replace test 3 by two mutations. (a) Outcome half: patch
`sequential._outcome_arm_start` to `max(1, data.window_start(time) - 1)` only; assert
`SequentialGComputation` and LTMLE (wrong mechanism, cell outcome) miss by > 1e-3 at the rule
and the policy, and `SequentialIPW` stays exact. (b) Censoring half: patch `window_arm_start`
to the non-held formula while pinning `_outcome_arm_start` to 1; assert `SequentialIPW` and
LTMLE/SDR (cell mechanism, wrong outcome) miss by > 1e-3 at never and always, and
`SequentialGComputation` stays exact. In test 2 name which cells are the witnesses. In test 4
also assert `window_arm_start(t) == 1` on the held panel for every node and order.

### 3. minor: handoff gates missing from the run list

Section 4 lists targeted runs only. CLAUDE.md makes the fast suite
(`pytest -q -n auto --dist loadgroup`) the handoff gate and requires `nox -s docs` before
handoff. That run matters here because the change adds a public method to `LongitudinalData`
whose numpydoc docstring the docs build checks.

Remediation: add both runs to section 4.

### 4. nit: docstrings and comments missed from section 3's list

`_outcome_arm_start`'s docstring (`sequential.py:2762-2767`, "It is ``max(1, t-k-1)``") and
the inline comment above the arm loop in `history_design` (`data.py:3454-3455`) become
incomplete on a held design. `LongitudinalTreatment`'s `markov_order` entry
(`study.py:1191-1194`) stays true but could name the held arm.

Remediation: add them to section 3's docstring list.

### 5. nit: study limitations page does not name held designs

`docs/technical-reference/method-evidence/option-markov-order.md:160-166` lists what reads
experimental under a window, and a held design is not on that list, although its key
(`("held", ...)`) keeps it off G57. One clause there ("a held treatment") would match section
1's "stays without a row". This is optional: the support key, not the page, decides.

## Checks with no finding

- Theory (check 2): the diagnosis holds (Runs). Keeping the held arm is the right remedy. On a
  held design the arm of every window node *is* `A_1` (`treatment_name`, `data.py:2102`), so
  the declared restriction keeps it. Refusing would remove a well-posed composition. Keeping
  `L1` as well would change what the order means on held designs only, and `baseline=` already
  does that. For a rule `d(W, L1)`, fitting among followers conditions on an event that is a
  function of the full history, so under the restriction the windowed regression equals the
  full-history one at the rule arm. No influence-curve, targeting or linear-remainder question
  arises.
- Completeness (check 3): every window consumer goes through `history_design` or
  `outcome_design` (`grep -rn "window_start\|_outcome_arm_start\|is_held_node" src`). Policy and
  history frames keep the full history. Fold assignments refuse a window. Pooled censoring and
  the hazard path are unreachable. Tilt nodes become policy nodes via `with_tilts`
  (`ipsi.py:180`). MTP nodes are policy nodes (`regimen.py:1214-1218`). No study or committed
  artifact uses a held window.
- Studies (check 5): "none" is consistent with `testing-strategy.md:70` ("regenerate every
  registered row that evaluates the path"): no registered row evaluates a held window, and the
  non-held path is unchanged. Module hashes in the G57 manifest are not gated (CLAUDE.md).
- Docs (check 6): the page list is complete apart from findings 4 and 5.
  `scope-and-refusals.md:359`, `validation-grid.md:150`, `evidence.md:497-501` (lmtp parity,
  non-held) and `parametric-gformula.md`/`structural-dynamic-effects.md` (refusals) stay true.
  `user-guide/longitudinal.md:918` "the last `k` nodes" is wrong today, and the plan fixes it.
- Open questions (check 7): (1) no study, agreed. (2) do not keep `L1`, agreed, with the
  `baseline=` sentence in the user guide.
- X70 overlap (section 7): correctly flagged; the reconciliation is X70's or the second PR's.
