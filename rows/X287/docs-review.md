# X287 documentation review

Reviewed library 8cbae45021a. One major, no blockers.

1. The known-treatment mechanism evidence page describes outcome learners at lines 26 and 189 without stating that users choose and validate them or linking the validation tools. Apply the nuisance standard, point 4. Link the inference reference directly to the same checks.

The two scorers read only the difference. Neither establishes marginal arm coverage. The API overview describes unchanged objects. The user inference page confines its mixed example to T01.binary. The reading-output guide already directs readers to each bootstrap reason. The results guide describes exporting intervals and can also explain the percentile columns.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | a8c1afd9e30 explains user selection and validation on all three reference pages and links to learner checks. The results guide names the two percentile export fields. |

## Fresh repeat review

No findings on 8cbae45021a..a8c1afd9e30. The links resolve, the learner guidance meets point 4 and the export fields match influence.py:3079–3082. A paragraph break at ca5e7f46bbe separates configuration from the study discussion. Docs impact passed without a waiver and prose has no new findings.

## Validation grid correction

CI on 9a8e882c81d found that the known-mechanism page now declares five limits while the grid counted four. At de3bc7aa1c19 the grid counts five and names the ATE restriction on both point studies. The full-refit page still declares six limits. An independent review confirmed both counts and requested learner validation guidance on the grid. The correction adds that link and a fresh repeat passed. Three focused documentation count checks passed. Docs impact and prose passed again. Library code and tests are identical to the GCP-tested revision.
