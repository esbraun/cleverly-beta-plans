# X418 confirmation, run of 2027-01-02

Library: cleverly-tmle `c3d7e472c513834c5aa78efbe65f2458d642a0d8`, head of `claude/project-thread-eyeqgy`, equal to its upstream, clean.
Plans: `b4db0c097ef109949843bdc20f90f9714c60914c`, contained in `origin/main`, clean. Main had moved on, so the check "HEAD equal to upstream" was read this way.

- One Spot c3d-standard-8, Python 3.13.18, locked dev environment, six workers, one numerical thread each.
- Before the draws: 628 floors, 616 of them at 40; 120 cells; `gate.py size` exit 0.
- Draws from 02:00:09 to 03:16:11 UTC, 7.21 CPU-hours by the scripts' own timings (`run.log.gz`, one line per cell and part, mixed over the workers).
- 100 parts of 1,200 fits, exit 0, no part repeated, no preemption. `parts.sha256` has their hashes. The parts are on branch `x418-confirm-ckpt`, `rows/X418/evidence/confirm/parts`.
- One merge on the machine, after its parts had the same hashes as the verified downloads: exit 0, 2,412 rows, three counts of targets, one decision (`report.jsonl`).
- `targets.md` lists by name every target that failed, was not judged or was sparse, at each line.

| Line | Failed | Not judged | Sparse | Judged |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 0 | 303 | 56 | 445 |
| 30 | 0 | 198 | 40 | 298 |
| 40 | 0 | 104 | 28 | 136 |

Decision printed by `gate.py`: 20.

In `run.log.gz` the bucket and machine names are replaced.
