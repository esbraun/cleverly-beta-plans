# D scope · declared targets and interval checks

## Recovery after the first attempt

The original `support-scope-next` attempt exited 1 before writing any tables. Preserve [its traceback](../runs/evidence/scope.stderr) and all `runs/evidence/scope.*` records at `ee179628445`. The synthetic size control omitted the replicate count that the declaration comparison reads. The repaired fixture gives both sides R=100 and varies only n from 10 to 11. The expected difference remains exactly `declaration n`. No study, evidence filter or decision rule changes.

Short read-only audit, seed 712, pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Run once after independent review on a new GCP worker per [the operator guide](../../../guide/study-vm.md). Use the full coordinator-assigned plans commit containing the dispatcher, [probe](../probes/D/scope.py), [filters](../probes/D/scope_filters.py), [options](../probes/D/scope_options.py) and D through D-3 deposits. From the audit directory run

~~~bash
bash briefs/short.sh support-scope-fixed "$REV"
~~~

The recovery arm writes `runs/evidence/scope-fixed.*` for `probes/D/scope.py "$root"` with a 600-second timeout, ordinary assertions enabled and one native thread. Confirm that these new records and `runs/D-scope/` are absent before dispatch. Expect minutes for imports, declaration reads, deterministic long-horizon design arithmetic and small CSV joins. No sampled data generation, fitted estimator, study execution, Parquet replay, timing claim, simulation or Monte Carlo alarm. Use the existing pinned worker environment. Keep the library clean. Do not overwrite any part. The source pin, worker environment, times, exits, warnings and output checksums travel with the packet.

Expect exactly five files under `runs/D-scope/` as well as the scope execution record under `runs/evidence/`. Save and push the execution record and the table checkpoint to the assigned audit branch as each becomes available, including inconclusive outputs. Poll in the foreground every few minutes until completion. Do not end the session mid-run. On restart inspect prior checkpoints and private snapshots, relaunch only an unstarted part on a new uniquely named worker after coordinator reconciliation. Leave failed attempts intact. Changes to the design require a new assignment. Verify backup, source cleanliness and removal of the worker and disk.

## Independent checks

Before release inspect the discriminator rules against the pinned adapters and compare the G46 joins with `tests/long_horizon_design.py:1362–1430`. Check that `declared_cells()` only reads the grid and never executes a sampling or fitting phase. Verify the long-horizon calls use the analytical design and the script never invokes a runner. Check status precedence for excluded roles, declaration exceptions, ungated G46 reports, failed cells and failed families. Require the expected controls below before relying on any positive interpretation. No unlinked, approximate, or mismatched cell clears a method.

After deposit read [D-scope](../D-scope.md) and `checks.json`. Expect 459 rows, 157 studies, no adapter exceptions, no absent constructors and true for every control. Require a separate decision on every exception and mutation miss, including a primary whose performance row is missing. A zero exit alone says nothing about completeness. Check the T59 BRR filter and swap, T53 stacked ATE, G14 RMST, G15 failed contrast and G30 secondary citation against D2 and the original artifact lines. Validate G46 Wald and BCa membership independently, including an ungated counterpart. Compare selected property targets with the actual readers. Report failures and limitations to the coordinator without modifying sources, thresholds, assignments or prior checkpoints.
