# Independent no-fit verification of the w25 confirmation

**Hold for independent review and explicit coordinator release.** This assignment verifies the one completed [confirmation](E-plus-confirm.md) under the [prospective rule](../E-stress-plus.md#prospective-sampling-and-decisions). Run only [plus_confirm_recount.py](../probes/E/plus_confirm_recount.py). Never run the collection, display, pilot, original reader or a registered study. No generated observations, model calls, fresh samples, bias reassessment, new hypothesis or further look.

## Assignment

Use one fresh private GCP Debian 12 x86-64 worker, 8 vCPUs, 32 GiB, one hour including setup and removal. Read-only library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, locked dev extras, Python 3.13.18 and the wrapper's six native thread limits set to one. No extra library paths. One isolated verification process, expected below 1 GiB, 720 s cap and stop below 3 GiB available. The original reader used 156,612 KiB in 3.00 seconds. Allow extra time for integer binomial arithmetic.

Use a full reviewed plans SHA DEPOSIT including this brief, the recount, the matching dispatcher changes and immutable inputs below. Confirm unused coordinator ledger and job entries, no previous starts or output files, fresh private packet prefixes and a clean detached checkout. The dispatcher must include `e-plus-confirm-recount` in the process-group survivor check and this exact arm.

```bash
e-plus-confirm-recount)
    one e-plus-confirm-recount runs/E-plus-confirm/recount 720 -I probes/E/plus_confirm_recount.py "$2"
    test "$(cat runs/E-plus-confirm/recount.status)" = 0
    test ! -s runs/E-plus-confirm/recount.stderr ;;
```

Run once from `external-review/external-follow-up-audit`.

```bash
test "$(git rev-parse HEAD)" = "$DEPOSIT" || exit 64
bash briefs/short.sh e-plus-confirm-recount "$DEPOSIT"
```

## Frozen inputs

| Item | Git identity |
| --- | --- |
| Authorized worker | `63bf4ca9a36d96fdfa7215e124c1bda21713a096` |
| Confirmation collection | `a468f449a2253aea5d0f750d0a8e079e1c9f2c02` |
| Readout including environment | `6195273b47a79dc804e653b40616af6db17a69e5` |
| Confirmation data tree | `804332a6db5b9c81e3113c7223fd9430739cf6db` |
| Confirmation logs tree | `2e4d3e792af87f19bf7cbbd005b16ebab4385c57` |
| [Reader output](../runs/E-plus-confirm/read.jsonl) blob | `2a0e3bdee8c1e96a6bf748e32e6b87a2ad93fb24` |
| [Trigger verification](../runs/E-plus-main/recount.jsonl) blob | `00b13611eb6e8f036aebc092ba6fde296bade3f5` |
| [Independent descriptive helpers](../probes/E/plus_recount.py) blob | `0cb26a045ca4d71949a1092f78f09ce5182c84d3` |

The verifier shares only record, comparison and descriptive helpers with the earlier independent recount. It imports neither original reader. It checks the trigger from the pinned stage-one summary without opening first-stage chunks. Authenticate four publication windows, four matching verifications, one terminal inventory, status, stderr, source and environment records, 400 distinct compressed SHA256 hashes and ordered ledger digest `62cd5c8f91a16636ec3670e2cf562bafdd03a59cf8697d8a1204efadfd399443`. Keep checkpoints outside the final attempt ledger. Require 20,000 sequential stage-two block-zero w25 identities, data seed prefixes and suffixes, derived fit IDs and distinct input fingerprints. Computing fit seed IDs is the only use of SeedSequence.

## Acceptance and preservation

Reconcile the exact saved flow. All attempts must have finite, issued, supported T01.continuous intervals with influence-curve inference, the rate caveat, empty limits, valid diagnostics and no recorded Python warnings or errors. Any contradiction stops verification without deleting an attempt. The stored flags cannot independently reconstruct row scores or rendered messages. Rebuild the 16 original reader records, including empty strata, sample errors and MCSEs, exact 99% limits, width and RMS SE ratio, leverage, training and capping diagnostics. Check adjacent CDF values and power at .93, .94 and .945 for m=16,000 and 20,000. Use integer binomial weights for all probability gates. Only displayed floating summaries receive numerical tolerance.

Require exactly four JSON records in order.

1. `inventory` with the expected pins, nine commands, 400 chunks, ordered digest and 20,000 attempts.
2. `design` with cutoffs 15,113 and 18,902, each lower-tail probability below .001 and the next at least .001.
3. `decision` with 18,798 hits among 20,000 supported public intervals, .9399, MCSE .001681, lower tail about 1.0753 × 10⁻¹⁰, alarm and no holds. The quarter-distance control has 7,250 hits, loss .5774, tail below .0001 and no saturation. Both centered ±.05 controls meet their signed 3.5 MCSE rules. Original mean error remains descriptive.
4. `complete` with agreement true on all 16 records, no further look, confirmation unauthorized and bias decision confined to stage one. Treat earlier records as provisional until this marker and all operational checks agree.

Preserve `runs/wave-e-plus-confirm-recount.txt` and `runs/E-plus-confirm/recount.{jsonl,status,stderr,time}`. Require exit and status zero, empty stderr, terminal `finished e-plus-confirm-recount`, no survivors, and both private no-overwrite packets and hashes verified. Stay active through verified preservation, termination and cleanup with foreground sleep-and-check polling every few minutes. Never end the turn mid-job. Commit and push all checkpoints and partials through the coordinator to the assigned audit branch. Keep the worker and private spool on incomplete backup. After interruption reconcile processes, packets, files and ledger. Never repeat a started, failed, ambiguous or completed command. Only demonstrably unstarted work may resume under separately reviewed recovery. Report any mismatch without altering code or results. After verified preservation and shutdown confirm removal of the VM and disk.
