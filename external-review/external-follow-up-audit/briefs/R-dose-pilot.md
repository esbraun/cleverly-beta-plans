# R dose · excluded pilot for X158-F2 and X158-F6

**Design review requested. Hold all execution pending approval.** Scope is the
[pilot](../probes/R/dose.py) only. Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
The coordinator freezes the plans SHA containing this brief, the pilot and
dispatcher before launch. The [source record](../R-dose.md) and
[main proposal](R-dose-main.md) specify the laws, learners, truths and targets.
No registered study, historical driver or regeneration script runs.

Include external-review/library-audit-2026-12-06/evidence/X158/probes and
external-review/library-audit-2026-12-06/evidence/X158/studies/a1 in the plans
sparse checkout with the audit directory. Independently verify each window size
against the observed nonzero weights. Inspect the actual support reason and
separate issued intervals from supported ones. A low-support interval still issues.
On timeout or leftover processes the wrapper kills the isolated process group.
Verify no surviving worker processes before removing the worker and disk.
From the audit directory on a clean worker, run
`bash briefs/short.sh dose-pilot <approved-plans-SHA>`. The dispatcher includes
`tests/studies` in its cone checkout, creates `runs/R-dose` and calls
`one dose-pilot runs/R-dose/pilot 900 probes/R/dose.py pilot "$root"`.
Use one 8-vCPU, 32-GiB VM. Seven single-threaded subprocesses per group,
fresh for each group, no other fits. Allow 15 min compute including worker
imports, plus setup and transfer. Prior X158 budgets suggest seconds to tens of
seconds per simultaneous group, with larger uncertainty for the 8,000-row
sieve. The wrapper monitors available memory with a 3 GiB guard. Keep one
BLAS and OpenMP thread. Check `runs/wave-dose-pilot.txt` and
`runs/R-dose/pilot.{jsonl,status,stderr,time}`. Preserve the first environment
and pilot snapshots, including any failure. The coordinator verifies checksums,
contents and clean state, commits and pushes each snapshot to the audit branch.
Monitor every few minutes in foreground through completion and cleanup. Do
not retry to change a result. Reconcile any partial snapshot before recovery.

## Fixed pilot

Each of the following eight cells has **seven excluded draws**, i = 0,…,6.
No pilot observation enters a statistical estimate, alarm or later run.
No test of coverage, accuracy or between-draw differences. No simulation
MCSE is applicable to these wiring checks. Keep individual times and process
high-water RSS for capacity planning, including each group wall time and
wrapper logs. These observations do not estimate scale exponents or aggregate
peak memory.

| cell | sample n | data seed | random_state |
| --- | ---: | ---: | ---: |
| coarse, wrong, fine, uneven | 8,000 | 8,158,000 + i | 8,158,900 + i |
| alarm-a-2000 | 2,000 | 8,158,100 + i | same as data |
| alarm-a-4000 | 4,000 | 8,158,200 + i | same as data |
| contrast | 2,000 | 8,158,300 + i | same as data |
| milder | 2,000 | 8,158,400 + i | same as data |

## Review before any main run

Require status 0, eight truth records, 56 unique pilot records exactly as
above, eight group times and one terminal count with zero errors. Require
positive finite SEs and ordered intervals. Each MSM has two coefficients,
each contrast 18 distinct pairs, each other curve eight. Check each reported
label, inference status and warning against [the expectations](../R-dose.md).
Investigate any refusal, quadrature warning or label discrepancy. Keep pilot
results separate even if all checks pass.

- Independent truth at orders 80 and 160 differs by less than 1e-10. Each
  local linear weight vector integrates 1 and z to 1 and 0 within 1e-12.
  The three-dose trapezoid and integral slopes must differ by more than 1e-4.
  All four integral projections must agree within 1e-12.
- On each curve replicate the captured oracle Q must agree with the law to
  1e-10, the public re-target with the returned estimate to 1e-10 and rebuilt
  node Kish relatively to 1e-9. Dropping the inverse density at observed
  doses must break the re-target check for at least one pair per fit.
- Check the original A1 weighted median absolute relative density error
  over observed doses and used nodes per fit. Require each cell median
  below 10%. Multiplying fitted density by 1.5 must put less than half the
  original weight within 10% on at least four of seven replicates per cell.
- At (0.8, 2.5) in alarm-a-2000 inspect median absolute TMLE minus one-step
  divided by one-step SE, also replacing that one-step with the residual
  omitted and sign reversed. Expect below 0.1 and both mutations above
  0.1. A miss triggers inspection of the implementation and pilot precision,
  never replacement of a draw or a statistical conclusion.
- Budget a prospective main group using the slowest pilot attempt ×
  ceil(R / 7) with 50% reserve plus measured startup, snapshots and
  checkpoint costs. A single probe must fit in 60 minutes with at least
  2 GiB free. If necessary, predeclare nonoverlapping blocks and per-block
  checkpoints before dispatch. If even that is infeasible, stop and state
  the gap. No extrapolated time is an observed runtime.

A separate reviewed brief, wrapper and release are required for any main
or confirmation assignment. The pilot has no main entry point.
