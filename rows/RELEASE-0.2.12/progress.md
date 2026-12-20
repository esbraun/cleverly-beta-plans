# RELEASE-0.2.12 progress

## Current state

- State: prepared, holding for the gate (plan section 1). Waiting on X151 (thread "Finish
  sampling designs audit (X151)"). Eric chose 12-20 18:52Z: external audit rows don't hold it.
- Branches: cleverly-tmle `claude/project-thread-skbxl2` (version 0.2.12, draft notes,
  releases.md); plans `claude/project-thread-skbxl2` (this row).
- Open PRs: none. No release PR until the gate holds.
- Running jobs: none.
- Next step: when X151 closes and its PRs merge, run plan section 5.2 (the cut).

## Log

- 2026-12-20: row opened; plan rev 1; notes drafted from #1155-#1230. Fixed `tools/plans.py`
  bump_ids, which bumped the first "row order <n>" in TRACKER prose instead of the IDs line.
- 2026-12-20: Eric's card: ship after X151 closes (G2). Dry run on the draft branch at main
  `e42b72ba6`: `sphinx-build -W` passes; all 27 offline notebooks execute (`--check`, no error).
  Diffs: the version line everywhere; under scikit-learn 1.10 (floating venv) a `C`
  FutureWarning in the notebooks using `LogisticRegression(C=np.inf)`, so run the cut from a
  `uv.lock` env; last-digit sensitivity moves in learner-choice (95% robustness limit 0.417 to
  0.416) and changed text in collaborative-tmle, interventions and discharge-to-readmission
  (read at the cut). TWINS not dry-run (network, about an hour; run at the cut).
