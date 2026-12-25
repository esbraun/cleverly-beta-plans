# X326 Part B: remediation of its reviews

Commits are on cleverly-tmle `claude/project-thread-slk783`, PR 1321.

## Implementation reviews

| review | findings | answer |
| --- | --- | --- |
| [first](implementation-review.md) | 1 major (product terms escape the covariate cap), 8 minors, 3 nits | `21e357e4`: a second cap, on the columns that a model builds; the rest fixed or stated |
| [second](implementation-review-2.md) | 1 major (custom transforms escape the count), 5 nits | `2c209267`, and stricter in `e3a9064a` |
| [third](implementation-review-3.md) | 1 major (subclasses and wrappers escape), 2 minors, 3 nits | `e3a9064a`: only a learner known to build no columns, or one whose columns are counted, reads a row |
| [fourth](implementation-review-4.md) | 1 major (a search over a `GLM`), 1 minor, 3 nits | `0bff0196`: a search counts only around a scikit-learn linear model; networks and boosters that can hold a linear model are refused. Not adopted: a test of the arm codes in the `ey[...]` mapping, because both arms read one row |

## Independent review ([report](independent-review-b.md), [check](../X341/evidence/x326-independent-review-check.md))

| finding | answer |
| --- | --- |
| S1, S2, S3 | fixed in `e3a9064a`, stricter than the tried patch |
| F1, S6 | the rows, the `benchmark=` docstring, the reference and the user guide say that the benchmark's sampling error is not covered |
| F2, F3 | tests of the committed table, each with a control |
| F4 to F7, S4 | as in the tried patch |
| S5 | moved to [X341](../X341/scope.md), with the tree learners |
