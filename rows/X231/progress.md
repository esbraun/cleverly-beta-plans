# X231 progress

## Current state

- **State:** implementation phase done. The correction, the thin-cell warning and diagnostics, the
  memory refit, the docs, the tutorial and the ledger rows are on the branch, and two implementation
  reviews are resolved ([1](implementation-review-1.md), [2](implementation-review-2.md)). The
  studies phase waits on the second excluded pilot.
- **Branches:** cleverly-tmle `claude/project-thread-6hjp2d` @ 27ca206ba3f7ecee22fe46bf3535c0487090c3c2.
- **Open PRs:** none in cleverly-tmle. Do not open one until the coordinator says the 0.2.12 release PR
  is in and the study has passed. The draft body is [pr-body.md](pr-body.md).
- **Running jobs:** the second pilot, once the coordinator starts it from
  [pilot2/brief.md](pilot2/brief.md): one cloud runner, about 7 CPU-hours, checkpoints on plans branch
  `claude/x231-pilot2`. Scratch: the runner's own, named in the brief.
- **Open decisions:** none waiting on Eric.
- **Next step:** read `summary.txt` of the pilot. Set R by plan section 5 (stop if a target's pooled 99%
  interval lies wholly below 0.945), declare `snmm-near-floor`, have its design reviewed, then write the
  runner brief (about 40 CPU-hours).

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
