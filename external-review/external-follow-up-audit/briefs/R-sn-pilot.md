# R correct-nuisance SNMM · excluded pilot only

**Hold for independent design review and explicit coordinator release.**
[Declaration](../R-sn-correct.md) and [pilot](../probes/R/sn_correct.py).
No incoming r04b results, registered studies, historical streams, main
fits, confirmation, retries or changes to a previous assignment. This
pilot has no performance readout and cannot enter any later estimate.

## Dispatch

One fresh private GCP VM with 8 vCPU and 32 GiB, Debian x86_64. Reserve
one hour including setup, inspection, uploads and shutdown. Use a clean
detached plans checkout at the coordinator's reviewed full SHA REV with
library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only.
Start in `external-review/external-follow-up-audit`. No extra library
sparse paths. The dispatch revision must already include this exact case
in [short.sh](short.sh), ahead of generic `long-*`.

```bash
long-sn-pilot)
    mkdir runs/R-sn-pilot
    one long-sn-pilot runs/R-sn-pilot/pilot 240 -I probes/R/sn_correct.py pilot "$2"
    test "$(cat runs/R-sn-pilot/pilot.status)" = 0 ;;
```

Execute once, using only the approved helper.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-sn-pilot "$REV"
```

The helper installs the locked Python 3.13 dev and study extras, fixes
native thread pools to one, saves environment first and runs one serial
isolated interpreter. No fit workers. Use GNU time and the wrapper's
3 GiB admission and quarter-second free-memory guard. Hard cap 240 s
including imports. Planning extrapolation at .25 s × 64 fits × 1.5
plus 30 s startup and 60 s for wiring and arithmetic is about 114 s.
Budget 2 GiB for the pilot process. Report actual times and peak RSS.

## Frozen checks

Before sampling, verify the eight-atom probabilities, four potential
outcome contrasts, nuisance means by conditional enumeration and weighted
GLM fits, centered scores, and negative controls in both laws. Require
the no-mediated-effect mutation to change a contrast by >.9, missing
L2 to miss a conditional mean by >.9, omitted W and wrong product factors
to fail their exact checks, and omitted future adjustment to leave a
score >.05. In the rare law require a product-of-means error >.08.
Verify the selection mass two ways, the stuck sampler rejection and
the operating-characteristic gates in the declaration. These checks
integrate known probabilities. They do not use any pilot fit statistics.

Run eight fixtures i=0…7 per case j=0…7 with data seed
71650000+100j+i and fit seed data seed+1000000. Use the fixed n=2000
and five folds. All draws are excluded, including successes and errors.

| j | case | purpose and required result |
| ---: | --- | --- |
| 0 | ordinary | unconditional rare law, retain whatever K and flow occur |
| 1 | tail | conditional rare law, all K≥6, at least one valid return |
| 2 | dense | ordinary r=.5, at least one valid return, quiet on return |
| 3 | missing | K=0, named missing A2 level on A1 rows |
| 4 | five | K=5, information strictly below five despite a count of five, named floor refusal |
| 5 | six | K=6 spread over folds, supported return without positivity warning |
| 6 | clump | K=6 all held out in fold index zero, full frame passes but training fails by name |
| 7 | warn | K=6 spread over folds with positivity_margin=.15, issued and PositivityWarning required |

Cases 5–7 place hits at fixed positions relative to the independently
reconstructed fold assignment. Only case 7 changes the warning margin.
These controls do not estimate natural frequencies. On each return
check the public estimate, SE and limits against the frame and diagnostic
triple, support row, inference, scale, split, and identification ratios.
Reconstruct the equations with empirical W-stratum means at time one
and direct OLS and a main-effects GLM at time two. The latter shares the
pinned logit fitter. Require agreement of the two own probabilities and
ratios within 1e−8, estimates within 1e−7 and influence values within
1e−5. Omitting the Jacobian off-diagonal block must move a curve by >1e−4.
This pilot checks the wiring. Do not calculate empirical coverage,
bias, mean SE/SD or any fit-performance statistic from it.

## Stop, preserve and report

The coordinator must keep the session active with foreground sleep and
checks every few minutes through completion. Preserve both private
checksum-backed archives, verify checksums and commit and push each
checkpoint or partial deposit to the assigned audit branch as received.
Preserve the files below exactly, including on failure.

* `runs/wave-long-sn-pilot.txt`
* `runs/R-sn-pilot/pilot.{jsonl,time,status,stderr}`

Require wrapper exit 0, terminal `finished long-sn-pilot`, status 0,
empty stderr, no live worker processes and both verified backups before
cleanup. Expect 84 JSON records in order, one start, two laws, one
selection, 15 power, 64 ordered attempts and a complete record with
64 attempts and empty problems. Check all case identities, counts,
training folds, status and warning classes, controls, power and resource
gates independently. Report counts and flags only to the auditor.
A failed check, timeout, incomplete archive, unexpected refusal or any
exception holds release. Preserve partials and the machine if backup is
incomplete. Reconcile private storage and live state before any recovery.
Never repeat a started or ambiguous attempt. No automatic next job.
