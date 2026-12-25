Needs another review. 0 blockers, 2 majors, 0 minors, 0 nits.

# X314 bounded mechanism review

Static review of library 2239d9229ed..75d54bf86e0 against plan revision 4,
solver scope and bound analysis. No tests or studies ran. The outside hold
remains in place. Both issues below predate the objective patch. They matter
under the solver scope requirement to resolve feasible-root defects before
study work. Neither demonstrates a change in a registered fit.

## Verified with no finding

- In fluctuation/mechanism.py lines 731–805 the free path keeps an existing
  finite objective and fills the two missing Newton exits with the guarded
  sum. Zero mass contributes zero. The clipped warm and hybrid returns use
  the weighted response log probability at the actual endpoint, including
  failure and the observation ceiling. The two-row witness gives the required
  change of log(.6/.7). Carries never enter that sum.
- Armwise columns retain their original stride and each indicator contributes
  once. Missing curvature suppresses the maximum. A measured infinite
  condition still counts. Validation in validation/score.py lines 716–725
  handles None and reads the original incoming score.
- In estimators/targeting.py lines 1841–1852, 3018–3026 and 3091–3119 the
  binary, composite and multi-arm paths select the appropriate shape. MAR
  includes misses with arm-specific weights. AdaptiveIPTW in estimators/iptw.py
  lines 1638–1662 reads probabilities, epsilon and failure, with its own
  score recomputation. Its update does not depend on the repaired likelihood
  or removed proposal curvature.
- The added tests in tests/unit/test_bounded_mechanism.py exercise both
  clipped returns, an unsolved endpoint, carry-only clipping, invalid sums,
  zero mass and armwise aggregation. No threshold or exemption changed.

## Major 1. Pinning at one iterate does not establish infeasibility

In fluctuation/mechanism.py lines 701–705 and 767–785 the documentation
claims that no epsilon moves the score when all rows pin. The only retry
uses a local hybrid solve. The same global claim occurs in
tests/unit/test_bounded_mechanism.py around lines 54 and 200.

Take two unit weights, A = (1, 0), g = (.995, .01), one column
H = (.001, .0005) and bounds [.2, .8]. The plain score at zero vanishes.
The bounded score is .00005 and is constant for every epsilon in
[-100, 100]. A local derivative is zero. Yet epsilon =
(logit(.4) - logit(.01)) / .0005 gives (.8, .4), an exact bounded root.
The interval of flatness can be enlarged by scaling H down. The analytical
counterexample refutes the documentation. The precise hybrid exit on this
fixture remains untested under the static brief.

Pin the witness and distinguish local pinning from infeasibility in source
and tests. For a failed scalar solve, bracket the monotone score through the
clipping breakpoints and verify the residual at the candidate. For joint
failures follow the independent convex check in bound-analysis.md. Keep
the existing failure when no verified root is found. No sibling hybrid
call appeared in the fluctuation package.

## Major 2. A near-zero design can report convergence above tolerance

In fluctuation/iterative.py lines 1457–1458 and fluctuation/mechanism.py
lines 744–752, use A = (0, 1), unit weights, g = (.3, .3), bounds [.2, .8],
one constant column 1e-9 and tol = 1e-12. The allclose shortcut returns
epsilon zero and success. The free branch fills the objective but preserves
success at score 2e-10, relative score .2. A finite tilt of
-logit(.3) / 1e-9 solves the equation. The added tiny-design test uses
balanced .5 predictions and cannot expose this case. Outer score restatement
can catch the residual but cannot make the inner success accurate.

Pin the unbalanced case. In the bounded wrapper check the actual score on
a numerically zero free exit before accepting success. For an above-tolerance
residual use a scaled solve and map epsilon back to the original design,
including carries. Preserve exact zero designs, zero mass and genuinely
solved early exits. This requires explicitly reconciling the plan's free
path preservation with its feasible-root requirement. Related allclose
shortcuts occur in iterative.py line 1336 and mechanism.py line 577.
Keep remediation local unless separately reviewed.

## Remediation plan

| Finding | Decision | Where |
| --- | --- | --- |
| M1 | Adopt | Plan §§3–5 and [bounded recovery](root-remedy.md). Check scalar breakpoints and use the integrated clipped score for coupled columns. Fail honestly if no candidate clears the original residual. Pin the plateau witness and its mixed-column counterpart. |
| M2 | Adopt | Same sections. Verify actual residuals for numerical-zero shortcuts on the bounded entry. Recover with column scaling and original-unit acceptance. Test the unbalanced tiny column and carries. |

## Implementation

| Finding | Recovery and tests |
| --- | --- |
| M1 | Library d9090d9a7cf and 81c9acb2f0a implement the bounded search. e6648639179 checks candidate predictions on the original scale. a2c909c2e59 forces the flat hybrid outcome including the scaled joint fixture. |
| M2 | e6648639179 verifies the numerical-zero shortcut against the actual score. a2c909c2e59 and 7cadcf25f67 cover tiny inputs, scaling, failure and consumer paths. |

Static checks only. Independent plan hold remains.
