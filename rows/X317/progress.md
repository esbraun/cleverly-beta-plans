# X317 progress

## Current state

- State: cleverly-tmle #1309 and #1311 both merged, checking main CI 51631249586
- Claude merged #1311 at 78735a9e3f88 from `claude/project-thread-v4r7hq` @ 7ed96540e9bc after green CI, docs-impact and verification. Merge tree identical. Main CI 51631249586 pending.
- Open decisions: none. Only a directly gated statistic qualifies.
- Open PRs: none in the library.
- Running jobs: no studies or owned VMs.
- Next step: Verify green main at 78735a9e3f88 and close with both PR numbers.

## The question

The seven `G42.*` rows (`StructuralNestedMean`) are the only regimen rows with `targets=None`, so every
regimen mean and contrast of such a fit takes its label from the configuration alone. They sit in
`UNDECLARED` of cleverly-tmle `tests/unit/test_measured_target_inventory.py`.

1. A regimen mean is linear in the fitted blips. Decide whether a passing coefficient cell covers such a
   mean, or whether only a mean or contrast with its own gated cell counts. The second is X221's rule for
   every other row: a target is a statistic, plans, cause, visit and interval kind, and it is supported only
   when the row declares it and a gated passing check scored it (cleverly-tmle PRs #1264 and #1274).
2. Map the primary scenarios and calibration cells of the studies the rows cite, as X221 Part B did in
   `tests/end_of_study_targets.py`.
3. Declare, extend the mutations, update the tutorials that print a label (model-based-over-time does).

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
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
- 2026-12-24: Main 51610896502 passed. Plan rev 2 and focused review `codex/x317-zero` @ 9b9a1fc4292f accept the identity and check both clustered outcomes. Waiting for Claude to land #1311 from `claude/project-thread-v4r7hq` @ 7ed96540e9bc. Codex will close after main CI.
- 2026-12-24: Claude merged #1311 at 78735a9e3f88 from `claude/project-thread-v4r7hq` @ 7ed96540e9bc after green CI, docs-impact and verification. Merge tree identical. Main CI 51631249586 pending.
