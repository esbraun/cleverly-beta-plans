# X106 part F acceptance review

Reviewer: Opus subagent, 2026-11-14. Subject: `F/acceptance.md` against `F/comparison-plan.md`
rev 2, plan.md 2.2 and 2.5, the procedure's "Acceptance packet and reviewer verdict", the evidence
in `F/evidence/2026-11-14/`, and cleverly-tmle `ace81996..a6073fde` (plotting and
`sensitivity/positivity.py`). Read-only. No benchmark or test suite was run. Every verdict was
recomputed from `records/*.jsonl` with a separate script.

## Overall verdict

**REVISE, packet only. No cell needs a rerun.** The measurements are sound. Every number in the
packet matches the raw records, and no failure was removed. R1 and R2 are legitimate redesigns,
and the R2 code is correct. One implementation-review finding (impl-review m1) was never closed,
yet the packet says every finding was fixed. Close M1 below and fix the minor packet statements.
After that, every component is READY or closed as stated.

## Verdict per component

| component | verdict | note |
| --- | --- | --- |
| F1a `max_points` | READY | display cells deterministic; 10k limited control (R2) passes on the ratio bound (1.019) |
| F1b rasterized line | reported, not adopted (agreed) | byte counts settle it; 2 runs instead of 5 pairs is stated and changes no verdict |
| F1c Kish from unit values | **REVISE (packet/disposition only)** | timing and memory READY at a6073fde (all four cells and 10k); M1 below is open |
| F2 `max_rug_points` | READY | m1: the undeclared pilot-floor shortcut set the default-10k pair count |
| F3 `max_intervals` | READY | m2: passes on the point-mean floor, not on a bound |
| F4a shared report | READY (witness only) | cache-clear control present (`test_plotting_x106.py` "Control: a result with its cache emptied") |
| F4b | closed (agreed) | 0.364 s < 0.5 s and 0.285 < 1/3 (`f4b.jsonl`) |
| F4c overlap | READY | lower bounds 1.63 / 3.20 / 4.60 against 1.5; RSS falls |
| F4d forest | closed at stage 0 (agreed) | max median `summary()` 0.0815 s < 0.1 s |
| F4e balance ranking | READY | 3.99 against 1.5; P = 200 (R1, warm) upper 1.003 |
| F4f `page` | READY | upper 1.070; remediation after 35b5d196 touched only `_weights.py` docstrings |

## Check results

1. **Numbers.** All E-table and small-data rows match `verdicts.jsonl` and my recomputation from the
   records to the printed precision. That covers pairs, ratios, bounds, mean differences and RSS,
   including F1c R2 (100k 1.51/1.45 at 12 pairs; 300k 1.68/1.44 at 10; 1m 2.35/2.01 with RSS 71.3/70.1;
   clustered 1.72/1.49 at 9) and every 10k-class cell. The display table and the F1b table match
   `records/display.jsonl`. The PNG, SVG and PDF sha256 are equal between base and candidate in
   every default cell. Every cell is deterministic across its two runs (30/30 summaries). Each record file holds exactly
   `10 + 2n` records, all `status: ok`, with the correct HEAD and sentinel per arm. So no failed or
   repeated run was dropped.
2. **Harness rules.** The s80 formula (`compare.py:57`, chi2 0.20 quantile) is correct. So are
   REVISE above 30 (`:61-64`, `:75-83`), the pilot excluded from the count (`:85`, indices from
   100), the lower-bound acceptance (`:88-90`) and the RSS rule of 1.05 or a 20 MiB floor (`:100`).
   The warm stage carries the cold call's RSS, as R1 states (checked in `f3-zipper-1k-r1.jsonl`).
   Two rules are not in the plan: m1 and m2. A nit concerns `:58`.
3. **R1/R2.** Both follow plan.md 2.2, which says that above 30 pairs the verdict is REVISE and
   the measurement is redesigned. Limits, the sizing rule and the 0.05 s floor are unchanged.
   Batches 1 and 2 stay in `verdicts.jsonl`, and the packet reports the batch 1 REVISE cells and
   the wrong R1 diagnosis. R2 is a code fix followed by a rerun under unchanged rules, which is
   the normal REVISE path. File times fit the declared order: `batch2.sh` was written at 21:52:25,
   after batch 1 ended at 21:49. `revision-r1.md` was last written at 22:13:20, before batch 3
   ended at 22:24:46. File times cannot prove that the R1 text predates batch 2, because the file
   was rewritten for R2.
4. **R2 code.** At a6073fde the default call passes `fraction, share` to `axis.plot` exactly as
   ace81996 did, and only a thinned line indexes them. `thinned = limit < fraction.size` agrees
   with `_line_points`, which returns every index when `limit >= count + 1`, so the note
   condition is unchanged. `kish_count(centred, centered=False)` performs the same float
   operations as `influence_row`'s `kish_count(values)` (`_curve_squares` centres with
   `values - values.mean()`). The result is bitwise equal, and
   `test_influence_reports_the_kish_count_of_influence_row` pins it on clustered fixtures. The
   default figures are byte-identical by construction.
5. **Template and deviations.** Every template field is present. The F1b run count, the batch 1
   pre-remediation candidate and F4b's thread setting are stated honestly, and none of them moves
   a verdict. m3 to m5 list the gaps.

## Findings

### Major

**M1. Implementation-review m1 is open, and the packet says every finding was fixed
(`acceptance.md:4-5`).** At a6073fde, `_concentration` (`_diagnostics.py`, the `kish_count(centred,
centered=False)` line) still returns `inf` or `nan` when |IF| is below about 1e-81 or above about
1e77. In the same cases the baseline raised `ZeroDivisionError` or `OverflowError` inside
`influence_row`. So F1c's "E, bitwise" claim fails on that domain. The test suite has no
finite-guard test, and the packet does not record the domain, although impl-review m1 asked for
that "either way". The fix is either of these:

- add `if not math.isfinite(kish): raise ValueError(...)` in the `_concentration` guard family,
  plus one test (this keeps bitwise output everywhere else);
- or record the domain in `acceptance.md` as a declared exception with an owner.

No timing cell moves.

### Minor

**m1. Undeclared pilot-floor shortcut (`compare.py:77-81`).** When the formula gives more than 30
pairs and every pilot difference is under 0.05 s, the harness runs 7 pairs instead of returning
REVISE. It fired on `f2-curve-10k` (pilot max |diff| 0.022 s) and on batch 1's
`f1a-influence-10k-limited`, which R2 supersedes. The rule is acceptable. A confidence-bound pass
on fewer pairs loses power but gives no extra false passes. `f2-curve-10k` also passes the
declared ratio bound on its own pairs (upper 1.038, upper bound of the mean difference +0.006 s).
Declare the rule in the plan or in `revision-r1.md`. In `verdicts.jsonl` these cells show
`pairs_needed: 31` although 7 pairs ran, so record the count actually run.

**m2. The 0.05 s floor is applied to the point mean difference (`compare.py:94-96`), not to a
bound.** This reading decides only `f3-zipper-1k-r1`: ratio upper bound 1.145 > 1.10, mean
difference +0.0134 s. The upper 95% bound of the paired difference, recomputed from the records,
is 0.054 s, so the cell would miss by 4 ms if the floor were read as a bound. The plan text ("with
a 0.05 s absolute floor") allows either reading. The rule has been in the harness since batch 1,
and the packet labels the cell "READY on the floor". The default zipper path adds only
`display_limit` validation and two O(B) `any()` calls (`_zipper.py:217-219`), so a real 13 ms
regression has no mechanism. Accept it, state the reading in the plan, and add the 0.054 s
bound to the packet row.

**m3. Display cells ran at 35b5d196, not at the final head (`records/display.jsonl` heads).** The
statement at `acceptance.md:60-62` does not name the candidate. By the code reading under check 4
and the zipper `held` logic (`held[...] == mask.any()` when there is no limit), byte identity
carries to a6073fde. Say so in the packet.

**m4. Evidence provenance.** The whole evidence directory is untracked in cleverly-beta-plans.
`probe.py` differs from commit 097cb2f, and its file time (22:25:59) falls after batch 3 ended
(22:24:46). `compare.py` was edited at 21:52:13, between batches 1 and 2. Every verdict
recomputes from the records under the current rules, and the batch 1 records already show the
floor shortcut and the export settings. So nothing points to an edit that moved a result.
Still, the procedure asks for reproducible scripts with hashes. Commit the directory, and either
record the sha256 of the probe and driver for each batch or state what the late edits were.

**m5. Follow-up line (`acceptance.md:41-42`).** It says there is no open follow-up. Two items are
still open: #689 (a6073fde) is not on main, and plan.md 2.5's post-merge 100k rerun is pending
(`:190-191`). Name the owner, the trigger (#689 merged) and the checkpoint.

### Nits

- `compare.py:58` uses `abs(mean)` in the accept-mode margin, where the plan uses the signed log
  ratio. A pilot with the candidate much slower would run its acceptance pairs instead of
  returning REVISE. The signed bound would still fail it, and every accept pilot here was
  positive.
- The F4c three-arm row shows "READY". Plan m5 says that cell is reported only and not gated, so
  label it "reported".
- F4b: `f4b.py` sets no thread variables and records no environment, and only
  `OMP_NUM_THREADS=1` is stated. Section 0 sets all five variables to 1. Record the environment.
  The verdict is not close.
- F1a display cells cover only 1m and clustered 1m, against the plan's 10k to 1m ladder. The
  vertex bound is deterministic and is tested in the fast suite at several n.
- Impl-review n4: `comparison-plan.md:243` still carries the old zipper note text.
- The W-F1c raw-rows mutation control was deleted in 2b4487ed (n1 allowed this). The
  `influence_row` comparison on clustered fixtures catches that mutation, so drop the control from
  the plan text.

## To clear REVISE

Close M1 (a guard with a test, or a declared exception in the packet). Correct
`acceptance.md:4-5` and `:41-42`. Note m1 to m3 in the packet or plan. Commit the evidence
directory (m4). No acceptance cell needs a rerun. After #689 merges, run plan.md 2.5's 100k
public-call rerun on main and record it.
