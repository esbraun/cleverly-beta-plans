# X165 progress

## Current state

- **State:** fixing. The F10b few-fold study ran and decided (tmle `claude/x165-few-folds`,
  pilot 6b597c39, primary f24838c2): 5-fold single splits pass (floor_5_measured); 2-fold with
  11 repeats is supported (glm_k2_r11, spline_k2_r11 pass G1 and G2; witnesses fail as
  designed). Checkpoint branch `claude/x165-few-folds-ckpt` f43904fa.
- **Branches:**
  - tmle `claude/x165-few-folds`: study, D9 redraw change, docs; main merged at e28cb03249;
    implementation review 1 READY WITH CHANGES (major: committed tables not re-readable, no
    recompute test), being remediated. Then open the results PR (body draft in the thread
    scratch `x165/pr-body.md`). Repeated fits stay `experimental` in it.
  - plans `claude/x165-decision-records`: [plan-decision-records.md](fixes/F10b/plan-decision-records.md)
    rev 3 (two plan reviews, all findings folded in).
- **How the support row is earned:** support rows cannot cite decision-file studies. Plan rev 3
  recommends (c) docs and key options now (PR-1, stacked on the results branch), then (d): rerun
  the `structural-nested-mean` licensing scenarios at 2 folds x 11 as an ordinary study record
  (about 8.5 CPU-h, paired with the base study's seeds) licensing `G42.repeated` and
  `G42.repeated_covariate_feature`. The few-fold study is cited in limits only. The decision-record
  kind (b) waits for a TMLE consumer.
- **Open decisions:** Eric's card on route (d) (2026-12-17); defaults E1-E6 in the plan's
  section 11 proceed as recommended unless he says otherwise. The two older F10 cards remain
  open with their recommended options implemented.
- **Running jobs:** none.
- **Next step:**
  1. Finish remediation, open and merge the few-fold results tmle PR.
  2. PR-1 (docs, key options, distinct-split rule) per the plan; implementation review; merge.
  3. PR-2: declare (d), design review, runner brief, run, register `G42.repeated` rows.
  4. Close X165 (move cited evidence to the audit `evidence/X165/`, then `close-row`).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-09: claim moved to thread "Deliver audit row X165"; audit started against tmle main 7f92b9e2.
- 2026-12-09: probes p01 to p07 run (SNMM, blip projection, learned regimen, separable): smokes show no alarm; candidate findings noted for promises/findings step.
- 2026-12-09: findings F1-F9 filed; findings review 1 remediated; F1 plan rev 2 passed plan review 1.
- 2026-12-09: F1 + F2 implemented. Implementation review (Opus) said ready after remediation, and its findings were fixed in 714adec5. Notebook model-based-over-time re-executed. Opened cleverly-tmle #1090.
- 2026-12-09: minors implemented; implementation review (Opus) found F3 too broad and F9 advising a fold change, plus F7 narrowing; all fixed (6b3cb848); opened cleverly-tmle #1096.
- 2026-12-09: r04b on the fix: count rule refuses 153 of 200 reps; the 47 survivors cover 0.68 on the A1 blip and node-1 intercept, 12 warned. Filed F10 (major proposed).
- 2026-12-09: C6 ladders done (SNMM, blip, learned, separable); overhead passes, memory breaches filed as F11 (owner X137); evidence notes for X137 and X141.
- 2026-12-09: F1 joint cell rule (all-level complement, one-hot reference, three-level joint sets) added to #1090 after an Opus review (ad7acacc).
- 2026-12-09: F10 plan rev 2 and rev 3 after plan reviews 1 and 2 (k_eff floor, registered laws' k_eff table, study redesign).
- 2026-12-09: F10 plan review 3 (sign-off of rev 3, ready with changes) applied as rev 4.
- 2026-12-09: Eric rated F10 major, fix after audit phase. Floor implemented (a5053278); study, driver and design test written; study design reviews 1 to 3 (Opus) remediated through 561b3cd6; plan rev 5. Cards to Eric on judging K and close-call cells.
- 2026-12-10: #1096 package check failed on scikit-learn 1.10 (C deprecation); merged main with the <1.10 cap (#1120), all 33 checks green, admin-merged (6bf876bf).
- 2026-12-10: F10 tune + pilot run (10.3 CPU-h); pilot stopped at the gate (rule review): only the 2-fold arms bind, a 2-fold interval defect, not the floor ([pilot gate review](fixes/F10/pilot-gate-review.md)). Split card to Eric.
- 2026-12-10: F10 branch merged main; floor family gated on 1- and 10-fold arms, resize stage (R = 2,400), design review 4 (Opus) remediated (c9da6c5a); plan rev 6; primary brief 2.
- 2026-12-10: plans #1545 merged (F10 rev 6, primary brief 2). F10b plan rev 1 (Opus high) and plan review 1; rev 2 recommends a few-fold refusal plus a measured 5-fold arm; repeats is option B on a card.
- 2026-12-10: Eric chose F10b option B; plan rev 3; implementation started on tmle claude/x165-f10b.
- 2026-12-10: F10b plan rev 3 merged (plans #1549). Parts A and B implemented on tmle claude/x165-f10b; implementation review 1 (0 blockers, 1 major: refuter refits of valid clustered fits were refused) remediated in 224f047a.
- 2026-12-10 21:05Z: Eric paused non-release work. F10 primary keeps running; F10b code lands for 0.2.11 after the F10 PR; the few-fold study is paused until after the release.
- 2026-12-11: F10 primary passed (K = 5); registered; tmle #1138 merged (039eb2e5) after three CI fixes. F10b merged main, 1,436 targeted tests pass, docs-impact passes with three waivers; tmle #1142 opened.
- 2026-12-11: tmle #1142 merged (bc294897) after two CI fixes (seed-site audit entry; a history-rows witness fit moved to in-sample). Release work for X165 done; few-fold study waits for 0.2.11.
- 2026-12-16: F10b few-fold study declared on tmle claude/x165-few-folds (1d13fcf33a). Design review 1 REVISE: D9 (b) learner redraw implemented as a library change, with environment checks, predictive G2 and failure-bound gates, conditional k3 and the slim layout (396027b053). Design review 2 READY WITH CHANGES, folded in (1d1f5d2ba6, df6db2e799). Checkpoint branch created; runner brief written (fixes/F10b/runner-brief.md), on HOLD for Eric's D9 card.
- 2026-12-17: few-fold study decided (f24838c2); decision-records plan rev 1-3 with two Opus plan reviews; route (d) on a card to Eric.
