# X314 smoke operator review

Static review of 5be0b0ad88ad against READER b5444a071bd6, the declaration,
row, working rules and VM and runner guides. No commands from either brief
executed. Hold remains. Two majors require repair and repeat review.

1. **Major, failed transport and deletion.** In the VM snapshot function,
   either upload can exit before the receipt and audit. The independent
   operator SCP covers only private logs. The archive, checksum and copied
   tree are in a sibling snapshots directory. A fresh snapshot cannot
   recover the original bytes of a partial marker or a live tree that
   changed. Give the operator the attempt label before upload, preserve the
   failure status and provide a private SCP fallback for that exact snapshot
   including any incomplete material. Verify available bytes against a VM
   digest and reconcile partial objects before deletion. If lost, record
   the gap and block resume. Keep failed material outside Git.
2. **Major, replacement handoff.** The zero-addition check proves the
   operator copy against HEAD. After SCP the VM audit validates each
   envelope against its own digest and prints counts. A different valid
   subset of the same size in an interrupted role passes this check and
   changes which fits the driver skips. The VM half requires exact comparison
   but supplies no way to do it. Compare a deterministic digest of sorted
   relative paths and file hashes on both sides before collect. Include all
   manifests. Check empty destination in the VM shell with a checked listing
   so a listing failure cannot look empty. Avoid nested quoting through
   Windows native command wrappers.
3. **Minor, reservation estimate.** Link the GCP-only instruction, give a
   measured basis or explicitly identify the first timing calibration, the
   expected time through push, and the first-checkpoint 50% overrun rule.
   Two hours costs up to USD 0.26 per attempt, USD 0.52 for two full
   reservations before storage and transfer.

Checks that passed on inspection include the row and assignment gates,
role order and cumulative file counts (19 files after R, 38 after D,
57 after C), isolated offline reader, exact archive allow-list, exclusive
writes, old blob and staged byte checks, branch and remote tip confirmation,
separate terminal receipts and private report, scoped deletion and disk
inventory. No approval to launch or advance to full.
