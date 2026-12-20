# Independent G51 challenge

Use the lead's `support-guard-review` arm of `briefs/short.sh` on
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Run once from the audit directory via
`python -u -B -I probes/D/guard_review.py "$root"` with the pinned environment, a single
thread per native pool, a 600 s cap and stdout in the text evidence file. No local runs.

The two fixed inputs follow the registered L-S laws at n = 1,000, horizon 5, ten folds,
split seed 0 and bounds (0.01, 1). Seed 90431 estimates all mechanisms. Seed 90432
declares both and omits W2 from the hazard. For each use the same data for native
hazard LTMLE, empty guard and default correction, matching the iteration cap at 200.
No study regeneration, Monte Carlo inference, timing claim or coverage alarm.

Expect empty guard and native hazard to agree exactly on points, standard errors and
influence curves. Check the row and evidence slug on each risk and their difference. An empty
guard carrying G51.estimated despite a different corrected curve is an attribution
failure if G51 provides no corresponding hazard interval checks. On the declared
control, where G51 explicitly states equivalence, inspect any small numerical differences
against the different stopping rules. A different label alone does not disprove equivalence.

Run `bash briefs/short.sh support-guard-review "$REV"` at the approved clean SHA on a
fresh budget-controlled 8-vCPU, 32 GiB GCP worker with a one-hour lease, locked dev
environment and the 3 GiB guard. Require unused outputs. Check the wave log and the
plain text `runs/evidence/guard-review.jsonl` (two headers, six risk differences,
twelve risks and four numerical comparisons), stderr including any warnings,
status zero, timing file, clean library, both private uploads, hashes and no survivors.
Keep foreground polling every minute. Coordinator commits and pushes each checkpoint
and checks retirement of VM and disk. Reconcile interruptions before resuming only
unstarted work. Never replace a started fit.
