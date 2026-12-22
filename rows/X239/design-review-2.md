# X239 study design review 2: `composite-tmle-targets`

Reviewed at cleverly-tmle `cce94bbf` (2026-12-22), before any run, against [review 1](design-review.md). Read only.

**Verdict: queue as is.** 0 blockers, 0 should-fix, 2 nits. Both nits are text and optional. The first would change
declaration text, so make it before the run or not at all.

## Findings

- **N1. One sentence of the reading is wrong for `drift`.** `tests/canonical/composite_tmle_targets/regenerate.py:27-28` says
  "The calibration cells, whose nuisances are correct, are the evidence for the label". The 17 `drift` calibration cells
  fit a wrong outcome regression (`DRIFT_MU`) with true mechanisms. The licensing rule above it is right and is not affected.
  *Fix:* "whose mechanisms are correct". *Declaration:* yes, text only.
- **N2. Plan section 5 was not brought up to the driver's reading.** The bullets at `plan.md` "Calibration" and "Red-cell reading"
  do not name the primary row as a condition (section 4 item 5 does), the failure-accounting cells, or the robustness reading of
  the one-wrong cells. The plan also holds back every target after a failed control, and the driver only those on its law. The
  driver is the declaration, so no reading is open. *Fix:* one line in section 5, "the driver's docstring is the declared
  reading". *Declaration:* no.

## The fixes of review 1

| finding | state |
| --- | --- |
| B1 | Fixed. The committed driver starts without a patch and reports `2000 x n=3000`. No use of the old `study.N` is left. The new design test reads both sizes through the driver's own parser, and would raise without `PRIMARY_N` |
| S1 | Fixed. The primary row is a condition for both kinds of target, and red primary and accounting cells have a reading |
| S2 | Fixed, and the claim holds on fresh draws: 19 of 20 `mechanism_drift` fits carry `sparse_arm_plugin`, against 0 of 20 each for the correct guarded fit, `outcome_drift` and the TMLE's `drift` setting. The status does read effective rows |
| N1 | Fixed in the plan |
| N2, N3 | Still owed on the evidence page |

## What was checked and holds

1. **The driver runs to its end.** A scratch script ran the committed `regenerate.py` in its declared form, with the guard on. It
   patched three replicate counts to 25 and the copy target to scratch, and nothing else. The primaries, all 10 property
   groups, summaries, accounting, manifest, run log and copy (8 files) finished with exit 0 in 57 s on 3 processes. The study is
   not in `registered()`, and no step needs it. The manifest records a clean worktree.
   The unpatched driver was started separately and stopped by a 45 s limit during its first fits. No fit failed in the 25-replicate
   run, so the failure path rests on review 1's planted failures; its code did not change.
2. **The cells are the declared ones.** 162 property cells came out, equal to `declared_cells()`: 54 calibration and 54 bias positives,
   25 and 17 controls, 6 corrected positives and 3 controls, and 3 reported. There are 20 primary rows (5 and 15), as declared.
3. **The reading is complete.** Each gated row type has one: primary, calibration positive, bias positive, corrected positive, control, and a
   cell red through accounting. `common_error` is reported only. No family has a joint verdict beyond its cells.
4. **What a pass licenses follows from what is measured**: each target by its own interval and bias, in each setting, with the
   sparse one-wrong fits read as robustness only.
5. **No declared value moved.** The diff renames `N` to `PRIMARY_N` with the same 3,000, and otherwise edits text and one test. No size,
   seed, law, learner, cell, margin or pilot file changed, and no file under `src/` did.
6. **Seeds.** Enumerated in full: 74,800 property, 4,000 primary and 19,200 pilot seeds here, against the parent's 28,800 property and
   2,400 primary seeds (roots 20262302 and 20262301). All are distinct within each stream, and no two streams share one.
7. The design test passes (69).

The scratch files were deleted. Neither repository was edited apart from this file.

## Remediation (2026-12-22)

N1: fixed before the run in cleverly-tmle e92cafce. N2: plan section 5 now names the driver's docstring as the declared reading.
