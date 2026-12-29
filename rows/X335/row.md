---
priority: S1
title: Check the learned regimen's variance for the covariance between folds
status: the finished change and the study's registered form are reviewed ([review](implementation-review.md)); the sizing pilot runs; cleverly-tmle PR 1362, work on `claude/project-thread-o6u2nc`
owner: cloud review thread
next: the owner's answer on the older adaptive study; read the pilot and set the sizes, declare and run the study; the pull request does not merge before the study is read
---

## Log

- 2026-12-25: X335 opened.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S1. With no effects a `supported` 95% interval covers .87 ([scope.md](scope.md), Triage). Statistical. It follows X332.
- 2026-12-28: claimed for the plan and the plan review. The plan builds on X332's rule while its study runs.
- 2026-12-28: [plan](plan.md) rev 1. X332's term carries over, exactly, at any number of nodes. Pilots: no effect .878 to .947 at two nodes and .877 to .948 at three; a rule with one coefficient per arm .888 to .915. The label is `experimental` at every fit: the coordinator's choice, not the owner's, open to change until the code merges.
- 2026-12-28: [plan review](plan-review.md) of rev 1: amend then implement, 5 majors. A pair without followers would stop a fit that runs today; a rare arm at both nodes reads .930 and was not in the plan; the study sizes missed the .90 chance; a straddling SE ratio had no end; constant .05 at three nodes had no cell. Rev 2 answers all 16 findings. The mechanism is now refitted for each pair of folds, the study has cells for the rare arm and for .05 at three nodes, and its gated cells pass together with a chance of .94.
- 2026-12-28: the plan review's repeat found all 16 answers good and 4 minors, fixed in rev 3. The review is closed. Plan rev 3 (the commit that adds this line) waits for its independent challenge.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 3 majors, 9 minors, so no hold. The challenge found the three majors, all in the study: the rare arm with a known mechanism is a fit that the package refuses at its default bound; red cells for a rare arm and three options would ship at any value; fits that show no interval are not counted, and one such draw would stop the run. They close before the study is declared. The repair itself reproduces with new seeds.
- 2026-12-28: plan rev 4 (the commit that adds this line) answers all 12 checked findings. The study diagnoses every red cell, floors a tolerated miss, counts fits without an interval, and gives the rare arm 64,000 draws. It waits for the repeat of the challenge.
- 2026-12-28: [repeat of the independent plan review](independent-plan-review-repeat.md) [checked](independent-plan-review-repeat-check.md): 0 blockers, 0 majors, 4 minors. Four sentences to write in, no further plan review.
- 2026-12-28: the repeat of the challenge is [checked](independent-plan-review-repeat-check.md): 4 minors, taken in plan rev 5, which is final. The study needs about 104 CPU-hours for the sizing pilot and 235 for its cells.
- 2026-12-28: [X332](../../archive/closed/2026-12-28-X332.md) is on cleverly-tmle main (`58e878ae`). Its `fold_covariance.py` is unchanged from the commit that the plan read: C is the sum of T * T', and the variance adds max(0, C). So the plan stands and nothing blocks the code. Take the other `X332:` line numbers again from main.
- 2026-12-28: claimed for the build, from cleverly-tmle `e9daf368`. X334, X331 and X340 are not on main yet and edit some of the same files; the build keeps its edits there small.
- 2026-12-28: built to plan rev 5 ([report](build-report.md)). All 21 planted faults were found, and the 11 fits compared outside the change are bit-identical. One question is open: the result's provenance has no place for the plan's declaration (section 3.5). The control that learns rules on the validation rows now shows its optimism on the fit without the correction only; the review reads that test.
- 2026-12-29: [review of the finished change](implementation-review.md): code 0 blockers, 0 majors, 3 minors; study 0 blockers, 1 major, 3 minors. An implementation written from the formula alone gives the same term on five other laws. The minors are fixed at `4b969a50`. The major: the study has no registered form (phases, regenerate, design test), so one repair run builds it. The open question on provenance is answered: the config holds the option, as for a point rule. The hold is cleared, and the pilot may run.
- 2026-12-29: the three older studies are [forecast](implementation-review.md#the-older-studies) from refits. Two stand. The adaptive three-node one would read its SE as too long in both gated verdicts (ratio 1.13 and 1.07), so the owner is asked how to treat it. The pages say so at `45ae2b06`.
- 2026-12-29: the [repair run](build-report-study.md) built the study's registered form. [Reviewed](implementation-review.md#the-repair-run): 0 blockers, 0 majors, 2 minors, fixed. N1 goes to 8,000 study draws.
