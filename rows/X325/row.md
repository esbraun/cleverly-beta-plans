---
order: 170.5
priority: S3
title: [Read the fold-wise clustered variance and the known-score mass in two fold-evaluated paths](scope.md)
status: Implementation in progress. Regression tests exposed the baseline errors. The first variance checks passed.
owner: Codex X325
next: Complete the stopping refusal, mass checks, independent oracles and docs. Integrate on codex/x325-folds and check GCP capacity.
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
