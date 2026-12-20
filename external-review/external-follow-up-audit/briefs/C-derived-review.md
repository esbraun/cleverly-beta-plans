# Independent point contrast and simultaneous-band export check

Use an unused GCP worker, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, and the clean audit branch commit containing this brief, `probes/C/derived_review.py` and the coordinator's launcher arm. No local runs. This is a deterministic public-output check on one seeded sample. No coverage verdict, study run, pilot or Monte Carlo SE applies.

## Launcher and records

Add these sparse paths before checkout and include `derived-review` in isolated process-group cleanup in `briefs/short.sh`.

```bash
if [[ $job == derived-review ]]; then
    paths+=(tests/canonical/tmle3 tests/canonical/full_refit_bootstrap tests/canonical/band_t_reference)
fi
```

Use this case arm.

```bash
    derived-review)
        mkdir runs/C-derived-review
        one derived-review runs/C-derived-review/probe 180 -I probes/C/derived_review.py "$root"
        test "$(cat runs/C-derived-review/probe.status)" = 0 ;;
```

From `external-review/external-follow-up-audit` in that clean checkout execute

```bash
bash briefs/short.sh derived-review "$(git rev-parse HEAD)"
```

Use the launcher environment, locks, single-thread settings and memory guard unchanged. Budget under a minute for the probe, excluding setup. Retain the environment archive (`runs/wave-derived-review.txt`) and the one terminal checkpoint (`runs/C-derived-review/probe.{jsonl,status,stderr,time}`) via the launcher's standard upload. Keep the session active through completion and verify both uploads. The coordinator retrieves, commits and pushes the records. Do not overwrite existing records, alter inputs, launch a study or rerun to improve the result. Return any failure with status and stderr.

## Frozen controls and decision

Use `make_binary_outcome` with 1,000 rows, data seed 75182, fit seed 75183, in-sample logistic regressions, no weights or clusters, default 95% inference. The script reads the committed tmle3 and full_refit_bootstrap summaries and property cells plus the ordinary binary band_t_reference cells. Compare the actual targets with the publications and labels. No inference about validity follows from a single realization.

1. With bands off, check both arm means and their ordinary difference and risk ratio on the same fit. The first two numerical controls must equal subtraction and division. For the new question compare the chance of at least one event in two independent draws under treatment versus control. For risks a and b, the plug-in value must be (a−b)(2−a−b) with gradient (2−2a, −2+2b). Check point values within 1e−10 and compare the printed gradient SE with the public SE to relative tolerance 1e−6 as a diagnostic. Two pairs with difference 0.2 must give different answers, 0.28 and 0.16. Require supported arm inputs on T01.binary, functioning measured controls, finite interval, unchanged evidence, no applicable warning and a supported label on this distinct unmeasured target to confirm the proposed S1. Refusal or experimental labelling defeats this reproduction. Unexpected evidence, missing inputs or arithmetic problems require review before release.
2. In separate fits without post-fit contrasts, hold data, method and t reference fixed. Change only the band multiplier from Mammen to Rademacher. Check the public band's label changes from supported to experimental and both pointwise labels remain supported. Compare each exported simultaneous endpoint to the corresponding band value, inspect the whole schema, metadata, warnings and short summary. Classify loss of the separate status in the frame as a separate presentation issue only if both limits are included and the experimental status cannot be recovered there. Do not infer an explicit supported claim on the band or a coverage failure.

## Coordinator handoff

Use one fresh eight-vCPU, 32 GiB worker with a one-hour lease. Check
the budget, fleet and unused prefix and run from the reviewed release.
Retain the clean-library check. Keep a foreground sleep-and-check loop
every few minutes through the final transfer, verification and cleanup.
Push each verified partial and terminal checkpoint on the audit branch.
After interruption inventory private receipts and committed records before
considering any unstarted work. Preserve all attempts, including a failed
control. Do not change the probe, law or reading after launch. Confirm
worker and disk removal.
