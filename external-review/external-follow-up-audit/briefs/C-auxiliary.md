# C auxiliary reporting replay

Run [the public probe](../probes/C/auxiliary.py) once in the audit directory of a clean
plans checkout at the pushed revision `$REV`. Use the [study VM guide](../../../guide/study-vm.md)
and [short worker](short.sh). The library pin is
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use the locked Python 3.13 dev environment.

```bash
bash briefs/short.sh auxiliary "$REV"
```

The dispatcher calls `one auxiliary runs/C/auxiliary 300 -I probes/C/auxiliary.py "$2"`.
Allow one eight-vCPU, 32 GiB worker for one hour including setup and recovery. One process,
Agg backend, native thread counts one, 3 GiB free-memory stop. Expect under two minutes of
probe work from the input sizes and explicit learners. This is a planning estimate, with no
local trial. The five-minute timeout bounds the job independently of setup.

## Review and controls

These are fixed-input print and label comparisons, with no simulation study or inference
judgment. The 20 forward draws are an estimator option. No study, threshold or seed changes.

1. Use the two-node example from the longitudinal guide, n = 300 and seed 0. Fit the
   three baseline methods on the same frame and plans. Retain method names, estimates,
   support, inference status and summaries. Compare every panel's y ticks with the method
   identities, then change only the figure labels to G, I and P. The expected automatic
   prefixes distinguish g-computation, IPW and the parametric g-formula. Check for TMLE
   on any of the three. Explicit labels must distinguish them or the control is inconclusive.
2. Use the adaptive IPTW reference example, n = 600 and seed 0, estimated mechanism.
   Change only the reported form. Compare the result arm means with the two values kept in
   each adjustment record, its round count, and the full text of both summaries. Expect
   the initial-model correction for one-step and the last adjusted model for targeted.
   The targeted form controls the latter wording. If no tilt occurred or the two forms
   coincide, do not infer a numerical distinction. The result should withhold intervals
   in both cases. The comparison tests reporting, not coverage.

The coordinator monitors in the foreground every few minutes until terminal. Keep
`runs/wave-auxiliary.txt` and `runs/C/auxiliary.{jsonl,status,stderr,time}`. Expect eight
JSON lines covering revision, fits, two label sets, two forms and two warning lists.
Check status, stderr, each record and the clean library. A caught error emits an error
record and a nonzero process exit. Preserve it. Report partial or inconclusive checks
without rerunning to change an outcome. No raw data, saved figures or credentials belong
in the output. Verify private snapshot checksums and contents, transfer and push each
checkpoint on the audit branch and confirm worker and disk removal. On interruption
inspect prior snapshots, preserve completed work and resume only unstarted work.
