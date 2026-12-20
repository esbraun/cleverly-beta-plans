# A · Public planning, settings and refusals

Draft for lead review and release. Use [availability.py](../probes/A/availability.py) on the clean pushed plans revision `$REV`. Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The independent installation is PyPI `cleverly[all]==0.2.11`. Both can report 0.2.11. **All page references below belong to the pinned checkout.** The paired experiment can establish whether the installed wheel follows those instructions. It cannot establish what a versioned release site or the wheel's own documentation promised. Check which guide the getting-started path presents before elevating A-107 from a build difference to a documentation finding.

## Dispatch and stops

Use one unused expiring GCP worker, 8 vCPUs, 32 GiB, one hour including setup. Review the fleet, cost preview and [operator guide](../../../guide/study-vm.md) first. No local execution. These are fixed public planning and signature checks. No study, learner training, estimate, figure creation, simulated accuracy evaluation or new support-label decision. The lead owns release, dispatch, review and Git. Reserve at most 20 minutes of probe time across four sequential processes.

Add `a-availability` to [short.sh](short.sh) before freezing. Include `docs/user-guide` in this job's sparse library checkout alongside `src`. Use the **same dual-install branch and isolated process-group cleanup** as `a-narration`. Its installation recipe at plans `0868d5957ef4f8e1bd2f5b102cb09f38ad287471` uses `uv venv --python 3.13 env`, `uv pip install -p "$py" -e 'library[dev,docs]' catboost lightgbm pyarrow polars`, `uv venv --python 3.13 wheel`, then `uv pip install -p "$PWD/wheel/bin/python" 'cleverly[all]==0.2.11'` in the work directory. No torch, copied source on the wheel path or canonical tables. Include both pushed `runs/A-narration/*.jsonl` transcripts in the plans checkout. Only the identity lines are read. Keep the dispatcher's single-thread limits, Agg, private snapshots, 3 GiB available-memory cutoff, timeout and isolated child cleanup. Use this case body from the audit directory.

```bash
mkdir runs/A-availability
for mode in runtime map; do
    limit=120
    if [[ $mode == map ]]; then limit=480; fi
    for kind in source wheel; do
        py="$HOME/work/env/bin/python"
        if [[ $kind == wheel ]]; then py="$HOME/work/wheel/bin/python"; fi
        prefix="runs/A-availability/$mode-$kind"
        one "availability-$mode-$kind" "$prefix" "$limit" -I probes/A/availability.py "$mode" "$kind" "$2" "$root"
        test -z "$(git -C "$root" status --porcelain)"
        case "$(cat "$prefix.status")" in
            0|2) test -s "$prefix.jsonl" && tail -1 "$prefix.jsonl" | grep -q '^{"case": "end",' || exit 75 ;;
            *) exit 75 ;;
        esac
    done
done
for status in runs/A-availability/*.status; do test "$(cat "$status")" = 0; done
```

Invoke `bash briefs/short.sh a-availability "$REV"` once. Keep the session active with foreground checks every few minutes. Preserve `runs/wave-a-availability.txt` and `runs/A-availability/{runtime,map}-{source,wheel}.{jsonl,status,stderr,time}`. Check arrival, SHA-256 and contents of the environment and each private packet. Have the lead push each completed checkpoint to the audit branch. Stop on low memory, timeout, process leak, interrupted upload, changed checkout, failed origin or identity checks, mutation, model-entry guard, or absent end record. Preserve partials and nonzero exits. The synthetic `__main__.fit` must trip the profile guard before the sentinel body. Actual intercepted calls stop before their body, including any benign preprocessing that uses a guarded entry point. The guard is a check for named Python entry points in the calling thread, with no claim about arbitrary native calls. No public fit or estimate is invoked. A complete exit 2 flags outer case errors for review and allows the other independent packets to finish. Nested refusals, mismatches and untyped errors remain data even on exit 0. No retry to alter an outcome. Reconcile backups after interruption before releasing any unstarted work. Verify VM and disk deletion.

## Identity and controls

Expect each pair to agree on revision, checkout pin, four guide hashes, fresh input hash, changed input hash and ordered end-record input manifest. Verify source vs site-packages, three installed module hashes against each installation's own A-narration identity and all dependency versions. Resolve dependency differences before attribution. Each case starts on a fresh copy of its mode's 960 rows. Runtime uses seed 72115173 and map uses 72115197. No archived example, fitted object or study sample enters planning. Flipping the first treatment must change the digest. Every unchanged flag must be true. The digest covers index, order and CSV values, with limited sensitivity to type-only changes. Compare each label within its pair. A broken control makes that comparison inconclusive.

### Runtime pair · A-107

Expect 28 cases per installation, 30 JSON lines including identity and end. For each setting, compare a constructed method with `Runtime` against its named method plus flat options, using the same seed. The object records normalized runtime fields. Check failure stage, class, typed refusal, condition, alternative, roadmap and message. For successes compare plan type, counts, roles, searches and exactness. Inspect peak and thread fields where present. The trial uses `TrialATE(population="trial")`.

| Comparison | Discriminator |
| --- | --- |
| Defaults on point TMLE, point and two-time Riesz, trial ATMLE and dose-response TMLE | Expect plans on both installs. A failed baseline blocks attributing a refusal to a changed setting. |
| Point TMLE at 1 GiB and −7 bytes | Positive budget should plan on both. Negative budget should fail before work, by name. |
| Each Riesz axis and trial at 1 GiB | Expect the pin to accept the budget and the wheel to refuse during method construction or normalization. Separate a named unsupported option from a legitimate memory estimate above 1 GiB. |
| Dose curve at 1 GiB | Expect the ordinary TMLE object to construct. Test the wheel's dose-specific translation refusal at planning against the pin and the ordinary point control. |
| Trial jobs 4, threads 1, then both | Isolate the jobs field. Expect threads alone to work on both and jobs alone or combined to plan on the pin and refuse on the wheel. |

Read `docs/user-guide/settings.md:157–159`, `run-time-and-memory.md:241–259`, `trial-with-external-data.md:201–202`, and [A-107](../A-narration-results.md). A paired divergence matching the predicted stage confirms the behavioral seam for that field. Agreement on valid plans weakens that hypothesis. Shared refusal requires checking the documented scope and the exact reason. A translation decision says nothing about actual memory use, enforcement during fitting, process count, numerical results or inference.

### Map pair · capabilities.md

Expect 68 study declarations including four deliberate negative configurations, plus nine separate inventory, binding and direct-route cases per installation. Expect 79 JSON lines with identity and end. The end index lists available and conditional names, mismatches and settings outcomes. Integer outcomes are total planned model fits. `inspect` points to a separate inventory or binding record. Use the detailed rows for decisions. A failed outer declaration leaves that row open. Evaluate the following in both installations.

- Require the twelve public method constructors to return their registered names. Check unique names, flags, `only`, refusal presence, five reason codes and exact `to_frame()` agreement. On each ordinary row expect the dropped row and all five altered cells to fail comparison. For a refused method with an error record, changing each refusal field must also fail. Require an unknown name to be rejected.
- Every identified question tries every registered name with public `effect.planned_fits`. For unavailable methods expect `CapabilityError`, the same reason, alternative and roadmap, and the declared condition prefixed with the method and estimand (`study.py:5531–5559,9220–9260`). Check the exception text against the record. For availability with no `only`, expect a plan. For an `only` row the automatic check only requires a typed default refusal. Manually require its condition to match the stated blocker and its explicit remedy to work. Adjudicate sample, representation and other option constraints separately. A matching flag alone cannot validate the documented list of methods.
- Compare named and object choices in the targeted settings. Check omitted method against named TMLE on ordinary and wide ATE or regimen questions and ATMLE on trial. The ordinary ATE explicit and flat four-fold logistic-learner choices should agree and differ from defaults. Zero fits is valid for complete natural course. Respect upper bounds and unpreviewed work.
- Review every warning and unexpected success or failure. Separate a documented gate from misleading guidance, an untyped exception, and a problem with the probe's declaration. Check the linked method, scope, known-limit and earlier finding records before registering anything. Cross-reference EFA-065–067 and A-104–107. Do not count multiple views of one cause as distinct findings.

| Guide lines | Questions and contrasts |
| --- | --- |
| 33–39 | Extend the nine arm questions to public plans, three levels, static, rule and stochastic plans, trend projections, learned and optimal values and contrasts. Check the EP loss inside a learned rule separately from named EP. Missing-outcome continuous MSM should refuse under X10, paired with complete dose MSM. |
| 45–50, 147–185 | Single, supported, tuned and vector shifts, policy contrast, binary and categorical odds, dose curve. Compare categorical factors against an invalid scalar and continuous against discrete dose. Check point and wide Riesz scope, both representers, direct weights without splitting, weighted analytic longitudinal settings and X53 missing-outcome shift. Default cross-fitted TMLE should refuse the latter while both Riesz choices can plan. |
| 56–66, 213–224 | Fixed conditional curve, OAT per arm, basis-free EP, explicit sieve and no-split challenge. Interventional mediation with and without an intermediate confounder, natural and incremental mediation. Three-level incremental mediation should refuse under X5. |
| 72–80, 134–143 | Public ranking plan. Known probabilities, two-phase and case-control designs, outcome missingness, controlled direct effect, cluster and BRR survey. Compare declared bounds and disabled cross-fitting on the real outcome. Exercise derivative selection with clusters and linearized replicate variance. |
| 92–101 | Wide and panel regimens, dynamic rule, dropout, trend, continuous node, g-formula with and without the normal covariate declaration, repeat measurements and odds changes. Check TMLE, SDR, g-computation, IPW, parametric g-formula and Riesz on applicable fixed plans, IPSI on odds, TMLE and SDR on repeated outcomes. |
| 113–126 | Grid, exact times, changing treatment, competing causes, elimination and separable plans. Check hazard with one-step targeting, collaborative and DR choices on grid, only TMLE at exact times and only ATMLE on the trial and pooled targets. Price irregular visits with the direct public planner. |
| 39, 58–59, 72, 95–96, 120, 141–143, 191–231 | Bind direct learned regimen, structural blip, projection, scores and ranking calls. Omitted score and planner-only misuse of `keep_fits` should fail binding. Inspect public checkpoint signature, extension names, five codes, fourteen callable chart exports and static assessment declarations. |

A signature bind checks accepted arguments only. The direct longitudinal classes without public planners receive no private calls. The static assessment registry cannot validate live result-dependent `capabilities`, downstream gates or actual intervals. Leave these to measured downstream evidence. The horizon studies at line 102, support labels, Riesz study claims, basis-size guard, solver behavior and numerical equivalences at lines 147–185 remain outside this probe.
