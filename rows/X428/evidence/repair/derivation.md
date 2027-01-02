For each fold f, let u be its weights divided by their full sum. On an empty
prefix, replace the reference prediction F by T where the policy assigns
arm a (H), and natural prediction D by T on recipients (K). The difference
of the resulting means therefore changes by
sum_cut u [ K(T-D) - H(T-F) ]. This is affine in a common T, so the maximum
absolute equal-fold average is attained at 0 or 1. Take the absolute value
after averaging, including zero contributions from unaffected folds.

At fixed original component curves the gradient of O-B is always (-1,1).
For each sampled unit sum (natural curve - reference curve)/n_f across
its rows and folds, divide by fold count and take the Euclidean norm s.
Repeated copies of a unit are dependent. Do not normalize by unit size or
reapply weights to normalized curves. The fractional gradient changes at
moved means, but neither rule refits curves. A move of magnitude d can
align with z s. Solving z²s² + E = (d + z s)² gives E = d² + 2 d z s.
This is a sensitivity allowance. Keep slope, credit, node subtraction
and reference intact. With a responder only the original slope applies.
Pool net allowances across independent strata with squared weights and
apply before repeat aggregation. Singleton normal fits keep X424.
