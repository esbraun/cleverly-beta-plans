Merge after fixes. 0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- The sole major in portability-review.md is resolved. The revised draft removes the unwaived-pass claim. At 0702408acf6 the Windows worktree docs-impact check with rows/X185/pr-body.md exited 0 with exactly one waiver.
- The waiver matches docs/user-guide/refutation.md lines 572 and 590. Sorting saved row filenames for verification leaves the treatment model, default 400 draws and confident-fail rule unchanged.
- The shared-test description matches 4f67d566e23 and 0702408acf6, including the fork requirement for the worker crash and the forced serial test of caller process, thread and order. This repeat checked the test code only. The Linux run log named in progress.md was unavailable for independent confirmation.

## Findings

None.
