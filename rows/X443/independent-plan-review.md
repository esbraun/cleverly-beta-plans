# X443: independent review of plan rev 1

Reviewed 2027-01-02 at plans commit 531c0e8871, against cleverly-tmle 4a0ad38f (X438 joined with main).

**Verdict: clear to build. 0 blockers, 0 majors, 3 minors.** All three make the change smaller.
No second reading of the plan is needed if they are adopted.

## The rule
Derived before reading the plan. With `D = s(a - b)` and `s > 0`, the curve is `s` times the
curve of the unit difference. The acceleration is a cubic sum over the 3/2 power of a square sum, and
the degrees of freedom are a squared square sum over a fourth-order spread. Both are free of `s`. The
variance and the allowance scale with `s²`, so the limits scale with `s`. The repair is exact in real
arithmetic. The failure is underflow: fourth powers go first (degrees of freedom 157.13 at 1e-80,
infinite at 1e-90), then cubes and the 3/2 power (acceleration not a number at 1e-150).

## The two questions asked

**Is it the same number at ordinary spacings?** To the last digit or two, yes, but not bit for bit.
At spacings 1/3, 0.1, 1/365, 1e-6 and 0.7, division by the spacing moved the degrees of freedom
or the acceleration by one or two units in the last place. At 0.5 and from 1 upward nothing moved. See minor 1.

**Is a hand-built mapping the only way to the closed cases?** For the two majors, yes, in the
routes tried. On the two-visit panel with every pair stored as a bare refusal
(`evidence/review/routes.py`), the public calls kept it withheld: subtraction, subtraction of
complements, `scale="level"`, a transform, the identity and the negative of a stored difference, and
the same calls on RMST and RMTL. `result.contrast` reads only names already stored, so an identity
copy must be put into a mapping by hand. The two minors in the scope (a tiny offset, a tangent function)
need no mapping. An ordinary `contrast` call reaches them. Documenting them is accepted: local values and
slopes cannot tell those functions from subtraction.

## Findings

1. **Minor. Divide by a power of two.** Use `np.ldexp(curve, -math.frexp(self._unit)[1])` in place of
   `curve / self._unit`. It is exact, so at spacings 1/3, 0.1, 0.5, 1/365, 1e-6 and 0.7 both quantities were bit-identical to
   the present code, and it repairs 1e-80, 1e-90 and 1e-150 as well. No stored number then moves
   at an ordinary spacing, and the plan's "separately from rounding" check becomes plain equality.
2. **Minor. One guard is enough.** `variance >= tiny` alone gave the same result as both guards at 1e-150,
   7e-153, 1e-153, 1e-154 and 1e-160 (`evidence/review/guards.py`). In risk units the variance here is
   5.1e-4, so the variance leaves the normal range before the squared spacing does. Drop
   `_unit**2 >= tiny`, or name a case where only it acts. The guard itself is needed: without it, 1e-160
   shows an interval with zero allowance, as the plan says. The mutation test then removes one guard.
3. **Minor. Shorten the documentation.** Drop the sentence on risk units and the floating-point range.
   No reader has a spacing of 1e-90, and it explains arithmetic, not a choice. Keep the advice to
   subtract the original risks of one fit, and the warning about near subtraction and tangent functions.

## Checked and accepted

- With the change, 1e-150 and 7e-153 give the unit interval [-0.200464, -0.102905] and the allowance
  5.9642242e-5, stored and fresh, in both orders and at both weights. From 1e-153 down the pair stays withheld.
- A bare refusal edited onto the stored risk difference is overridden by a valid sibling at 1e-150 after the
  change. The present code does the same at spacings 1 and 0.5, so this is the known private
  edit of the scope and not a new effect.
- Only `_small_sample_df` and `_acceleration` read `_carrying_curve`. Bands, bootstrap and saved fields are not touched.
- Ordinary estimates on a tiny outcome scale have the same underflow. Leaving them out is right for this row:
  the repair belongs to pairs whose unit is known.
- No study: the numbers at ordinary spacings do not move, and with minor 1 not even in the last digit.
