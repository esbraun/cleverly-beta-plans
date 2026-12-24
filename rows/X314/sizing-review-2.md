implement

Plans ae2e1ae3d20644d19bc00d572af911fb3aebfd84, sizing.md rev 2. Library e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e. Counts are 0 blockers, 0 majors, 0 minors, 0 nits.

Fresh repeat under guide/process.md, limited to sizing-review.md, its remediation table and the sizing.md diff from 83a2ad41f977 to ae2e1ae3d206. All three findings are resolved. This clears implementation of the sizing calculation only. No data inspected, fits or studies run, replication count selected or declaration approved.

| Finding | Verification |
| --- | --- |
| Minor 1 | Resolved at sizing.md lines 61-63. The historical sensitivity retains V/4 + H. For equal v, the hierarchical prediction adds H to (v + H)/2, exceeding the historical variance by H/2. The text correctly limits the inference from the historical penalty and preserves both binding predictions. |
| Minor 2 | Resolved at lines 87-89. Away from the fixed boundary, the first panel contributes 1/2048 squared in grid width, i.e. 1/(2048^2), at height one. The remaining width contributes its mass times t. At D = a = 0, the rank-50 uniform order statistic among 10,000 has mean 50/10001, giving analytic miss 9951/10001. The grid still integrates 1 - U by the upper sum. Fixed counts stay fixed and quadrature loss alone cannot trigger fallback. |
| Minor 3 | Resolved at lines 25 and 91. Excluding superseded reports makes eligible draws a subset of nonlabels. Passing detection through 20,000 permits fewer than 200 nonlabels, so activation is impossible on a pass there. Beyond that search the nonlabel event supplies a conservative bound. The eventual activation claim now depends on positive eligible probability and leaves unknown eligibility unresolved. |
