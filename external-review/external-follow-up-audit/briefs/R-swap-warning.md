# R verification of repeated warnings on learner checks

**Pending independent review and coordinator release.** This is one fixed public
API check and one cap control. It addresses the [MTP pilot](../runs/R-res-late/swapglm.stderr)
at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Keep all pilot
artifacts. The earlier count used hooks and a default filter set explicitly.
Here the [probe](../probes/R/swap_warnings.py) uses native stderr with no
filter, capture, wrappers, monkeypatches or warning handlers. This is a
deterministic check of emitted text, with no simulation, timing verdict,
level assessment or statistical claim. No study, library edits or wheel.

## Execution

One new private Linux worker, 8 vCPUs, 32 GiB RAM, two-hour lease under
the [launcher guide](../../../guide/study-vm.md). Coordinator checks the
fleet, budget, output paths and unused private namespace, then supplies the
reviewed full plans SHA as `REV`. In a clean detached checkout at that SHA,
from the audit directory, execute only

```bash
bash briefs/short.sh res-late-warnings "$REV"
```

[Dispatcher](short.sh) checks the pins, installs locked 3.13 dev dependencies
and records the environment, with the usual six thread limits at one.
Run `uncapped` then `capped` in separate isolated processes, each via
`one` with 90 s cap, 8 GiB address limit, 3 GiB host floor. Each should
take seconds after setup. No default-library swaps. The single-worker
assignment ends after these two cases.

## Witness and decision rule

Recreate [p01](../../library-audit-2026-12-06/evidence/X179/probes/p01_learners_cost.py)
and its [law](../../library-audit-2026-12-06/evidence/X179/probes/_law.py)
directly at n = 500, data seed 21, fit seed 2 and check seed 0. Keep
both logistic nuisances, both +0.5 shifts and the second cap at 1.5.
Change only the first cap from None to 1.0. The first fit must have two
would-be extrapolations out of 500 under the uncapped shift and an observed
maximum above both finite caps. Check the first fit's own extrapolation
warning as a positive control and its absence with both caps as the negative
control. No assertion about conditional support follows from a cap.

Require six JSON lines per arm in order (`start`, `fit`, `plan`,
`calibration`, `drift`, `swaps`). Read native stderr between the matching
`--- fit ---`, `--- plan ---`, `--- calibration ---`, `--- drift ---`,
`--- swaps ---` and `--- end ---` markers. Count each warning header once,
excluding echoed code lines. Keep all other warning classes separately.
Record the original result's attached warnings if available. Require
planned drift up to 80 refits and swaps 6 (one explicit alternative),
then successful check readings. Calibration is the zero-refit execution
control. Drift must actually refit (10–80, early stopping allowed).
Swaps must make six refits and return a GLM comparison. The two policy
arms need not stop drift at the same draw.

- A repeat requires multiple **identical** uncapped extrapolation warnings
  within the stderr segment of a single successful check. Compare that
  count with the same segment's returned refit count. The pilot suggests
  one copy per refit. State separately for drift and swaps whether this
  stronger observation holds. One output for the fit and one per check
  would give no within-check repetition.
- Require silence for that message in preview and calibration, and in the
  capped arm. A failed control, bad status, missing segment or incomplete
  check is inconclusive for the corresponding comparison. Do not classify
  absence on the capped arm alone as evidence of good warning handling.
  No evidence about `refute()` or default-library swap timing.

## Checkpoints and custody

Keep the runner active with foreground sleep-and-check polling every few
minutes until complete. Never end the turn mid-run. Save the environment
first, then each case immediately, including partials, via the supervisor.
Expected packets are `environment`, `warn-uncapped`, `warn-capped`.
Expected files are `runs/wave-res-late-warnings.txt` and
`runs/R-swap-warning/{uncapped,capped}.{jsonl,status,stderr,time}`.
Stderr is required evidence. Coordinator verifies private SHA-256, identity
and contents and commits and pushes each checkpoint and partial output to
the audit branch. Check worker and disk removal. After interruption or
restart, reconcile the latest checkpoint, worker and private outputs with
the coordinator. Stop for recovery instructions before resuming unstarted
work on a new worker. Never overwrite or repeat a started observation,
change code or thresholds, or launch follow-ups on this assignment.

## Recovery for the unstarted capped control only

The initial assignment is closed. At 107d54050cc1800a008ee54d758221a7ad0e40ea
the uncapped process returned zero with all six records and final stderr marker.
The supervisor exited 1 after the verified upload. Its helper reused the
caller's shell variable file for sanitizing stderr and the caller tried
to read uncapped.stderr.status. Environment and uncapped receipts at
a3957a6817c967443a6508fa85d7f11e1d3374f0
are verified and immutable. No capped start, packet, file or surviving
process appeared. The library checkout remained clean. Keep the original
uncapped evidence. Do not dispatch the initial arm again.

After review and coordinator release only, use a fresh one-hour GCP lease
and free private prefix with the same settings, library, probe, custody,
checks and 90 s ceiling. Check both original deposits and declarations
before dispatch. Only the dispatcher changes. It scopes the helper variable,
pins the prior tree and environment and uses literal output paths.

```bash
bash briefs/short.sh res-late-warnings-capped "$REV"
```

Expect environment and warn-capped packets, wave-res-late-warnings-capped.txt
and the four capped files under the same runs layout. Match package, CPU
and thread records across leases. Keep native stderr. Hold on any difference
or interruption, including an ambiguous start. Never replace a prior input.
