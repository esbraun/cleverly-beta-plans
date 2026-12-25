Clean. 0 blockers, 0 majors, 0 minors, 0 nits.

Independent static X316 implementation repeat against plans
ca4c48944e4b2bf6dcd996190c1e85dd5dce82d8, including the findings and
remediation in [resume-review.md](resume-review.md). Reviewed the library
diff from adf181170553d5495b969b074b8fc9849185ec55 to
8f693ae556ce7615a5dd532ae39359d04d5b6bb8 in
`tests/studies/curve_levels_resume.py` (V) and
`tests/unit/test_curve_levels_resume.py`, with the affected call paths.

## Findings resolved

1. **Blocker closed.** P checks the canonical envelope of the stored
   value. V now also compares its canonical JSON bytes with those of the
   independently rebuilt header or merge. This distinguishes 1 from
   1.0 even when the altered envelope has a valid digest. Inventory
   rejects the header before prepare fills the remaining directories or
   checkpoints. Both finish and verify check the merge before ledger
   publication. The fixtures re-envelope the changed schema at those
   interruption points, confirm the float survived decoding and check
   that publication stopped. The merge case restores the exact bytes
   and retains the adverse resume and verification assertions. The
   related comparisons bind checkpoint keys, both smoke paths, original
   records, owner keys and seeds, and the second complete pass by
   canonical serialization. They leave P's statistical tolerances intact.

2. **Major closed.** Admission takes the exclusive snapshot before the
   nonblocking shard lock. A waiting entrant therefore has no shard lock
   that could excuse a recovered suffix. The provisional stack unwinds
   before the snapshot on failure. Only after inventory, receipt checks,
   peer checks and scan succeed does the lease transfer to the worker.
   It spans the work loop while individual fits take shared snapshots.
   Peer checks never wait on a writer that needs the snapshot. The
   synthetic interleaving checks pending entry, both refusals and empty
   lock sets at snapshot exit. After a receipt it admits B, extends B's
   prefix, admits A while B holds its lease, then requires A to refuse
   the same suffix after B exits.

The fixture changes directly exercise the two regressions. No shared
test, exemption, floor, threshold or acceptance rule was relaxed.
No Python, tests, probes or fits ran in this review. The contention
fixture models lock order and lifetime without exercising OS scheduling.
This closes the two implementation findings only. Launch gates and
remote receipt reconciliation remain separate.
