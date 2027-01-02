# X445: carry the allowance for hidden outcomes into any contrast built by hand

Found on 2027-01-02 by the last independent reading of X441 (PR 1427) and by its reviewer.

**What happens.** When outcomes are missing and a small group shows no responder, the library adds an allowance for
the hidden outcomes to the variance of each fitted risk, difference, ratio and attributable measure. A contrast that a
user builds with `contrast()` gets its variance from the influence curves and has the allowance only when it is recognised as one
of the fitted differences. In 1,000 rows with nobody responding in a treated group of 3%:

| contrast built by hand | its interval | the matching fitted interval |
| --- | --- | --- |
| `ey1 - ey0` without `gradient=` | -0.039 to 0.024 | -0.053 to 0.039 |
| `2 * (ey1 - ey0)` | -0.075 to 0.046 | -0.107 to 0.078 |
| `ey1` alone | 0.031 to 0.071 | 0.029 to 0.090 |

In the worst fits of the reading the standard error was 0.0131 against 0.2566 (difference), and with clusters 0.0070 against 0.1262
(`ey_obs - ey0` against the fitted PAR).

**What PR 1427 already settles.** Slopes `(c, -c)` get the difference's allowance times `c²`, a single nonzero slope
`c` gets the level's allowance times `c²`, and `ey_obs - ey0` with clusters is recognised. Any other combination
gets a sentence that the allowance is left out.

**What is left for this row.** Every other contrast: the mean of two risks, slopes such as `(1, -0.99)`, contrasts of more than two levels,
and smooth functions through their gradient. They still print an interval that is too narrow, with a warning sentence.

**Severity.** S1. A narrow interval on main. After PR 1427 it is marked, not corrected.

**The work.** Find a rule for a general gradient `g`.

- Starting point: a conservative bound from the inputs' own allowances `a_j`, `(sum_j |g_j| sqrt(a_j))²`. Show whether it holds for
  the squared-reach form of the allowance, and with clusters, splits and weights.
- Compare it with the allowance recomputed for the combined curve, if the fit keeps what that needs (the groups, their
  followers and the reach of each level). It is narrower where the hidden outcomes of the levels are different people.
- The rule must give the fitted value back for the difference and for one level, or the fitted rule stays for these.
- Say what a split fit does, where the allowance can change which split is taken.
- Joint intervals and `covariance()`: the diagonal holds the allowance and the other entries do not. Decide whether
  a matrix that holds both is possible, or whether the docstring's sentence is enough.

**Out of scope.** The size of the allowance itself (X426, X428, X433, X441).
