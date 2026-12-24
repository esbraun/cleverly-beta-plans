Needs another review. 0 blockers, 1 major, 1 minor, 0 nits.

# X314 numerical recovery review

Static review of library `1bb4914f9b2..7cadcf25f67` against
[root recovery](root-remedy.md) and [M1 and M2](mechanism-review.md).
Scope covers `src/cleverly/fluctuation/_bounded_root.py` and numerical tests
in `tests/unit/test_bounded_mechanism.py`. No runs. The existing hold stays.

## Verified, no finding

- The signed directional derivative is nonpositive. Reversing both slope
  and weighted slope preserves the crossing search for negative steps.
  The pinned pair can cross the free interval of row two to reach .4.
  The constant tiny column can move from .3 to .5.
- Connected blocks preserve global mass, omit zero weights and retain
  dependent columns. The inverse update uses the correct gradient change.
  Restart sweeps and rank-aware polishing have finite budgets.
- Original-unit verification at lines 281–290 rejects invalid mapped fits.
  Forced hybrid misses, a weak second column, duplicated and inactive
  columns, and the legacy failure assertions exercise distinct cases.
  No threshold or exemption was relaxed. No Python 3.11–3.13 incompatibility
  found. Cost assessment is analytic only.

## Major 1. A rounded search residual can veto an exact scalar root

`_bounded_root.py:62–102,176–184,250–255,276–289`. Take two rows with
A = (1, 0), g = (.3, .3), bounds (.2, .5), tol = 1e-12,
H = 2^-29 times (3, 5) in one column and w = 2^47 times (5, 3).
The tiny free shortcut needs recovery. At epsilon = 2^29 both probabilities
clip to .5. The original contributions are exactly opposite. The scaled
score is well inside 1e-12 too.

In binary64 the normalized weights are (.625, .37499999999999994) and
the scaled column is (.6, 1). Even at saturation the ordinary dot leaves
2^-55, or a comparable positive residual with fused multiplication.
Both terms decrease monotonically as the step grows. The search requires
at most 1e-12 divided by (20 times 2^18), about 1.91e-19. No step passes.
The tail is too small to trigger separation. After the last finite knot
the code can make about a thousand additional full score evaluations on
the same plateau and return a huge step before discarding the solution.

Treat the tighter mapped tolerance as a refinement target. When the scaled
score meets tol, verify the mapped original equation before rejecting the
candidate. Keep finite plateau candidates at the near edge and reserve
exponential expansion for actual missing remote knots. Apply the check to
joint candidates too. Add the witness above with an original-score check
and a finite near-edge epsilon assertion. Keep both final tolerances intact.

## Minor 1. The joint infeasibility control fails on a single column

`test_bounded_mechanism.py:519–529`. For A = (0, 1), the second column
(1, -1) has score proportional to -p1 - (1 - p2), strictly negative
throughout the box. An axis-only separation check suffices. Add a case
with rows (1, 1) and (1, 2) times 1e-9. Each equation separately admits
a root in the box, while together they force p1 = 0 and p2 = 1.
Pin the projected tail for the separating combination and the failed fit
so the control distinguishes joint separation from an iteration cap.

## Remediation

| Finding | Fix |
| --- | --- |
| Major 1 | 7775bbed5ef verifies mapped candidates against the original equations, bounds the plateau search and handles the extra gradient requirement. Test at 91ee787f166. |
| Minor 1 | 91ee787f166 uses the joint-only separating example and checks the direction. |

See [the recovery protocol](root-remedy.md). Static checks only. Runtime verification awaits outside clearance.
