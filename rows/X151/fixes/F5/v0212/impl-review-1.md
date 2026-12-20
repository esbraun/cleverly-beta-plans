# X151-F5 0.2.12: implementation review 1 (steps 5a and 5b)

2026-12-20. Adversarial review of:

- the library diff `8e45c131..1fb0aea1` on cleverly-tmle `claude/x151-f5-v0212`;
- the harness `d2_select.py` and `impl-notes.md` on this branch (`claude/x151-f5-v0212-harness`);
- measured against `plan.md` rev 4.1 with its reviews 1-4 and the decided cards O-1 to O-6.

Unless a finding says otherwise, library paths are relative to the cleverly-tmle root, and
harness lines are in `rows/X151/fixes/F5/v0212/d2_select.py`.

**Harness version.** Harness line numbers refer to `d2_select.py` at `224cd59`, the version this
review read. While the review was being written, `796a011` landed on this branch. It:

- sets `W_heavy` `sig` to 0.9;
- adds gzip unit checkpoints and a DRAFT runner brief;
- raises C's cap to 76.

From its parity-known section on, it moves the line numbers by about 40-80. I have not re-read
it, so S9 and m6 may be partly addressed there. Check them against `796a011`.

**Verdict.** The library's formulas match the plan:

- C2, the count floor, c_S, the df cap and its scope, constant weights, C3 with the ATT residual
  part, and K0, T and K1 with the t penalty priced once;
- the I11 and I12 fixes are correct.

The harness's selection rule is not yet the plan's rule:

- the owned-clause forecasts do not compute what 5.5 defines;
- several eligibility conditions of 5.6 (a) and (d) are missing.

**Neither may run 5c or select until the two blockers and the harness majors are fixed.** On the
library side, the I10 witnesses leave six compositions untested, and one longitudinal engine falls
through unlabelled.

Counts: **2 blockers, 6 majors, 11 should-fix, 10 minors.**

## What I ran

All runs used a sparse worktree at `1fb0aea1` with the canonical artifacts left out, except
`sparse_arm_support`.

**Targeted tests:**

- `test_arm_leverage_derived.py`, `test_arm_leverage_compositions.py`, `test_arm_leverage.py` and
  `test_sparse_arm_support.py`: 100 passed and 1 failed. The failure is
  `test_the_committed_record_passes_every_gate_at_the_library_pins` (see M6).
- The edited shared modules (`test_rule_and_intervention_declarations.py`,
  `test_support_label.py`, `test_composite_missing_data.py`, `test_longitudinal_msm.py`): 487
  passed.

**Deliberate mutations.** Each was reverted after its run.

| mutation | where | result |
| --- | --- | --- |
| `weighted = False` in `arm_counts` | `_arm_leverage.py` | caught |
| log-OR gradient set to 1 | `_arm_leverage.py:364` | **survives**: 75 passed (S4) |
| return the report unchanged for every composition except regimes and incremental | `tmle.py:5165` | **survives**: 229 passed over the compositions, arm-leverage, composite-missing-data and support-label modules (M4) |

**Not run:** `nox -s docs`, because the disk is nearly full. The implementer did not run it
either.

## Checks 1-9 at a glance

| check | result |
| --- | --- |
| 1. formulas | Match the plan: `ArmLeverage.factor`, `arm_leverage`, `LeverageCorrection.df`, `cluster_arm_allowance`, `_record`, `_gradient`, `ratio_contrast`'s slopes, the ATT blocks. Small departures: m1, m2 |
| 2. switches | The hook re-runs `with_arm_leverage` under each candidate's shape, κ, scope and b, and `constants()` sets all four on `_arm_leverage`. Floors are post-processed from `c_lab` plus `conc`. `ARM_LEVERAGE_EXACT` is toggled only by `parity-s`; the selection relies on the library default (see M6). The shipped-candidate parity flag `cp` guards the hook's reach. Silent fallbacks: S5 |
| 3. shipped defaults | b = 0, κ = 2.42, bracket, scope "weighted", F 20, F_att 24, F_is 160 and k_min 20 are as the plan says. `ARM_LEVERAGE_EXACT = True` departs from "today's defaults unchanged" (M6) |
| 4. I10 labels | Every TMLE composition is either corrected or labelled, and continuous treatment is documented as exempt. Gaps: `ContinuousLongitudinalTMLE` and IPSI (M5); the riesz and zero-count fallthroughs (S1) |
| 5. I11, I12 | Correct (`multiplier.py:1693`, `replicate.py:726`). The witnesses pass and fail their mutations |
| 6. witnesses | C2, the count floor, the cap, one t penalty, C3, K1, continuity, I11 and I12 are real. The labelled compositions (M4) and the OR gradient (S4) are not covered |
| 7. shared tests | No threshold is lowered and no skip or xfail is added. The pins are justified. Two tests suppress the new label without witnessing it (S11). PINS are edited ahead of the record (M6) |
| 8. docs | Accurate, apart from m1 and m2. The roadmap F44 (e) text is stale (S10) |
| 9. harness | B1, B2 and M1-M3 (below) |

## Blockers

### B1. The owned-clause forecasts are not plan 5.5's

**Where:** `d2_select.py:1806-1848` (`_owned`). These forecasts feed preference (i), the first
ranking criterion.

Plan 5.5 asks for a dev plug-in forecast of each clause of the owning verdict **at the owning
study's registered R**, mirrored for upper clauses. A red counts as cleared only when every
clause forecasts at least 0.90. The code departs from that in five ways:

- **The upper clause.** `p_up = Φ((upper − ratio)/sb)` (line 1840) is P(point ≤ 1.07). The
  clause is "99% upper end ≤ 1.07", so the forecast must include the 2.576·SE_R margin, as
  `_plugin` does for the lower end. As written, a cell sitting at 1.05 reads about 0.75-0.9,
  when it should read near 0.
- **The SE is not rescaled.** `sb` is the dev bootstrap SE at n ≈ 600, not scaled to the study's
  R. The docstring says it is scaled; the code does not do it.
- **The coverage clause is a point check.** `p_cov` is 1 if coverage ≥ 0.92, else 0 (line 1841).
  That is not a forecast and not the owning clause.
- **I6's own clauses are missing.**
  - Its coverage is gated on both sides, (0.92, 0.98), and the upper side is never read.
  - Its SE-ratio clause is the 99% interval within [0.93, 1.07], and the lower bound 0.93 is never
    read.
  - That is the case plan 5.5 names: a candidate that clears I6 on the SE ratio while it turns
    the coverage red.
- **I7's coverage clause is missing.**

**Fix.** For each owned red, encode its owning verdict's clauses as `(statistic, side, bound)`.
For each clause, compute the probability that it passes at the registered R, using the same
machinery as `_plugin` and `p_coverage`. For an upper clause, mirror the formula:
`Φ((bound − r)/(sd·√(n/R)) − 2.576)`. Read I6's 0.93 and 0.98 sides as well. A red is cleared
only when every clause is at least 0.90. Use the owning study's ratio function (see S7). Add a
unit test on synthetic readings, in which:

- a cell at ratio 1.05 with SE 0.01 is **not** cleared;
- a coverage of 0.985 fails I6.

### B2. Several eligibility conditions of 5.6 (a) and (d), and step 4, are missing

**Where:** `evaluate` (`d2_select.py:1573-1652`) and `select` (`:1851-1928`).

**Missing:**

- **Block H validity bars.** `_owned` creates `validity_fails` (line 1817) and never appends to
  it, so block H has no coverage or SE/SD bar. Plan 5.5 puts the validity bars on S′, W **and H**.
- **The unaffected-rise bar.** `UNAFFECTED_GAP` and `UNAFFECTED_RISE` are defined (line 1379) and
  never used.
- **Control share, rule 3′ (a).** Absent.
- **Control width, rule 3′ (b).** Absent: the `iid_equal100_noid` width-multiplier median must be
  ≤ 1.02 and its 90th percentile ≤ 1.06.
- **(d): the sized sparse-arm-support run at most 28 core-h.** Absent. N per cell is sized in
  `b1`, but no cost is summed.
- **Step 4: D7's witness rule at the final constants.** Absent. The `select` docstring claims it.
  `d1_select.d7` exists and is not called.

**Fix.** Add each one, reusing `d1_select`'s unaffected and control logic (`d1_select.py:734-790`)
and `d1.d7`. Run the block H validity bars (5.5 coverage and SE/SD) on every H reading inside
`evaluate`. Sum the sized N × the per-draw cost from the smoke against 28 core-h. Each one adds
to `fails`.

## Majors

### M1. Preference (i) counts the wrong units

**Where:** `select.cleared`, `d2_select.py:1870-1878`, with `_block_c`, `:1747`.

- **I3 and I5 are not counted.** Plan 5.6 (i) lists I3, I5, I6, I7 and I9, and I1 once per J-band.
  - I3: the Q3 package floors, read on C-c.
  - I5: C-f's `cluster_robust` cell with its IID control.
- **A spurious "40+" J-band is counted as an I1 band.** Neither `_fv_cells` (C-d) nor C-f puts `J`
  in `spec`, so `j = cell.spec.get("J") or 0` is 0, and `_band_of(0)` returns `"40+"`.
  - C-d, C-f and C-e's J ∈ {40, 44} cells therefore form one extra band, and that band can add a
    cleared red.
  - C-d's real J (4 to 20) is lost from its band.
- **I1 band clearing reads cells that hold no ledger key.**
  - It requires every family and estimand in the band to read 99% upper ≤ 1.20.
  - That includes the `*_fixed_bounds` families, which read 1.8-2.48 and carry no ledger key
    (plan I1), and the known-g and control families.
  - No candidate can then clear a J ≤ 10 band, so (i) cannot rank on I1 at the bands that matter.
- **I1 is read on dev ends, not forecast.** I1 uses the dev 99% upper end, not a forecast at the
  owning study's R (5.5 owned clauses). The IID control's clause is not read.

**Fix:**

- Give C-d cells `J = cell.clusters`.
- Exclude C-e threshold cells and C-f from the I1 bands.
- Count I5 from C-f on its own clause.
- Count I3 from C-c on the floor table's clause.
- Restrict I1 to the families and estimands that hold ledger keys: build the set from
  `red_cells.CLAIMS["X151-F5"]`.
- Use the B1 forecast machinery for every clause.

### M2. Unread validity cells pass by default

**Where:** `_block_c` at `d2_select.py:1798`, `select`, and `run`'s cap-stop file at `:1124-1126`.

- Plan 5.6 (m4-1): if a cap stop leaves a validity cell unread, no candidate is eligible on that
  band, and the selection returns to review.
- The code fails a band only when `n >= MIN_READ`. A band with n < 200 is skipped silently and is
  not listed as unread.
- `select` never reads the `cap-stop-*.json` files.
- `evaluate` lists unread readings for S/W only.
- Plan 4.4 says a rung whose in-sample reading has fewer than 200 supported fits cannot be
  selected. The F_is rung loop at `:1919` treats unread readings as passes.

**Fix:**

- Collect every validity band with n < 200 into `unread`.
- Read the cap-stop files and list the cells they name.
- When either list is non-empty, mark every candidate ineligible on that band, and set
  `chosen_by` to "return to review".
- In the F_is loop, skip a rung whose in-sample group is unread.

### M3. The stratum and band bars read a different population from the plan and probes

**Where:** `d2_select.py:1584-1630`.

The plan's "clustered stratum" is "supported fits with c_fac < F ≤ c_lab, pooled per group". The
probes that set its numbers (`probes/sel2.py:66-75`) read a narrower population:

- cross-fit **bar** cells only;
- **clustered, non-control** cells only (`e["id"]`, not `iid_` or `ct_`);
- the arm and contrast groups only.

`evaluate` reads every S′ and W reading:

- unclustered cells, where the ATT's first-order c_fac (the reweighted arm) is below its pooled
  c_lab by construction, so every unclustered ATT near the floor enters an "att stratum" that the
  plan never defined;
- in-sample cells;
- controls.

The near-floor bands likewise pool every reading, not the bar cells.

**Fix.** Restrict the stratum to supported fits of clustered, non-control, cross-fit bar cells in
the arm and contrast groups. Restrict the bands to the D-F18-2 bar readings (`d1.bar_readings()`),
as `sel2.py` does.

### M4. The I10 witnesses cover only regimes, incremental and LTMLE

**Where:** `tests/unit/test_arm_leverage_compositions.py`, against `tmle.py:5138-5281`.

Plan 2.1 and 8.2 require a witness for each labelled composition:

- learned rule;
- policies;
- MSM;
- effect modification;
- treatment observation;
- intermediate value.

Each witness is a sparse-arm fit that is labelled and a balanced fit that is not, plus a mutation
that returns the report unchanged and fails the test.

None exists. I mutated `_leveraged` to return the report unchanged for every composition except
regimes and incremental. All 229 tests in the compositions, arm-leverage, composite-missing-data
and support-label modules still pass.

The two compositions with their own count logic are untested end to end:

- treatment observation: the divisor `P(Δ_A = 1 ∣ W)` and the rows `treatment_recorded`;
- the intermediate value: `P(Z = z ∣ A, W)` and the rows at Z = z.

**Fix.** Add the six witnesses, each with a sparse fit and a balanced fit. Add the early-return
mutation for each, and check the count against a hand computation on the two compositions with a
divisor.

### M5. `ContinuousLongitudinalTMLE` falls through unlabelled

**Where:** `src/cleverly/survival/longitudinal.py:631`.

- It is a longitudinal TMLE over regimens of a discrete treatment, which O-6 decided to label.
- It neither calls `with_arm_leverage` nor gets `sparse_history_labels`.
- `docs/technical-reference/inference.md:425` names only "`LTMLE` and SDR".
- Longitudinal `IPSI` (`estimator.py:12615`, `_estimator = "ipsi"`) is also outside
  `_SPARSE_HISTORY_ENGINES`, although the cross-sectional incremental composition is labelled.
- Neither exemption is stated in the plan or the docs. That is the silent fallthrough check 4
  forbids.

**Fix.** Do one of the following:

- label `ContinuousLongitudinalTMLE` from each regimen's Kish count of `w/∏g`, and IPSI from the
  smallest arm count, as `composition_count` does;
- or name both in `inference.md` and plan 2.1 as exempt, with the reason.

Add a witness for whichever is chosen.

### M6. `ARM_LEVERAGE_EXACT = True` and the edited PINS turn the fast suite red

**Where:** `src/cleverly/_inference_status.py:208`, `tests/studies/sparse_arm_support.py:270-279`
and `tests/unit/test_sparse_arm_support.py:358`.

- Plan 5.2 says 5a works on the F18 branch "with today's defaults unchanged". Section 7 says
  "Nothing in step 5 changes a shipped default until 5e".
- With the derived factor on by default, every sparse-arm interval moves now.
- `PINS` is edited to describe constants that the committed registered record was never run
  under. `test_the_committed_record_passes_every_gate_at_the_library_pins` therefore fails, which
  I confirmed.
- That leaves the fast suite, the handoff gate, red on the branch until step 7.
- The harness relies on the default being True. `constants()` never sets `ARM_LEVERAGE_EXACT`,
  only `parity-s` sets it to False.

**Fix:**

- Ship `ARM_LEVERAGE_EXACT = False` until 5e.
- Restore `PINS` to the record's constants (the three keys can stay, with `ARM_LEVERAGE_EXACT:
  False`).
- Have `d2_select.constants()` set `ARM_LEVERAGE_EXACT = True` explicitly for every candidate,
  and have `SHIPPED` and the `cp` parity read under that setting.
- Flip the default and the PINS together at 5e, in one commit with the regenerated record.

If the row thread instead decides that C2 ships now (plan 4.6 item 2 reads "replace the bounds
outright"), record that as a plan amendment and an owner decision. The fast-suite red still needs
a disposition.

## Should-fix

| id | where | finding | fix |
| --- | --- | --- | --- |
| S1 | `_arm_leverage.py:569`; `longitudinal/estimator.py:5170` | `composition_count` returns `inf` for a riesz or unfitted propensity, so the composition is **unlabelled**. The arm path labels the same case with `UNCORRECTED_ARM_REASON`. `sparse_history_labels` skips a history with `effective_n` ≤ 0 or nan (`on_degenerate=0.0`), so a history no row follows is unlabelled | Return `nan` and label unconditionally with `UNCORRECTED_ARM_REASON` when no mechanism is exposed. Treat `effective_n` 0 as below the floor and nan as "no count", which is labelled |
| S2 | `_arm_leverage.py:571`; `tmle.py:5225-5281` | Policies read every arm. Plan 2.1 says "arms with policy mass", so a policy that never assigns the sparse arm is labelled. The learned rule's count reads all followers, not "the rows that follow the rule in the evaluation folds" | Pass `arms=` with the arms that carry positive policy mass. Read the learned rule's followers per evaluation fold. Or amend plan 2.1 to say why every arm is read |
| S3 | `tmle.py:638-644` | `_targeted_outcome` takes the `mean` group's targeted fit for every estimand. The ATT and ATC residual parts R_a therefore read the mean group's residuals, not their own group's. `test_the_att_residual_part_...` checks against the same object, so it cannot see this | Pass each group's targeted fit, and let `arm_counts` choose by stem (att → `att`, atc → `atc`, else `mean`). Make the witness compute e from `result.fluctuations["att"].targeted` |
| S4 | `_arm_leverage.py:363-364` | The log-OR gradient 1/(μ(1−μ)) has no witness. The mutation to 1 survives the suite | Add an `or` assertion beside `test_the_log_risk_ratio_reads_gamma_one_over_mu`, and a post-fit `ratio_contrast(kind="or")` check |
| S5 | `d2_select.py:1418-1421`, `:1697-1705` | `candidate_record` and `c_reading` fall back to the **shipped** row whenever a candidate key is absent (`-`), and `candidate_record` also does so when `cp` is false. Block C records no b sweep, so `b_reported` silently reads K0 2.42 at b = 0 for block C | Return "unread" for an absent key. Restrict `b_reported` to S′, W and H, and list the `cp`-false records per candidate in `select.json` |
| S6 | `select`, `d2_select.py:1851-1928` | The 5.6 and 5d outputs are missing: over-width shares, max-weight-over-ceiling quantiles, C2's first-order error, s_R and c_S/s_R², the band-forecast keys (J = 5 and 7, the strata `drtmle_known` keys, the 40 jackknife keys as unpaired), the J ≤ 6 clause-2 forecast that triggers O-2, and preference (iii), which is a constant `0` placeholder at `:1894` | Add each to `select.json`. Implement (iii) from `b1`'s sized N over declared R |
| S7 | `d2_select.py:1831-1838` | The owned readings use `sparse_arm_support`'s `se_ratio` and `supported`, not the owning studies' clause functions (case-control, learner-assessment, C-TMLE). They read every estimand in the cell's truth table, not the owned ones | Call each owning study's verdict function on the records, or document its equivalence. Restrict to the owned estimands: I6 ate, ey1 and rr; I7 ate; I9 ate; I8 `ate` and `rr[low vs high]` |
| S8 | `d2_select.py:1917-1919` | When no grid value passes, the floor steps fall back to the shipped F, F_att or F_is silently | Record "no passing value" and set `chosen_by` to "return to review" |
| S9 | `d2_select.py:419, 425`; `impl-notes.md` | `W_heavy` reads c_S 3.2/7.8/9.3 (min/median/max) and `W_heavy_cl` 4.1/6.7/10.2. The target is 8-15, and the cap binds only above c_S = 6. This is a known open item, but it blocks 5c for block W | Tune `sig` (and `lo`) on more than 6 draws so that the median c_S is about 10 and the 10th percentile is above 6, then record it in the run brief |
| S10 | `docs/roadmap.md:2849-2858`; `nox -s docs` | F44 (e) still says the correction and the label "read neither" the compositions | Rewrite (e) to say what is now corrected, labelled and exempt, and what stays open (a derived count and a study). Run `nox -s docs` and `python -m tests.docs_impact` before the library PR |
| S11 | `tests/unit/test_support_label.py:820`; `tests/unit/test_composite_missing_data.py:1376` | Both tests now suppress the new label with `without_sparse_arm_label`. The shipped behaviour (the MSM binary twin and the unguarded composite fit are now labelled) is not witnessed anywhere, and "still reads supported" describes a counterfactual | Keep the fixture, rename the test to say the floors are lifted, and add a sibling assertion that the shipped fit reads `sparse_arm_plugin` with `UNCORRECTED_ARM_REASON` |

## Minors

| id | where | finding | fix |
| --- | --- | --- | --- |
| m1 | `influence.py:1579-1591`; `inference.md:273` | A concentrated weighted arm adds `cluster_term / max(c_S, 2)`, not the term at c = 2. The docs say the factor is "held at 3 + b" and do not mention the clustered term | Use `/ ARM_LEVERAGE_COUNT_FLOOR` when concentrated, and say "3 + b plus the clustered term at c = 2" in the docs |
| m2 | `inference.md:273` | "Degrees of freedom at 1" holds for clustered fits. An unclustered concentrated fit reads max(1, 5) = 5 through `_leverage_arm_df` | Qualify the sentence: "1 on a clustered fit; the unclustered floor of 5 still applies" |
| m3 | `influence.py:3324-3331` | `_contrast_arms` deduplicates arms by the **values** of their pieces. Two distinct arms with equal floats (a residual that is unread or equal) merge, and their gradients cancel | Key on an arm identity: carry the arm code (or `id`) on `ArmLeverage` |
| m4 | `_arm_leverage.py`, T shape; `test_arm_leverage.py` D6 test | T now reads c_lab, not D6's `row_factor_count`, so T ≠ D6 A1 on the ATT and ATC. The plan calls T "D6 arm A1" | Note it in plan 4.2 and in `impl-notes.md` |
| m5 | `d2_select.py:94` | `TIE_ORDER` puts "none" (κ = 0) last, but "then the smaller κ" puts it before K0 1.21 | Put "none" before `K0_1.21`, or state the intended order in the plan |
| m6 | `d2_select.py:1115-1116`, `:1049` | Each unit's budget is `(cap − used)/jobs`, so a batch of 2·jobs units can spend up to twice what remains. Units that break on budget are not listed in `cap-stop`. In practice the overshoot is bounded by one batch | Pass `(cap − used)/len(batch)`. Append partially-run units to the stop list |
| m7 | `d2_select.py:1603` | The width guard subtracts 1.28 × the **SE ratio's** SE, not the width ratio's | Bootstrap the width ratio, or scale `ratio_se` by `width_ratio/ratio` |
| m8 | `impl-notes.md`, "S′ against S" | The parity on A3 and A3_0.12 is not bit for bit (5.7e-13), as plan 5.3 asks | Record the accepted tolerance in plan 5.3, with the summation-order reason |
| m9 | `influence.py:1671-1683` | When any R_a is unread, C3's shares fall back silently to the largest-factor arm. The record does not say so | Store a `shares_read: bool` on `LeverageCorrection` and count it in the harness's checks |
| m10 | `d2_select.py:1920-1924` | The k re-read uses the count of `evaluate` fails, not D-F18-2's rule, and does not repeat steps 1-2 when k moves (it only writes a note) | Either run steps 1-2 again in code, or state in the plan that the repeat is manual |

## Items for the row thread

- **M6 needs a decision.** The choice is to keep the derived factor off by default until 5e (the
  plan's text) or to amend the plan so that C2 ships now. In both cases the registered-record test
  needs a disposition.
- **Block C's cap (impl-notes, "Timing smoke").** The decision is still open, and M1's fixes do
  not change cost.
- **S9 blocks block W** until the heavy cells reach their c_S target.

## Remediation

2026-12-20, by the implementer. Library: cleverly-tmle `claude/x151-f5-v0212` at `04197336151`
(`fbbd5767f0c`, `a1584786876`, `64befb33041`, `7745a7a0784`, `abc6e89f7a5`, `d5fe8fb74d2`, `04197336151` on top of `1fb0aea158a`).
Harness: `d2_select.py` at `85688a32f19` on this branch. "Done" means changed and witnessed as stated;
"disagree" says what was done instead and why.

| id | outcome | what changed | witness |
| --- | --- | --- | --- |
| B1 | done | `Clause` (statistic, side, bound) and `clause_forecast`: a ratio clause is `p_ratio`'s predictive formula mirrored for an upper side, a coverage clause `p_coverage` on the 99% end (upper side on the uncovered count). `owned_table()`: I6 the calibration verdict at `CALIBRATION_REPLICATES` (3,600) on ate, ey1 and rr; I7 the SE screen (0.80, 1.20) and coverage floor 0.90 at 1,000; I8 and I9 the calibration verdict at 800. A red clears only when every clause of every owned estimand forecasts ≥ 0.90 | `d2_select.py selftest`: ratio 1.05 with SD 0.01 forecasts 0.81 on I6's upper side (not cleared); coverage 0.985 forecasts 0.04 on its upper coverage side (fails); a clean reading clears every clause (min 0.958); the upper side equals the mirrored lower side |
| B2 | done | `evaluate`: block H validity bars (coverage and SE/SD on every H reading, unread under 200); the unaffected-rise bar on the D-F18-2 bar readings (raw vs known within 0.03, rise of the median over raw > 0.03 fails); rule 3′(a) control share and 3′(b) `iid_equal100_noid` width multiplier (median ≤ 1.02, p90 ≤ 1.06); (d) `sas_run_hours`, the sized run's core-hours against 28 (smoke: 15.3, declared 8.5); step 4 `d7()` at the final constants on the witness cells, firing returns to review | select smoke (below) reads each one |
| M1 | done | C-d cells carry `J = cell.clusters`; C-e threshold cells, the witness and C-f never enter an I1 band (`_band_of` returns None past 39 and only keyed readings count); `ledger()` reads `red_cells.CLAIMS["X151-F5"]` and `owning_keys` matches each reading to its keys (arm-means, floor-stacked and floor-tmle references, fold variance for I1; point estimands for I3); I1 clears per band, I3 once, I5 from C-f's fold-evaluated cluster-covariate fit on the calibration clauses at `COVARIATE_REPLICATES`; every clause through `clause_forecast` at the owning R. The IID controls' clause 1 is not forecast: block C fits no IID SE (stated in `_block_c` and impl-notes) | smoke: 218 I1 readings over the four bands, 4,962 I3, the I5 reading |
| M2 | done | validity bands and the witness under 200 shown fits go to `unread`; `cap_stops()` reads every `cap-stop-*.json`; either non-empty sets `chosen_by` to "return to review"; the F_is loop skips a rung whose in-sample reading is under 200 | smoke: 710 unread validity readings → return to review |
| M3 | done | bands and stratum read only `d1.bar_readings()` cross-fit S′ cells, groups `arm` (ey*) and `con` (ate) as `probes/sel2.py`; the stratum only clustered, non-control cells (`_stratum_cell`); band groups under 200 are unread | code |
| M4 | done | six witnesses in `test_arm_leverage_compositions.py`, each a sparse fit labelled and a balanced fit not; hand counts for treatment observation and the intermediate value (both Z levels) | under the review's `_leveraged` mutation all six labelled tests and both hand-count tests fail |
| M5 | done | longitudinal `IPSI` joins `_SPARSE_HISTORY_ENGINES` (its count is the same Kish count of w times the incremental weights over the censoring mechanism); `ContinuousLongitudinalTMLE` is exempt (no single count: its weight moves with S_c(u−) inside a node), stated in `inference.md` and plan 2.1 | `test_an_ipsi_history_is_labelled_below_the_floor_only` (lifted floor labels the δ = 20 regimen and its contrast, not the natural course; dropping "ipsi" unlabels it); `test_the_continuous_time_engine_is_exempt_and_reads_its_follower_floor` |
| M6 | done | `ARM_LEVERAGE_EXACT = False` shipped until 5e; `PINS` restored to the record's seven keys; the three switches pinned in `SWITCHES`; `constants()` sets EXACT True for every candidate, `one_draw` fits at `constants(SHIPPED)` so `cp` reads the derived shipped candidate; `parity-s` sets False and True explicitly | `test_the_committed_record_passes_every_gate_at_the_library_pins` passes again |
| S1 | done | `composition_count` returns nan for a Riesz or unfitted propensity and `label_sparse_arms` labels it with the uncorrected-arm reason; `sparse_history_labels` reads effective_n 0 as below the floor and nan as no count, labelled | `test_a_composition_without_a_count_is_labelled`, `test_a_history_no_row_follows_is_labelled[0, -1, nan]` |
| S2 | done, partly disagree | a discrete policy reads only the rows its policy assigns (`ratio > 0`). The learned rule already reads out-of-fold rule values, which are the evaluation-fold followers: no change | `test_a_policy_reads_only_the_arms_it_assigns` (unit level: a single-arm shift on a binary treatment is refused as continuous) |
| S3 | done | `_targeted_outcome` returns each group's targeted fit; `arm_counts` reads the ATT's and ATC's own residuals | the ATT residual test now reads `result.fluctuations["att"].targeted` and checks it differs from the mean group's |
| S4 | done | — | `test_the_log_odds_ratio_reads_the_logit_gradient` (fitted and post-fit `ratio_contrast(kind="or")`); the gradient-to-1 mutation fails it |
| S5 | done | `candidate_record` returns None for an absent key (unread), `c_reading` skips it; both count `absent` and `cp_false` per candidate in `tally`; `b_reported` reads S′, W and H only | code |
| S6 | done | `select.json` holds per reading the over-width share (> 1.15 SD); `diagnostics()` the max-weight-over-ceiling quantiles, C2's first-order error, s_R = Σγ²R_a/(tv n²) and c_S/s_R² per cell (records now keep `n`); `keyed` the band-forecast keys; `unpaired_keys` the ledger keys block C does not read (J = 5 and 7 among them) and the 36 jackknife keys; `o2_trigger` the J ≤ 6 clause-2 forecast; preference (iii) `added_draws` from B-1's sized N | smoke output |
| S7 | done | owned clauses restricted to the owned estimands (I6 ate, ey1, rr; I7 ate; I8 ate and rr[low vs high]; I9 ate) and read over every fit with an interval, as the owning verdicts read every replicate; the statistic's equivalence (mean half-width over its quantile is the reported SE) documented in `_owned` | code |
| S8 | done | a floor with no passing grid value records "no passing value" and sets `chosen_by` to return to review | smoke: all three floor notes |
| S9 | done | `W_heavy` stays at sig 0.9 and reads the labelled regime (noted in the harness); `W_heavy_cl` uses the new cluster-constant weights law (`wclust`) on J = 40 of M = 100 at sig 0.4: smaller arm c_S median 11.7 (q10 7.0) at c_lab 123, treated arm c_S 21 at c_lab 418, none labelled | `HEAVY_PROBE_CL`; `test_cluster_constant_weights_keep_the_other_laws_draws` |
| S10 | done | roadmap F44 (e) says what is corrected, labelled and exempt, and what stays open | `sphinx-build -W` clean (after documenting `Fluctuation.variance_mechanism`, a warning on the F18 base) |
| S11 | done | both tests renamed `..._with_the_floors_lifted`; siblings read the shipped fit's `sparse_arm_plugin` and `UNCORRECTED_ARM_REASON` | `test_the_shipped_binary_arm_twin_takes_the_sparse_arm_label`, `test_the_shipped_unguarded_composite_fit_takes_the_sparse_arm_label` |
| m1 | done | a concentrated arm adds the clustered term at c = 2 | `test_a_concentrated_weighted_arm_holds_its_clustered_term_at_two` |
| m2 | done | `inference.md`: "df 1 on a clustered fit; the unclustered floor of 5 still applies" | — |
| m3 | done | `ArmLeverage.key`; `_contrast_arms` merges on it | `test_two_arms_with_equal_pieces_stay_two_arms` |
| m4 | done | noted in plan 4.2 (T row) and impl-notes | — |
| m5 | done | `TIE_ORDER` puts "none" before `K0_1.21` | — |
| m6 | done | each unit's budget is (cap − used)/len(batch); a unit that breaks on budget is listed in the cap-stop file as partial | code |
| m7 | done | the width guard reads the width ratio's SE, the SE ratio's scaled by width/ratio | code |
| m8 | done | plan 5.3 states the accepted tolerance (psi bit for bit; 1e-12 on the three-arm cells' interval, df and SE) | — |
| m9 | done | `LeverageCorrection.shares_read`; records carry `sr`; the smoke checks count unread shares and `diagnostics` per cell | `test_unread_residual_parts_fall_back_and_say_so` |
| m10 | done | step 3 runs in code on D-F18-2's own bars (`dff2_fails`) over S′, W and C, repeats steps 1-2 once if k moves, and returns to review on a second move | plan 5.6 step 3 says so |

**Record format.** The lossless slimming only: the compact k20 record drops `lo`, `hi`, `label`,
`ref_df` and the per-variant `c`; the SE is not rounded. Full records gain `sr` and `n` (m9, S6).

**Select smoke.** `select` on the smoke rows (165 cells, 786 draws: 2 a cell, 6 on block C) runs end
to end in about 75 s: every step runs and writes `select.json`
(19 MB). It reads `chosen_by` "return to review: 710 unread validity readings, 0 cap-stopped units",
as it must at 2-6 draws a cell (every band is under 200). The (d) cost reads 15.3 core-h (declared
8.5), the k re-read 1 D-F18-2 failure at every k (the pooled coverage, unread), D7 91 witness
readings with none fired, the O-2 trigger fires (J ≤ 6 clause-2 forecast 0.18 on 2-6 draws), and
the floors' "no passing value" notes set return to review. A live draw of five cells (S, W_heavy_cl,
H, C-d, C-a) at the new harness reads `cp` true on every record and the slim k20 keys.

**Tests.** Targeted only. The changed modules and their neighbours (arm leverage ×3, sparse-arm
support, rule and intervention declarations, support label, composite missing data, longitudinal
MSM, contrasts, contrast conveniences, IPSI ×5, continuous longitudinal, learned regimen, policy
plumbing, ratio trim, fluctuation): 989 passed. A second set (Riesz ×2, LTMLE bootstrap, known
mechanism weights longitudinal, longitudinal support frame, shift fit, documentation prose and
links, MSM deferred arrays, two-phase weight label, cluster limits): 8,048 passed, 1 failed:
`test_every_finding_carries_a_judgment`, whose four remaining findings are the same four paragraphs
the F18 base `8e45c131` fails (checked by running the test on the base's `docs/`); the one finding
this change added (the compositions paragraph) is fixed. `sphinx-build -W` clean; ruff and mypy
clean on the changed files.
