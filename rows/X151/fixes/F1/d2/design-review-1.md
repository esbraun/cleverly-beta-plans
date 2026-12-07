# X151-F1 D2 design review 1

Reviewer: Opus (medium), 2026-12-07. Plans head `33ccb216` (brief), run pin `RUN = 9ac1fd41`.
Read: `plan.md` rev 5.1 (sections 3, 4 and 8), `plan-review-3.md` with its remediation table,
`d2/declaration.md`, `brief.md`, `smoke.md`, `cells.py`, `d2.py`, `family.py`, `rules.py`,
`d2_select.py`, `test_d2_select.py` and `truths.json`, checked against `d1/d1_select.py` and
`d1/truths.json`.

Checks I ran, all on smoke seeds `review1:` with cleverly at `7fec4e78`:

- `test_d2_select.py`: 5 passed.
- `d2.py run --smoke --reps 400` on `ctk4_equal40`, `ltmle_iid_giant0.5`, `re+_fewlarge` and
  `iid_w10_equal100`, then `d2_select.py --allow-partial`.
- `--reps 1000` on `ct_geom_J50`, `re_lnorm1_J30`, `ct_lnorm1_J30` and `ct+_lnorm1_J30`.
- A seed-collision check: none of the 61 `crc32("d2:" + cell)` values equals any D1, `fable:`,
  `pilot2:`, `pre2:`, `d2smoke:` or `cmc:` value.
- `d2.py plan`: the shards are 416 and 415 units, with loads of 101,690 and 101,590.

No file other than this one was changed.

**Verdict: run after fixes.** Findings 1 and 2 are code fixes in `d2_select.py` only. They need no
refit and no new smoke of the fits. Because the rule must be committed before the first replicate,
they move `RUN`, and the brief's pin moves with it.

## What holds

- **Laws and truths.** Each cell's law matches plan section 4. The D2 ATT truth for `mix6`,
  `mix30` and `attc` is 0.144608, equal to the ATE. That value is correct:
  - under these laws the propensity reads only cluster membership;
  - membership is independent of W;
  - the outcome has no cluster term.

  So A is independent of (W, Y^a), and ATT = ATE. D1's 0.144098 was the covariate-propensity
  ATT. Every other truth equals D1's.
- **Seeds.** They are fresh against D1 and every earlier prefix. They are deterministic per
  (cell, rep) and do not depend on the shard. Learners take `random_state=rep`, as in D1.
- **Checkpoints.** A unit file is written to a temporary name and then renamed. A restart skips
  every existing unit. The restore copies only `.npz` files. `__pycache__` is git-ignored, so the
  run guard's clean-tree check survives the imports.
- **Shards.** The shard split is balanced to 0.1%.
- **Replicate counts.** The total is 207,600, matching the declaration. Raised cells at the
  lower end of their shares reach 400 supported replicates. In the smoke:
  - `ct_lnorm1_J30` ATE share 0.120, so about 480 at R = 4,000;
  - `ct+_lnorm1_J30` share 0.115, so about 640 at 5,600;
  - `ct_geom_J50` arm means share 0.067, so about 536 at 8,000.
- **Thresholds.** Every threshold equals D1's: G1 0.93, 1.07 and 0.92; finite-sample red at
  0.95; 2(b) 0.935 and 0.93; rule 1 99% and 1e-12; rule 3 [0.96, 1.09]; ties 2 and 2%;
  B = 2,000. No floor moves. (D-b) and (D-f) are the only removals from the gates. Both are
  declared and counted (17, and 6 or 3), as plan-review-3 finding 4 required.
- **Controls.** Every control has something to measure. A control that does not fail is
  declared as printed, named in rev 6 and selection-neutral. The `V0 for V3` mutation fires on
  its target (SE ratio 0.891, 99% interval 0.814 to 0.987), and so does `the df gate removed`
  (coverage 0.907). The F3 mutation is candidate 3, which is sized to be read.
- **Stored fields.** Every candidate and G4 mutation reads only stored scalars: `Ktest_css`,
  `K0_css`, `Krho_ik_V3`, `raw`, `Kmass_css`, `Karm_css`, V3, V0, `I`, `pw`, `fp`, `kt_branch`
  and the library row. Dropping the per-cluster sums loses nothing that is declared.
- **The brief.** It is mechanical and complete:
  - the full commit pin, the exact commands, checkpoints and restore, and relaunch-once;
  - per-shard result branches;
  - the keepalive rule: foreground sleep-and-check, never end the turn, with fallbacks;
  - resume after a restart, hourly pushes, and runner permissions limited to committing outputs,
    with no change and no rerun to alter a result.

## Findings

1. **Major. `d2_select.py`, `main` and `load`: `--allow-partial` bypasses the decisions guard.**
   With `decisions.json` unset, `--allow-partial` skips both the refusal and the provenance
   check. A merged, complete `d2:` directory then prints every verdict under every option of
   (a) and (b) before Eric's answers are committed. The declaration says the script "refuses a
   full selection while it is unset", but only the flag's name enforces that.

   **Fix:** while (a) or (b) is unset, refuse whenever any loaded unit's `seed_prefix` is `d2:`,
   so that partial reads work on smoke seeds only. Add a test.

2. **Major. `d2_select.mutation_readings` and declaration reading 5: the `no condition` mutation
   cannot fire at its witness.** At `ltmle_iid_giant0.5`, the lead without the condition reads
   `supported` in 0.930 of replicates (372 of 400). It does not reach 1.0, because the arm count
   from Ktest's fallback rounds below 4 in some draws. Below 95%, reading 5 tests only the
   anti-conservative clauses. The mutation's target failure is the SE ratio of 1.22 that section
   8 cites, which is on the conservative side. The smoke reads SE ratio 1.232 (1.111, 1.381),
   coverage 1.000, and `fires: NO`. D2 is the declared source of section 8's G4 powers, so it
   would report this control as dead.

   **Fix:** for supported shares from 0.5 to 0.95, read section 8's G1 over the supported
   replicates, with both sides of the band. Print the clause that fired.

3. **Minor. Section 8's G4 table, and the same printout: the `raw J` and `total mass` mutations
   at `ctk4_equal40` fire for the wrong reason.**
   - The smoke reads coverage 0.925 (0.885, 0.955) and SE ratio 1.62 (1.42, 1.84). The mutation
     "fires" on the conservative, fixed-size SE ratio, not on the under-coverage it targets.
   - `Tw` rejects in 0.375 of ATE draws, so section 8's "where the gate moves nothing" is false.
   - D1's 0.895 had no gate, so it is not this mutation's reading.

   **Fix:** this is the same printout as finding 2. Section 8 should set the power from the
   coverage clause.

4. **Minor. Plan section 4, "Expected outcome": the raised R also raises the power on the other
   readings of the raised cells.**
   - At `ct_geom_J50` ATE, about 7,400 replicates are supported.
   - At `re_lnorm1_J30` ATE, about 14,800 are supported, at a share of 0.93 to 0.94, close to
     the 0.95 switch to 2(a)/G1.

   The smoke reads coverage 0.959 and 0.962, so the risk is low. **Fix:** name these readings in
   the expected outcome. No threshold change is needed.

5. **Minor. Plan section 4, "Expected outcome": the joint pass probability of the lead is not
   stated.** It is at most about 0.35, from `ct_geom_J50` EY0 alone. With EY1 and the
   `iid_giant0.3` margin it is about 0.2 to 0.35. The smoke reads EY0 and EY1 at 0.925 on 67
   supported draws. **Fix:** state that "none passes" is the likelier outcome.

6. **Minor. `d2_select.load`: the recorded commit is not checked against the pin.** The function
   checks that every unit carries a single plans commit, but not that the commit is `RUN`.
   **Fix:** compare it with the pinned hash.

7. **Minor. Brief section 6: the push cadence is ambiguous.** "First push at about 30 minutes"
   does not match "after every 12th poll". **Fix:** say "after the 6th poll, then every 12th".

8. **Minor. `rules.MUTATIONS` comment: the docstring does not match the tuples.** It promises
   "the witness R", but the tuples do not carry it. **Fix:** cosmetic.

## Remediation

Applied 2026-12-07 by the implementer (Opus, medium). Code fix `f66e5f82`, which is the new run pin
`RUN = f66e5f82870c2e741aad21d314944d464a3e9c1c`. The brief's pin and the declaration's run commit
moved to it in `5e35eaa3`. `test_d2_select.py`: 8 passed (3 new). Smoke on seeds `remed1:` at
cleverly `7fec4e78`: `ctk4_equal40`, `ltmle_iid_giant0.5`, `re+_fewlarge` and `iid_w10_equal100`
at R = 400, read with `d2_select.py --allow-partial`. The run guard was re-run on a clean detached
checkout of `f66e5f82` (shard 1/2, not `--smoke`). It printed `plans_dirty: False`, the pinned
commit, cleverly `7fec4e78`, `src` clean and seed prefix `d2:`, and it started. I stopped it after
its first unit, and deleted that unit file and the checkout unread.

| finding | fix | where |
| --- | --- | --- |
| 1. `--allow-partial` bypasses the decisions guard | `check_provenance` refuses any read that loads a `d2:` unit while (a) or (b) is unset, `--allow-partial` included. Smoke prefixes still read. Checked by a test and by a 10-replicate `d2:` smoke unit, which was refused | `d2_select.py`, `test_d2_select.py`, declaration "Decisions" |
| 2. `no condition` cannot fire at its witness | At a supported share of 0.5 to 0.95, a mutation is read by section 8's G1 over the supported replicates, with both sides of the band (`g1_clauses`). Every line names the clauses that fired. Smoke: supported 0.927 (371), SE ratio 1.295 (1.157, 1.446), **fires: SE ratio lower end > 1.07 (too wide)** | `d2_select.mutation_readings`, declaration reading 5, plan sections 4 ("Printed with the table") and 8 (G4 text and row) |
| 3. ctk4 `raw J` and `total mass` fire for the wrong reason | Section 8's rows now state that `Tw` rejects in about 37.5% of ATE draws, so the gate does move the df. They state that both mutations fire on the too-wide side as well as on coverage, and they set the declared power from the coverage clause. D1's 0.895 is marked as not this mutation's reading. Smoke: coverage 0.900 (0.855, 0.935), SE ratio 1.561 (1.378, 1.783). It fires on the too-wide, coverage-lower and coverage-upper clauses, and the printout names each one | plan section 8, declaration reading 5 |
| 4. Raised R adds power on other readings | Expected outcome names `ct_geom_J50` ATE (about 7,400 supported) and `re_lnorm1_J30` ATE (about 14,800, at a share of 0.93 to 0.94, near the 0.95 switch). It gives 2(b)'s failure probabilities there at true coverages of 0.92, 0.925 and 0.93, and the smoke's 0.959 and 0.962. No threshold changes | plan section 4 |
| 5. Joint pass probability not stated | Expected outcome states that the lead's overall pass probability is about 0.2 to 0.35, with `ct_geom_J50` EY0 capping it near 0.35, and that "none passes" is the likelier outcome | plan section 4 |
| 6. Recorded commit not checked against the pin | `run_pin()` reads brief.md's `RUN=` line. Every `d2:` unit, and every unit of a full read, must record that commit, clean, at `7fec4e78`. Checked by a test | `d2_select.py`, `test_d2_select.py` |
| 7. Push cadence ambiguous | Section 6 now says: push after the 6th poll (about 30 minutes), then after every 12th poll (at most 60 minutes), and once at the end, each push carrying every checkpoint and the partial log. The keepalive paragraph says "at least hourly, and once at the end" | `brief.md` |
| 8. `rules.MUTATIONS` comment | The comment now matches the tuples. D2 reads each witness at the cell's own R | `rules.py` |

The thresholds are unchanged. The mutation reading changed before the first replicate, and it is
declared. It is not a gate of D2.
