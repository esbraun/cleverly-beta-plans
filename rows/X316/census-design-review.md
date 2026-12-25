**Queue after fixes.** The full G14 census design stands. One should-fix
in batch receipt sizing, zero blockers. No declaration change. Repeat
review of the corrected receipt path before assignment.

| Gated cell or check | Smallest input | Conditional pass probability | Detection for stated control |
| --- | --- | --- | --- |
| Paired G14 replay and merge | 266 IDs per smallest shard, 2,000 people per ID | Indicator of all 1,600 pairs and exact smoke witnesses | 1 for missing ID, changed smoke or unequal paired node |
| Historical reproduction | 1,600 complete IDs | Indicator of zero inside, exactly 1,592 kept and all four original pairs | 1 for one fewer kept |
| Former raw | 1,600 | Indicator of at least 1,592 kept with base agreement | 1 for a ninth miss |
| Empirical | 1,600 | Indicator of at least 1,592 kept after derivation and pruning | 1 for nine mandatory misses |
| Inclusion | Four old caps | Indicator of four domination links from passing evidence | 1 for a missing link |
| Deployed | 1,600 | Indicator of at least 1,592 kept with head agreement | 1 for nine both-active terminal IDs |
| Views and verification | 56 comparisons per ID including four scoped | Indicator of agreement, proposal isolation and exact report verification | 1 for an altered recorded open set or report byte |

Joint pass is the indicator of the intersection, still unknown. These are
fixed records and deterministic controls. Checkpoints are not interim
statistical looks. No new calibration family, prospective power or ladder.

# X316 full census pre-queue repeat

Reviewed plans 09bdbcceba2eb28af2431b8b6d6484473873398c, [brief](width-census-draft.md)
blob cc9154782ed8e12283fa845ffe6842e69370189c and unchanged [design](width-design.md)
4570240eb56af5ef3ed31c6c91d11fa508293b59. Library db5a9683934db995ba3cf55a94ab8915f22b5108
to 4332c5dfc7721a44a5da9f863219f77b1f2d248a. P and C denote tests/studies/curve_levels_replay.py
and curve_levels_recount.py, blobs b2f4682e2f092fb12d26601734a12f632f1bce7f
and 1e23413a320e43f17133c04f6d0da55f58b670ac. Static only.

## D1 · should-fix · make the receipt cost match the schedule

Brief lines 299, 430–448, 561–610 and 638–653. The four-minute allowance
assumes one streaming inspection. The verifier indexes the entire compressed
tar, then seeks to headers and IDs in logical order. The archive producer
does not enforce that order. A backwards seek in the gzip stream requires
decompression again from the beginning. Reverse order can cost roughly
800 whole passes for 1,600 similarly sized blocks. This is a possible
access pattern, not a measured runtime. In addition the manual review list
collects every digest. Just six array hashes per node give 18 × 6 × 1,600
= 172,800 occurrences per side before deduplication, plus IC and input
hashes. The two-ID timings do not establish that review of all distinct
strings fits a live receipt. Missing the deadline stops the wave.

Read regular members once in archive order into fresh private files under
the existing strict allow-list, rejecting links and duplicates. Check the
complete inventory and read those files in logical order for the same
envelope, stamp, seed, loss and privacy checks before staging. Mechanically
validate fixed-format hashes at known schema paths and record counts,
retaining the complete private audit. Keep every free-text or unexpected
value and key for review, including hash-shaped text elsewhere. Preserve
the remote byte checks and acknowledgement deadline. Reforecast on the
first actual batch as planned. No change to evidence or statistical gates.

## Composition and disposition

The [first design review](width-design-review.md) finite sums and controls
carry forward unchanged. The [accepted smoke](smoke-evidence-review.md)
at 6719a962452d970e8d21dc0560bb7333ca057476 contributes two independent
execution witnesses per side. P:580–704,741–820 requires matching headers,
original records and exact repeated captures for IDs 0 and 1. The denominator
is 4 × 267 + 2 × 266 = 1,600 per side, with 3,212 shard files plus six
separate smoke files before merge. No dropping or double counting smoke IDs.

The [readout](smoke-readout.md) gives 267 × (2.951 + 2.511) / 2 = 729.177 s.
Doubling, adding two hours and rounding up gives three hours, USD 0.39
before extras. The six-prefix batch removes six serial acknowledgements
at the first completion. Pending completions trigger another save. With
successful receipts, 1,200 + 900 = 2,100 s fits the hourly rule. A late
catch-up has only the remaining absolute budget. Four wave receipts are
an estimate. Retain the overrun stop and separate recovery assignment.

C:405–575 and brief lines 725–846 keep the eight-miss budget, exact event
floor, raw and rounded controls, cap inclusion and deployed counts separate.
Two disjoint active terminal masks imply one has at most 1,000 rows against
1,550 required at width 31. The cap is 23. The two observed label losses
alone cannot decide the ninth miss. A valid adverse exit requires the
exact blocker message and corresponding report, then identical independent
verification and disposition. Keep the failed IDs and view differences for
X316 and escalate under [plan §4](width-plan.md). No proposal credit, scope
expansion, G51, adaptive work, registration or launch authority follows.
