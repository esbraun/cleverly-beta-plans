Merge after fixes. M1 resolved. 0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

Fresh X186 statistical claims repeat, limited to M1 and the three pages in `git diff 9bbb86c60cc..e45003a996b -- docs`.

- The settings page includes defaults in the user's validation responsibility. Point-treatment TMLE names both outcome and treatment learners. Collaborative TMLE includes the separate mechanism fit without changing the limits on sensitivity results.
- All three relative links resolve to the "Choosing and checking learners" section in `docs/user-guide/methods-learners.md`. It directs users to validation tools and distinguishes method support from learner adequacy. This satisfies nuisance standard point 4. No learner implementation, tracking or certification changed.
- The point-treatment introduction now claims a plug-in estimate. The adjacent table separately describes consistency and the product-rate requirement for intervals with flexible learners. It gives no guarantee that the learners meet that requirement. The CV-TMLE link points to its "What this solves" section.
- The worktree docs-impact check passed with the X186 draft PR body. No study inputs or results changed.

## Findings

None.
