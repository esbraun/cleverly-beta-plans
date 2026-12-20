# G · Excluded band-rank pilot

**Hold for independent implementation preflight and coordinator release.** The [rev 2 design](../G-band-plan.md) and [design review](../reviews/G-band-design.md) govern this pilot. Freeze the runner and dispatch together on the reviewed plans revision `REV` (full SHA supplied by the coordinator). Record the runner, worker, approvals, start time, REV and unused evidence prefix before launch. The read-only library pin is `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No production, confirmation, registered study, alternate route, seed search, retry after a failed check, or local run.

## Dispatcher integration for coordinator review

In `briefs/short.sh`, include `|| $job == g-band-pilot` alongside `g-band-fixed` in **both** the `tests/studies` sparse path condition and the isolated group cleanup condition in `one`. Keep the pinned Python 3.13 locked dev environment. Retain the existing environment upload, single-thread exports, GNU time, process-group supervision, 3 GiB stop and write-once packet uploads. Add this case to the dispatch before freezing REV.

~~~bash
    g-band-pilot)
        test -f "$root/tests/parallel.py"
        test -f "$root/tests/studies/refuter_calibration_band.py"
        export PYTHONPATH="$root:$root/src" VECLIB_MAXIMUM_THREADS=1
        mkdir runs/G-band-pilot
        echo "pilot-setup-seconds $SECONDS"
        for gb_cell in PJ1 LJ1 summary; do
            mkdir "runs/G-band-pilot/$gb_cell"
            for gb_i in 0 1 2; do
                if [[ $gb_cell == summary && $gb_i != 0 ]]; then continue; fi
                gb_cap=$((2600 - SECONDS))
                (( gb_cap > 40 )) || exit 75
                gb_limit=$((gb_cap - 25))
                gb_base="runs/G-band-pilot/$gb_cell/$gb_i"
                one "gb-${gb_cell,,}-$gb_i" "$gb_base" "$gb_cap" \
                    probes/G/band_pilot_watch.py "$gb_cell" "$gb_i" "$2" "$root" "$gb_limit"
                test "$(cat "$gb_base.status")" = 0
            done
        done
        echo "pilot-total-seconds $SECONDS"
        test "$SECONDS" -lt 2700 ;;
~~~

## Single release

The coordinator assigns a separate run-only runner and an evidence branch in the release record. Use one fresh private eight-vCPU, 32 GiB Linux GCP worker under the budget launcher with a one-hour lease including setup and teardown. Check available fleet capacity and budget first. Run only the following in the clean detached plans checkout at `external-review/external-follow-up-audit` using the approved full SHA. Keep the foreground supervisor and sleep-and-check polling active every few minutes until all transfers, worker and disk cleanup finish. Never end the turn while the job is active.

~~~bash
timeout -k 10 2690 bash briefs/short.sh g-band-pilot "$REV"
~~~

The pilot's 45-minute wall limit includes checkout, sync, controls, six sequential fresh Python processes and summary. Start the clock at dispatcher entry. The internal caps reserve at least 100 seconds at the end and 25 seconds per active packet for termination and reporting. The outer timeout covers setup or transfer stalls. If interrupted check for any surviving isolated process group, stop it and retain the logs before teardown. The lease includes time for receipt checks and cleanup. No parallel fits. Keep all thread exports at one. Use non-isolated Python so the pinned fixture imports from the library checkout. Only its band and policy declarations and learner class are reused.

[Supervisor](../probes/G/band_pilot_watch.py) checks thread limits, requires at least 26 GiB available before each child, samples Linux process-tree RSS and available memory at half-second intervals and stops at the smaller of 24 GiB RSS and initial availability minus 2 GiB, or at 3 GiB available. It allows ten seconds for child termination, then kills. `one` checks free memory every quarter second and collects the isolated group on exit. Stop after any unsuccessful packet. Preserve even empty output and the corresponding status, timing and stderr. No statistical interpretation by the runner.

## Frozen inventory and checks

[Driver](../probes/G/band_pilot.py) accepts only phase zero. Each law has n = 2,000 and indices 0, 1, 2. Base seeds are 812000000 + 100i for PJ1 and 813000000 + 100i for LJ1. Fit and refute at base + 1 and + 2. Plant masks use +10 through +29 in preflight order. Every index has a clean and a stale call of 20 refits each on the same original. Index 0 also has 19 refits on each law and two additional PJ1 controls of 20 refits each, independent draw and renamed policy. Only the rename gets another original. Expect seven originals, 16 calls, 318 actual refits and 636 verified assignments including replay.

[Draw checks](../probes/G/band_pilot_draws.py) reconstruct the clean precursor twice, compare the actual refit input and fitted values, check paired folds and mask changes, reject synthetic mapping errors and swapped replay order, and restore all patches. [Reading checks](../probes/G/band_pilot_checks.py) run before every sample and in the summary. They include degeneracy, decision and count boundaries, missing eligibility, a support-label change, the one-endpoint trigger and the wrong-sign veto. The driver checks fitted axes, classifier route, warnings, public verdicts, registry evidence, independent arithmetic and a flipped eligible decision. An incomplete or inconsistent record blocks release.

## Evidence and handoff

Expect eight write-once uploads including `environment` (`runs/wave-g-band-pilot.txt`), `gb-pj1-0` through `gb-pj1-2`, `gb-lj1-0` through `gb-lj1-2` and `gb-summary-0`. Archive each packet's `runs/G-band-pilot/<PJ1|LJ1|summary>/<index>.{jsonl,status,time,stderr}`. The guard atomically replaces only its newly reserved empty stdout file. Each JSON record includes resource measurements, child status and, on a completed child, the result including times and warnings. Save setup and total seconds from the dispatcher log. Verify hashes, members, pins, revision, exact trial identities, seeds, statuses and completion before accepting any packet. Push verified checkpoints and partial evidence to the assigned branch after each packet. Do not modify library files or thresholds.

For an infrastructure interruption, inventory local and remote receipts first. Preserve partial attempts separately. Stop and report the last verified index, missing work, guard status and elapsed time to the coordinator. This initial dispatch refuses an existing run directory. A recovery dispatch requires independent review of the missing-only selection, restoration of verified packets at their original paths and remaining clock budget. No complete index may run again. Never overwrite evidence or replace failed attempts. Keep the same revision, pin and seeds. Verify all six records together before the summary.

An exit of zero records execution success only. The coordinator checks complete instrumentation and controls, the L2 decisions on all 12 paired calls, descriptive L0 on all four scope controls, all warning and support records, limits and the signed gate. Require at least two of three rejected plants in the prescribed direction for **each** law (PJ1 positive, LJ1 negative) with no wrong-sign rejection. Retain clean rejections without using them to clear or fail a law. A weak gate leaves `eligible_for_review=false`. A successful gate permits a separate production review only. Keep every pilot sample excluded. Report setup time, original fit, clean and plant time by law, embedded reconstruction time, scope costs and peak RSS. Use the design's 2× allowance on measured work and setup for any later feasibility proposal. No size or power claim from this pilot.
