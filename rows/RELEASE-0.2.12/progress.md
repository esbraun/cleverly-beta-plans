# RELEASE-0.2.12 progress

## Current state

- State: release PR cleverly-tmle #1260 merged. Tag target: main `f45f54791df9c020ca9905e31b46556650c7f47f`.
- Running jobs (cleverly-tmle Actions, both on the tag target): full CI 51141025527, verification 51141032164.
- Next step, when both are green, on Eric's laptop (plan section 5): annotated tag `v0.2.12` on that commit,
  push it, watch `publish.yml`, approve the `pypi` environment, then create the GitHub release from
  `release-body.md` here. If a run is red, fix it on main and run both again on the new commit.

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
- 2026-12-22: cut at `4940e26bc`. All 28 notebooks executed in the `uv.lock` env; only TWINS numbers
  moved (standard error 8.90 to 9.35). An independent review of the notes found 4 false statements and 9
  gaps, all fixed. #1260 merged on green.
