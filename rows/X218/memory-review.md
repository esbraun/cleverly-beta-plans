Merge after fixes. No further change requested for this diff. Linux CI remains pending.

0 blockers, 0 majors, 0 minors, 0 nits.

Fresh repeat review of audit/x218 from 90669682cfb to dfc67c7f42a after ci-review.md. Only tests/unit/test_atmle_parallel.py changed.

## Verified, no finding

- The shared test edit is necessary. Two quick tasks in a reusable loky pool could measure one worker twice or include memory left by earlier tasks. The supplied Windows PID probe demonstrated reuse before the edit and two fresh workers afterward. The old CI result of 381984768 bytes against 335544320 (run 51063236661, job 157666800227) alone cannot establish whether that particular worker was fresh.
- At lines 242-275, _pool_pids waits for executor shutdown, uses the fit's max_nbytes=None and dispatches one task per batch. Each task imports cleverly.estimators.atmle before creating its PID marker in an empty temporary directory. The barrier fails after 60 seconds and the helper requires two distinct PIDs. Both workers must finish importing before the parent samples their resting RSS. A missing process or field fails the read.
- _status reads the same VmRSS field and multiplies by 1024 as _resident did. The sampling point moves from inside the import task to immediately after the tasks return. This measures resident base memory. The separate fold-path and two selection probes still count startup and fit peaks via VmHWM. No other fresh-worker baseline probe found.
- atmle.py lines 3837-3883 charge 320 MiB per worker for both routes. The estimate allows some retained memory and excludes nuisance fitting. This test makes no claim about arbitrary warmed workers. No production, threshold, skip, exemption, study or claim changes.
- Called the changed test directly with in-memory PID and RSS substitutes on Windows. Both PIDs were queried for VmRSS. With the first at 220 MiB, 381984768 bytes on the second still failed and exactly 320 MiB passed. Two 100 MiB workers failed the threefold upper limit. No validation evasion. These checks exercise the assertion only. The real /proc measurement requires Linux.
- git diff --check and PR-wide tests.docs_impact with the X218 body passed. No full suite or study run.

## Findings

None.
