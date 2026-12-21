Needs another review

1 blocker, 1 major, 0 minor, 0 nits.

## Verified, no finding

- Reviewed all 29 changed non-notebook pages at e42b72ba6b8..b9a9088cd1e against rev 2. The docs impact command with the draft PR body exited 0. All 12 routed targets were edited, with no waiver or map change. The two findings below concern the inference guide. Notebooks and callbacks are a separate review.
- The technical counterexamples give the correct signs and conditional no-shock probability. The canonical Beta generator and measured 0.9494 coverage agree with the quickstart. The asymmetric interval evidence includes the lognormal mean. No coverage repair is claimed. Known assignment can eliminate the ATE product remainder without solving tail sampling.
- The 69 registered matches cite the 33 studies in the draft body. The T07, T52, T53, T55 and T59 changes distinguish historical measurements from present interval support. No numerical PR contradiction found. The quickstart fit reproduced T01.continuous and its experimental label, the assessment count and the 90% bootstrap example including note 3.
- The no-cost arm reversal and disabled-condition mutation tests passed. The support predicate and warning use outcome and estimator information without nuisance tracking. No new learner, certification gate or exemption. The guide points to checks for user choices.

## Findings

1. Blocker. docs/user-guide/inference.md:86–90. The edited sentence says a yes/no outcome and fitting every row yield supported bootstrap inference. An ordinary in-sample binary fit requesting an ATE and a risk ratio instead gets experimental bootstrap support. T01.binary licenses only P1 for this operation (src/cleverly/_support_rows.py:352–363 and tests/unit/test_support_review_fixes.py:253–283). Restrict the positive example to an unweighted ordinary in-sample binary ATE matching T01.binary with the other support conditions met. The linked bootstrap evidence page already limits the claim.
2. Major. docs/user-guide/inference.md:37–42. Immediately after the example of costs observed only as zeros and ones, the guide promises a note when the analyst supplies a fixed range. For costs known independently to lie in [0,1000], those observations still trigger automatic binary classification (src/cleverly/data/validate.py:520–529). Supplying q_bounds alone raises at src/cleverly/estimators/tmle.py:5840. Limit the bounds instruction to continuous outcomes and tell readers with misleading 0/1 observations to set outcome_family="gaussian" on PointTreatment first. Link to docs/user-guide/data-design.md:127–132, which already distinguishes the two declarations. The workflow and quickstart explicitly scope the range instruction to continuous outcomes.
