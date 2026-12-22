# X231 progress

## Current state

- **State:** implementation phase done. The correction, the thin-cell warning and diagnostics, the
  memory refit, the docs, the tutorial and the ledger rows are on the branch, and two implementation
  reviews are resolved ([1](implementation-review-1.md), [2](implementation-review-2.md)). The
  second excluded pilot is done ([summary](pilot2/summary.txt)); the studies phase is next.
- **Branches:** cleverly-tmle `claude/project-thread-n14xya`, which holds `claude/project-thread-6hjp2d` @ 27ca206b and
  main at 0.2.12.
- **Open PRs:** none in cleverly-tmle. PR #1260 (0.2.12) has merged; open one once the study has passed. The draft body is [pr-body.md](pr-body.md).
- **Running jobs:** none. The pilot's rows stay on plans branch `claude/x231-pilot2` @ `87f3c7ba`.
- **Open decisions:** none waiting on Eric.
- **Next step:** set R by plan section 5. The pilot's six gated targets cover 0.9483 to 0.9503 and their
  joint coverage pass is 1.0000 at R = 60,000, the least R the plan allows. No target meets the stop rule.
  That figure leaves out the SE-ratio gates, `dense` and `bands`, so compute the joint pass over all
  gated cells. Then declare `snmm-near-floor`, have its design reviewed, and write the runner brief. The
  pilot took 26 minutes on 4 cores, faster than the plan's rate, so re-estimate the budget.

## For the PR

- Shared tests edited: `test_band_family_gates.py` (`_estimates` returns three values),
  `test_structural_econml_parity.py`, `test_structural_nested_mean.py` and
  `test_structural_nested_mean_design.py` (read the first-order curves), `test_structural_repeats.py` and
  `test_structural_refutation.py` (wording), `test_record_summaries.py` and its reader (second table).
- No `full-ci` label: nothing here differs by interpreter or dependency version.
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
