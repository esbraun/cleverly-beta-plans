# Independent reproduction of interval scope

Reproduce the following public calls as fixed witnesses for review under audit §2.3. Hold for independent preflight and an explicit release on the pushed revision. All samples, estimands, draws, learners, seeds, folds, method choices and controls remain as recorded in the linked briefs. Verify probe blobs before the first invocation. This check cannot establish empirical calibration. No repeated simulation study, tuning, new law or replacement result.

| Witness | Original plans revision | Blob | Cap in seconds | Records | Prior evidence |
|---|---|---|---:|---:|---|
| [tilt](G-tilt-scope.md) | 9bd50598e52c88960664671684a48a7d90ee7f85 | 95e9b301d74eaacdef3f707ac1d8940a7b82026c | 360 | 89 | [original](../runs/G/tilt-scope.jsonl) |
| [boot](D-boot-targets.md) | 4a05eb1a238d88904d678d33399aa0692b9cebb8 | 05829d56675c6aeea2de1a0555b0054c5665d197 | 600 | 6 | [original](../runs/evidence/boot-targets.jsonl) |
| [band](D-band-targets.md) | a78fb92c6fc05fc965dba9922e983a0a37d5dba5 | be9e6154767b3cce8aaaa90b753cb0343ce01922 | 600 | 8 | [original](../runs/evidence/band-targets.jsonl) |

## Execution

Use one new eight-vCPU, 32 GiB GCP worker, one-hour lease, after private prefix, budget, quota and fleet checks by the coordinator. Use the [launcher](../../../guide/study-vm.md) and [dispatcher](short.sh) on the audit branch with the pinned library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Run **bash briefs/short.sh support-target-review "$REV"** once. Use isolated Python 3.13 in the locked dev environment, Agg and single native threads. Test fixtures are present for the support calls. Maximum combined sequential probe time 1560 seconds. Keep the 3 GiB free-memory stop, group cleanup and pin checks. Poll in the foreground every few minutes until completion. Preserve the environment in runs/wave-support-target-review.txt, then the output of each witness in runs/target-review/ with the name in column one and .jsonl, .time, .stderr and .status suffixes. Verify private hashes, contents, statuses, empty stderr, clean source and no survivors. The coordinator commits and pushes every verified checkpoint, including partials. After interruption stop for reconciliation. Only unstarted work can be resumed under another review. Verify retirement of VM and disk.

## Adjudication

Compare every JSONL byte with its original, then compare controls and public evidence with the independent source reading. Investigate any difference, warning, incomplete record or exception, even at exit zero. Reviewer must try to refute the scope reading by identifying relevant secondary evidence, documented exceptions or caveats. Keep the exact calibration grid, observed support and actual interval coverage separate.

- Tilt. Inspect gamma and confidence level separately, the full sentence, short summaries, parent status, explicit directions and figure notes. A narrow evidence sentence may limit the strength of the alleged overclaim.
- Bootstrap. Compare each requested mean with the directly measured difference and the risk-ratio exclusion. Require all 200 usable draws, correct arm mapping, no hidden warning or eligibility change. Distinguish the earlier low-draw issue.
- Band. Separate fixed 10,000-draw family comparisons from the 9,999-draw control. Inspect overlap of folds, marginal points and changes to membership and endpoints. Do not transfer evidence from an in-sample family.
