# X240 case-control support

## Current state

[PR #1275](https://github.com/esbraun/cleverly-tmle/pull/1275) on
`audit/x240` @ 51cec43b2 conflicts with library #1267. CI 51224855892.
Integration branch `audit/x240-rerun-sync` @ f5c4719c8 merges ac229ecbc.
Plans `audit/x240` follows #2126. The #1267 evidence supersedes prior
case-control counts, notices and warnings wherever those differ. Both
records are reporting. The matched cells now pass. Design I untreated means
at both counts and RR at one have conservative intervals under X315.
See statistical-review-3.md. No X240 study or decision for Eric.

No X240 VM. Initial GCP checks passed before #1267. Monitor fleet for
new capacity. Scratch: TEMP/x240-checks, efa240-grid, efa240-tmle and
efa-coord-plans worktrees.

Inference and ledger fixes reviewed clean. Docs impact passed without the inference waiver. Next, verify
the sync branch on GCP with sync.ps1 and sync.sh and clean up. Check the
old run, fast-forward the PR to the verified merge, repeat docs impact
and verify CI. Merge when clear, verify main, close via plans.py and a PR.
