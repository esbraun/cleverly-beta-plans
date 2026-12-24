amend then implement

# X311 plan review, revision 1

Plans 5a1668b06aa7f123107ae53d51f55ccdb890dc89, library 90c893ccf2dc97e05037ccea4dfaa7cb7032d384.
Blockers 0, majors 0, minors 1, nits 0.

| Claim or check | Verdict |
| --- | --- |
| H licenses a narrow positive claim | Pass on scope. In tests/studies/targeting_curves.py lines 73, 509-546, 708-728 and 865-908, H supplies both scores and reads S alone. Coverage reconstructs the limits using its critical value. Rejection checks the stored limits. The evidence page lines 115-119 and 178-182 confirms the plan's rates, intervals and gates. See finding 1 for wording. |
| Role and configuration are representable | Pass. study.py lines 7732-7746 and 7862-7915 preserve primary-first insertion, validate each external score, reject repeats and forward alpha and draws. targeting_curves.py lines 1157-1166, 1231-1256 and 1396-1478 normalize the grid, pool the span and expose each local critical value. Pass the configuration tuple and role explicitly since supported point states alone cannot distinguish K, B or the second score. Role limits the empirical claim only. |
| An experimental share affects every band member | Pass. Lines 121-161, 911-923, 1521-1551 and 1585-1814 distinguish cut and top-row codes, configuration flags and actual withholding. Using the emitted subunit TOC rows avoids the incomplete toc_status cache and unrelated curve-wide reasons. The planned isolated failure on an otherwise eligible fit is essential alongside the mixed fixture. |
| Table and serialization | Pass. Lines 938-958, 1033-1086 and 1480-1496 propagate COLUMNS. _support.py lines 216-249 and inference/multiplier.py lines 556-628 support all four names, joined tuples, supported reason and null nonmembers. No evidence owner for the paired reporting cell belongs on this band. |
| Summary and plot | Pass. _summary/_targeting.py lines 66-79, 136-165 and 210-231 show the primary grid in both details. vocabulary.py lines 5285 and 5305 provide the note. plotting/_targeting.py lines 212-217, 256-269, 308-325 and 340-354 and plotting/_core.py lines 842-868 allow notes keyed to the selected score and actual brackets even if the primary is withheld. |
| No limit changes, theory and tests | Pass. Lines 1695-1750 retain the whole maximum and original endpoints. The planned fixed-draw reconstruction and baseline comparisons cover both scores and missing limits. The summary fixtures at lines 53-84 need the stated adaptations for the positive and isolated negative cases. No new estimand, identification, score, estimated index substitution, remainder or inference path. No linear-remainder issue. |
| Studies and statistical merits | Pass. The failed pointwise substitute demonstrates the distinction. One-sided null size gates and power cannot certify calibration under varying effects. No fresh study, learner selection, threshold adjustment or comparator claim. Roadmap lines 225, 364-375, 647 and 2049-2059 and architecture-invariants lines 10-49 support retaining the reporting owner and pending comparator. |
| Assessment and docs | Pass. Only TOC notes change. No new result type, option, sweep, matrix entry or assessment input. Both conditional-effects pages at the cited locations and the result and plot docstrings cover the change. git grep -n X311 -- docs tests returned no matches. |
| Nuisance standard and open questions | Pass. The label ships and inspects no learner. Study lines 660-678 use arm-specific spline linear or logistic regression and logistic treatment regression, with linear outcomes and known mechanism in K. These are study choices only. No learner gate, certification or new learner advice. No open question. |

## Findings

1. **Minor.** Plan section 1 proposes "measured 95% joint coverage" as a reason to pin and repeat across all surfaces. The evidence page docs/technical-reference/method-evidence/targeting-curves.md lines 116 and 178 records 0.9555 for the nominal 95% band. Describe the target unambiguously before pinning the reason. Suggested text follows.

   "The targeting-curves study checked joint coverage of the nominal 95% band over the nine fractions from 10% through 90% for the primary external score in a two-score fit."

All numerical evidence above comes from the cited source lines. No study or numerical experiment was run.

## Remediation

| Review finding | Decision | Change |
| --- | --- | --- |
| [1](plan-review.md), minor | Adopt | Section 1 now names 95% as the nominal level. Section 0 retains the measured 95.55%. |
