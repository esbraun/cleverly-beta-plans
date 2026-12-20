# A · Resume only unstarted availability checks

Use only the fresh job `a-availability-resume`. Use the [original brief](A-availability.md) for all hypotheses, controls and scope except the changes below. Do not invoke either previous job again.

## Preserved failure and diagnosis

The release was `08a3a838885d75a27ee31491f15b45b8c9bc92cc`. [Environment](../runs/wave-a-availability.txt) and [source transcript](../runs/A-availability/runtime-source.jsonl), [stderr](../runs/A-availability/runtime-source.stderr), [status](../runs/A-availability/runtime-source.status) and [time](../runs/A-availability/runtime-source.time) are preserved at `f8b0684f2dd0d82255b84d2eac480c829c39b94c`. The probe exited 1. The dispatcher stopped with 75 before starting any other part.

- Line 1 identifies the source and runtime input. Lines 2–7 show the two ordinary point plans at default and 1 GiB (20 fits, 360 candidates each), and two typed invalid-declaration errors for −7. Lines 8–11 give 730 fits, 180 candidates for point Riesz under both budgets and spellings. Lines 12–15 give upper bounds of 1,480 fits, 720 candidates for two-time Riesz under the same choices. All fourteen report unchanged input and no warnings. These are source controls for A-107. The wheel comparison is pending.
- Line 16 is a stop on `trial/default/object`. The stack shows that identification and method construction had succeeded. No plan was returned and the call remains interrupted. Keep that missing result in the comparison. **Never replay or replace any of the fifteen attempted source calls.**
- At library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, `study.py:8927,8941` calls `estimators/atmle_result.py:1069–1077`. It prices the dictionary with `estimators/atmle.py:4032–4052,4078–4095` and `estimators/_working_basis.py:369–388`. The original profile guard intercepted the entry to `WorkingBasis.fit` before the body ran. Lines 104–145 of that module ignore y, compute means, scales, knots, levels and pair indices on training covariates and return the transformer. The planner needs its width for a memory estimate. The original guard conflated this preprocessing with model training. **This stop is a harness issue.** There is no evidence of a trained nuisance learner, an unsupported setting or a defective library refusal in this traceback.

## Second preflight

The attempted recovery at `aa47543000858005f5fe14fbd7229931c2eda166` exited 1 inside identity emission, before any case. The [environment](../runs/wave-a-availability-recovery.txt), [empty transcript](../runs/A-availability-recovery/runtime-source.jsonl), [stderr](../runs/A-availability-recovery/runtime-source.stderr), [status](../runs/A-availability-recovery/runtime-source.status) and [time](../runs/A-availability-recovery/runtime-source.time) remain at `45bc356f168539b81f50d0573bd7160b65e0d197`. The previous recovery script compared the tuple from `PKG.parts[-2:]` directly to the JSON list from the saved identity. The comparison at line 147 always failed on that field. The new wrapper verifies those five blobs and compares identity records in JSON form, preserving ordered path elements and strict version, hash and thread comparisons. An assertion failure now names the mismatched field and both values. No exclusion, guard, seed or declared case changes.

## Release and mechanical dispatch

The [recovery entry point](../probes/A/availability_recovery.py) imports the [same declaration module](../probes/A/availability.py) by exact path. The original probe changes only to make its driver importable and to keep its sentinel effective under import. No seed, fixture, declaration, configuration, order or outcome criterion changes. The recovery validates the original environment and four packet blobs directly from the checkout. It rejects missing, extra or altered packet members and checks the exact stop and ordered labels. For source runtime it also requires the same Python and core versions, package location, three file hashes and both input hashes. The source runtime filter validates each excluded label in order before the case callback, then admits the explicit thirteen-label suffix only. The wheel labels belong to their own install. The two map processes use their independently declared seed.

Only the recovery entry point allows the reviewed covariate transformer in its original guard. The exception requires the exact `_working_basis.py` blob `1b2689070fe7fefa0c4a0528efbd477bf07bffef`, six adjacent stack frames through public planning, the built-in class and code object at defaults, a trial label, default CV basis, no y, and a two-column subset identical to the selection's covariates. The guard logs each admitted row count. Any other guarded model entry stops the process. It allows no arbitrary transformer and no `WorkingDictionary.fit`. A wheel with a different basis blob has no exception. The original synthetic sentinel must trip. The permission controls must admit the valid tuple and reject changes to label, chain, blob, response, custom basis, transformer identity and covariate check individually. This remains a current-thread Python guard with the limits in the original brief.

Before dispatch the lead must reconcile both previous private backups and confirm no other part started. Review costs, fleet and [operator guide](../../../guide/study-vm.md). One fresh expiring GCP worker only, 8 vCPUs and 32 GiB. Cap the allocation at one hour including setup and the four probes at 20 minutes combined. No local runs, fitted estimates, learner training or library edits. Retain the clean pushed plans revision `$REV`, library pin, both previous environment records and packets, and both A-narration identities. In [short.sh](short.sh) replace `$job == a-availability-recovery` with `$job == a-availability-resume` in the three existing tests for the guide sparse path, the paired install, and process-group cleanup. Keep all six thread limits and Agg. The earlier recovery arm is retired. Use this case arm.

```bash
    a-availability-resume)
        mkdir runs/A-availability-resume
        for mode in runtime map; do
            limit=120
            if [[ $mode == map ]]; then limit=480; fi
            for kind in source wheel; do
                py="$HOME/work/env/bin/python"
                if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
                prefix="runs/A-availability-resume/$mode-$kind"
                one "availability-resume-$mode-$kind" "$prefix" "$limit" -I probes/A/availability_recovery.py "$mode" "$kind" "$2" "$root"
                test -z "$(git -C "$root" status --porcelain)"
                case "$(cat "$prefix.status")" in
                    0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
                    *) exit 75 ;;
                esac
            done
        done
        for status in runs/A-availability-resume/*.status; do test "$(cat "$status")" = 0; done ;;
```

Invoke `bash briefs/short.sh a-availability-resume "$REV"` once. Never reuse an old directory, environment record, worker prefix or packet. Retain `runs/wave-a-availability-resume.txt` and `runs/A-availability-resume/{runtime,map}-{source,wheel}.{jsonl,status,stderr,time}`. Save and verify the environment and each private packet, arrival, SHA-256 and contents. The lead pushes each completed checkpoint. Keep foreground polling every few minutes until finished. Stop on the original memory floor of 3 GiB available, timeout, group leak, backup failure, guard trip, identity discrepancy, mutation or missing end record. Preserve all partials and statuses. As before, only completed exit 2 may continue to the next independent part with outer case errors flagged. Reconcile any interruption before considering further unstarted work, with no blanket relaunch. Verify worker and disk deletion.

## Expected readout

| New part | Cases | JSON lines | Reconcile |
| --- | ---: | ---: | --- |
| runtime-source | 13 | 15 | First `trial/default/keyword`, then trial budget, jobs, threads and combined controls in both spellings, then four dose rows. Last `dose/budget/keyword`. |
| runtime-wheel | 28 | 30 | All cases in the original order. The trial default object has no completed source plan for comparison. |
| map-source and map-wheel | 77 each | 79 each | Original 68 study declarations and nine inventory or direct cases. Compare the ordered input manifests. |

For runtime, compare the source recovery's `scheduled_manifest` with the wheel's `input_manifest`. The former is a schedule checksum only, including the failed label. The source recovery's actual `input_manifest` covers only thirteen rows. Require exactly the original fifteen source labels in `excluded`, none on other parts. Join fourteen original source results and thirteen new ones by label against the wheel, retaining the interrupted observation separately. Use the new trial default keyword as the settings baseline and report the missing object baseline. Never impute it from a different map fixture.

Inspect `basis_rows` on each admitted trial path, expecting five selections per returned default-CV source plan. The trial map label has multiple planner requests. A wheel planner without the width calculation can legitimately record none. All nontrial cases must have empty lists. Examine all outer failures, nested errors, warnings and the original control requirements independently of status. A-107 concerns the pinned checkout guide versus PyPI behavior. A build difference alone does not show what release-specific documentation promised. No additional library finding is established by the preserved failure.
