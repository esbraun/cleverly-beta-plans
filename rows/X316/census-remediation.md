# X316 paired census receipt remediation

Static response to [design review](census-design-review.md) 69347a478bfb
and [operator review](census-ops-review4.md) 6b055b45828b. Hold for fresh
independent review. No execution, timing claim or launch authority.

| Finding | Change in [brief](width-census-draft.md) | Preserved checks |
| --- | --- | --- |
| D1 and O7 | The receipt streams gzip tar once in physical order. Every regular member goes to an exclusively created private file at its mapped allow-listed name. Reject links, sparse files, duplicates and unknown paths. Resolve an unseen recovery label in the same pass. Check the inventory and all six ordered prefixes before local logical reads. | Header, original IDs, seed, canonical envelope, stamp, loss and adverse-report checks. Failed extractions stay private. No staging before acceptance of the applicable verification and privacy checks. |
| D1 and O8 | Only exact schema paths receive lowercase 64-hex validation. A checked smoke witness identifies the view and component positions. Count 108 node digests, one input and 54 ICs per successful capture. Count part, warning, envelope, declaration, lock, merge and report digests separately. | Keep full private values and original bytes. Each remaining distinct key or text, even a digest-shaped string, has its field context, first file, exact example path and count for review. Preserve failures. Retain Git overlap, index and remote byte checks before live acknowledgement. |
| D1 timing and O8 space | Measure the first real batch through acknowledgement, including private inspection and Git. Reforecast the largest receipt and remaining batches. Check free space for retained archives, extracted files, expanded audit, index and Git copies on both machines. | Four minutes remains a planning estimate. Keep the 1,200-second schedule, absolute 900-second acknowledgement budget and STOP with private reconciliation on overrun. |

## Pins

* Reviewed brief cc9154782ed8e12283fa845ffe6842e69370189c. Revised brief ba959e8f69a95aec9a677ec83569256f36a58a4c.
* Design 4570240eb56af5ef3ed31c6c91d11fa508293b59. Accepted smoke checkpoint
  6719a962452d970e8d21dc0560bb7333ca057476. No repeat or change to the 1,600-ID gate.
* Library db5a9683934db995ba3cf55a94ab8915f22b5108 to 4332c5dfc7721a44a5da9f863219f77b1f2d248a.
  Replay b2f4682e2f092fb12d26601734a12f632f1bce7f and reduction 1e23413a320e43f17133c04f6d0da55f58b670ac.
