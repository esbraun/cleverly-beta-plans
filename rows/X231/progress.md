# X231 progress

## Current state

- **State:** studies phase. The implementation is done and reviewed twice. `snmm-near-floor` is declared, its
  driver smoked end to end, and its design reviewed twice ([1](design-review.md), [2](design-review-2.md)):
  no blocker, and the second review found nothing to fix before the run.
- **Branches:** cleverly-tmle `claude/project-thread-n14xya` @ `2ab5edb8`, which holds `claude/project-thread-6hjp2d` @ 27ca206b
  and main at 0.2.12.
- **Open PRs:** none in cleverly-tmle. Open one once the study has passed. The draft body is [pr-body.md](pr-body.md).
- **Running jobs:** the declared run, about 4 hours on one 4-core cloud runner ([brief](study/brief.md)). Results go
  to cleverly-tmle `claude/x231-near-floor`, checkpoints to plans `claude/x231-near-floor-ckpt`. The second
  pilot's rows stay on plans `claude/x231-pilot2` @ `87f3c7ba`.
- **Open decisions:** none waiting on Eric.
- **Next step:** when the runner reports, read `gates.csv` against the red reading in the study module's docstring.
  Then merge the results branch, register the study (registry, descriptions, document, evidence page, grid,
  support-row limits, `recorded-before.md`), re-execute `docs/examples/model-based-over-time.ipynb` (its outputs
  still name 0.2.11), and open the PR.

## For the PR

- Shared tests edited: `test_band_family_gates.py` (`_estimates` returns three values),
  `test_structural_econml_parity.py`, `test_structural_nested_mean.py` and
  `test_structural_nested_mean_design.py` (read the first-order curves), `test_structural_repeats.py` and
  `test_structural_refutation.py` (wording), `test_record_summaries.py` and its reader (second table).
- `full-ci` label set on #1277: the PR edits shared evidence code.
- Checks on the branch: about 9,000 targeted tests over the SNMM, summary, planning, plotting, support,
  provenance and docs modules; mypy; ruff; `tests.docs_impact` passes with the draft body; the docs site
  builds with `-W`. The fast suite did not run; CI does that. The last commit re-ran only its own modules.

## Log

- 2026-12-22: Finding reproduced (3,999 fits, coverage 0.930). Cause: the variance ignores each
  unit's leverage. The correction gives 0.944 to 0.951 in both rare directions and on the original
  law, and leaves the dense control unchanged ([pilot/results.md](pilot/results.md)).
- 2026-12-22: Plan reviews 1, 2 and 3: 2, 0, 0 blockers and 5, 3, 1 majors, all adopted.
- 2026-12-22: Implemented. Paired probes: every committed study stands
  ([probe/results.md](probe/results.md)). Binary outcomes needed the t reference.
- 2026-12-22: Implementation review 1: 0 blockers, 4 majors, all fixed; the weighted whole-fit mutation
  (G1) fails as it must. Review 2, on the fixes: 0 blockers, 0 majors, 5 minors, all fixed.
- 2026-12-22: Second pilot, 20,000 kept fits per rare law at `27ca206b`: gated coverage 0.9483 to 0.9503, SE
  ratios 0.994 to 1.010 corrected against 0.913 to 0.928 first-order.
- 2026-12-22: Study declared. R = 60,000 per rare law, 40,000 for the two `balanced` GLM bands. Design review 1:
  0 blockers, 2 should-fix, both fixed; review 2: none.
- 2026-12-23: Study read and registered, PR cleverly-tmle #1277 opened. Next: green CI, merge commit, close the row.

## Traps

- Correct the scores and use the same `solve` as the first-order curve: noise of 1e-15 on exact zeros
  changes the degrees of freedom.
- The clustered variance already divides by a leverage. Read plan section 2, "Clusters", first.
- `check_model` must read `pure_curves`: correcting one side adds variance to a difference that can be 0.
- The least-informed contrast can lie in a cell with no row at one level (additive features). Name rows
  through `_deciding_groups`, not through the cell.
- A "Recorded before" note is read as one paragraph by `test_recorded_before.py`: keep the ledger link in
  its first one.
- A stale plans clone can take many minutes to fetch. Make a new one with `--filter=blob:none`.
- `uv sync` took over 15 minutes in this container on 2026-12-22; start it first.
