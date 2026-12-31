# X408: independent review of the build

2026-12-31. Read: cleverly-tmle `codex/x408` at `d0b9d0d0` with its table commit `4ec8bde8`, the [build report](build-report.md) and the [harness](evidence/harness/README.md), against [plan rev 3](plan.md).

**Verdict: the library code follows the plan. 0 blockers, 1 major, 1 minor, both in the test harness and both repaired by the reviewer.** A [later reading](reading-of-review-changes.md) found a blocker and a major in the harness that this review missed, so the harness is not cleared here. The major would have made a correct build fail the single final test. The reserved seed 40827031 is not drawn.

**Before the draw** an independent reader who did not write them checks the two things the reviewer wrote: the merge with main and the harness repair. Then the plan names the three commits.

## Commits for the final test

| role | commit | content |
| --- | --- | --- |
| table (base of all three runs) | `3992d44c4d10f80d4c2c4c945da856478d4489aa` | main `145084bb` plus the table fix |
| build | `041d48960a974c4531986168558d133f4d01c550` | the same plus X408, on `claude/project-thread-a6sggz` |

Main had moved and conflicted in `inference/influence.py`, `inference/results.py` and `longitudinal/estimator.py`. Both sides had added a line at the same place, and both are kept. The build descends from the table commit, and the two differ only by X408's 15 files.

## Findings

**M1. The harness stops on a number that main itself leaves undefined.** When the plug-in SE of a total is exactly 0, main shows limits equal to the point and a p-value of 0/0. The harness demanded a finite p-value from every shown result, on main's runs too. At the full index range on the development seed this ended both iterated-mean shards at the first `main1` run (indices 39 and 50). It happens on 2 of 400 development samples, so the chance of a stop in the real run is about $1-(1-.005)^{400}=.87$. The builder's short rehearsal of 11 indices did not reach one. *Repair:* the p-value is recorded as undefined, and the comparator accepts that only beside an SE of exactly 0 and limits equal to the point. Two new controls in `break_comparator.py` reject it beside a positive SE and reject a missing limit. Indices 39 and 50 join the development schedule. No limit, seed or count changed.

**m1. The harness could not run on the merged base or on Linux.** Development mode patched the table fix into a base that now has it, and `dependencies.txt` named two Windows-only packages. *Repair:* the patch step and the two packages are gone.

## The open question on "finite"

**The builder's reading is right.** An infinite Satterthwaite reference is a documented state, and so are undefined limits of the diagnostic interval on a withheld result. Neither is a missing number. The same holds for the p-value of M1. Each is recorded under its own mark and must be equal in all three runs. Point, variance, curve, SE, the limits of a shown interval and every other shown p-value stay required. Plan rev 4 says so in §4 B1.

## What was checked

Development seeds only. The scripts are in [independent-review/](independent-review/).

| check | result |
| --- | --- |
| The rule, recomputed from the raw table of data alone (`own.py`, `cmp.py`): 31 settings with both engines, 2 and 3 visits, dynamic and static plans, weights with zeros, clusters, folds with repeats, SDR, and working models with three links | 2,530 combinations, 205 newly withheld, 0 disagreements |
| Point, variance, curve and spread bytes, status and limits of everything else, table commit against build | 0 differences |
| The incidence table against the matching contrasts (`tabchk.py`) | 640 rows, 94 withheld, all agree |
| 16 mutations of the library, among them two of the reviewer's own: the width counts only full plans, and the working model's positive and negative parts are netted (`mut.py`) | all 16 caught by the new test file |
| Full-size rehearsal of the final test with development seeds, repaired harness (`full_rehearsal.py` shows how) | A: 288,000 decisions, 0 discrepancies. B: 400 and 60 samples, all gaps 0 |
| The harness against a wrong build | two mutated decisions were rejected by the comparator: hazard at index 1, iterated mean at index 0 |
| The three control scripts on a rehearsal of the repaired harness | all pass, 36 defects rejected by the comparator |
| Static tier, ruff, mypy, docs with `-W`, on the merged build | 12,415 passed, clean, clean, clean |

**Not checked:** the full suite, which CI runs.

**Docs.** The pages are true and state the limits: one survivor or one early event can keep an interval that is not reliable, and a combination can lose an interval that would have covered. `docs/user-guide/longitudinal.md` and `longitudinal-plans.md` do not speak of totals and need nothing. The pull request says so in two waivers.
