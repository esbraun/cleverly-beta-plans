# X158-F6 final seal review

**GO for one isolated read-only recount at `9abc6a760f86144b096f6cb4e98fab2e972b76de`.** The [witness preflight](X158-witness-review.md) also holds at that exact revision. Its brief, probe, dispatcher and historical A1 law are unchanged from the reviewed revision. Include the sibling A1 directory for the witness.

## Provenance

I resolved each deposit commit and its named objects directly in Git, then checked each object at the release revision. Every full ID matches the [sealed block](../briefs/R-dose-recount.md). The table abbreviates those IDs. The main tree includes its logs. All four environment blobs equal `fa2fd43e06d3e302a49e18e6854ec1cf167c4388`.

| Assignment | Deposit | Data tree | Terminal log tree | Chunks, end exclusive | Confirmation targets |
| --- | --- | --- | --- | --- | --- |
| main | 46af038537f6 | bf2577c0bb26 | included | four cells | |
| a2 | 6f582f1a4111 | 8e97c888a011 | 17e76b8ab392 | 0 to 1600 | 5 |
| a4 | 0e29d76b94b6 | d521351fe887 | e31552903528 | 0 to 3200 | 5 |
| contrast | 8abd4da3dc8d | 332605b30195 | 486c1d90be67 | 0 to 1600 | 7, 12 |

Each confirmation has one assignment directory. Its summary start stamp, targets and terminal completion range agree with the reader. Each summary has status zero and empty stderr. I rely on the coordinator's verification of packet checksums, final exits and resolved validity gates. This was a receipt and source review. I did not process raw draws or run either job.

## Release and acceptance

The three original blobs in the [recount review](X158-recount-review.md) match its revision. The reader remains `d47c11b5620efd0f6ffba005e42bf04584dc79a4`. Only the three seal lines changed in the brief, now `0d388f4963260c1ee63400e355c8ffbe43102f61`. Dispatcher `7e547572e35b37a00e5d3ff8d23b736c305973c6` retains the isolated 1,800-second arm, locked dev setup, six single-thread limits, memory guard, process-group check and packet preservation. The added routes do not alter recount execution.

Use the clean sealed checkout on a fresh worker after confirming no prior start or unresolved assignment and unused output and backup prefixes. Run the [brief](../briefs/R-dose-recount.md) once. Keep foreground monitoring through verified preservation. Check GNU time peak RSS separately from the 3 GiB host availability guard.

Accept only 28 ordered records with terminal agreement, 8,400 distinct chunks and 64,000 attempts across the seven cells. The reader checks 104 publication and 104 verification logs plus seven summaries. Require both verified packets, zero exit and status, empty stderr, the terminal finish line and no survivors. Preserve partials and stop for review on any discrepancy or ambiguous start. This clearance makes no claim about the resulting decisions.
