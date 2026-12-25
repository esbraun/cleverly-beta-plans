Revise before assignment. 0 blockers, 3 majors, 1 minor. Keep the census stopped.

# X316 continuation operations review

Static review at plans `e5e5efc11ad23a65e72cc04bf77ac5ed82ad0d9b` and
cleverly-tmle `adf181170553d5495b969b074b8fc9849185ec55`. Read the
[brief](width-census-draft.md), [smoke procedures](width-smoke.md),
[design](width-design.md) recovery contract and VM guide against V and
the unchanged replay and recount code. No Python, probes, tests, transfer,
reservation or study. Repeat the operations review after remediation.

## Findings

1. **Major, receipt comparison.** Brief lines 402, 408 and 998 require
   the operator to compare the context and receipt hashes with V before
   staging. V.checkpoint and save print only the receipt number and digest.
   The uploaded journal gives only snapshot and key. Live saves append
   to a shared side log. Print the hash of meta/context.json with the
   exact snapshot, key, receipt number and digest in save. Record that
   tuple privately before upload and reconcile it with the checksum and
   the operator's independent output before staging. Specify how to
   recover an unseen upload after VM loss when the journal is unavailable,
   including comparison to the already anchored context and prior chain.
   A missing initial anchor requires review.
2. **Major, incident preservation.** Lines 604–622 generate
   `incident-XXXXXXXX` but delegate download to smoke lines 448–454.
   The first command rejects every such label. The independent listing
   also stops at the first incident. Give a separate incident-only label
   check and exact two-object download into fresh private storage, with
   checksum verification and a durable private receipt before teardown.
   Account for the remaining objects even when an incident exists. Keep
   automatic recovery blocked and keep incidents outside public staging.
3. **Major, attempt identity.** Lines 113–116 fix the initial attempt.
   Smoke's independent reconciliation overwrites both $label and $vm for
   every predecessor. There is no command restoring the assigned identity
   before preview, launch or cleanup, or selecting a fresh replacement
   label. Following the predecessor loop literally can address the old
   attempt. Scope history variables separately and derive the active VM
   from the fresh assignment. Check it against the durable log before
   booking, transfer, acknowledgement and deletion. Preserve the same
   checkpoint branch and chain across assignments.
4. **Minor, privacy.** Lines 125–127 reproduce a private snapshot label
   despite smoke's private receipt rule. Refer to the attempt and archive
   digest and resolve the label from the private log. Keep raw paths,
   diagnostics and listings there.

## Checks without findings

* The launcher, design, wait helper, replay, recount and lock blob pins
  agree. The selected owner cwd, interpreter, absolute V path and worker
  arguments match V. Receipt zero binds six smoke and 85 census files.
  Each cumulative save uses the receipted subset even if later blocks
  arrive. The Git tree omits the separate smoke copy. Restoring under
  parts, moving meta to its sibling and overlaying the disjoint pinned
  smoke tree yields V's layout. A stopped receipt verifies the recovered
  prefixes before dispatch. Merge products instead require final recovery.
* The extractor restricts members, checks canonical envelopes and hashes,
  enforces ordered prefixes and recomputes the receipt chain. Digest
  suppression uses exact tuple paths. Other keys and strings remain for
  private inspection. The index check covers prior files and new bytes.
* Final recovery order matches V.finish. Both passes read the census
  twice. The wrapper distinguishes adverse status 2 by matching the
  actual message and nonempty blocker list. The final manifest binds
  context, latest receipt and all three products. Preserve the adverse
  report and both independent statuses.
* The [fixture amendment](confidence-implementation-review.md) at
  `adf181170553` changes only the confidence ledger test. The three census
  transitions 11 to 10, unchanged 00 and 01 to 11 give the asserted
  marginal and joint counts and review IDs 0 and 2. Smoke stays separate.
  The paired corruption guard still flips a bit. The minor is resolved
  by inspection. The assigned VM runtime gate remains pending.

## Remediation for repeat review

Against 5d54661f9a09. Revised [continuation brief](width-census-draft.md)
at plans 3c06584cf897d8aa112b81d48e4b74ea7fd3583a, blob
94f70f2e23789835fc4559b7d99e0be583c13aef. Static changes only.
Keep stopped pending independent reviews and new assignment.

| Finding | Change | Stop condition |
| --- | --- | --- |
| 1 · receipt comparison | Each save prints the snapshot, key, context SHA256, V receipt number and digest, and archive SHA256. A matching durable private proposal and read-back permit precede upload. Recompute the tuple from the archive, original sources and entire chain before staging. Reconcile unseen labels against the durable origin proposal, initial anchor and existing Git tree. | No recovery from a missing anchor, ambiguous proposal, unexplained status or divergent prefix. Reconcile late transfers before another save. |
| 2 · incident custody | Account for all private objects across attempts before processing pairs. Keep unknown and incomplete items visible. A separate incident-only function downloads exactly the archive and its checksum, verifies them and reads back a durable sealed receipt before deletion. | No public staging, automated recovery or acknowledgement for an incident. Preserve unresolved evidence. |
| 3 · attempt identity | Bind the assigned label, active worker, branch, hours and plans pin in the private journal. Separate history and download variables. Check identity before booking, transfers, permits, acknowledgements and deletion. New assignments use fresh labels and the same checkpoint ancestry. | Refuse used labels, repeated launches, stale identity or unresolved prior work. Rebudget only remaining work after interruption. |
| 4 · privacy | Resolve attempt a's historical snapshot name only in private from its archive hash and prior receipt. | Keep private names, paths, CLI output and raw diagnostics out of both repositories and public reports. |

V is 8f693ae556ce7615a5dd532ae39359d04d5b6bb8, SHA256
c16604d4812dfd8c0cb8733af9f81c57b54b56acbddb6cf93abe16367e784085.
The new VM gate requires 39 confidence and 6 recovery cases. Allow 24
additional minutes provisionally for 12 serialized admission scans before
concurrent fits. Reforecast against actual timings. The 234-minute estimate
retains the four-hour reservation limit and the 900-second live receipt
deadline. No statistical, seed, prior-capture or adverse-disposition change.
