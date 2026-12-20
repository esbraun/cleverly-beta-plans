# Independent review of scalar contrast wording, eligibility and band exports

Use the reviewed clean plans SHA `$REV` containing [contrast_review.py](../probes/C/contrast_review.py), pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, one unused private GCP worker under the [VM guide](../../../guide/study-vm.md), Python 3.13 locked dev dependencies, Agg, one job and one native thread. From the audit directory run `bash briefs/short.sh contrast-review "$REV"`. Coordinator adds the following arm and includes `$job == contrast-review` in the existing process-group cleanup test.

```bash
    contrast-review)
        test -d runs/C
        one contrast-review runs/C/contrast-review 480 -I probes/C/contrast_review.py "$2"
        test "$(cat runs/C/contrast-review.status)" = 0
        test -z "$(git -C "$root" status --porcelain)" ;;
```

This is a short independent reproduction, no simulation. Expect under five minutes for the five small fits. The timeout is 480 seconds, with the normal 3 GiB reserve. Preserve the environment and JSONL, status, stderr and time packets even on an exception. Expect 25 JSON lines including revision and end. Do not edit inputs or rerun to change the results. Leave execution and retrieval to the coordinator. Read the output against the following criteria.

* Seed 47610 gives two binary-treatment risk estimates on 1,200 rows with three folds. Keep the fit fixed except for the band's identity scale on a second fit, or a propensity cap of (.35, .65) on a third fit. The default and identity fits should have identical point results and labels. The point and band labels should agree on the default, differ on identity (the band lacks a registered cell under `_support.py:240–243`) and both become experimental under the cap. Compare the summary, labels, reasons, warnings and actual frame including metadata. Compare stored band bounds with their matching row and a deliberately permuted row. If the triple of support patterns fails, do not infer mixed-status loss from agreement on the default. Distinguish a missing export label from an incorrect stored label.
* On default and capped point fits compare the supplied contrast with its value and derivative computed directly from the arm risks and curves. Read actual labels, evidence, limits and rendered descriptions. Compare the subtraction, native ratio and explicit ratio scale with the guide's default-gradient log construction and the same log construction with analytic gradient. Use the same gradient and null 1 for numerical interchangeability of the two scale constructions, and check a distinct null 1.5. A domain refusal at the default null is expected on the log transform. For the plots distinguish an incorrect automatic label from an incorrect number.
* The two additional smooth functions are the reciprocal difference of risks and the excess fraction relative to the intervention risk. They differ from the original difference and ratio. Their derivative identities require a nonzero risk difference and positive risks, verifiable in the raw point records. Check whether the label distinguishes validation of the function's interval from that of its inputs. Compare any positive claim with the actual support row, the registered targets and any stated extension by the delta method. A fitted value and curve matching the formula provide no evidence of coverage. Capped inputs should make all derived records experimental.
* Seed 19 gives 200 trial members and 2,000 external controls. Both CV and pooled estimation target the trial population. Identity preserves the target, doubling multiplies the point, curve, SE and endpoints by two, reversal negates the point and curve and reverses the negated interval. Compare the frame reason and forest note with the stated target, including the explicitly named reversal. Keep working-model and experimental caveats. No test of empirical coverage, simultaneous calibration or method validity is intended.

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
