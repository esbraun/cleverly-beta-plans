# A · Distinct planning declarations for unresolved routes

Draft for independent review. The [results](A-availability-results.md) retain both failed preflights, the interrupted object call, and all completed packets. This supplement uses [availability_supplement.py](../probes/A/availability_supplement.py) only. No completed declaration, failed fixture, model fit or original job is run again. The release guide at `5535a74b62a626d1de2b75dcd0d9d20686870487` explicitly differs from checkout `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Treat differences in newly introduced APIs or resource knobs as build differences unless the matching guide promises the behavior.

## Operator

Lead owns release, dispatch and Git. Use one new expiring GCP worker, 8 vCPUs, 32 GiB, one hour including setup. Review fleet, cost and [operator guide](../../../guide/study-vm.md) first. No local execution. Budget two sequential 180-second calls. Use a clean pushed plans revision `$REV` including the new probe, unchanged `probes/A/availability.py`, and the saved `runs/A-narration/{source,wheel}.jsonl` and `runs/A-availability-resume/map-{source,wheel}.jsonl` identities.

[short.sh](short.sh) includes `|| $job == a-availability-supplement` beside the resume job in all three tests for `docs/user-guide` sparse inclusion, paired installation and isolated process-group cleanup. Use the same dual Python 3.13 environments as [the first declaration](A-availability.md), checkout editable plus docs extras and separate PyPI `cleverly[all]==0.2.11`. Keep one-thread limits, Agg, private snapshot controls and 3 GiB available-memory cutoff. The separate case follows.

```bash
    a-availability-supplement)
        mkdir runs/A-availability-supplement
        for kind in source wheel; do
            py="$HOME/work/env/bin/python"
            if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
            prefix="runs/A-availability-supplement/$kind"
            one "availability-supplement-$kind" "$prefix" 180 -I probes/A/availability_supplement.py map "$kind" "$2" "$root"
            test -z "$(git -C "$root" status --porcelain)"
            case "$(cat "$prefix.status")" in
                0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
                *) exit 75 ;;
            esac
        done
        for status in runs/A-availability-supplement/*.status; do test "$(cat "$status")" = 0; done ;;
```

Run `bash briefs/short.sh a-availability-supplement "$REV"` once. Save `runs/wave-a-availability-supplement.txt` and `runs/A-availability-supplement/{source,wheel}.{jsonl,status,stderr,time}`. Verify arrival, SHA-256 and contents of each private packet. Lead pushes each completed checkpoint. Keep the session active with foreground polling every few minutes. Stop on failed identity, mutation, profile stop, missing end, timeout, memory breach, leaked group or failed backup. Preserve all nonzero exits and partials. A complete status 2 flags outer errors while allowing the other interpreter's independent work to finish. Reconcile backups after interruption before considering any unstarted work. No repeats to change results. Verify worker and disk deletion.

## Controls and decision rules

Expect thirteen JSON lines per installation including identity and end. `map` selects the common preflight checks. Importing the original module only defines helpers and initializes a frame. The supplement replaces that frame and seed before any declaration, never calls the old driver, and uses the original strict no-fit profile with **no** working-basis exemption. Check seed 72116243, 1,280 rows, same fresh and flipped-treatment digests across the pair, differing fresh and flipped hashes, and a distinct hash from the prior maps. Require original per-build module identities, four checkout guide hashes, clean input flags, matching ordered input manifests, all eleven labels and a tripped synthetic sentinel. Read each detailed result, including nested exceptions and warnings independently of status.

| Lines | Declaration and discriminator |
| --- | --- |
| 2–5 | Dose interval [1.25, 2.75] sits strictly inside a 1.03–2.97 grid. Two interior doses at 1.65 and 2.35, bandwidth .22. Catalog checks every named planner, including default TMLE exactly once. Compare that plan with the default object. Object and keyword budgets are 1 GiB. Expect acceptance on checkout and a named refusal in wheel dose translation. If either default fails, do not attribute that arm's result to the override. |
| 6–7 | New two-node regimen **means**, with absorbing first events and mutually exclusive causes. Every second treatment, time-varying value and outcome is missing after a first event. Both first and second risk sets must include both causes. Expect catalogs and public TMLE plans. On these and the dose row require twelve names, frame parity, negative cell and refusal mutations rejected, and contextual refusal agreement. Investigate each default mismatch before labeling it. |
| 8 | Three candidate exposures and a fixed in-sample logistic pair with the documented `cleverly.estimators.TMLE` import. Expect six model fits. Bind `keep_fits=True` on the execution signature. The planner signature should reject it. No call to the fitting function. |
| 9 | Two stretches per unit. All visits precede possible events. Both always-treated and never-treated histories have actual events by 4.5. Assess risk at 4.5 and 7.5. Bind the fit signature and call the planner only where callable. Expect an upper bound on checkout. Wheel should have no planner, and the missing method is never invoked. |
| 10 | On newly named covariates and a missing response, inspect the two relevant catalog records and price only per-arm OAT and in-sample DR, the X51 and F21 alternatives. |
| 11 | A different continuous score lies by construction in [−.85, .95]. Price Riesz with declared bounds (−1,1) in native `RieszTargeting` and flat keyword forms. Require matching counts and exactness. |
| 12 | Alternate 32-PSU BRR fixture. Price DR only with `reduced_crossfit="pooled"`. Check the effective folds, refusal or count. This tests a proposed remedy without seeking a favorable split. |

For lines 10–12 require the study's catalog attribute absent and the identified effect's callable. Keep all earlier default failures in their original evidence. A positive preview here supports a remedy on a new fixture and cannot substitute for a missing same-input pair. Report any residual blocker, do not extend a plan count to a statement of fit validity or measured memory use.
