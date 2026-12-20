# Correct-GLM SNMM independent recount

**Hold for coordinator review and release.** One deterministic verification
of the two [declared](../R-sn-correct.md) decisions in the [first
readout](../runs/R-sn-main/read.jsonl). No sample generation, fitting,
bootstrap, additional endpoints, new test or confirmation. Use only the
[recount](../reviews/SN-glm-recount.py). Never dispatch the earlier study.

## Assignment

Add this arm before `long-*)` in [short.sh](short.sh). Freeze a full
plans SHA REV containing the arm, script, brief, all 360 compressed chunks,
worker logs and the original readout. Verify an unused output prefix and
coordinator ledger entry. Run from `external-review/external-follow-up-audit`
in the clean detached plans checkout.

```bash
long-sn-glm-recount)
    one long-sn-glm-recount runs/R-sn-main/recount 180 -I reviews/SN-glm-recount.py
    test "$(cat runs/R-sn-main/recount.status)" = 0
    test ! -s runs/R-sn-main/recount.stderr ;;
```

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-sn-glm-recount "$REV"
```

One fresh private GCP Debian x86_64 VM, 8 vCPU, 32 GiB, one hour including
setup and cleanup. Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
read-only, src only, locked Python 3.13 with dev and study extras, six
native pools at one. Standard wrapper environment checks only. The isolated
recount uses the standard library in one process. Budget 1 GiB, 180 s cap,
3 GiB free-memory stop. The full original reader used 331,576 KiB and
13.93 seconds including bootstrap.

## Verification and recovery

- Worker `cfe7b784d25767c2b1d0fadeb103c307d7453608`, full collection
  `8930989cf6dc1cdca012b52daedde753d970ce64`, first readout
  `f520f184bff08cfcb7f12914fdc068520dfb40e5`. Check readout SHA256
  `359d6c9c97d777b07c06fcb75c03dc2496f4d09c5714003bce5225ea449dc834`
  and ordered compressed SHA256 ledger
  `9f4318a02b54499bf97b8057b9abc37afff2e69073184ecbc131388390b0bb75`
  against both publication and verification logs. All 18,000 ordered
  attempts must reconcile, with 2,000 dense returns, five named tail
  split refusals, 15,995 tail returns and no warnings.
- Expect four JSON lines. Require inventory, two decisions in declared
  order and terminal complete with agreement true. Inclusive public hits
  14,922 for the A1 intercept and 14,908 for the A2 modifier, m=15,995
  each, exact h=15,095, b=27, both direct and neither near. A mismatch,
  incomplete record or error holds interpretation. Do not repeat or
  replace a command or start a fresh study.
- Stay active with foreground sleep-and-check polling every few minutes
  through uploads and cleanup. Never end the turn mid-job. Verify the
  environment and final private archives and both SHA256 sidecars, wrapper
  exit and status zero, empty stderr, terminal `finished long-sn-glm-recount`
  and no survivors. Require `runs/wave-long-sn-glm-recount.txt` and
  `runs/R-sn-main/recount.{jsonl,time,status,stderr}`. The coordinator
  commits and pushes checkpoints and partials to the assigned audit branch
  as received, at least every five minutes during active work. After
  interruption resume supervision from the ledger and verified backups.
  Preserve incomplete outputs and worker until reconciled. Remove VM and
  disk only after independent backup and process checks. No changes to
  code, inputs, decisions, seeds, tests or artifacts.
