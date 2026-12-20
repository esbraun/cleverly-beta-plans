# Independent replay of three printed S1 examples

This §2.3 check runs the public examples in [the findings](../../external-follow-up-audit-findings.md)
once each on library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
The [probe](../probes/R/serious_witness.py) imports only the helpers in the
printed examples, `sn_correct.frame` and `plus_pilot.generate` and `solve`.
It reads row zero of each fixed chunk directly, checks its SHA-256 and
the helper's Git blob against the archive stamp, then compares the public
surfaces independently of any study driver, reader or recount.

## Fixed inputs and expected observations

| Finding | First record | Data and fit seeds | Expected public interval and target |
| --- | --- | --- | --- |
| EFA-048 | [tail](../runs/R-sn-main/main/tail/00000.json.gz) | 73165000 and 74165000 | [1.0894, 2.5787] contains 2 and [0.1159, 1.5694] contains .7 |
| EFA-054 | [w250](../runs/E-plus-main/main/w250/00000.json.gz) | stage 1, block 0, index 0 and 1992944537 | [0.2646, 0.5169] misses .25 |
| EFA-055 | [sites26](../runs/E-plus-main/main/sites26/00000.json.gz) | stage 1, block 3, index 0 and 3603094041 | [−0.0348, 0.1126] contains .06 |

The point draws use seed prefix `[20261219,505,1,block,0]` with stream 0
for data and 1 for the fit seed. Require the original pairing digest,
sample shape and treatment count. The first site draw has three responsive
sites of 26. Its realized patient-weighted effect .05 differs from the
population target .06. The tail draw uses five folds and history counts
549, 461, 6 and 984 in binary order. Keep all four exported SNMM rows.

## Acceptance and challenge

Require issued, supported intervals with matching support row, reason,
inference code and no Python warning. Match each estimate, SE and both
endpoints in the public estimate and export to the archived readings
using absolute and relative tolerances of 1e−10. Check the target
inclusions above and the printed four-place blip endpoints. Check the
point limits against the archive. Preserve the actual tables and point
summaries for review. The ridge summary should caution about narrow
intervals and suggest cross-fitting, while the export lacks that caution.
Look for the site summary's few-cluster t explanation and the export's
limits. Read both for any specific warning that would qualify the claims.

On copies of each reading separately raise the upper endpoint by .01,
flip the exported label to experimental and mark inference withheld.
The same comparator must reject each change. Remove each point summary
and plant a narrow-interval warning in the ridge export as separate
controls. A missed control, mismatch, missing result or error goes back
for review. Keep every outcome without substitution or retry.

These three calls check reproducibility and what a user sees. The first
tail draw and the site draw both cover their targets. A single hit or
miss supplies no estimate of coverage. The original declarations and
independent [SNMM](../runs/R-sn-main/recount.jsonl) and
[point](../runs/E-plus-main/recount.jsonl) recounts govern the statistical
decisions. No new draws, simulation, retesting or pooling.

## Operation

After separate preflight, the coordinator dispatches one fresh private
GCP worker with a one-hour reservation. From the audit directory on the
reviewed plans commit run `bash briefs/short.sh serious-witness "$AUDIT_SHA"`.
The default source checkout and dev environment suffice. Expect seconds
for the three sequential fits plus setup. The supervisor limits the probe
to 300 seconds, fixes thread counts to one and guards available memory.
Monitor in the foreground until completion. Preserve the single uploaded
part and environment file, including any partial or failed output. Return
`runs/wave-serious-witness.txt` and
`runs/R-serious-witness/replay.{jsonl,status,stderr,time}` through the
coordinator for deposit and review. Require exit status zero, empty
stderr and three JSON lines in the table order with `matched=true`.
Stop on an interrupted job and report the saved state to the coordinator.
