Needs another review. 1 blocker, 1 major, 0 minors, 0 nits.

Independent static X316 implementation review of V and its recovery fixtures.
Plans d9d4c22ca3e3ecafc6eef6d47c2ae5d50bda7827, width-design rev 2,
rejection-response and confidence-plan-review. Library
d6a3ddd29b82a6c16de5848300534886fee43817 against P and C at
4332c5dfc7721a44a5da9f863219f77b1f2d248a and base
db5a9683934db995ba3cf55a94ab8915f22b5108. The subsequent adf181170553
changes only the separate confidence unit test. No execution, study
authorization, docs check or claim of passing fixtures.

## Verified, no finding

- tests/studies/curve_levels_resume.py (V) loads pinned head P and
  verifier confidence by absolute path. Only the selected owner and its
  src enter the import path. C and its seed import run from head.
  Launcher, isolation, venv, thread caps, Git checkouts, source bytes,
  owner payload, seeds, evidence and origins retain the frozen guards.
- The two historical Git trees supply six smoke and 85 census files.
  Context, inherited raw hashes, prefix inventories, chained cumulative
  receipts and exclusive publication preserve ID 44. Latest remote tip
  reconciliation remains an operator obligation. A local chain alone
  cannot detect restoration of an older valid prefix.
- Both confidence checks run on every scanned capture. Smoke equality,
  P pairing, ordered projections and hashes, table checks, C.audit and
  the second ordered C._compare_views pass retain the five readings.
  An adverse report is written before exit 2. The operator must check
  the exact diagnostic and blockers as argument errors also exit 2.
- tests/unit/test_curve_levels_resume.py exercises stale context,
  inherited mutation, gap, loss, side swap, chain drift, partial header
  preparation and an adverse synthetic reduction resumed after merge.
  No shared test, exemption, threshold, estimator or label change.

## Findings

1. **Blocker** — V:264–266, 472, 496 and
   tests/unit/test_curve_levels_resume.py:163–182. After interruption
   with only merge.json present, change declaration.schema from 1 to
   1.0 and write a valid P envelope for that value. P._load checks
   canonical bytes against the stored value. Python mapping equality
   accepts the changed number. V then hashes the existing file into
   final.json and fresh verify accepts the same drift. The whitespace
   mutation only tests the envelope. The same issue on a newly prepared
   unreceipted head header lets V stamp the expected header even though
   frozen P._merge would stamp the actual one. Compare P._json of each
   loaded header and merge to P._json of the independently rebuilt
   value after P._load, or compare the exact rebuilt envelopes. Add
   re-enveloped numeric-type mutations before the first receipt for
   head headers and before completing an interrupted merge. Require
   refusal before publishing anything further. Keep P unchanged.

2. **Major** — V:410–431. A held peer lock does not yet establish that
   the peer passed admission. Suppose shard B has a valid recovered
   unreceipted suffix. Clean A enters the exclusive snapshot. B takes
   its directory lock and waits for the snapshot. A sees B locked,
   exempts its suffix and releases the snapshot. B fails its own
   receipt check, but A may advance without a receipt for B. This
   defeats the restart guard even though the operator should have
   receipted first. Acquire the nonblocking shard lock inside the
   exclusive admission snapshot, retaining it through work and
   releasing it on failed admission before peers inspect it. Test
   interleaved startup with a synthetic suffix and a waiting peer,
   plus a genuinely admitted active writer. No owner fit is needed.

## Remediation

| Finding | Decision | Library change |
| --- | --- | --- |
| 1. Re-enveloped numeric drift | Adopted | `34ffb139227` compares canonical bytes of rebuilt headers and merge against decoded P envelopes. It also compares canonical key, smoke, evidence, payload and second-pass bindings. The new interrupted-prepare control changes schema 1 to 1.0 before the first head receipt. The interrupted-merge control makes the same change before the ledger. Each re-envelopes the changed value and requires refusal before further publication. |
| 2. Pending peer mistaken for active writer | Adopted | `8f693ae556ce` acquires the shard lock inside the exclusive snapshot, verifies the prefixes and transfers the lock to the writer only after successful admission. Failure releases the provisional lock before the snapshot ends. The synthetic contention control models a waiting peer with a recovered suffix, failed admission, a verified active peer and its subsequent exit. |

Library `8f693ae556ce7615a5dd532ae39359d04d5b6bb8` pins V SHA256
`c16604d4812dfd8c0cb8733af9f81c57b54b56acbddb6cf93abe16367e784085`.
Startup scans serialize. Admitted writers still share the snapshot lock
during fits. No change to the CLI, P, C, the confidence rules or output
layout. Six synthetic recovery tests now replace the earlier count of four.
Ruff and whitespace checks passed. No Python, tests, fits or probes ran.
Independent re-review and the remaining launch gates still apply.
