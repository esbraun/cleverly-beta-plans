# X151 confirmation of tail15 ATT only

Pending separate design and implementation review and coordinator release.
The [frozen declaration](R-primary-main.md) and [driver](../probes/R/primary_main.py)
remain byte-for-byte at plans a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30.
Use the [main assignment](R-main-a.md) environment and source pin
e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Do not change the frozen checkout.
No other cell is assigned here.

The [main record](../runs/R-primary-main/logs/rmain-a/tail15-summary.jsonl)
returned 3,755/4,000 supported ATT hits, .93875 (MCSE .00379), exact 99%
interval [.92833,.94811]. The upper endpoint lies inside [.948,.952].
This mandates one fresh run at 4R. Keep both runs separate even if they disagree.
No change to the law, truth, estimators, endpoints, controls or criterion. Use
only supported issued ATT at n=2,000 with tail b=.015. Stage 2, zero-based
cell index 12, independent seed prefix [20261219,151,2,12] plus replicate ID
0 through 15,999. Exactly 16,000 attempts in 320 consecutive 50-attempt chunks.
The other three keys remain descriptive. At 16,000 eligible, nominal MCSE
is .00172 and the plug-in MCSE at .93875 is .00190. With m issued in group,
use sqrt(p_hat*(1-p_hat)/m), exact 99% limits and the frozen minimum m=500.
A clear alarm needs upper <.948 and the contraction control must alarm at .95
and lose at least .05 coverage. Review any invalids and errors. No further
attempts after an ambiguous confirmation. The corresponding earlier limit
is X151-F16. This check cannot by itself create a new defect.

## Mechanical assignment

Reserve one fresh two-hour budget-controlled GCP worker, 8 vCPU and 32 GiB,
7 processes, one native thread each. The 4,000-attempt main took minutes.
Allow about 15 minutes of draws and verification, with setup, checksums and
the 4,350 second final-window reserve in addition. Use a frozen audit checkout
at the full original SHA above. Fetch the reviewed release SHA for the
[confirmation wrapper](R-confirm.sh) only and verify the Git blob identity
before dispatch. From the audit directory, with the wrapper in worker scratch,

~~~bash
bash "$HOME/R-confirm.sh" rmain-confirm-a
~~~

The wrapper checks both supervisor blobs before creating scratch copies. It
restricts the supervisor to tail15 at 320 chunks and selects confirm for child
commands, restores and snapshots. The dispatch job prefix preserves the existing
environment preflight. Each window uses the original driver, with consecutive
half-open chunk ranges 0–100, 100–200, 200–300, 300–320, each followed by
--verify, then a full --summary. The driver runs as follows for the first fit.

~~~bash
"$py" -B -u probes/R/primary_main.py confirm runs/R-primary-main tail15 --plans a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30 --start 0 --stop 100
~~~

Use runs/R-primary-main/confirm/tail15, runs/R-primary-main/logs/rmain-confirm-a
and runs/wave-rmain-confirm-a.txt. Never mix main and confirmation checkpoints.
Use all [supervisor safeguards and recovery instructions](R-release.md), with
confirm as the stage. Sol polls in the foreground every few minutes and keeps
the session active through completion. Private generation-guarded uploads every
40 seconds during fits and at exit. The lead checks every SHA-256 and member,
stage, seed prefix and record order, commits and pushes checkpoints as they
arrive. On interruption verify worker and backups, including pending bytes.
Restore verified same-stage chunks using the manifest and digest hook on a fresh
worker under a new unique attempt suffix. Resume only missing work. Never
alter the parameters, overwrite a file or replace an observation. Report raw
records to the lead and verify backups before removing the worker and disk.
