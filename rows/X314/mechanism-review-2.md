Needs another review. 0 blockers, 1 major, 1 minor, 0 nits.

# X314 bounded mechanism integration repeat

Static review of library `1bb4914f9b2..7cadcf25f67` against the [prior
review and answers](mechanism-review.md) at plans `884f795f4688` and
[root remedy](root-remedy.md). The search internals have a separate review.
No tests, studies or evidence comparisons ran. The independent hold remains.

## Verified with no finding

- M1 is resolved at `fluctuation/mechanism.py:757–836`. Both clipped
  proposals face the full-sample weighted residual. An invalid hybrid leaves
  the warm endpoint intact. On a miss the mapped candidate must clear every
  original equation. The plateau pair reaches (.8, .4) at the stated
  coefficient. The forced hybrid tests at `tests/unit/test_bounded_mechanism.py:458–494`
  check entry into recovery and the probabilities in both mixed blocks.
  A separate weak-equation case preserves an accepted hybrid even when
  the optimizer reports failure.
- M2 is resolved at `fluctuation/mechanism.py:471–493,746–756,815–836`.
  The tiny-design shortcut reads the actual tilted score. The .3 example
  starts at 2e-10, maps back to -logit(.3)/1e-9 and gives .5 on both rows.
  The tests from line 431 check the separate carry, original scales,
  likelihood, clipped recovery and retained failures. No validation
  threshold, exemption or floor changed. Mocked proposals force branch
  coverage alongside the unmocked calls.
- The armwise stride and first failure survive at `fluctuation/mechanism.py:874–923`.
  At `estimators/targeting.py:1841–1852,3018–3026,3091–3119` binary and
  multi-arm treatment use their own geometry. Observation regressions include
  misses with arm weights, giving 3/4 and 2/5 in the new fixture.
  At `estimators/iptw.py:847–856,1638–1678` the production update supplies
  epsilon for replay on each bounded fold design. The own-fold entries
  take production values before refitting and recomputing the relative
  score. The helper test checks replay. Registered effects and retargeting
  comparisons remain for the planned evidence audit.

## Major 1. A small free Newton coefficient can hide a large score

The additional free-exit audit requested in [root remedy](root-remedy.md)
exposes a pre-existing case outside the two approved interventions.
At `fluctuation/iterative.py:1471–1508` use A = (0, 1), g = (.3, .3),
unit weights, a constant column H = 1e12, bounds [.2, .8] and tol = 1e-12.
The first Newton step is (.2/.21)/1e12. It improves the likelihood and
passes the coefficient step test at line 1507. Both probabilities are
expit(logit(.3) + .2/.21), about .5263. Neither clips. The objective
is present, so `fluctuation/mechanism.py:755–756` returns success with a
relative residual about .0263 and an absolute residual over 2e10.
The root is -logit(.3)/1e12. The same example works at H = 1e6 and
tol = 1e-6. An outer restatement may catch this. There is no evidence
here of an affected registered result.

Reconcile the preservation rule before sign-off. Pin the example and
check successful free step exits against the existing Newton gradient
per unit weight. Recover a miss locally in the bounded wrapper or report
failure if verification fails. Preserve gradient-qualified exits and
explicit failures. Leave shared Newton and unrelated callers alone.

## Minor 1. The fast-path test description still promises unconditional identity

At `tests/unit/test_bounded_mechanism.py:81–86` the stated identity for all
inert bounds conflicts with the .3 tiny-design example at line 431 and
the early objective fill. Restrict the description to a valid ordinary
free proposal with a current objective and the explicit failure control.

## Remediation

| Finding | Fix |
| --- | --- |
| Major 1 | fc3f5756ecd checks the Newton gradient per unit weight. Preserve the failure marker and endpoint on singular exits, withholding success if necessary. Regressions at fc4f6084136 and dca3edab1cd. |
| Minor 1 | fc4f6084136 restricts the free-path identity description to the cases actually covered. |

See [the recovery protocol](root-remedy.md). Static checks only. Runtime verification awaits outside clearance.
