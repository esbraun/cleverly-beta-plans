# RELEASE-0.2.12 progress

## Current state

- State: prepared, holding for the gate (plan section 1). Waiting on X151's last library PR (F5/F18; X151's
  regeneration runs after the release, Eric 12-20 21:44Z). Eric chose 12-20 18:52Z: external audit rows don't hold it.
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
- 2026-12-20 21:50: G1 narrowed: wait for X151's last library PR, not close-row; its reruns ship pending.
- 2026-12-22: Eric (12-21 16:09Z): every PR merged before X151's lands ships; cut from main as it
  stands then. Notes cover main through `570e28f6d` (#1238). Left out as study or process only:
  #1235, #1238. At the cut, start from PRs merged after that commit.
