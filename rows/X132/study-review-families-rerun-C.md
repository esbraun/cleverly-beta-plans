**Verdict: queue after fixes.** A full rerun with the design unchanged is the right instrument. The declaration rests on values that can be defended, provided the brief says outright that they are carried forward. The mechanics have three gaps that would stop a Sonnet runner or the merge. Fix B1–B3 and S1–S2 before queuing.

# Study review: brief-families-rerun-C (X132, `learner-assessment-families`)

Reviewed read-only: the brief, `tests/canonical/{sharded_run,declared_run,regenerate}.py`, `tests/canonical/learner_assessment_families/{regenerate.py,manifest.json,run.log}`, the study, cells, properties and rules modules, `tests/studies/evidence/family_regen.py`, `tests/unit/test_family_regen.py`, `tests/canonical/reruns-pending.md`, git history (a21bc432a8 = HEAD~1, fold-wise fix b3926b01), and plan-C / progress.md. No test or study was run.

## 1. Instrument and declaration

**A full rerun is correct, and it is owed.** The published record is a targeted composite:
- Stage B (fd8e13af6a) rebuilt the law L1 history keys.
- Stage C (e04be98c3a) rebuilt only the law S history keys (`family_regen.py` docstring, lines 1–60).
- Law CS was left for X132 (progress.md:246).

Stage C finished *before* the fold-wise fix b3926b01 (progress.md:251). That fix touches `survival/_censoring_steps.py`, `_step_runs.py`, `engine.py`, `longitudinal.py` and the `_weight_*` validation modules. So even the regenerated L1 and S keys are stale on the current code, and law CS is stale through Fix-21 as well. Another targeted stage would stack a third composite on two stale ones, so the full rerun is the cleaner instrument. This rerun is owed because the code changed, not because a result came back red: the X130 run passed every gate. It therefore does not "buy a pass".

**Seeds, counts and bounds are safe under sharding.** Every draw comes from `seed_of(stream, ...)` under SEED 20271341 and depends on the key alone. The declared shard filter applies only to which keys a shard computes. The primary bound (0.01) and the property FAILURE_BOUND (0) are unchanged (`regenerate.py:49-51`). The gates G1..G11 and K1..K6 sit in `_learner_assessment_families_rules.py`, which nothing proposes to edit.

**What the declaration rests on:**
- SCREEN_RECORD (`learner_assessment_families.py:143-153`) comes from 42ffad19 (pre-Fix-21, pre-Part C). Its ratios are i 1.045, ii 10.88, iii 5.85, with chosen=None, so G9 stays printed.
- PILOT_RECORD (`:190-204`) comes from 1f2cac59, also old code. Its values: c1=40, c2=27, c3=27, g4=0.99997, g9=None, k5_replaced=False, separations ((40,40),(0,40)), and the P-* labels. Its family product is 0.986.

Several of these figures were measured on code that no longer exists:
- c2 is the G7a cap on the P-gSL-CS family flag, and that flag runs through the censoring mechanism.
- The G6 separation figure.
- The oracle-CS reading behind G5.
- The screen's "no candidate" verdict. This one is low risk, because ratio i at 1.045 is far from 0.90.

Re-piloting now would move thresholds after the X130 verdicts were seen, which the rule forbids. Carrying them forward unchanged is therefore correct. The brief must say so, though (see S1).

## 2. Controls and gated measurements

- **K1–K6 still show their target failure.** They re-run the history check with a mutated `history_basis` and read it at adjusted p = 0.05 (`_learner_assessment_families_cells.py:115-135`). Part C changes the calibration fits and fold grouping, not the history basis mutation. The K rows keep their mechanism.
- **Every gated check still has something to measure.**
  - G3a, G7a and G11a read the history family flag (`__family`).
  - DETECTIONS, LEVELS and the ladder read history, subsample and drift.
  - The comparison reads the M2 labels (properties `gated()` and `verdicts()`, about lines 550–635).
- **Calibration feeds no gate.** It feeds only the printed `__slope` cells and the `c_*_slope_rate` entries (properties about lines 710–830). Part C's main effect therefore lands in printed cells, and law CS moves through the shared fits. That is what the rerun is for.
- **No nonzero witness is lost.** No control reads calibration.

## 3. Sharding mechanics

- **Key assignment and the primary phase are sound.** Declared shard keys come from `properties.shard_checkpoints`. The last shard runs `draw_and_fit` (`sharded_run.py:252-255`). The merge refuses on overlaps, gaps, incomplete shards, missing checkpoints or a declared/smoke mix (`sharded_run.py:266-319`).
- **The run key includes the python and library patch versions** (`regenerate.py:417, 456`). Shards with different versions cannot merge. This has happened before: in X130, shard 2 had to be rerun over a numpy/pandas mismatch (progress.md:137). See B3.
- **The merge is tied to the run commit.** It requires that HEAD equal the shards' head (`sharded_run.py:275-276`) and that the guard passes (`rm18_shared.py:553`: clean tree, HEAD equal to @{u}, cleverly from this tree, thread variables set). It publishes into `tests/canonical/` of the tree it runs in (`declared_run.publish_run`, lines 88–153). The PR branch is now at 6e71f4ddab, one commit past a21bc432a8, so a merge there refuses. See B2.

## 4. Mechanics for a Sonnet runner

**Blockers**

- **B1. `J` and `i` are never set.**
  - Setup uses `mkdir -p /tmp/lafam-$J` (brief line 55) and env.sh is written under `$J`.
  - The run command uses `--shard $i/4 --output /tmp/lafam-$J/out` (line 73).
  - Nothing defines either variable, and shell variables do not carry between Bash calls.
  - As written, every shard writes to `/tmp/lafam-/out` with `--shard /4`.
  - Fix: give each runner a literal shard number. Write `i=<n>; J=s<n>` into env.sh, and open every block with `source /tmp/lafam-s<n>/env.sh` using a literal path. Since `$J` names env.sh's own path, it must be literal in the brief. Do the same in the keepalive, checkpoint and restart blocks.

- **B2. The merge location and the commit of results are unspecified.**
  - The Finish section (lines 122–127) has the row thread run `--merge`, but does not say where.
  - It must run on `claude/x132-lafam-run` at a21bc432a8, with a clean tree, upstream equal to HEAD, and the shards' python and library versions.
  - The published files must be committed on that branch, pushed, and then brought to the PR branch, by cherry-pick or by copying the record directory.
  - `brief-declared-C.md` spelled this out; this brief needs the same steps.

- **B3. No interpreter pin.**
  - There is no `.python-version`, and requires-python is `>=3.11`.
  - `uv sync --locked --extra dev` (line 63) pins the libraries, but not the python patch version, and that version is in the run key.
  - Fix: use `uv sync --locked --extra dev --python 3.13.14`, matching the X130 manifest. Have each runner report `.venv/bin/python -c "from tests.canonical.regenerate import python_versions; print(python_versions())"`, and require all four outputs to be equal before the merge.

**Should-fix**

- **S1. State what is carried, and pre-commit the red reading.**
  - Carried as declared figures: SCREEN_RECORD (42ffad19) and PILOT_RECORD (1f2cac59), unchanged, with all counts, seeds and bounds.
  - Re-piloting is excluded because it would move thresholds after verdicts were seen.
  - The 0.986 family product describes the old code, not this run.
  - Restate the X130 red-cell rule (`regenerate.py:58-64`): any red gate goes to diagnosis and reporting, with no revert to old artifacts and no further rerun to clear it.
  - Name the cells most exposed to the new code: G7a/c2, G6, G5 (oracle CS), and all `__slope` printed cells.

- **S2. The "Smoke" section is missing.** Lines 31–32 say "MEASURED (property smoke at a21bc432, share 0.01): see 'Smoke' below", but no such section exists. Either add the measured figures, or make the property smoke (`regenerate.py --property-smoke`, line 463) a required step before the shards, with a stop rule (see section 5).

- **S3. HEAD is printed but never checked.**
  - Line 51 prints `git rev-parse HEAD @{u}` and relies on a comment.
  - Replace it with `test "$(git rev-parse HEAD)" = a21bc432a8<full sha> && test "$(git rev-parse @{u})" = "$(git rev-parse HEAD)" && test -z "$(git status --porcelain)" || echo STOP`.
  - Repeat the dirty-tree test after `uv sync`.

- **S4. Nobody is told to create the frozen branch.** `git checkout -B claude/x132-lafam-run --track origin/claude/x132-lafam-run` fails unless the branch already exists on origin. The brief should say the row thread pushes it at a21bc432a8 before dispatch.

- **S5. Checkpoints should be tarballs.**
  - Lines 101–108 `cp -r` thousands of small checkpoint files into a git commit every hour, which bloats history and slows each push.
  - Use the tarball scheme from `brief-declared-C.md`.
  - The restart section (lines 114–118) restores only the folder layout. Add the restore for the tar or split-parts variant, and `rm -rf /tmp/lafam-restore` before restoring.
  - Say that `out/` may hold only `shard.json`, `checkpoints/` and `run.log`. `shard_run` refuses anything else in `--output` (`sharded_run.py:190-264`).

- **S6. The report fields are thin.** Each runner should report:
  - the first stdout line (`shard i/4: N keys`)
  - `shard.json` `complete` and the key count
  - the shard's wall seconds and CPU count
  - its `python_versions()`
  - the head sha

  Give the expected key count per shard so the runner can spot a wrong shard. Give a progress denominator for the hourly comparison ("keys done / N").

**Nits**

- `export JOBS=\$(nproc --all)` is correctly escaped. A comment saying so would stop a runner from "fixing" it.
- The keepalive `find -path '*checkpoints*'` (lines 86–89) is fine.
- Name the scratch to delete at the end: `/tmp/lafam-s<n>`. The `~/.cache/cleverly/runs/...` scratch matters only to the merge machine.
- The `study` extra (catboost) is not needed; the families modules do not use catboost. `--extra dev` is enough.

## 5. Budget

The declared figure is 69.4 CPU-h:

| kind | CPU-h |
| --- | --- |
| ladder | 51.8 |
| direct | 8.3 |
| drift | 5.3 |
| history | 2.0 |
| oracle | 1.9 |
| primary | 0.09 |

The X130 run actually took 8183, 7648, 7236 and 7043 s of wall time on 4 cores, about 33 CPU-h. Declared history assumes TOOL_SECONDS history at 1.0 s, but the stage C smoke measured about 30 CPU-s per law-S key with the Part C members (progress.md:247). History and history_small could therefore rise several-fold, to roughly 5–15 CPU-h, and law CS survival members may cost more. That still fits inside the declared margin, given the 33-hour actual, but it is a measured risk, not a certainty.

Make the property smoke a required step, and state the stop rule in advance: if smoke-extrapolated CPU-h exceeds 69.4 by more than an agreed factor, stop and return to the row thread. Do not change counts. The budget is a cost estimate, not a declared quantity, so going over it changes no gate.

## 6. What the row thread must do after the merge

1. Run `--merge` on `claude/x132-lafam-run` at a21bc432a8 (B2). Check the shards' heads, keys and versions first. Commit and push the published record there, then bring it to the PR branch.
2. Check `manifest.json` on the PR branch: `generation_mode` must no longer be `targeted_family_regeneration`, and the shards must be listed. Delete `tests/canonical/learner_assessment_families/family_regen/`; `tests/unit/test_family_regen.py:35-56` asserts it is absent once the mode is not MODE. Decide whether to retire the families entries in `family_regen.STAGES`.
3. Retire the pending ledger entry:
   - Remove the row at `tests/canonical/reruns-pending.md:38`.
   - Remove its entry in `cleverly._reruns_pending.RERUNS_PENDING`.
   - Remove the **Rerun pending.** note on the families evidence page.
   - Remove the matching validation-grid limitation.
   - Drop any `is_pending` gating in refit tests.
   - Check the other pages that cite the families study under a pending note: `docs/user-guide/methods-learners.md:715`, `refutation.md:94`, `survival-exact-times.md:88`, and `technical-reference/continuous-time-survival.md:258/267/612`, plus the notebooks `exact-event-times.ipynb` and `plots.ipynb`. Some of these notes also cover other studies, so edit only the families part.
   - `tests/unit/test_learner_assessment_families.py:906-907` still reads `pending_limits` for the refutation study; leave that unless that row also clears.
4. Update the study docstring Status (`learner_assessment_families.py:10-17`, "declared run at f203d7a3") to the new run commit. Rewrite the method-evidence page `learner-assessment-families.md`: drop the stage B/C composite prose, and refresh the slope numbers and every quoted cell.
5. Report `gates.csv` and the properties verdicts next to the X130 verdicts, gate by gate. Record any red under the pre-committed reading (S1) and do not rerun. Update the validation-grid and evidence rows, and any design tests that pin committed numbers.
6. Run `python -m tests.docs_impact --worktree --body-file <body>`, `nox -s docs`, and the fast suite (`pytest -q -n auto --dist loadgroup`). Update progress.md, including the actual shard seconds against the budget.

## Memory

Nothing in memory bore on this review, and nothing in memory asked for any action.