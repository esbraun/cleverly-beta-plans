# X165 progress

## Current state

- **State:** fixing. The F10b few-fold study is declared, design-reviewed and briefed. The run
  is on HOLD until Eric confirms D9. F10 and the F10b code are done and merged (tmle #1090,
  #1096, #1138, #1142).
- **Branches:**
  - tmle `claude/x165-few-folds`: the declaration, driver, design test and the D9 (b) library
    change. Heads 1d1f5d2ba6 (review 2 fixes) and df6db2e799 (slim kept fits per arm); the
    run pins **df6db2e799**.
  - tmle `claude/x165-few-folds-ckpt`: the checkpoint branch, created at df6db2e799.
  - plans `claude/x165-finish`.
  - No open PR. The tmle PR opens after the results; the body draft is in the X165 scratch
    notes, `pr-body.md`.
- **Reviews:** design review 1 (REVISE, all fixed) and design review 2 (READY WITH CHANGES,
  r2-m1/m2/m3 and n1/n2 folded in).
  - The library change: a repeated fit redraws a split whose nuisance learner raises a
    `DataError`, within the 3S cap, recording `fold_redraws` and `learner_redraws` separately.
  - The pilot gates before the primary:
    - the joint coverage-and-failure family pass at 0.95;
    - every cell's own failure-bound pass at 0.5;
    - each single-split gated arm's predictive G2 pass at 0.8;
    - each witness's predicted chance of failing G2 at 0.9;
    - the k3 arms enter the primary only if both predict a G2 pass of at least 0.5.
- **Outputs decision** (the coordinator's call, taking the recommended option of Eric's card):
  commit the summaries and slim kept tables (`kept/<arm>.csv.gz`). The raw chunks go to the
  `-ckpt` branch only, with their sha256 in `sizing.json` and `decision.json`.
- **Open decisions:**
  - The D9 card to Eric (learner redraw; option b recommended and implemented). The brief does
    not start until the coordinator confirms Eric's choice.
  - The two older F10 cards (how K is judged; close-call cells) are still open, with their
    recommended options implemented.
- **Running jobs:** none.
  - Brief: `fixes/F10b/runner-brief.md`. Claude or Codex Cloud: Part 1 is the pilot (2
    shards) then size; Part 2 the primary (6 shards); Part 3 decide.
  - About 230–330 CPU-h plus 20–50 for top-ups, and about 24–40 h to a pushed result.
  - GCP VMs do not fit better (two waves, about 60 VM-hours).
- **Scratch:**
  - runner: `/home/user/x165ff-run`, `/home/user/x165ff-ckpt`, `/home/user/x165ff-results`;
  - thread: `/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/x165`
    and `.../x165ff` (the tmle worktree), and the smoke run `.../smoke2`.
- **Other rows:**
  - F10 constraint: registered SP at n = 500 has min k_eff 8.6; a floor K <= 8 moves no
    registered study.
  - TRACKER: X165-F10 is row 9n, X165-F3..F9 row 9o.
  - F6 (G66 id) goes with X182. F8 goes with X168-F2 / X183. F11 is X137's.
  - The D7 cross-estimator check is queued with the coordinator.
- **Next step:**
  1. Eric answers D9.
  2. The coordinator starts brief Part 1.
  3. Read `sizing.json` and start Part 2, then Part 3.
  4. Read `decision.json`, add a `G42.repeated` support row if the repeated route passes, and
     open the tmle PR from the draft body with the release-notes line.
  5. Close the row.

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
