# X315 pilot preflight stop

On 2026-12-24, x315-pilot-a used library c7f6f61e36b and the
[pinned instructions](pilot-brief.md). Focused checks passed, 2,375 tests,
113 warnings, 389.92 seconds. The HTTP transfer retry during setup left a
clean checkout at the assigned pin. Single-thread math, eight workers
available. No VM was launched for the advisory code.

## Observed work

Smoke exited zero and verified twice. The coordinator checked all 18
published envelope hashes, key-to-manifest links, summary-to-key hashes
and zero errors or stops against `codex/x315-pilot-ckpt` @ 04da85b0d689
under ckpt/x315/pilot-a/smoke. [Manifest](sizing/smoke/manifest.json)
and [summary](sizing/smoke/summary.json) are the original bytes.
Both paired controls yielded two finite jointly supported readings per
target. These are smoke checks only.

| Law | Smoke CPU seconds |
| --- | ---: |
| 11 | 3.971 |
| 12 | 2.428 |
| 13 | 3.128 |
| 14 | 1.618 |
| 15 | 2.113 |
| 16 | 2.079 |
| 17 | .883 |
| 21 | 1.300 |
| 22 | .327 |

Total 17.847 draw CPU seconds plus .701 merge and verification, 51 wall
seconds. 3,147,397 bytes before compression and 513,775 after. Multiplying
by 200 gives 3,710 core seconds, about 464 seconds on eight workers before
imbalance, startup, serial aggregation and backup. Allow 630 MB plus
summaries and snapshots. The two-hour reservation remains adequate.

After rechecking plans e5708a1a1309, library b10cc1be853, ownership, overlap
and the smoke summary, the coordinator authorized phase 3. The schedule
check stopped with a cluster stream collision at cv_equal100/3416.
The message alone does not identify which side of the composite state
check matched. Zero pilot draws, no pilot manifest and no forecast.
Do not bypass the check or generate a different smoke sample.

## Proposed resolution for review

Retain the registered seeds, phase 1, phase 3 data and resampling keys.
Resolve only collisions in phase 3 reduced fit seeds by deterministic
allocation, rechecking the entire state and key inventory before any draw.
Any other collision still stops. Require review of declaration, code and
study before a fresh VM. Acceptance remains closed.

## Cleanup

Phase 3 exited 1 after 14 seconds. No pilot directory. stop01 matched
smoke01. Verified VM and disk absent. Insert to delete 05:20:01.498 to
05:34:19.616 Pacific, 858.118 seconds at USD 0.13 per hour, estimated
USD 0.0310. This is a launcher estimate, separate from billing.
