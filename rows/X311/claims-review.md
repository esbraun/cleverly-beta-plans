# X311 statistical claims review

Revise before merge. Independent review of 90c893ccf2d..6acd205499f against plans 736d803737a9 rev 2. Zero blockers, two majors and one minor.

1. Major. Both conditional-effects pages describe learners. The user guide at 186–188 and technical reference at 719–721 link to checks but omit explicit responsibility. Readers must choose and validate nuisance learners. A support label does not certify them.
2. Major. The summary and plot consumers promised in the user guide at 406–408 have yet to land at this pin. Check the primary and selected score respectively.
3. Minor. Technical reference 490–493 and 594–595 and the band reason at targeting_curves.py 1744–1746 need the exact sample rule. At n = 2,001 a 10% cut through singleton rank 201 beside tied ranks 199–200 triggers the flag at 1549–1553. Sample proximity alone cannot establish a population limit.

The reviewer checked tests/studies/targeting_curves.py 73, 170–177, 509–546, 708–722, 886–908 and tests/canonical/targeting_curves/properties.csv 45–49. H uses a pooled fit and assesses its primary score. Joint coverage was 95.55% (99% interval 94.82% to 96.21%). Reading the pointwise intervals jointly gave 76.17%. N and U measure size and P measures power. The configuration, ordered grid, alpha, draws, membership, withholding and nulls at targeting_curves.py 911–924, 1688–1759, 1777–1854 match the planned scope.

## Remediation and independent repeat review

| Finding | Resolution |
| --- | --- |
| 1 | Adopted in 858f3b76eac. Both guides specify user responsibility, link checks and disclaim certification. |
| 2 | Adopted in 3937640577f. Both summary modes and selected plot notes now display the label and reason only for a band shown. |
| 3 | Adopted in 858f3b76eac and 1c4cc31c59d. D3 and the band reason reflect the sample flag, including the n = 2,001 adjacent singleton witness. |

Pass. A fresh reviewer checked these three fixes at 6acd205499f..6205f72bc7d against ea88d91ed6a9. No blockers, majors or minors. The withheld-primary case can still show the comparison band. Gain and difference views omit the statement.
