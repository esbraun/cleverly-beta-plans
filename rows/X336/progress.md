# X336 progress

## Current state

- State: the code, its tests and the documentation are done and pushed. The implementation review and the independent review are closed. The study is written, not run and not registered.
- Branches: `claude/project-thread-i9wihp` in cleverly-tmle at `89fd4bbc`, base main `36006ebb`.
- Open PRs: none in cleverly-tmle. It opens when the study has passed. The body is in `pr-body.md`.
- Running jobs: the declared run, four shards by [this brief](study/brief.md), on branches `claude/x336-replicate-thin-s1` to `-s4` with checkpoints in `-ckpt`.
- Open decisions: none.
- Next step: merge the four shards at `89fd4bbc` (last section of the brief), read `gates.csv` by the red reading of the study module, register, write the evidence page, merge main, ask for a merge slot, open the PR.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: both gaps reproduced on main, and two more found (the score's risk difference, and thin levels under replicate weights). A prototype outside the repository was piloted. Plan rev 1 written. Scripts and tables are in `probes/`.
- 2026-12-25: review 1 found that the correction counted the leverage twice inside strata. Rev 2 matches it to the design's variance form, and a new pilot supports it.
- 2026-12-25: reviews 2 and 3 confirmed the variance rule and corrected its edge cases and the rule for a score's risk rows. Plan rev 4 is final.
- 2026-12-25: the fourth check of the plan found 1 major and 4 minors. Rev 5 closes them.
- 2026-12-25: code, tests and documentation written. New standard errors, degrees of freedom and statuses equal the prototype's on 24 fits. Paired probes: the risk rows of `score_assessment`, `score_assessment_compositions` and `assess_score_2k` move their median standard error by at most 0.2 percent; 900 replayed rows of four studies without replicates are identical.
- 2026-12-25: every finding of the implementation review is closed in `afbc610f`. Each new test was checked against a mutation of the code it protects, and fails on all 15 mutations. The independent review started.
- 2026-12-25: every finding of the independent review is fixed in `f31a0e55`. The study `replicate-thin-projections` is written. Its design review found five points to fix, and a second review of the changes one more, in the text. Four are closed, and the fifth needs the pilot.
- 2026-12-25: main merged at `2ad10a22`. The sizing pilot is read and the study declared (design-review.md, "Remediation and repeat").
- 2026-12-27: the four shards of the declared run were merged. All 54 gates pass and every control fails as declared. The rows are committed at `b73fea7a`, and 405 fits replayed on the code after the merge of main are identical. The study is registered at `018cb821`. cleverly-tmle PR 1333 is open and waits for CI.
- 2026-12-27: main merged again and the declared run published. PR 1333 merged as `5156b22e` with every CI job green.
