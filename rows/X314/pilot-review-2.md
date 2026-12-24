Queue after fixes. 0 blockers, 1 should-fix, 0 nits.

## X314 repeat pre-queue review

Reviewed plans cdb054d9d415..7299b7892778 against library 970ca1e5a8f, the two earlier reviews and the VM guide. Static inspection only, with no cloud calls, tests, fits or draws.

| Gated cells touched | Pass probability | Control power | Minimum count | Joint pass probability |
| --- | --- | --- | --- | --- |
| None | N/A | N/A | N/A | N/A |

Smoke and pilot remain descriptive at 2 and 400 draws per setting. The prospective registration calculations in [the first review](pilot-review.md) stand. No change to the scientific declaration is required.

### Should-fix 1. Reject incomplete summary contents before accepting the terminal backup

In pilot_records.py:128-142 the top-level keys and cell names are exact, but an empty EY1 or ATE object passes. The positive fixture at test_pilot_records.py:47 demonstrates this. A pilot power object containing only the conditioning string also passes. Removing the entire observed projection or a target's groups leaves draws_sha256 intact because it covers draw hashes alone. A fresh archive checksum authenticates those incomplete bytes. The driver recomputes smoke on pilot entry but there is no corresponding later check of pilot before VM deletion. The draws are recoverable, so this weakens verification without invalidating the design.

Check the required cell, target and nine group keys against drtmle_sparse_support_metrics.py:223-274,329 onward, including the setting-specific diagnostics. Respect unresolved scales and the absence of coverage in W's main-only diagnostic. Require the pilot power keys and both projection structures from drtmle_sparse_support_sizing.py:219-231,263 onward, allowing a null first_400_step. Exercise a complete synthetic example and remove a target payload, group, control diagnostic and observed projection in turn, keeping draw hashes valid. This needs no fitting or reaggregation.

### Earlier findings checked

- Terminal backup and process status. In pilot.sh:64-110 the helper only observes. A finished receipt requires a final pack and both conditional uploads under the separate timeout. Failed transfer yields 12 or preserves stopped status 11. A fresh snapshot can retry either transfer without relaunch. The brief requires branch confirmation and a separate finished receipt even if a live archive includes a summary.
- Publication race. pilot_records.py:56-70 freezes terminal presence before enumeration. The driver's atomic rename, immutable records and complete hash-set check prevent a later summary from joining an earlier partial set. A failure can be packed privately but blocks audit, stage and restore. The interruption inventory covers pairs without a local receipt and holds ambiguous evidence for review.
- Provenance and restart. The reference follows the driver's interleaved schedule order, metadata, eight-worker environment, canonical encoding and manifest construction. The VM validates draws with the pinned driver. The operator checks unique allowed regular members, archive and record digests, prior blobs and index bytes. Counts are 22 smoke plus 4,002 pilot files. The replacement rechecks the reference and restores into empty output. A fresh phase starts absent, a partial phase resumes, and the driver verifies smoke before pilot. The VM uses create-only writes for new objects. The operator handles Git writes and transfers through IAP. Actual permissions and capacity remain private launch checks.
- Timing and lost start. The brief covers the 100 draws/minute forecast, over-60-minute warning, missing progress, observation and upload allowance, push reserve and inspection of the live command even without a PID file. The start guard and lock prevent duplicate normal launches.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Summary integrity | Adopted | 4facfe09ae34 checks target and group structure, variant diagnostics and both sizing projections. All four offline cases passed including eleven omissions with unchanged draw hashes. The scientific design is unchanged. |
