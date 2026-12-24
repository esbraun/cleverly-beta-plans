---
order: 170.5
priority: S3
title: [Read the fold-wise clustered variance and the known-score mass in two fold-evaluated paths](scope.md)
status: Closed. Both X187 follow-ups fixed by cleverly-tmle #1308, merged at 2239d9229ed9. Main CI passed.
owner: Codex X325
next: None. See the archived verification and reviews at the pinned plans commit.
---

## Log

- 2026-12-23: X325 opened from two follow-ups of X187 part B, cleverly-tmle #1279, merged in #1285.
- 2026-12-23: Codex X325 claimed both X187 follow-ups against library main b8da26d12e79.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X237 #1303 (`claude/project-thread-2p7gdd` @ f2bc91d981e) on inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X310 (`claude/x310-fold-axis` @ c7bdc39ac01) on tmle.py and cv-tmle.md. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X313 (`claude/project-thread-751ciw` @ 03b22e46480) on tmle.py and CV and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X314 on inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X315 on tmle.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X319 (`claude/project-thread-95tudv` @ 410c9018558) on tmle.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) on omitted_variable.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-24: Reproductions on `codex/x325-plan` @ f610b0208e51 show both mass errors and mismatched limits for rows and clusters. See [numbers](reproduction.md).
- 2026-12-24: Plan rev 1 on `codex/x325-plan` @ 494d6b2954d0 specifies the fold variance and declared mass checks.
- 2026-12-24: Plan review `codex/x325-plan-review` @ c3099f1bc7a3 found repeated stopping margins differ. Rev 2 @ f24f131697b6 keeps point bounds but withholds those limits at every strength.
- 2026-12-24: Fresh review on `codex/x325-plan-recheck` @ 36838129f815 closed the blocker. Implementation starts from b8da26d12e79 on codex/x325-folds, codex/x325-mass and codex/x325-witness.
- 2026-12-24: Baseline and implementation checkpoints. Library `codex/x325-folds` @ 50bbb2fbe24, `codex/x325-mass` @ 51904c03d03 and `codex/x325-witness` @ b5594d7125c. Three focused variance controls passed. No study planned. The three GCP slots were occupied at the last check.
- 2026-12-24: At 18f8199e37ca the two original examples match to 1e-12. All 11 declared-mass cases and 28 limit cases passed with five affected cases rechecked after final assertions. The first docs impact check passed without waivers. Library `codex/x325-folds` @ 18f8199e37c, `codex/x325-mass` @ a6b0e2e27f3 and `codex/x325-witness` @ af6d23d5c1b.
- 2026-12-24: Implementation review 66ff7662aeb2 passed nine checks. Statistical review 75cc230f17d0 requires qualifying ratio bias. See docs-review.md for three documentation findings. Library `codex/x325-folds` @ 28de48ba9bd, `codex/x325-mass` @ a6b0e2e27f3 and `codex/x325-witness` @ af6d23d5c1b.
- 2026-12-24: Repeat reviews 1f0137e46fa9, eb0944a407dd and 2f9862e4857e closed all findings. All 37 refusal tests passed. Docs impact passed again without waivers. No ledger changes. Three VMs active, no slot taken. Library `codex/x325-folds` @ 29f6e430136, `codex/x325-mass` @ a6b0e2e27f3 and `codex/x325-witness` @ af6d23d5c1b.
- 2026-12-24: X237 merged first in #1303. Library `codex/x325-folds` @ c6f0795668ec includes 92073d3da04. The reviewed patch ID 6bd4ec7af2b1 is unchanged and docs impact passed. All slots still occupied at 02:09 Pacific.
- 2026-12-24: At 04:24 Pacific launched x325-checks-a through study_vm.py on a free slot, one hour reserved at USD 0.13. Checking c6f0795668ec. X321 PR #1307 at 3e210da18971 is in CI under the agreed first-ready ordering.
- 2026-12-24: X321 #1307 merged first at b10cc1be853. Its general missing-limit guard also handles the X325 stopping refusal, so both readings retain the new level argument. Switched verification to aa493a50c859 before any checks began. Added the shared part G tests.
- 2026-12-24: X321 sync review a44e627a7263 passed. On aa493a50c859 all 2,501 targeted tests, lint, formatting and mypy passed. Fixed two docs links in 7a1953686b86. Independent review, prose, strict build and docs impact passed. GCP cleanup verified. Opened cleverly-tmle #1308 at `codex/x325-folds` @ 7a1953686b86.
- 2026-12-24: X314 (`codex/x314-harness` @ 42e467df5ab) shares tmle.py, summary vocabulary and inference docs with X325 (#1308 @ 7a1953686b86). Existing first-ready order applies. X314 takes earlier merges and preserves clustered refusals.
- 2026-12-24: Clean CI on 7a1953686b86 identified two additional in-page references absent from the incremental build warnings. Replaced both with the exact subsection title in b7dcaa485e48. Independent review, prose and docs impact passed. No code changed.
- 2026-12-24: Clean docs passed. The widened-interval mutation needed a current source anchor and a control retaining draw metadata. Both focused checks and independent review passed. PR #1308 updated with `codex/x325-folds` @ 42b3a311659c.
- 2026-12-24: At 42b3a311659c the learned endpoint differed by one last-bit step. Restored partition arithmetic without changing the exact gate. Seven focused cases, a deterministic discriminator and fresh review passed. CI on `codex/x325-folds` @ b972dc914678.
- 2026-12-24: Merged cleverly-tmle #1308 as 2239d9229ed9 after 29 passing checks at b972dc914678, including both previously failing shards. Three conditional jobs skipped. No open PR runs. The patch ID a75e623434a8 matches the branch and X317 changed no shared file. Main CI run 51612197496 pending.
- 2026-12-24: Verified main push run 51612197496 at 2239d9229ed9, 26 successful and two conditional skips. Zero-strength limits match at matched levels or explain the repeated-stopping hold. Conditional cluster checks use declared or observed mass as fitted. No registered study changed. One GCP worker and disk verified gone, estimated USD 0.04. X325 closed.
