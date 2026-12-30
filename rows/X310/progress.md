# X310 progress

## Current state

- State: two threads. "Build two-fold coverage study (X310)" reads the last two runs. "Prepare two-fold study registration [X310]" owns the library branch and the
  registration ([registration-plan.md](registration-plan.md), section 9 for what is built).
- Eric, 2026-12-24, on a card: one split of two to four folds is refused for `TMLE`, `LTMLE`, `SequentialDR` and `LongitudinalIPSI`. It is on the library branch, with an error
  that names five folds.
- cleverly-tmle branch `claude/x310-two-fold` (no PR: it waits for brief 6). It holds the declaration, driver, sizing and design test ([declaration.md](declaration.md)), the
  fold-count support key ([report](fold-axis-report.md), [review](fold-axis-review.md)), the packaging command, the results section, the refusal and the registered `five-fold-cvtmle`.
  `claude/x310-run-2` pins the run commit `feec0717`: do not push to it. Do not run briefs 6 or 7 from the library branch: it refuses their fits.
- **`TMLE`'s standard error changed on main after the run commit** (PR #1257, X151-F18). Its estimates and every other estimator's fits reproduce bit for bit on the merged
  tree. A paired refit measured what that does.
  In `tmle:cs`, all 12,000 draws: the two-fold excess goes from a pass to 0.07, a defect; five folds still pass. In `tmle:ad`, 240 draws: the excess rises by 0.06 at two folds
  and by 0.01 at five. The gates disagree, so the registration plan (section 5) asks for a
  new declared run of `TMLE`: round 2, on new seeds.
- **Round 2 of `TMLE`** ([declaration](round-2/declaration.md)) runs at `5c34d8f9` on `claude/x310-run-3`, which nobody pushes to. It is read in full
  ([reading](readings/round-2.md)): two folds are a K defect, five folds pass. Rows on plans `claude/x310-run-3-ckpt`; keep it. To read again: `read` at that commit over its eight
  `look-2-*/ad-2` directories and the twelve of stage 1, about 9 minutes. Never mix them with round 1's.
- `claude/x310-run-1` and its checkpoint branch hold the first launch, which stopped unread. Nothing in them is used.
- Stage 1 is read: [readings/stage-1.md](readings/stage-1.md). Its rows are on plans `claude/x310-run-2-ckpt`; keep that branch
  until the study registers.
- Stage 2's cloud part is read: [readings/stage-2-cloud.md](readings/stage-2-cloud.md). Rows on plans `claude/x310-stage-2-ckpt`; keep that branch too.
- `TMLE` has its outcome: [readings/stage-3-tmle.md](readings/stage-3-tmle.md). Rows on plans `claude/x310-stage-3-ckpt`; keep it.
- Stage 2 is read in full: [readings/stage-2.md](readings/stage-2.md), with the repeats of `TMLE` and `LTMLE` ([reading](readings/repeat-tmle-ltmle.md)).
  Keep every checkpoint branch (`claude/x310-run-2-ckpt`, `claude/x310-stage-2-ckpt`, `claude/x310-stage-3-ckpt`, `claude/x310-repeat-ckpt`) until the study registers.
- The repeats of `SequentialDR` and `LongitudinalIPSI` ([brief 7](runner-brief-7.md)) are read ([reading](readings/repeat-sdr-ipsi.md)). To run: only
  [brief 6](runner-brief-6.md) (Google, `blip:ad` second look), the last run of round 1.
- Then check out the pinned commit and run `python -m tests.studies.two_fold_run read --inputs <every directory that holds a run.json> --output <dir>`:
  about 30 minutes for the cloud part, so run it in the background. Then register the study.
- `read` works only on the commit that drew the rows. Later stages must keep `src`, `tests/studies`,
  `tests/discrete_law*.py` and the pilot rows unchanged, so run them from `claude/x310-run-2`.
- Pilot records stay on plans branch `claude/x310-pilot-ckpt`; the rows the sizing reads are committed in
  cleverly-tmle under `tests/canonical/two_fold/pilot/`.

For the PR, once the study is read:

- Main is merged (28 conflicts). Merge it again before the PR, and refit a sample of stored draws of every cell: `two_fold_run.draw_rows` must return the stored rows.
- `G42.clustered` is at ten folds again, after the first implementation review: no cited cell holds its modifier interval at five folds with equal clusters.
- Shared-test edits of the refusal: `tests/conftest.py`, `tests/tiers.py`, `tests/few-fold-modules.txt` (the fold-mechanics tests that keep two to four folds), and
  `tests/studies/evidence/study_imports.py`.
- Shared-test edits of the merge, besides those of `fold-axis-report.md`: fits raised to their study's fold count in `_capability_sweep_support.py`, `test_dose_response*.py`,
  `test_mediation_{refusals,result}.py`, `test_truncation_label.py`, `test_support_{reason_text,dispositions}.py`, `test_targeting_curves.py`, `test_fold_targeted_support.py`,
  `test_point_contrast_{support,arithmetic}.py`, `test_point_measured_targets.py`, `test_riesz_direct.py`; and `tests/docs_map.py`.
- Register the study as [registration-plan.md](registration-plan.md) says.
- `five-fold-cvtmle` is registered: `T02.binary` and `T02.continuous` cover five folds or more, and a five-fold `rank_exposures` run reads supported.
- [pr-body.md](pr-body.md) is the draft body, with the docs waivers. List the shared-test edits of `fold-axis-report.md` in it.
- The independent review of `4860e529` is answered (registration plan, section 9). Before the PR: briefs 6 and 7, round 2 of `TMLE`, the package, and the
  roadmap item with the red readings.
- `test_plotting_x106.py::test_a_refusal_dropped_from_the_check_is_caught` failed once for a subagent on the base
  commit. It passed in three later runs and was not reproduced.

## Log

One dated entry per step, newest last.

- 2026-12-21: row opened.
- 2026-12-21: plan rev 1.
- 2026-12-21: plan review 1 (revise); plan rev 2.
- 2026-12-21: plan review 2 (revise); plan rev 3.
- 2026-12-21: plan review 3 (revise); plan rev 4.
- 2026-12-21: plan review 4 (revise); plan rev 5.
- 2026-12-21: plan review 5 clean (implement); minors folded.
- 2026-12-21: pilot driver and reader written and smoked; runner brief (3 shards); checkpoint branch `claude/x310-pilot-ckpt`.
- 2026-12-22: partial pilot read (three adaptive cells); plan rev 6 drafted.
- 2026-12-22: full pilot read (ten cells); results committed; rev 6 draft updated.
- 2026-12-22: bias read without refits (`x310_bias.py`), finite law S chosen blind, allocation, fold counts of 224 rows; plan rev 6 written, draft deleted.
- 2026-12-22: design review 6 (revise); plan rev 7; `blip:cs` A1 coverage diagnosed (fades with n, no K effect).
- 2026-12-22: design review 7 (revise, no blocker); plan rev 8; confirmation review (one clause, fixed); planning phase closed.
- 2026-12-22: implementation phase opened. Laws, learners, gates, controls, outcome table and driver written; blip SE diagnosed (no defect).
- 2026-12-22: fold-count support key built, reviewed (4 majors, fixed), rechecked (3 minors, fixed), merged into the study branch.
- 2026-12-22: sizing at 400 simulations: whole study with controls 0.983, 0.975 and 0.930 at true excess 0, 0.01 and 0.02.
- 2026-12-22: design review 1 (1 blocker in the driver, 8 should-fix), repeat (2 should-fix), confirmation (run as is); runner brief 1.
- 2026-12-22: shard 3 stopped on a `CapabilityError`. Driver fixed, reviewed, repeated clean; run commit `feec0717`; brief 1 rev 2.
- 2026-12-22: stage 1 read; controls hold; briefs 2 and 3 written.
- 2026-12-23: `blip:ad` ran 4.5 times slower than planned on Google. `EarlyStoppedCatBoost.predict` and `predict_proba`
  (`tests/studies/blip_projection.py`) pass no `thread_count`, so every worker starts a thread per CPU. The run commit stays, because a new one would
  make the rows drawn so far unreadable together; the workers start with one allowed CPU each instead (brief 3 rev 3). Pass `thread_count=1` there after the study is
  registered: it is result-neutral. Any later `blip:ad` run on more than four CPUs needs the same start.
- 2026-12-23: cloud part of stage 2 read; brief 4 written.
- 2026-12-23: `TMLE` second look read; brief 5 written.
- 2026-12-24: stage 2 and two repeated fits read; `sdr:ad` calibration diagnosed; briefs 6 and 7 written.
- 2026-12-24: main merged into the library branch; label tests main added brought to their studies' fold counts; registration plan rev 1, reviewed, rev 2.
- 2026-12-24: implementation review of the packaging and the page (13 findings, fixed). Eric chose the refusal; built, `five-fold-cvtmle` registered, both reviewed in a fresh
  context (2 blockers and 5 majors in the refusal, none in the registration; fixed, registration plan, section 9).
- 2026-12-24: the review fixes re-checked in a fresh context: two more cases of a check refused on a fit with very few clusters, fixed. Paired refit of `TMLE` read.
- 2026-12-24: round 2 of `TMLE` declared at its present standard error, reviewed twice; brief 8 written.
- 2026-12-24: round 2 merged into the library branch (`1f06b115`). At packing, round 2 gets its own artifact folder, gates and calibration blocks, beside round 1's
  ([declaration](round-2/declaration.md) says what the page must say). Shared test fixtures that fitted two or three folds of a refused estimator moved to five.
- 2026-12-24: twins tutorial run at five folds and its text updated. Every test module found that fits two to four folds of a refused estimator was run and fixed; the fast suite in full waits for CI on the PR. The 12 tests of the
  committed two-fold package fail until the study is packed.
- 2026-12-25: round 2, stage 1 read; brief 9 written.
- 2026-12-25: the page reports round 2 of `TMLE` from [its stage 1](readings/round-2-stage-1.md), and the refusal's message now says that two folds covered less often. The packaging command
  takes `--round`, and writes `tests/canonical/two_fold/round-1` and `round-2`. After the second look of `tmle:ad`: pack round 2, run `page --round 2`, and update the
  three bullets under the round 2 tables of `cv-tmle.md` by hand (coverage loss, five-fold excess with its bound, SE ratios). 16 tests of the committed packages fail until both rounds are packed.
- 2026-12-25: round 2 read in full.
- 2026-12-25: round 2 of `TMLE` packed at `36822f11` (`tests/canonical/two_fold/round-2`): the committed rows give [its reading](readings/round-2.md). The page has the final numbers. Round 1 is
  packed after briefs 6 and 7 are read; 12 tests of its package fail until then.
- 2026-12-27: brief 7 read.
- 2026-12-27: the page reports the repeated fits of all four estimators, with their three limits. The refusal stays as built: two or more distinct splits run, and the message names five folds. Left: brief 6,
  then the full read, the package of round 1, the roadmap item, a last merge of main and the PR.
- 2026-12-30: brief 6 and the whole of round 1 read ([reading](readings/round-1.md)). No runs are left. The Google snapshots of brief 6 can go; the five checkpoint branches
  `claude/x310-*-ckpt` stay until round 1 is packed. The refitted `blip:cs` rows are in the project folder `x310-blip-probe`.
- 2026-12-30: main `fcae02df` merged (51 conflicts). Round 1 packed at `95eaa256`: the 18 controls and all outcomes read as in [round 1](readings/round-1.md). Tests that main added since fit five or ten folds.
  Implementation review at `903c754b`: the `drift` learner check refused its own refits on a `TMLE` fit whose split a replicate design caps at 2 to 4 folds. Fixed at `bad89151`, with two
  sensitivity replays and the learned-rule placebo that passed splits the same way.
- 2026-12-30: repeat independent review answered at `2787f4b8` ([answers](independent-review-2-check.md)). Affected modules, the static tier, mypy, the docs build and the docs check pass. Next: the repairs are read, then the PR from
  [pr-body.md](pr-body.md), label `full-ci`. The twins tutorial is still being run again.
- 2026-12-30: twins tutorial run again, no number changed. Repairs of the third reading at `563bd64b`. The 3,000 `blip:cs` draws are refitted with X380 (project folder `x310-blip-probe`, with the page edit as `x380.patch`);
  once X380 is on main: merge it, apply the edit, commit the keyed rows, then open the PR.
- 2026-12-30: the last review clears the hold. X380 merged and its refit committed at `82e9be2a`. Library PR #1373 opened.
