# D independent arm-mean challenge

Pinned e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Run from the audit directory on the single-thread GCP dev worker via the lead's support-few-review dispatch.

```sh
python -u -B -I probes/D/few_review.py "$root"
```

Allow 600 seconds, expected under a minute. Keep the text output for the lead. No fitting locally. No coverage simulation. The law supplies one independent example per design and measures no sampling property.

- Use seed 725129 + J, fit seed 0, with J set to 0 for independent observations. Draw binary_outcome_dgp at n=1000 and the equal10_arms law at J=20 (200 rows) and J=10 (100 rows). The script writes both laws out. Use main-term logistic regressions, matching the estimated-mechanism arm-floor settings for the clustered law. Use two generated unstratified folds for targeting and evaluation with the pooled targeting comparison. Use in-sample, five-fold stacked and five-fold evaluated targeting on the clustered data, pooled in each case.
- Inspect each single-arm public point and 95% interval, its support label, stated evidence, limits and warnings, and compare with each arm of a public levels request and the joint engine fit used by the arm-floor study. Require maximum absolute difference at most 1e-12 for the location, variance, influence curve and interval, with identical status, df and scale, to count as a numerical match. A planted 0.01 shift must break that check. A match requires a source check of common targeting and inference before concluding the evidence transfers.
- The public ATE on each grid provides the contrast control. Changing targeting should change the independent row. J=10 challenges the in-sample and stacked arm floor of 15. Expect an experimental arm label there. A support-scope alarm requires an issued supported interval with no corresponding measured target in the relevant design. Separate missing evidence from an incorrect citation. No MCSE or coverage claim.

Use `bash briefs/short.sh support-few-review "$REV"` with the approved plans revision
on a fresh private eight-vCPU, 32 GiB worker from the budget launcher, one hour total.
Use locked dev packages, one native thread and the 3 GiB available guard. Require
unused evidence paths. Verify clean pin, status zero, stderr and process groups.
Inspect `runs/evidence/few-review.jsonl` as plain text. Require seven warning records
and examine any embedded traceback even at exit zero. Retain the wave log, time and
all output. Poll in the foreground every minute through completion. Coordinator verifies
hashes, commits and pushes checkpoints and confirms worker and disk removal. Preserve
incomplete attempts. Reconcile all deposits before resuming only unstarted work.
