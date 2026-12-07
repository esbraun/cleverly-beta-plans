# X94 part D progress (joint-learner interval fix)

X94 parts (a) to (c) closed 2026-12-02 (archive/INDEX.md; full history in git at c4e2ef2). Part D
reopens the row for the opt-in improved joint fit and study S-d; plan `plan-d.md`.

## 2026-12-02: part D (joint interval fix), thread "Fix joint learner interval width"

- Diagnosis `rows/X94/joint-interval-diagnosis.md`: J's wide SE hides a 0.29-0.50 SD remainder bias; network Q is weak on S-c's law; canonical dltmle no better; scripts in `rows/X94/joint-interval/`.
- Eric 12-02: default canonical (dltmle) unless findings say otherwise; ship both: canonical default plus opt-in improved fit (full-path targets, seed ensemble, stacked initial with the user's learners).
- Plan `rows/X94/plan-d.md` rev 2, Opus review + re-review: verdict implement (minors in its section 11).
- Next: implement on a branch from cleverly-tmle main once PR C merges; implementation review; S-d exploration screen, declaration, design review, timing, pilot brief.
- Implementation (cleverly-tmle `claude/project-thread-icanou`, 783af34b4): D1 `td_lambda`, D2 `n_networks`, D3 `LTMLE(joint_initial="stack")`, preset `TDTransformer.full_path_ensemble()`, docs (methods-learners.md, longitudinal-tmle.md). Tests: `test_torch_td_lambda.py`, `TestEnsemble`, `test_joint_stack.py` (22). Opus implementation review running (read-only).
- S-d exploration screen running: `rows/X94/joint-interval/screen_sd.py`, draws 0 to 3 on an exploration stream (sample seed 7,740,000 + rep), arms JI, JS (poly2 S), JS0. Next: review fixes, screen reading, S-d declaration + design review, timing, pilot brief to a runner.
- 05:2x: review fixes pushed (47781b8ed). Screen read (`sd-screen.md`): JS cuts Q RMSE 25% vs JI; S library fixed to poly2 in (W, L_t). S-d harness on cleverly-tmle at 0537d6f46 (`tests/studies/deep_ltmle_stack.py`, `_pilot.py`, design tests; smoke n=600 in `joint-interval/screen/smoke_sd_n600.txt`). Running: Opus design review of S-d; single-thread timing of one n=2000 draw. Default library inside S: 380 CPU-s per fit at n=2000 vs 0.5 for poly2. Next: design-review fixes, brief, pilot via a runner.
- Design review of S-d: "fix first" (`design-review-sd.md`, with resolutions). Fixes pushed at cleverly-tmle 87f38c927: per-node readings, JSn arm, bias in sizing, JS's two-sided vs conservative readings with pre-stated trigger, paired Q and JS - KS readings, seed hygiene; 27 design tests pass. plan-d section 5 updated. Timing: 778 CPU-s per draw single-thread at n=2000 (pilot ~87 CPU-h at 400 draws, ~346 at 1,600). S cost with the default library: 380 CPU-s at n=2000, 915 at n=8000 (poly2 0.5 and 1.0); in methods-learners.md.
- Re-review: "run the pilot"; its two reading majors and minors fixed at cleverly-tmle d829a8d90 (`design-review-sd.md`, re-review section).
- Handoff state: see the newest entries below.
- 11:18Z: S-d pilot shard 4 (draws 320-399) done on `claude/x94-sd-pilot-4` at 6e5189b7 (5.2 h wall, no restarts). Check: 80 draws in full; one JSn fit failed (draw 380, "quasibinomial IRLS did not converge" in the harness GLM on the non-Markov library), no other failures. JSn is reporting only; its readings skip the failed draw. Shards 1-3 still running.
- 11:24Z: shard 3 (draws 240-319) done on `claude/x94-sd-pilot-3` at 44b6f925 (5.4 h wall, part r240 30% over estimate). 80 draws in full; JSn failed on draws 264 and 276 (same IRLS non-convergence), nothing else. JSn failure rate so far 3/160: report it with JSn's readings.
- 14:01Z: shard 1 (draws 0-119) done on `claude/x94-sd-pilot-1` at faf1cd1f (7.8 h wall, ~31 CPU-h). 120 draws in full. Draw 73: every poly2 stack arm (JS, KS, JS0, XS1-3) failed with "quasibinomial IRLS did not converge" in the harness GLM; JSn failed on draw 76. A gated-arm failure: diagnosing (capturing the failing fit on draw 73); candidate fix is the GLM's existing opt-in `numerical_separation=True` for the declared library, which changes only fits that raised, applied before the extension and primary. Shard 2 still running.
- 14:12Z: shard 2 done; all four merged on cleverly-tmle at d5c29da4f; reading in `sd-pilot-reading.md` (status extend; JS bias 0.10-0.21 SD, a learner remainder; JS0 and KS unbiased).
- Draw 73 diagnosed: undamped IRLS cycling from the intercept start (maximum exists). Fix: opt-in `step_halving` in `tests/studies/fractional_glm.py`, S-d's libraries opt in, fixture + tests (cleverly-tmle 18a683841). Extension brief `runner-brief-sd-ext.md` (six shards, `claude/x94-sd-ext-1..6`, ~320 CPU-h) sent to coordinator.
- 2026-12-03 00:50Z: extension runners hit cloud VM restarts about every 30 min (shards 1, 3, 4), killing 2.7 h parts. Added `--chunk` (parts of a divisor of 40; resume skips windows a finished part holds; draws seeded one by one, so no row changes) at cleverly-tmle 3cc13a0d7; told all six shards to merge it and relaunch with `--chunk 4`. Merging the extension: parts of 40 and of 4 load together (`load_rows`).
- 03:06Z: extension shard 2 (600-799) done on `claude/x94-sd-ext-2` at 000c37e8 (four 40-draw parts, ten 4-draw parts).
- 05:50Z: extension shard 6 (1400-1599) done on `claude/x94-sd-ext-6` at 65fe5cb7.
- 06:50Z: extension shard 5 (1200-1399) done on `claude/x94-sd-ext-5` at 45c7b34f. Waiting on shards 1, 3, 4.
- 07:08Z: extension shard 1 (400-599) done on `claude/x94-sd-ext-1` at a290426f. Waiting on shards 3, 4.
- 08:12Z: extension shard 3 (800-999) done on `claude/x94-sd-ext-3` at dc2f06e0. Waiting on shard 4 (1000-1199).
- 2026-12-03: 1,600-draw reading "diagnose" (no defect); decision card to Eric pending (recommended: improve the blend first). Plan D2 (`plan-d2-draft.md` rev 2.1: targeting within bins of logit pi-hat, H-lin, isotonic g) reviewed twice ("proceed to screen"), sources read first-hand (`sources-d2.md`). Screen harness at cleverly-tmle 2a0cedeca (`tests/studies/deep_ltmle_stack_screen.py`, replay controls exact). Stage A brief `runner-brief-sd2-stageA.md` sent to coordinator.
- 16:19Z: Eric chose "Improve the blend first" (after a misclicked card). Stage A screen proceeds.
- 16:26Z Eric: finish this row, don't pick up a new row after it (usage).
- 2026-12-04 03:33Z: D2 stage A done (runner plans branch `claude/x94-sd2-stageA` b6efac2a, copied to `screen-d2/stageA/`). No survivor (`screen-d2/stageA-reading.md`): H-lin, H2 and H4 do not reduce the bias, ISO helps only at t3. Plan fallback: S-d primary with JS's bias as a limit (~640 CPU-h at 3,600 draws). Eric's cost call is on a card (options: primary with the bias as a limit; register the 1,600-draw pilot as measured, no primary; drop the opt-in). Stage B not run.
- 2026-12-04 15:16Z: Eric chose "Run primary, bias as a limit". Declaration `sd-declaration.md` rev 1 (R 3,600 property draws + 1,000 table fits, ~820 CPU-h; KS gated; JS gated with pre-declared red readings: conservative SE and learner-remainder bias, owner X94). Next: design review, properties module + regenerate driver (cleverly-tmle branch), smoke, runner brief.
- 2026-12-04 16:00Z: declaration rev 2 (design review NOT READY → fixed; re-review READY WITH FIXES → R1-R5 fixed). Run code at cleverly-tmle 15d90db5c5 (`deep_ltmle_stack_properties.py`, `tests/canonical/deep_ltmle_stack/regenerate.py`). Runner brief `runner-brief-sd-primary.md` drafted (12 shards, COMMIT placeholder until the two-shard smoke + merge passes). Waiting on Eric's card: conservative SE reading + ~950 CPU-h.
- 16:15Z: switched the record to `reporting` before the run (expected no-defect JS reds; gated would refuse to publish). Two-shard smoke (n 600, 2 draws) at cleverly-tmle 336ce617d3: both shards complete, merge wrote the artifacts and manifest; the property summary, bias and calibration readings and the shift check run on the smoke's real checkpoints. Brief final at that commit; sent to the coordinator once Eric answers the conservative-reading card.
- 18:59Z: Eric chose "Yes, conservative reading" (~950 CPU-h). Brief sent to the coordinator for twelve runner threads.
- 2026-12-05 12:10Z: shard 5 done (claude/x94-sd-results-5 3f9bfc0f, 17 h, 1 restart; py 3.13.14 numpy 2.5.4 scipy 1.18.1 pandas 3.1.1 sklearn 1.9.1).
- 12:51Z: shard 1 done (claude/x94-sd-results-1 abad7aab, no restarts, same versions).
- 13:00Z: shard 6 done (claude/x94-sd-results-6 253617cc; 2784 keys = 84 table fits, expected for blocks of 1,000/12).
- 13:51Z: shard 11 done (claude/x94-sd-results-11 79d4297a, 2 restarts).
- 14:02Z: shard 4 done (claude/x94-sd-results-4 4fed7ecc, no restarts).
- 14:05Z: shard 3 done (claude/x94-sd-results-3 233fc49d, 1 restart; stale .started markers to ignore at merge).
- 14:16Z: shard 2 done (claude/x94-sd-results-2 af6bb60b, 1 restart).
- 14:17Z: shard 8 done (claude/x94-sd-results-8 508b29eb, no restarts).
- 14:51Z: shard 10 done (claude/x94-sd-results-10 88ac5b27, no restarts).
- 15:13Z: shard 7 done (claude/x94-sd-results-7 b73aa5af, no restarts; stale .started markers). Remaining: 9, 12.

## Handoff (2026-12-05 15:20Z, paused by Eric for usage)
- State: S-d primary running at cleverly-tmle 336ce617d3 (branch claude/project-thread-icanou, pushed, clean). Shards 1-8, 10, 11 done; 9 and 12 running. Each result is on cleverly-tmle `claude/x94-sd-results-<k>` under `sd-run/shard-<k>/` (some hold stale primary `*.started` markers; drop them before merging).
- Next (only work allowed until Eric lifts the pause): when 9 and 12 report, check out 336ce617d3, fetch the twelve results branches, and run `python tests/canonical/deep_ltmle_stack/regenerate.py --merge <12 dirs> --output <scratch>` with `uv sync --frozen --extra dev --extra torch` and thread vars at 1. Then read properties.csv per `sd-declaration.md` section 4/4a (calibration_reading, bias_reading, remainder_agreement, shift_failures). Commit the artifacts to tests/canonical/deep_ltmle_stack/ and register.
- Paused (not started): the method-evidence page, the support row leaving experimental, the cleverly-tmle PR, and plans PR #1311's merge (green; needs Eric).
- Open decisions: none.
- 15:58Z: shard 12 done (claude/x94-sd-results-12 324cf0c7, no restarts). Remaining: 9.
- 2026-12-05 16:50Z: shard 9 done; all 12 merged in the declared form; artifacts at cleverly-tmle 04b9844fd6. Reading `sd-primary-reading.md`: registers (KS green, XS1 and shifts hold; JS conservative on risk_always_t3/t5, bias limit on ate_t5 0.218 SD). Next after the pause: red-cell owner rows, evidence page, support row, cleverly-tmle PR (listed in the reading).

## 2026-12-06: resumed after the pause (thread "Ship X94 Deep LTMLE improved joint fit")
- Eric lifted the pause and asked to restart X94 (12-06 20:14Z, via the coordinator).
- Merged main into cleverly-tmle `claude/project-thread-icanou` (bf3a283dd9; conflicts in `_support.py` and `validation/longitudinal.py`, kept both sides).
- 4cbac954e9: the keep-sites gate (which counts `fit_panel` since PR C) allows the seed-ensemble member fits as fits inside the outer learner.
- 5a554201ae, c87bbdeafa: S-d registered.
  - Owners `X94-stack-conservative-se` and `X94-stack-learner-remainder`.
  - Page `method-evidence/deep-ltmle-stack.md`.
  - Support row G68 for `joint_initial="stack"`; the network-only joint fit stays experimental.
  - The three table-phase bias-leg red rows (ATE t3 and t5, risk_always_t5) were put under the remainder owner, per declaration 4a. This is under review.
- acf008bdeb: `joint_initial=` is an ENGINE_ONLY refusal on method objects.
- Next: an independent review of the registration (running), docs-impact, the cleverly-tmle PR, admin-merge on green, then close the row.
