# X325 documentation review

Checked library b8da26d12e79 through 18f8199e37ca against the draft PR body.
The automated impact check passed without waivers. Reading the pages identified
the following issues for remediation and independent repeat review.

| ID | Severity | Finding |
| --- | --- | --- |
| D1 | Major | cv-tmle.md:75–78,480 and inference.md:879–882 still exempt known-score mass or imply that dropping an arm is always an option. |
| D2 | Major | cv-tmle.md, scope-and-refusals.md and user-guide/sensitivity.md describe learners without making the user's choice and validation responsibility explicit alongside a link to validation tools. |
| D3 | Major | scope-and-refusals.md:200 needs the fold_median_stopping inference gap and qualification of default limits. |

The routed point-treatment TMLE page distinguishes the two masses. The
sensitivity guide and validation methods give the matched levels, signed
variance and affected stopping cases. The API index delegates to docstrings.
The point-treatment, sampling weights and survey nonresponse examples do
not enter the changed fold paths. The estimands, reading-output and
results-assessment guides do not assert the changed guard or limit rules.
The statistical review separately covers ratio bias.

## Remediation at 29f6e4301360

| ID | Decision | Change |
| --- | --- | --- |
| D1 | Adopted | abcecf83054b reconciles the known-score eligibility and leave-out guidance with the guard. |
| D2 | Adopted | 28de48ba9bd names user choice and validation responsibility and links the tools on all three pages. |
| D3 | Adopted | 28de48ba9bd qualifies the limits and adds the stopping refusal. |