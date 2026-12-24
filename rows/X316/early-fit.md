# X316 early local fit incident

2026-12-24 UTC. During development of the property test on library `9b5173b9247`,
a local pytest run unintentionally executed six G17.three_arm fits before design review,
contrary to the GCP-only rule. No VM was used. The test was uncommitted. It patched the
draw, fit and extraction functions in the parent and asked for one job. The checkpoint
path in `tests/studies/evidence/replication.py:470?478` always uses at least two isolated
workers. They imported the real functions. The mock call-count assertion failed after
both shards. This assertion detected the error too late to prevent execution.

- Exposure: n = 2,000, interval_calibration, root 3160503, spawn keys (0,i) with
  i = 0,2,4 then 1,3,5. No other streams are authorized by this event.
- The test exited with status 1 before merging or summarizing. Workers ended. The six
  temporary checkpoint files were removed unread and the directory verified empty.
  No estimates, summaries or checkpoints enter evidence, sizing, tuning or decisions.
- Retire root 3160503 in full. Its replacement 3160511 is assigned before any new run.
  Retain every other stream, threshold and sample size. Check disjointness again when
  finalizing the declaration. There is no registered result to rerun.
- Delete the unsafe dispatch from the test. Exercise mock interfaces by construction,
  with no path to a real worker. Review this change and the stream exclusion before
  testing on a worker. Any test capable of dispatching fits runs on GCP only. Full
  study gates and separate design review still apply. No local fallback.
