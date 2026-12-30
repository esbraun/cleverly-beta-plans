# X335 progress

## Current state

- State: code reviewed, study read and registered.
- Branch: cleverly-tmle `codex/x335`, PR 1362 (label full-ci), head `37d5a41a`. Static tier and docs build pass there.
- Running jobs: none. The shard branches `x335-run-1` to `x335-run-8` of this repo hold checkpoints of the finished run and may go.
- Waiting for: the independent reading of the study code (`interval_audit.py`, `red_cells.py`, the failure rules and two test files), then CI.
- Next step: fix its findings, merge PR 1362 as a merge commit when every job is green, then `python tools/plans.py close-row X335`.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-28: pilots (`evidence/`, table `summary.csv`; the draws are not kept, the scripts make them again) and plan rev 1.
- 2026-12-28: plan review, its remediation, new pilots (rare arm, strong confounding, three nodes with the mechanism refitted) and `chances.py`. Plan rev 2.
- 2026-12-28: repeat of the plan review, clean after 4 text fixes. Plan rev 3.
- 2026-12-28: independent challenge and its check. New draws of the rare arm and no effect are described in the check; scripts in `evidence-review/`.
- 2026-12-28: independent challenge, its check, and plan rev 4.
- 2026-12-28: the challenge's repeat, 4 minors, plan rev 5 final.
- 2026-12-28: built, pushed, and merged with main. The conflicts were text only: both sides' entries stay, and the support cases of G47 and T57 are gone.
- 2026-12-29: review of the finished change; fixes pushed; pilot briefed (about 76 CPU-hours).
- 2026-12-29: forecast of the older studies finished; pages and ledger corrected at `45ae2b06`. The pilot still runs on `4b969a50`, whose library code is the same.
- 2026-12-29: repair run merged into the work branch and reviewed; controls piloted. Next: merge main once cleverly-tmle PR 1363 is in (conflict in `longitudinal/_memory_guard.py`: keep both sides).
- 2026-12-29: pilot read, study declared, design reviewed twice, run command smoked in two shards and merged.
- 2026-12-29: owner's decision on the older adaptive three-node study: keep it as a record, measure it anew (cell U10). The failure rules, descriptions and row checks of the registration are written, not pushed.
- 2026-12-30: study read and registered, pushed at `37d5a41a`.
