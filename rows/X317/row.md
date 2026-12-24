---
priority: S3
title: Declare the measured targets of the structural nested mean rows
status: cleverly-tmle #1309 and follow-up #1311 merged, awaiting main CI 51631249586
owner: Codex X317
next: The row owner verifies main CI 51631249586, then close-row X317 for both PRs.
---

## Log

- 2026-12-23: opened from X221.
- 2026-12-23: Codex X317 claimed for planning on plans 50dd21e2d840.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR. Shared work at X237 f2bc91d981e4, X310 feec0717c49, X313 03b22e46480, X319 410c9018558 and X314–X316 planning from b8da26d12e79.
- 2026-12-24: Plan on `codex/x317-plan` @ afa7e76b9784 maps direct evidence only. Library `codex/x317-targets` @ b8da26d12e79 unchanged. Merge order in #2379.
- 2026-12-24: Plan #2383, clean independent review `codex/x317-review` @ 4a179e40474a. Start `codex/x317-targets` @ b8da26d12e79 under #2379 order. No study needed.
- 2026-12-24: Library `codex/x317-targets` @ 951d63e3cd1 includes docs 784a37fec18 and tutorial source 2ce8d625b4c. Six smoke checks passed. Three VMs running elsewhere. Preview for x317-tutorial-a up to USD 0.26. No launch.
- 2026-12-24: Library `codex/x317-targets` @ f1c6f3206b6. Claims C1 and docs D1/D2 fixed in ffa3ade96d6, repeat clean. Independent implementation review next. No launch.
- 2026-12-24: Ready to execute `codex/x317-targets` @ d12d00c83ad668e7263df287b2ceb31d482c0826. I1 and I2 cleared after independent repeats. Docs impact passed. Three slots occupied, no launch or charge. Wait for availability.
- 2026-12-24: Ready to execute `codex/x317-targets` @ 3562ff265eb54c9348c8a4b3d527fc723dae090c, superseding d12d00c83ad after merging X237 #1303 at 92073d3da04. Preserved width limits and local targets. 144 targeted checks and docs impact passed. No VM launched.
- 2026-12-24: `codex/x317-targets` @ 3562ff265eb54c9348c8a4b3d527fc723dae090c remains ready. X321 #1307 at 3e210da1897 also touches _support_rows.py. First ready lands first, X317 takes earlier merges before PR. Two running VMs at handoff, no launch yet.
- 2026-12-24: All three slots were occupied at the final prelaunch check. No launch or charge. `codex/x317-targets` @ 3562ff265eb remains pinned for tutorial-run.md.
- 2026-12-24: Ready to execute `codex/x317-targets` @ 6e54ac279c78006c728224a9d65d179e45989fd9 after X321 #1307 b10cc1be853. Only shared change adds sensitivity entries in EXEMPT_STUDIES, preserved unchanged. No launch yet.
- 2026-12-24: Run x317-tutorial-a launched per tutorial-run.md on `codex/x317-targets` @ 6e54ac279c78. Two hour reservation up to USD 0.26. No study changes. X325 #1308 has no overlapping paths.
- 2026-12-24: `codex/x317-targets` @ 80dd900923cdad921e7d7e80397b516a34baff5f. Tutorial 9 standard and 1 slow passed, independent output review clean. Verified VM and disk absent, 250 seconds estimated USD 0.009. Ruff and docs impact green.
- 2026-12-24: Opened cleverly-tmle #1309 on `codex/x317-targets` @ 80dd900923cd after plans #2470. Based on b10cc1be853, no overlapping open PR or Red main issue.
- 2026-12-24: `codex/x317-targets` @ 80dd900923cd failed test_record_summaries.py:178 in job 159466784111. The fixture now includes an unmeasured mean. Staging changes on `codex/x317-summary-test` @ 80dd900923cd while other checks finish.
- 2026-12-24: `codex/x317-summary-test` @ 904d1dbf4dbc fixes summary assumptions and lost structural rate advice found on #1309 at `codex/x317-targets` @ 80dd900923cd. Two independent reviews passed. Docs impact passed with updated PR body.
- 2026-12-24: Fast-forwarded `codex/x317-targets` @ 729933daa1904f8f71f81133028a9a0fe7c19b3b from `codex/x317-summary-test` @ 729933daa19. All three shard fixes independently cleared. PR body updated. Ruff and docs impact passed.
- 2026-12-24: cleverly-tmle #1309 merged as 08edf92f4e7b from `codex/x317-targets` @ 729933daa19. All four head workflows successful, 29 passed and three conditional skips. Main run 51610896502 queued.
- 2026-12-24: Independent review of merged #1309 found one major: the all-zero regimen mean is `ey_reference`, which the study scored, yet reads experimental. A follow-up PR from `claude/project-thread-v4r7hq` fixes it. Keep the row open until it merges.
- 2026-12-24: Fix `claude/project-thread-v4r7hq` @ 75181ce8de0e747501b2027c1b4318c03ef09767 (merge base 2239d9229ed9). Implementation review found two minors and a nit, all fixed. Waiting for independent review, then open the PR with fix-pr-body.md.
- 2026-12-24: Main 51610896502 passed. Plan rev 2 and focused review `codex/x317-zero` @ 9b9a1fc4292f accept the identity and check both clustered outcomes. Waiting for Claude to land #1311 from `claude/project-thread-v4r7hq` @ 7ed96540e9bc. Codex will close after main CI.
- 2026-12-24: X317 #1311 (`claude/project-thread-v4r7hq` @ 75181ce8de0e) before X315 (`codex/x315-variance` @ 19982e5de59) on _support_rows.py under existing order. X315 preserves the new targets. No action for X317.
- 2026-12-24: #1311 merged as 78735a9e3f88 from `claude/project-thread-v4r7hq` @ 7ed96540e9bc, all CI jobs green. Main run 51631249586 pending. The follow-up is done; the row can close once main is green.
