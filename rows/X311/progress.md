# X311

## Current state

- State: S3, GCP verification and docs review. [Implementation review](implementation-review.md) and [repeat claim review](claims-review.md) passed at 6205f72bc7d. Focused groups passed 33 and 50 tests. Launched one Spot worker for [regression verification](verification.md), no new study. X237 #1303 has capability sweep failures. X311 (`codex/x311-band` @ 6205f72bc7d) and X237 (`claude/project-thread-2p7gdd` @ a758cbf7182c) now follow first green and ready in `_summary/vocabulary.py`. Trial merge clean. The later merge preserves both note keys. Take the first merge before opening if available. No refresh of an open PR except a conflict or failing check. The same first-green order applies to `docs/user-guide/reading-output.md`. X237 changes width near line 165 and X311 adds the targeting band to the inventory near line 320.
- Branches: `codex/x311-gates` @ 5b1c2102f793, `codex/x311-band` @ 6205f72bc7d.
- Open PRs: None.
- Running jobs: GCP x311-check-a, two-hour limit, $0.26 reserved. See [commands](verification.md). Coordinator records checkpoints on codex/x311-gates or its successor. Docs await the revised head.
- Scratch: none
- Open decisions: None.
- Next step: Correct plot guidance and the band inventory. Check the rendered docs on the revised head and record the VM results and cleanup.
