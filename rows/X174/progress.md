# X174 progress

## Current state

- State: audit done; findings filed (no blocker or major; minors X174-F1, X174-F2). Scale: pilot,
  R0 and an n ladder here (L0); R1 (CatBoost) by a runner, folded in (all pass; default
  `refute(fit)` is the unusable class at R1, about 15-23 h, information since the guide states the
  cost up front).
- Branches: plans `claude/project-thread-cgo7mq` (this audit); R1 runner `claude/x174-r1-runner`
  (prune after its table is folded in).
- Open PRs: none (audit plans #1555 merged; R1 fold-in PR, see the log).
- Running jobs: none. Scratch: none left (`/tmp/audit-X174`, `/tmp/audit-X174-R1` deleted).
- Open decisions: none.
- Next step: implementation phase, one batched minors fix in cleverly-tmle:
  - F2: name the `future_treatment` and negative-control z as the normal-equivalent z of the
    p-value on asymmetric intervals, print value / SE beside it, "z > 8 (p-value floor)" at the cap,
    unit test at a large effect. No study.
  - F1: the fix plan chooses between storing the placebo, subset and random-common-cause draws
    in the checkpoint (per-draw seeds: result-determining, regenerates the `refuter_calibration_*`
    studies, Opus design review first) and a call-time warning that `checkpoint=` and `progress`
    do not cover those tests (no study). See the finding's disposition.
  - Then close the row (`tools/plans.py close-row`).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit run by thread "Deliver audit row X174" (claim moved from "Work through
  unclaimed audit rows", which owns X152 and X160 only). promises.md (19 promises), probes
  p01-p09, coverage.md, findings X174-F1 and X174-F2, scale evidence
  `rows/X143/audit-evidence-X174.md`. Opus findings review: asked for the evidence file, a capped-z
  check (became F2), an R1 usability class (R1 runner; the library states the cost up front, so
  any class is information), a resume probe (p08, holds), and the F1 study consequence (amended).
- 2026-12-10: plans #1555 merged the audit. R1 runner finished (branch `claude/x174-r1-runner`
  18b3e8a); its table is folded into the evidence: per refit 0.96-0.99x, peak 2.75 GiB, refits
  equal planned, default `refute(fit)` about 15-23 h at R1 (information, no finding). Base LTMLE
  1M memory note handed to X137 through the coordinator.
