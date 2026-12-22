# Release 0.2.12

Rev 1, 2026-12-20. Owner: cloud thread "Prepare and ship 0.2.12 PyPI release". Eric asked on
2026-12-20 18:25Z: "prepare the next pypi deployment - you have full permissions. execute when
[the] last audit row is in." Earlier (12-18 8:39 AM PT) he asked for 0.2.12 once all audit rows
finish. Model: the 0.2.11 plan (`rows/RELEASE-0.2.11/plan.md` at plans `1fe29fb^`) and
cleverly-tmle `docs/development/releases.md`.

## 1. The gate

The release PR opens only when every line holds on cleverly-tmle `main`, checked from git and
GitHub, not from TRACKER alone.

| # | condition | how it is checked |
| --- | --- | --- |
| G1 | X151's last library PR is merged: calibrated variance propensity (F18), the reselected sparse-arm multiplier (F5) and the registered `sparse-arm-support` revision. Eric (card, 2026-12-20 21:44Z): X151's library-wide regeneration (about 2,000-2,400 core-h) runs **after** 0.2.12, so X151 stays open; the records it moves ship as reruns pending (as in 0.2.11), listed from that PR's body under Known limitations | the PR merged on main (X151 thread messages this thread) |
| G2 | External follow-up audit rows (X184 onward, 2026-12-19) do **not** hold 0.2.12 (Eric's card, 2026-12-20 18:52Z, "Ship after X151 closes"). Their open S1/S2 findings are listed under Known limitations; fixes merged before the cut ship | TRACKER's external-audit table at the cut |
| G3 | Every December audit blocker and major has its fix merged or a named owner (unchanged from 0.2.11 G2/G8; the rows other than X151 closed with this checked) | archive entries X145-X183 |
| G4 | Every row of `tests/canonical/reruns-pending.md` and `tests/canonical/recorded-before.md` (cleverly-tmle #1238) is either cleared or disclosed in Known limitations | both files at the cut |
| G5 | `main` green at the cut SHA (every job of the push run `success`; none cancelled) | `actions/runs/<id>/jobs` |

Does not gate: scaling rows (X137, X138, X140), X54 (l), X133, X144, X11, R comparator runs,
and anything else outside the audit. What has merged at the cut ships, with its notes.

## 2. Gate status

2026-12-20 21:50Z: G1 narrowed to X151's last library PR (Eric 21:44Z); X151 steps left: selection run (to about 05Z 12-21), declaration and review, registered run (GCP), library PR. 18:40Z: **hold**. X151 is running the F5 re-selection (two Sonnet runners, about
105 core-h, from 16:35Z), then the registered run, review and library PR. G2 settled (Eric 18:52Z).
Docs build (`-W`) passes on the draft branch. Main is at `e42b72ba6` (#1227, 12-19 19:21Z); 67 PRs merged since v0.2.11 (#1155-#1230).
Four rerun-pending rows remain (`two_phase_tmle`, `ltmle_few_cluster`, `adaptive_iptw_pairing`,
`few_cluster_adaptive_learners`: X151 Q4/Q5, laptop).

## 3. Version

0.2.12 (patch-only `0.2.N` series, releases.md).

## 4. Notes

Draft: cleverly-tmle branch `claude/project-thread-skbxl2`,
`docs/development/release-notes-0.2.12.md`, written from the PR bodies of #1155-#1230. Two TODO
blocks (X151's final PRs, known limitations) are filled at the cut. Before the PR opens, every
bullet is rechecked against the merged diff (template step 7), and PRs merged after
`e42b72ba6` are added.

## 5. Steps

### 5.1 Prepare (now, before the gate)

1. Draft notes and version bump on the branch (done 12-20).
2. Dry run at current main: `nox -s docs`, and execute the notebooks once to surface breakage
   early (TWINS: `python scripts/execute_notebook.py docs/examples/<twins>.ipynb --timeout 5400`).
   Dry-run outputs are not committed; the real run is from the cut commit.

### 5.2 Cut (when G1-G5 hold)

1. Ask the coordinator for a merge freeze on cleverly-tmle `main` until the release merges.
2. Rebase the branch onto the cut SHA (or recreate it: version, notes, releases.md).
3. Re-execute all 28 notebooks from that commit, one at a time, committing and pushing each,
   in an environment synced from `uv.lock` (`uv sync --extra all`; scikit-learn 1.9.1 at
   12-20). Under a floating install, scikit-learn 1.10 prints a `C` FutureWarning into six
   notebooks (dry run 12-20; see section 2).
   Read every changed output; fix prose quoting a moved number.
4. Targeted checks only (no full suite in the cloud): notebook stamp and tutorial tests,
   `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` per notebook,
   `nox -s docs`, `python -m tests.prose`, `python -m tests.docs_impact --worktree --body-file <body>`.
5. Open the release PR "Release 0.2.12" (attribution header, assign esbraun, no review request).
   Opus medium implementation review compares notes with the full diff; remediate until clean.
6. Green CI (success, not cancelled): admin-merge as a **merge commit**. Record the SHA.

### 5.3 Tag and publish (laptop, eudaimonia)

Cloud cannot push tags or create releases (project memory `release-tags-need-eric`). Ask the
coordinator for a Remote Control session on `C:\Users\erics\Documents\Projects\cleverly-tmle`:

1. `git fetch origin main --tags`; `origin/main` is the merge SHA; `_version.py` reads 0.2.12.
2. `git tag -a v0.2.12 <sha> -m "cleverly 0.2.12"`; `git push origin v0.2.12`.
3. Watch `publish.yml`; approve the `pypi` pending deployment
   (`gh api repos/esbraun/cleverly-tmle/actions/runs/<run>/pending_deployments -X POST`, `pypi`
   environment id, `state=approved`).
4. After PyPI shows 0.2.12 (wheel and sdist): `gh release create v0.2.12 --latest --title
   "cleverly 0.2.12" --notes-file <notes without the H1>`.
5. Confirm the `pages` deploy from the tagged commit.

### 5.4 After

Plans PR `close-row RELEASE-0.2.12`; project memory; tell the coordinator; lift the freeze.
