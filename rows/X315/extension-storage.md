# X315 engineering notes for the gated extension

**Historical only.** Superseded by [plan rev 4](plan.md). No run authority.

Planning only, against 19982e5de59. No new streams or implementation.
[Precision rev 2](precision-extension.md) controls. Recheck against the
actual qualification and clearance reports before proceeding.

## Bounded recording

Keep the original replay pin. Put the later extension entry point and
schema in a sibling directory under tests/diagnostics. Bind the tree,
environment, locked comparisons, certificate, both repos, prior inventories,
full assignment schedule, controls and shard layout before dispatch.
Never use the pilot's compacted rows for storage. They lose screens,
folds and counts. Reuse its canonical ASCII envelope and LF with a
payload digest and validate every restored success on GCP.

- Phase 5 has two logical blocks of two. Phase 6 has 150 and 240 logical
  blocks of 400. Eight bounded workers and one writer, spill in key order
  with holes explicitly listed on interruption. Bound the outstanding
  futures. Avoid any all-draw object map.
- Record contiguous immutable segments within each logical block.
  Use deterministic lossless compression, splitting below 40 MiB at
  record boundaries with space for transport. Bind the full key, schema,
  run, length, ordered payload and envelope hashes, compressed checksum
  and segment-independent ordered block digest. Compare decoded bytes to
  the source before retiring scratch. Never repack a partial into a
  duplicate full blob. Exact references only, no rounding.
- Journal the dispatched ranges durably. On a failure stop dispatch,
  preserve the failure and terminal marker, drain outstanding work and
  back up immediately. Never analyze a partial outcome. On preemption
  reconcile the last journal, verified segments, uploads without a
  completed manifest and remote checkpoint tree. Reuse completed keys.
  Treat potentially lost failures as unresolved, expose any ambiguity
  before retry. Dispatch only missing keys under the reviewed restart rule.
- Restore and verify in order on GCP for the single analysis. Use typed
  columns for keyed exact reductions and quantiles. Cross-check with
  small fixed fixtures and preserve every original record separately.

## Transfers

Use a separate plans checkpoint worktree for `codex/x315-extension-ckpt`
and an append-only sequence of small manifest-linked deltas. Send each
new segment once. Use the [operator](operator.md) immutable snapshot
procedure and publish the chain manifest last. Start early enough to
finish a push every 30 minutes and at part boundaries and stops. Check
the allow-list, byte hashes, remote tree and chain. No GitHub writes
on the worker. Keep the branch named in the row until closure, and
follow the process retention rule for archives still needed then.
Only summaries, inventory, hashes and analysis go to plans main.

Budget approximately 1.58 GB compressed once each to bucket, operator
and Git, plus metadata, retry, verification and any restoration. Git
history persists and the bucket expires after 30 days. Measure the smoke,
storage and upload costs, worker memory, time for schedule, draws, replay,
backup and operator wait before approving the wave. Seven hours at .13
would be USD .91 compute only. Review a fixed sequential shard layout
before dispatch if the measured total needs it.
