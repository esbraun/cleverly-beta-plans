# X315 feasibility of a balanced correction

[Plan](plan.md) §3, [yield comparison](yield-screen.md).
This is a diagnostic upper bound, separate from implementation of a
candidate. No variance procedure may optimize on outcomes or on this
oracle. No registered draws. Use one common set of independent design-I
keys for these calculations and the paired candidate comparisons.

## Question

For J=1 and J=3 EY0, could any of the following corrections deliver
the required fall? Allow **every** partition into contiguous unions
of the original ordered 20 levels, including singleton levels and
the full arm. Allow a separate inverse multiplier z_L on each original
level L, anywhere between t_L=1/T_L and its union's t_U=1/T_U.
Require the pre-cap identity Σ A_L z_L=M_U on each union, where
A_L=M_L T_L, and the post-cap carrier floor H≥√.92 H20 in plan §3.
Use the mathematical floor, without the extra numerical cushion.
Retain the original raw point fit, Q, design projection, single-arm
leverage formula and shape. Ignore all pooling eligibility checks,
support vetoes, other targets and outcome blindness in forming the
bound. This relaxation favors improvement even with an oracle choice
per realized draw. Baseline is always feasible.

These restrictions express contiguous coarsening, no extrapolation,
the balance identity and the arbitrary-residual diagonal bound. They
include the proposed method even if every other arm stays fixed.
They do **not** cover arbitrary inference rules, for example surrendering
balance, changing the point fit, changing the
partition below 20, abandoning shape, extrapolating or dropping the
carrier floor. In fact an outcome-dependent choice inside the same
boxes is already covered. Explain the scope of every conclusion.
No fixed-seed impossibility follows from a population projection.

## Lower bound per draw

At library 19982e5de59 check the fit and mapped curve against
_case_control_known_prevalence_law.py:258–277, tmle.py:690–708,
targets/base.py:87–124,726 and two_phase.py:1448–1467,2050–2076.
Reconcile on the integrated version before relying on any bound.
The law has known prevalence, constant weights within each outcome y,
single unclustered in-sample fit, zero prevalence SE and no fold or
estimation stratum. An alignment shift constant within outcome drops
out of the design-specific centering. Let Q_i be the targeted control
prediction and write

    x_i = Q_i + 1{A_i=0} (Y_i−Q_i) H_i
    a_y = p_y²/[n_y(n_y−1)]
    V(x) = Σ_y a_y Σ_{i in y} (x_i−mean_y x)².

Here p_1=.1 and p_0=.9. Verify both the bare variance and the
reported SE squared, including the leverage factor. Use only the actual
implementation's active cap and group structure. If any hypothesis
fails, stop and rederive.

Fix x* at baseline. Let Δ=x−x*, zero off carriers, and let ρ_y be
the share of carriers in outcome y. By Cauchy,
n_y(mean_y Δ)² ≤ ρ_y Σ_{i in y} Δ_i². Therefore

    V ≥ V* + Σ_carriers a_y [2(x*_i−mean_y x*) Δ_i + (1−ρ_y) Δ_i²].

The right side separates across fine levels. Within L, H_i is the
clipped z_L/s_i. On any union U add λ Σ A_L(z_L−t_L) for any real λ.
It is zero at balance. Minimize the augmented separable lower bound
over each level's box from §3, including the post-cap floor. Check
both endpoints, each clipping knot and every in-piece stationary
minimum of the quadratic. Sum the minima. Each λ gives a valid lower
bound. Maximize the concave dual to tighten, retaining only verified
lower values. Minimize the resulting union costs by shortest path over
**all** boundaries, adding V* once. Take the maximum with the sum of
within-outcome noncarrier residual sums of squares about their own
means times a_y, which is another lower bound by dropping carriers
before minimizing over centers. Adding verified anchors and taking
the maximum of valid lower bounds is allowed. A feasible minimum from
a numerical solver alone has the wrong direction.

At the same pin verify _arm_leverage.py:909–937 and
inference/influence.py:1688–1710,1776–1790. With zero allowance and
no cluster term the single arm multiplier is (1+B)/(1+B−2A), or
3 on concentration. Since A≥0 both are at least one. Start with
one to favor feasibility. For tightening set S=ΣwH², T=Σw²H²,
N=Σw³H⁴ and P=Σw²H⁴ on carriers, where T here is a weight sum.
Then A=N/(ST), B=P/S². Use N_lo=c⁴N20 and S_lo=c²S20 with c=√.92.
Upper-bound S,T,P separately by summing the per-level upper box
values in each union and taking longest paths. Then A_lo=N_lo/(S_hi T_hi),
B_hi=min(1,P_hi/S_lo²). Where valid the multiplier lower bound is
min(3,(1+B_hi)/(1+B_hi−2A_lo)). The ratio increases in A and decreases
in B. Check interval signs and use one on any ambiguity about tightening.

Use directed enclosures for all computations, including floating
implementation deviations, boxes, feasible clipping, balance tolerance,
and dual residual. If a permitted absolute balance error is ε_U,
subtract |λ|ε_U from that union cost. Widen endpoints to include
implementation tolerances. Prove enclosures against tiny rational
enumerations, multiple caps and ties, zero movement, known optima,
and the actual 20 and proposed readings. Never clip a contradictory
bound back to the observed result. Hold on failed validation. Predeclare
work limits and conservative fallbacks. Large numbers of levels
must not lead to skipped partitions or omitted draws.

## Reading and escalation

Let h_min be the square root of the product of certified nonnegative
variance and multiplier lower bounds. For a common baseline h0, upper
bounds for the two yield statistics are log(h0/h_min) and
h0−exp(d)h_min. If h_min is zero report an unbounded log gain. Also
evaluate the paired arithmetic difference directly, including identity.
Use one-sided simultaneous 99% upper limits on these population means
with paired whole-draw uncertainty, shared-target dependence and
predeclared tail checks. Use Bonferroni over two contrasts and two
case-control laws if inferring individual impossibility. Negligible
sample error is not numerical certification. Separate the deterministic
per-draw inequality from statistical generalization. Count any missing
required draw as inconclusive. Never impute zero movement to missing keys.

An upper bound below the required d (or below zero for the arithmetic
contrast) provides evidence against the *population yield requirement*
within the stated class. A loose bound proves nothing. Show active
constraints and contrast the other scientific options, including the
documented nonmerging correction. Demonstrate why excluded approaches
are unsuitable or leave the question open. Report remaining log gap,
historical registered headroom, uncertainty and the unaltered red.
For a genuinely fixed sample, fixed spread and common bootstrap indices,
coordinatewise SE lower bounds propagate through the arithmetic means
and their percentile upper endpoints. Do not invoke this stronger claim
without a reviewed authorization and exact verified registered inputs.
No registered replay in this diagnostic.

No automatic exception. If the evidence establishes a meaningful
limitation, present it to Eric under scope criterion 1 before spending
on safety. If still inconclusive, stop for new scientific review.
