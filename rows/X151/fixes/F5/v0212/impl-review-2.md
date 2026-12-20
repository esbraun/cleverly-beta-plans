# X151-F5 0.2.12: implementation review 2 (confirming, before step 5c)

2026-12-20. A confirming review of implementation review 1's remediation, before the step 5c
development run (about 105 core-hours with the pilots and smoke). It covers:

- the library on cleverly-tmle `claude/x151-f5-v0212`, `1fb0aea158a..04197336151` (7 commits);
- the harness on this branch at `433991eecfe`: `d2_select.py` (identical to `D2_REV` =
  `85688a32f19`), `runner-brief.md` and `impl-notes.md`;
- `impl-review-1.md` and its remediation table;
- `plan.md` rev 4.1.

Library paths are relative to the cleverly-tmle root. Harness paths are relative to this folder.

**Verdict: ready to run.** I found no blocker and no major that changes a record.

- All 29 findings of review 1 are resolved, or their disposition is acceptable.
- I agree with all four of the implementer's disagreements.
- Every candidate switch toggles in the replays.
- Each record holds every field `select` reads.
- Both parity checks hold at `04197336`.
- The `wclust` law change leaves every other law's draws bit for bit unchanged.
- The brief pins `RUN` and `D2_REV` correctly.

The one thing that holds the start is not a defect. The brief is still marked DRAFT, pending the
decision on block C's cap of 76 core-h. Card O-1 (full size, about 113 core-h) does not settle that
cap. Remove the DRAFT box only once that decision is recorded.

**New findings.**

- **One new major, in the library only:** NM1. It touches no record in this run.
- **One optional pre-run change:** P1. It is the only point that cannot be fixed after the run.
- **Select-side items:** a handful, all fixable after the run.

## What I ran

All runs used a worktree at `04197336`, with `PYTHONPATH=src:.`, the shared `.venv`, and one
thread per worker.

**Targeted tests.** I ran `test_arm_leverage.py`, `test_arm_leverage_derived.py`,
`test_arm_leverage_compositions.py`, `test_sparse_arm_support.py`, `test_support_label.py` and
`test_composite_missing_data.py`: 297 passed.
`test_the_committed_record_passes_every_gate_at_the_library_pins` is among them (M6).

**Harness checks.**

- `d2_select.py cells` prints 165 cells.
- `selftest` reads 1.05/0.01 as 0.81 on I6's upper side (not cleared), and coverage 0.985 as 0.04
  on the upper coverage side. A clean reading's lowest clause is 0.958. The mirror is exact.

**`parity-s 1`** used the D-F18-2 dev records of `claude/x151-f18-d1-out-0` and `-1`.

- It covered 818 records over all 37 cells.
- psi matched bit for bit, under the first-order switch and with the derived factor on.
- The interval, df and SE matched exactly on 35 cells. On A3 the gap is 1.4e-14, and on A3_0.12
  it is 3.4e-13. Both are within plan 5.3's accepted 1e-12 (m8).

**`parity-known 3`**: `drtmle_known`, `tmle_in_sample_known` and `tmle_stacked_known` gave 45
records each, with 0 differences.

**Switch toggles** (`one_draw`, rep 10,000; the full table is in the next section). The probe
covered 20 cells, which span every cell kind:

- S′: `L0.02_noid`, `L0.02_id`, `A3`, `SATT0.02_3`;
- W: `W_heavy_cl`, `A3_ATT`;
- C-a, C-b, C-c (strata, three-arm, share), C-d, C-e (witness J = 6, threshold J = 40), and both
  C-f cells;
- all four H cells.

The probe compared each pair of candidates that differ in one switch only. `cp` was true on all
1,303 records with candidates. No arm estimate lacks a candidate table.

**`wclust`.** I drew every law of the study cells, the D-F18-2 pool and block W, except
`W_heavy_cl`, under the `sparse_arm_support_laws.draw` at `1fb0aea1` and at `04197336`. That is 51
laws (`arm3`, `d2`, `mix`, `smooth`, `weighted`) × 3 seeds. All 153 frames are identical.

**Shown counts at J ≤ 6.** I ran 6 draws of each C validity cell at J ∈ {4, 6}. Every (part,
family, estimand) showed all its fits, so no J 4-6 validity band is structurally under 200 at 600
draws a cell. This matters because an unread band returns the whole selection to review (M2).

**Mutations.** Each one was reverted, and `git status` was clean after each.

| mutation | where | result |
| --- | --- | --- |
| ATT/ATC read the mean group's residuals (`own = residual`) | `_arm_leverage.py`, S3 | caught |
| concentrated count `max(count, 2)` | `influence.py`, m1 | caught |
| `label_sparse_arms` without its nan branch | `_arm_leverage.py`, S1 | caught |
| policy rows: every row | `tmle._regime_rows`, S2 | caught |
| arm identity dropped (merge never) | `influence._contrast_arms`, m3 | caught |
| `shares_read` always True | `influence.py`, m9 | caught |
| history filter `effective_n > 0` restored | `longitudinal/estimator.py`, S1 | caught (3 tests) |
| `"ipsi"` dropped from the engines | `longitudinal/estimator.py`, M5 | caught |
| review 1's M4 mutation: return unchanged for compositions other than regimes and incremental | `tmle._leveraged` | caught (6 labelled kinds, both hand counts, the policy test) |
| `smallest = min(counts)` (no nan guard) | `tmle._composition_labelled`, S1 | **survives** (22 passed): m-new-1 |
| clamp `max(effective_n, 0)` removed | `longitudinal/estimator.py` | survives, but this is an equivalent mutant: −1 and 0 are both below the floor |

**Not run:** the full suite, `nox -s docs` (the disk is low; the implementer reports
`sphinx-build -W` clean), `select` on new rows (the implementer's smoke covers it end to end) and
block H's I8 owned clauses at n.

## Things the run pins (check 2)

### Every candidate switch toggles

`constants()` sets all five module globals: `ARM_LEVERAGE_EXACT`, `CLUSTER_ARM_SHAPE`,
`CLUSTER_ARM_ALLOWANCE`, `ARM_DF_CAP_SCOPE` and `ARM_LEVERAGE_ALLOWANCE`. `_arm_leverage._record`
and `cluster_arm_allowance` read them at call time. `one_draw` fits under `constants(SHIPPED)`,
so the reported interval, and through it `cp`, is the derived shipped candidate.

The table shows, for each switch, the records whose reading differs between two candidates that
differ in that switch only:

| switch | where it toggles | where it cannot, by construction |
| --- | --- | --- |
| κ (none / 1.21 / 2.42) | clustered fits whose treatment varies within a cluster: S′ `_id` cells, every C part, C-f | `_noid`, W, H. No clustered term applies there. K1 is also 0 where c_fac ≥ df_ref + 1 (C-e J = 6, the C-f covariate fit) |
| shape (K0 / T / K1) | as κ: unweighted clustered fits, outside the weighted cap scope | weighted fits: inside the scope the library forces the reference shape (`_record`, `shape="reference"`) |
| scope (weighted / every) | every unweighted fit in S′, W `A3_ATT`, all of block C, H `la` and `mar` (raw/k5) | weighted fits (`W_heavy_cl`, `cc`), which are in the scope under both |
| b (−1, −0.5, +1) | the k20 sweep of every S′, W and H record | block C (by design, O-5) and the non-k20 variants |
| `ARM_LEVERAGE_EXACT` | `exact = 1` on every k20 S′/W/H record. Scope toggles on block C, which happens only on the derived path, confirm it there | — |

`W_heavy_cl` separates the candidates only on b. Its weights are cluster-constant and its
treatment is cluster-level, so it carries no clustered term, and it is weighted, so it is in the
cap scope under both scopes. It is therefore a validity bar on the df cap that all candidates
share. That fits its purpose (S9) and is not a defect.

### Every field `select` needs is in each record

| record | fields | read by |
| --- | --- | --- |
| S′/W non-k20 | `psi lo hi df se se_ic mult c_fac c_lab lab sup status cand` | `arrays`, `candidate_record` (`conc` comes from the candidate row) |
| S′/W/H k20 | the above plus `exact conc cap tv n rfc term arms shares sr allowance scales shift max_w ref_df label reason` | `arrays`, `diagnostics` (`max_w`, A, B, R_a, γ, `tv`, `n`, `sr`) |
| C k20 | `psi df se_ic c_fac c_lab status lab sr sup cp i u` | `c_reading`, `_block_c`, `owning_keys`, `_checks` |
| C replay | `sup cp i u` | `c_reading` at k |

Block C's `u` rows store `[hw, covered, labelled, conc]` per candidate. `covered` is read against
the truth at fit time, and no per-candidate df is kept, so a block C truth cannot be corrected
after the run. I checked the one truth that looked size-dependent, the C-e witness at
`CE_ROWS` sizes. `equal10_arms` has δ = γ = 0, so the truth does not depend on cluster size.

The one gap is P1 below.

### Parity at 04197336

Both parity checks hold, as listed under "What I ran".

### The `wclust` law change

The plain path is the code it replaced. The weights are drawn last, so nothing after them moves.
That holds on all 153 frames. The unit test checks only that A and Y are equal between the plain
and clustered draws, not old against new. My comparison closes that gap, so I ask for no change.

### The runner brief

- `RUN` = `0419733615182989efbbd3327f440ea5576bfa83`. That is the head of `origin/claude/x151-f5-v0212`.
- `D2_REV` = `85688a32f19…`. `d2_select.py` and `d1_select.py` are unchanged from it to `433991e`.
- The CAPS grep line matches line 116.
- `cells` prints 165.
- `run <block> $SHARD 2 4 $OUT` matches `run(block, i, k, jobs, out_dir)`.
- The import check pins the worktree's `src`.
- The env, resume (gzip skip, a torn line dropped), push (private index, `add -f`, stale `.jsonl`
  dropped, five retries, no force) and Finish steps are correct.
- The poll's core-hour sum reads the same `seconds` that `spent()` does.

Two caveats:

- **The cap-stop file is rewritten on relaunch (R1 below).** After a block is cap-stopped, any
  relaunch rewrites `cap-stop-<block>-<shard>.json` to list every unit of the block, the complete
  ones included. The runner would report that larger list. The result is not wrong, because a cap
  stop already returns the selection to review. Fix it in `select`. For this run, the brief can
  tell the runner to report the first file's count.
- **The storage figures are stale (m-new-3).** The header's "about 600 MB of gzip a shard (S 73,
  W 13, H 4, C 512)" is the pre-slimming figure. The Storage section's 0.95 GB over both shards is
  the current one.

## Review 1's findings

**Status key.** "Resolved" means I confirmed the change, and the confirming check is named.
"Accepted" means the implementer did something other than what review 1 asked, and I agree.

| id | status | how confirmed |
| --- | --- | --- |
| B1 | resolved | `Clause` and `clause_forecast`, `owned_table`; `selftest`. Disagreement accepted (see below) |
| B2 | resolved | read: block H validity in `_owned`, the unaffected rise, `_rule3`, `sas_run_hours`, `d7` in `select`. See R2 on (d)'s basis |
| M1 | resolved | read: `owning_keys` and `ledger()`; C-d `J`; `_band_of` is None past 39; I3 and I5 counted |
| M2 | resolved | read: block C and H unread lists, `cap_stops`, F_is rung skip. The J ≤ 6 shown probe shows no structural unread band |
| M3 | resolved | read: bands and stratum on `d1.bar_readings()`, the `arm`/`con` groups, `_stratum_cell` |
| M4 | resolved | review 1's mutation now fails 8 tests |
| M5 | resolved | the IPSI engine-removal mutation is caught; the continuous-time exemption is documented in plan 2.1 |
| M6 | resolved | default False; the record-pins test passes; `constants()` sets EXACT; `parity-s` sets it both ways. Disagreement (SWITCHES) accepted |
| S1 | resolved | two mutations caught. A gap remains: m-new-1 |
| S2 | resolved | the policy mutation is caught. Disagreement on the learned rule accepted |
| S3 | resolved | mutation caught |
| S4 | resolved | the implementer reports the gradient-to-1 mutation fails. I did not re-run it |
| S5 | resolved | read: `candidate_record` None, `c_reading` absent, the tally, `b_reported` on S′/W/H. See R3 |
| S6 | resolved, with P1 | `diagnostics` reads S′/W/H. Block C keeps no `max_w` (P1) |
| S7 | resolved | read: owned estimands; the "every fit with an interval" mask |
| S8 | resolved | read: `floor_notes` set `chosen_by` |
| S9 | resolved | `W_heavy` is the labelled regime. `W_heavy_cl` uses `wclust` at sig 0.4 (`HEAVY_PROBE_CL`: c_S 11.7, q10 7.0, c_lab 123) |
| S10 | resolved | the implementer reports the roadmap F44 (e) rewrite and a clean `sphinx-build -W` |
| S11 | resolved | in the 297 passed |
| m1 | resolved | mutation caught |
| m2 | resolved | doc |
| m3 | resolved, but introduces NM1 | mutation caught |
| m4 | resolved | plan 4.2's T row |
| m5 | resolved | `TIE_ORDER` |
| m6 | resolved | read: the per-unit budget is (cap − used)/len(batch); partial units are listed |
| m7 | resolved | read |
| m8 | resolved | plan 5.3; measured 3.4e-13 |
| m9 | resolved | mutation caught |
| m10 | resolved | read: `dff2_fails`, and the repeat of steps 1-2 |

### The four disagreements

- **SWITCHES beside PINS: agree.** The committed record's `pins` holds the seven old keys. The test
  compares `pins["library"] == PINS`, so adding the switches to `PINS` would turn the record test
  red. That was review 1's M6 problem. `check_pins` refuses on either dict, so nothing is lost.
  5e moves the switches into `PINS` with the regenerated record.
- **Learned rule under S2: agree.** `learned_rule_treat` returns each row's rule from the
  out-of-fold regression (a rule learner fits inside each outer training fold). The regime rows
  are therefore the evaluation-fold followers that plan 2.1 names. No learned-rule fit is in this
  run.
- **B1's predictive formula: agree.** Review 1's formula, Φ((bound − r)/(sd·√(n/R)) − 2.576),
  treats the dev point as the truth. At r = 1.05 and sd = 0.01 (n = 600, R = 3,600) it gives about
  0.99, so it would clear the cell that review 1 said must not clear. The implementer's
  Φ((bound − r − Z·sf)/√(sd² + sf²)) is `p_ratio` mirrored. That is the formula plan 5.5 asks for
  ("the same formula as the gated readings"), and it reads 0.81. The upper coverage side,
  `p_coverage` on the uncovered count against 1 − bound, is exact by the symmetry of
  Clopper-Pearson.
- **The two-sided reading for I8 and I9: agree.** Plan 5.5's table says "99% upper end ≤ 1.07,
  and their coverage clauses". Their owning verdict is the two-sided calibration verdict, and 5.5's
  rule clears a red only when every clause of that verdict forecasts ≥ 0.90. The added 0.93 side
  cannot bind on a multiplier ≥ 1. I8 is routed and never counted. This lives in `select` only.

## New findings

### NM1 (major, library; does not affect this run's records). Arm identity ignores the stratum

**Where:** `_arm_leverage.arm_counts`, `key=f"{kind}:{arm:g}"`, with `influence._contrast_arms`.

The m3 fix merges a post-fit contrast's arms on `ArmLeverage.key`. That key holds neither the
stratum nor the regime scope, so the same arm in two strata gets the same key.

A probe fits a two-stratum TMLE with `ARM_LEVERAGE_EXACT` on. It gives:

- `ey1[s=1]` and `ey1[s=0]` both carry `arm:1`;
- `result.contrast(lambda q: q[0] - q[1], ["ey1[s=1]", "ey1[s=0]"])` reads a single arm
  `('arm:1', gradient 0.0)` with multiplier 1.0824, the second stratum's factor.

Two distinct row blocks have merged. Their gradients cancel, and the surviving arm's pieces belong
to whichever input came last. So a contrast of a sparse stratum against a dense one reads the dense
stratum's factor: an under-correction. Before m3 these arms were kept apart, because their values
differed.

**Why not this run:** no estimate in this run is a cross-stratum post-fit contrast. C-c's
`[S_*=s]` estimates are fitted per stratum, and H's contrasts are fitted. `cp` and the parities
are unaffected.

**Fix, before 5e or the library PR:**

- Put the stratum (and, for regimes, the regime label) into the key, for example
  `f"{kind}:{arm:g}@{stratum}"`.
- Add a witness: a cross-stratum `ey1` difference must keep two arms with gradients +1 and −1.
- Add the mutation that drops the stratum from the key, and check that it fails.

### m-new-1 (minor, library). The mixed nan/finite composition count has no witness

**Where:** `tmle._composition_labelled`, `smallest = math.nan if any(...) else min(counts)`.

Reverting the guard to `min(counts)` passes every compositions test. Python's `min` keeps a nan
only when it comes first, so a multi-draw fit with a finite count ahead of a nan reads finite and
can go unlabelled. The S1 test uses a single draw.

**Fix:** add a witness with two draws, a finite count first and then a nan.

### m-new-2 (minor, docs). A stale line in `impl-notes.md`

"Timing smoke" still says "`CAPS["C"]` becomes 76 (this commit still holds 70)". `D2_REV` holds 76.

### m-new-3 (minor, brief). Stale storage figures

The header's per-shard storage figure predates the slimming (see the runner-brief caveat above).
Use the Storage section's numbers.

## Must change before the records are written

None is required. One optional change is worth making if the brief is re-pinned anyway for the cap
decision.

### P1 (should-fix, decide before the run). Block C's records drop `max_w` and `shift`

Plan 5.6 asks `select.json` for "the quantiles of the largest calibrated weight over the auto
ceiling" per cell. `read` computes `max_w` and `shift` on every block C k20 fit. `compact` then
drops them: they are not in its `keep` tuple. So `diagnostics` can read them only on S′, W and H,
and block C's few-cluster calibrated fits can never be read after the run.

**Fix.** Add `"max_w", "shift"` to `keep` in `compact` (lossless, a few bytes a record). Then
re-pin `D2_REV` in the brief, keeping the CAPS grep line. Otherwise record in `impl-notes.md` that
5.6's weight-ceiling quantiles read S′, W and H only.

No other field is missing. Every switch toggles, and every parity holds.

## Fixable in `select` after the run

| id | finding | fix |
| --- | --- | --- |
| R1 | On a relaunch after a cap stop, `run` rewrites `cap-stop-<block>-<shard>.json` with every pending task, complete units included (`while pending and used < cap` is skipped, then `stopped += pending`). In the rare case where a block's units all finished at or over the cap share and the shard then relaunched before `$DONE`, the file names only complete units and still forces "return to review" | In `cap_stops`, drop entries whose unit has a `.jsonl.gz`. In the brief, report the first stop's count |
| R2 | 5.6 (d) compares `sas_run_hours`, whose own declared basis computes 8.5 core-h, with 28, a bar the plan derived as twice a declared 14. The two bases differ by about 1.65× | Compare `core_h / declared_core_h ≤ 2`, or reconcile the declared 14 with `COST`, and state which in plan 5.6 |
| R3 | `b_reported` evaluates b ≠ 0 at the final k. The sweep exists only on k20, so if step 3 moves k, every S′/W/H record reads absent and the report is empty | Read O-5's levels on k20 whatever k is |
| R4 | `select` returns to review on any unread validity band, while plan 5.6 (m4-1) makes candidates ineligible "on that band" and then returns to review. The outcome is the same | None needed. Just note it |

## Summary for the row thread

- **Verdict:** ready to run once the C-cap decision removes the brief's DRAFT box. No blocker and
  no record-affecting major.
- **Before the records are written:** optionally P1, adding `max_w` and `shift` to block C's
  compact k20 record and re-pinning `D2_REV`.
- **After the run, in `select`:** R1-R3.
- **Library, before 5e or the library PR:** NM1, the arm identity without the stratum, which is a
  major; and m-new-1.

## Remediation (row thread)

| finding | disposition |
| --- | --- |
| P1 block C drops max_w, shift | fixed before the run: `compact` keeps them (36a770df); brief's D2_REV re-pinned |
| m-new-2, m-new-3 | fixed: impl-notes cap line, brief storage header |
| R1, R2, R3 | `select` post-processing; fixed before the selection is read (after the run) |
| NM1 contrast key without stratum/regime | library; fixed with witness + mutation before step 5e / library PR (no record in this run affected) |
| m-new-1 nan guard two-draw witness | library; fixed with NM1 |
