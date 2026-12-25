**Queue as is for design and receipt handling.** D1, O7 and O8 closed.
Zero blockers, should-fixes or nits. No declaration change. Assignment,
hold, capacity and budget checks remain separate. No launch authorization.

# X316 G14 census repeat review

Static review of [remediation](census-remediation.md) against the
[design](census-design-review.md) and [operator](census-ops-review4.md)
findings. Only receipt handling changed. No Python, tests, probes, fits
or cloud activity.

| Affected check | Smallest input | Conditional pass | Detection |
| --- | --- | --- | --- |
| Live wave | Six headers, possibly zero blocks | Indicator of six valid prefixes and accepted receipt before deadline | 1 for one missing header, duplicate member or ID gap |
| Successful block | One ID | Indicator of valid provenance and all required digest fields | 1 for one missing or malformed required digest |
| Complete paired replay | 266 IDs in the smallest shard | Indicator of both full sides with exact witnesses | 1 for one missing final ID |

The [previous gate table](census-design-review.md) stands. Joint pass
is the unknown indicator of all fixed checks. A checkpoint adds no
statistical look. No change to the 1,600 pairs or 1,592 threshold.

## Findings resolved

* **D1 and O7.** [Brief](width-census-draft.md) lines 269-301 and
  530-629. Even reverse physical order now needs one forward archive
  pass. The verifier copies the current regular, non-sparse member into
  an exclusive mapped file, rejecting duplicate or unknown names and
  links. Only then does it check the inventory and read locally in
  logical order. Four groups of 267 and two of 266 plus six headers
  give 1,606 files per complete side. A prefix gap cannot satisfy the
  exact name set. Discovery uses the same allow-list and cannot be live.
  Absent parts require stopped recovery. Failed verification stays private.
* **D1 and O8.** Brief lines 631-776 against replay lines 169-205,
  251-260, 285-296, 380-427, 498-560, 644-710 and 776-816. Each
  successful capture contributes 18 times six node hashes, one input
  and twice 15 views plus twice 12 components. That gives 260,800
  fixed digest occurrences per complete successful side before part,
  envelope and warning fields. Exact tuple paths and full lowercase
  hex matches separate those values from the review index. Every key
  and remaining string retains context, example location and count.
  A failed capture keeps both warning lists and loss without requiring
  success fields. It stops dispatch. Merge has 14 stamps, 3,200 capture
  hashes and one projection. Recount lines 510 and 532-566 and
  longitudinal_width_counts.py lines 60-61 confirm the records hash and
  both table names. Form checks do not establish content agreement.
  Canonical envelopes, overlap checks, index bytes, remote tip and
  independent replay verification remain required.
* **D1 timing and O8 space.** Brief lines 440-459 and 777-850 now cover
  private copies and review through acknowledgement. Four minutes is
  unmeasured at full scale. Reforecast from the first batch and check
  both disks before each receipt. The 1,200-second interval plus the
  absolute 900-second budget gives 2,100 seconds on success, within
  the hourly rule. Stop and reconcile if the remaining budget fails.

## Pins

* Plans 09bdbcceba2eb28af2431b8b6d6484473873398c to
  2a67144d4d2e02b3f5edd622201f09376b514dd2. Brief
  cc9154782ed8e12283fa845ffe6842e69370189c to
  ba959e8f69a95aec9a677ec83569256f36a58a4c.
* Unchanged width-design.md 4570240eb56af5ef3ed31c6c91d11fa508293b59.
  Smoke 6719a962452d970e8d21dc0560bb7333ca057476, base ID 0
  5a9173dd53a252e11ca04312787e8738d8c592b5.
* Library db5a9683934db995ba3cf55a94ab8915f22b5108 to
  4332c5dfc7721a44a5da9f863219f77b1f2d248a. Under tests/studies,
  curve_levels_replay.py b2f4682e2f092fb12d26601734a12f632f1bce7f and
  curve_levels_recount.py 1e23413a320e43f17133c04f6d0da55f58b670ac.
