# X316 width smoke operator repeat review

**No blockers, majors, minors or nits.** All three majors and both minors
in width-ops-review.md are resolved. This closes only the operator review.
The draft still requires the design and assignment gates. No launch approval.

Static review of the remediation and width-smoke.md changes from
`217b13bda8d7` to `14040e1f975d55bcdd16eef3dcdfc3fbb7266d0a` (brief blob
`038731a97bae5daeb81985705f08c2b30fc82294`). Library head
`4332c5dfc7721a44a5da9f863219f77b1f2d248a`, base
`db5a9683934db995ba3cf55a94ab8915f22b5108`. No execution, tests or cloud access.

## Remediation checks

1. **Recovery.** Lines 55-81, 191-253, 309-319 and 515-550 reopen the
   checkpoint at the remote tip, reject divergence and check both current
   environments against restored headers. The fields match
   tests/studies/curve_levels_replay.py lines 740-810. A header-only head
   after complete base passes prefix verification. A gap, recorded loss,
   incomplete base under head or mismatch on a shared index stops recovery
   (driver lines 588-643). Resume requires an unfinished side. Acceptance
   still requires every expected block on each requested side.
2. **Operator errors.** Lines 51-53, 86-133 and 515-565 require terminating
   native failures, bound the missing-marker retry and restore the preference
   in finally. The one-shard name and first marker line match tools/study_vm.py
   and tools/study_vm_boot.sh. Failures route to inspection, backup and cleanup.
3. **Polling.** Lines 326-377 capture the exit under errexit. tools/wait_run.py
   can return 10 even if the final upload fails. The separate done and
   checkpoint gates catch that case. The operator watches uploads during
   the blocking call. Neither 11 nor 12 advances the job.
4. **Minor fixes.** Both pytest invocations use -x -v (291, 299). The plans
   assignment uses main ancestry. The design blob matches 33ea354437cd.
   Both head literals, replay blob, shared lock and launcher and wait helper
   hashes match the pinned trees.
