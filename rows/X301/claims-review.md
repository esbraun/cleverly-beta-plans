needs another review

1 blocker, 1 major, 1 minor, 0 nits.

# X301 independent statistical claims review

Plans 27aea67d7fd9f863212b6740cbb9fb358f1974e7, rev 1 and plan review including remediation.
Library e4fbbc29054e7804c4e8054e365b1de813516700...c57e908ab78f7ffc59cfae2cff208f45d0f1a98a.
Scope is the four changed docs and directly related claims against intended implementation.
Static review and derivations only. No study or implementation sign-off.

## Verified, no finding

- Technical reference lines 173–197. In src/cleverly/bases.py:1672–1759 zero selects Constant, mappings take the last eligible entry, and positive sizes truncate at the maximum. Tensor recursion, indicator levels, interior knots and cosine counts agree with lines 787–800, 927–946, 1009–1054 and 1282–1361. The cell column gives 1 + 2(k + 1)^2, hence 33 and 51 at 1,023 and 1,024 rows, or 33 throughout with maxima three. The old callable branch in riesz/dictionary.py:201–274,625–629 could exceed that cap. The raw history, eligible training counts, repeated deterministic calls, CV refusal, separately rebuilt default and bare categorical exception agree with rev 1. The default's density refers to the theoretical sequence subject to the stated rate conditions and width refusal.
- Lines 286–297 and natural-extension-verdicts.md:90. Read [CNS v5, Assumption 1, p.16](https://arxiv.org/pdf/1809.05224v5#page=16). Spanning the regression class is a condition on the family. Neither penalty choice nor finite evaluations establish it. Under the specified independent inputs, integrating cos(5πu) against modes zero through four gives zero by product-to-sum. The normalized fifth mode has squared norm one. Thus aligned errors can contribute linearly. This is a missing direction in the history span, with no claim of measured bias or coverage. Exact saturation removes this projection term. No new interval, estimated-index exception or comparator claim.
- Lines 405–411, inference.md:946–947 and capabilities.md:169–175. Scheduled provenance and fixed integer provenance are separate from fitted kind. No default row applies to either user declaration (_support_rows.py:5420–5485,9145–9189, tests/studies/riesz_study_tools.py:209–213,293 and riesz_regimen.py:332). Experimental status alone does not withhold inference. Point and regimen stamping (engine.py:714–732, longitudinal.py:1290–1325) preserve unsolved precedence and fixed-stage withholding, with diagnostic access only for spread and interval. Inner search failure by itself only warns, subject to finding 2.
- Nuisance standard, all four checks. No learner added, tracked or certified. No added learner/settings reads in the docs diff. The dictionary belongs to the direct estimator. The reference already directs users to select and check their learner with validation tools (lines 41–43,364–366,382).

## Findings

1. **Blocker** — docs/technical-reference/riesz-tmle.md:317–321. The revised consistency paragraph retains an incorrect attribution. [Balkus et al. v2, Remark 2, p.13](https://arxiv.org/pdf/2604.21721v2#page=13) gives a sufficient product of cumulative weight error and error against the regression of the estimated pseudo-outcome. At two stages, the first factor can have error of order n^(-1/5), the second factor zero error, and the second regression aligned error of order n^(-1/5), with zero first pseudo-regression error. Both matched factor products vanish while the second cumulative product can be of order n^(-2/5). Nor does a small product imply both errors vanish. Use the cumulative omega and tilde Q minus Q-star norms already defined above, state consistency conditions separately, and bound the inconsistent-regression remainder by the sum of cumulative weight errors for bounded regression errors under the remaining consistency assumptions. The projection product is a component check, not a substitute for the full remainder.
2. **Major** — src/cleverly/riesz/direct.py:621,675 and longitudinal.py:359, pinned in tests/unit/test_riesz_direct.py:1566. Related pre-existing claims conflict with revised inference.md:947. A fixed dictionary with a failed inner search solve and converged selected solve warns that the interval stands even when withholding applies. Say the search warning alone does not withhold inference. Update the text assertion while retaining the eligible case's actual access check.
3. **Minor** — docs/user-guide/capabilities.md:172. The unqualified point-estimate promise includes the ordinary constructor Sieve(basis), which defaults to size="cv" and is refused (riesz/dictionary.py:681). Limit the sentence to an accepted fit with a fixed size or declared schedule and mention CV refusal.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | a1eb85edbd6 corrects the sufficient cumulative rate and separates consistency from product conditions in riesz-tmle.md. |
| 2 | Adopted | 7ea877c5cd6 changes both warnings and checks interval access with and without fixed withholding. |
| 3 | Adopted | a1eb85edbd6 limits the user guide promise to accepted fits and names the CV refusal. |
