# X316 G51 interval evidence and binding weights
Rev 3, 2026-12-24

## Decision before any G51 spending

**Answered 2026-12-27: yes, as measured only.** See [Eric's answers](g14-decision.md#erics-answers-2026-12-27).

This is the proposed G51 part of [the plan](plan.md), covering the two rows in
[the inventory](inventory.md). The question for Eric is whether a **measured finite-size
claim** may earn a new G51 level under the screen below. Recommend yes for a claim
explicitly limited to the study. That changes the requirement for a new label where
a fixed bound binds. Keep the root-n requirement for interval validity everywhere.
If the label itself must imply that validity, do not use this route.

Until that decision, a clean repeat review and resolution of the visit-five audit with
the G51 owner, **no G51 bookings, smoke, pilot, diagnostic or study runs**. Subsequent
runs still need their own design reviews. No change to estimates, guards, bounds,
statuses, old labels, difference labels or empirical gates under this plan.

| Scope on five-node L-S, ten folds, n = 1,000, 4,000 and 16,000 separately | Disposition |
| --- | --- |
| G51.declared, a0 and a1 at each of 1–4 | The calculation below clears the proposed screen. Retain both randomized configurations, correct hazard and omission of W2. All eight levels still need the full evidence in the plan. |
| G51.estimated, a0 and a1 at each of 1–4 | All eight unmeasured on a theory hold owned by X316. The available fitted neighborhood fails even at visit 1. No runs for these levels unless the proof below clears in fresh review first. |
| Each row at 5, a0, a1 and a1 − a0 | Same screen at all three sizes. Declared clears. Estimated is unresolved for all three targets, including the reversed difference by symmetry. Take these existing claims to the G51 owner now, within X316. |

The visit-five labels record gated measurements. The evidence and its historical
interval scales stand. The estimated screen failure does **not** show those observed
verdicts were false. Confirm that the labels promise only that measurement and put
the limitations below in both rows' `limits` and on the evidence page. Record the
owner's decision. If any existing label promises more, treat it as a possible support
bug before proceeding. Resolve scope with Eric before any change to those labels.
Under a strict validity interpretation also refer **both** declared levels and their
difference at 5, and hold both declared arms at 2–4. Only randomized visit 1 escapes
the cumulative floor automatically, with the other inference conditions still required.

## What the screen means

For a fixed candidate evaluated on a fresh unit, add the expected score correction
to its plug-in error. This is a population remainder in the estimating equation.
It excludes the sample score left at stopping and empirical-process error. It gives
neither the bias of a random fit on its own data nor a coverage guarantee.

Write p0_t = g0 G0(t) for assignment and retention through the event check at t,
p_t for the fitted product, b_t = max(.01,p_t), h_t for the final hazard, S for its
survival, C_t for the product of 1 − h_j over t < j ≤ k, and w_t = S0(t−1) C_t.
The probability of reaching the check in this arm is S0(t−1) p0_t. Telescoping the
survivals gives the ordinary risk remainder

    E sum_t w_t (h_t − h0_t) (1 − p0_t / b_t).

Use this identity where the implemented survival ratios equal continuation products.
With true mechanisms, a fixed wrong hazard can leave a constant term on a binding
region. Even an error n^(-1/2) times a fixed function there can give a nonzero limit
after multiplication by √n. Clipping probabilities at alpha can itself change their
limits on Gaussian tails. A correct pre-clipping logit specification, the lack of
observed hits, or green gates cannot prove an o_p(n^(-1/2)) remainder. Keep the
theorem conditional on that requirement together with the original rates, sampling,
targeting and reduction conditions. No extension to partial declaration or one-wrong
estimated-index inference. H1 or H2 on the relevant reduction does not remove clipping.

Freeze the following **additional** screen before any run. For each coordinate and n,
require the uniform bound below ≤ .01 σ_k / √n. The .01 allocates one twentieth of
the owner's .20 standardized primary bias margin on a fixed reference scale. It is a
design tolerance, not a change to the empirical-SD margin or a conversion between SDs.
Use the bounded ordinary risk score at the truth to define σ_k, independent of results.
For C0_t evaluated at truth and b0_t = max(.01,p0_t),

    σ_k² = Var(S0(k)) + E sum_t S0(t−1) C0_t² h0_t (1−h0_t) p0_t / b0_t².

This follows by conditional orthogonality of successive event innovations. For a
difference use the variance of the survival difference and add both innovation sums
(disjoint arms). Add the two arm bounds. This reference is neither the reported SE
nor the unbounded efficiency calculation. Keep every actual primary, calibration,
control, failure, warning, sizing and disposition rule. In particular do not subtract
the bound from observed error or adjust intervals.

The bound must hold on a joint event of probability at least .9999 per draw under
each design, covering all folds, shared fits, arms and requested horizons of that draw.
A .0001 exception budget is one hundredth of the owner's .01 failure cap. State the
probability and the conditional nature of the screen. Do not infer an unconditional
mean bound without integrating the complement. Keep exceptions in the study, account
for them in sizing, and inspect every observed exception. No conditioning of gates on
success or convergence. Fit failures retain their own rules.

## Randomized law with all mechanisms held

All three auxiliary score contributions vanish. Either guard uses the bounded ordinary
score, although stopping can differ. With p = p0, the following upper bound is uniform
over hazard fits, including all their updates and alpha clipping, since C_t and the
absolute hazard error are at most one.

    B_k = sum_{t≤k} E[S0(t−1) (1−p0_t/b0_t)].

Here is a conservative analytic certificate that also covers the old difference. Put
Z = .4 W1 + .6 W2, d = √.52 and s = −W1 + 2 W2. Then Z is normal with SD d, and
s given Z is normal with mean .8 Z / .52 and variance 5 − .8² / .52. At t = 1 the
term is zero. For j = t−1 ≥ 1, p0_t = .5 (1+exp(Z−2.5))^(-j). Binding starts at
z_j = 2.5 + log(50^(1/j)−1). On that tail the derivative of 1−100 p0_t decreases
(its maximum over the whole line is at exp(Z−2.5) = 1/j). Thus the multiplier is
bounded by j(1−50^(-1/j)) (Z−z_j)_+. For x = z_j/d,

    E[(Z−z_j)_+] ≤ d φ(x) / x²,

by bounding φ(x+u) by φ(x) exp(−xu) and integrating u ≥ 0. All z_j exceed 3,
so P(s ≤ 2 | Z) < .10 on each binding tail. For s > 2 survival through j is at
most .476^j in either arm. The following bounds round outwards.

| j | lower x | upper slope | upper E[S0(j) given Z on tail] pointwise | upper contribution |
| --- | ---: | ---: | ---: | ---: |
| 1 | 8.84 | 1 | 1 | 1e−18 |
| 2 | 5.94 | 2 | 1 | 4e−10 |
| 3 | 4.82 | 3 | .22 | 8e−8 |
| 4 | 4.15 | 2.50 | .16 | 1.25e−6 |

Hence B_k < 1.4e−6. For −2 ≤ s ≤ 0 (mass > .31), h0_1(1−h0_1) > .019
and C0_1 ≥ expit(1)^4 > .285. Just the first innovation gives variance at least
2 × .31 × .019 × .285² per arm. Thus σ_k > .030 per arm and > .043 for the
difference. Even using √n < 127 the standardized bounds are below .006 and .009,
respectively. Do not extrapolate to larger n.

Guard against a full event cell, where code can set a 0/0 survival ratio to zero.
A complete event-free subject in each arm suffices to exclude it throughout the
panel. P(s ≤ −1, Z ≤ 0) > .16 by conditioning on s. In that region each survival
factor exceeds .88 and each retention exceeds .92. The probability of a complete
event-free subject of a specified arm exceeds .5 × .16 × .88^5 × .92^4 > .030.
The chance either arm has none is at most 2 exp(−.030 n). Zero hazards alone
preserve the product identity. Check the held masks and any degeneracy explicitly.

## Estimated mechanisms

Neither raw logistic coefficients nor the true-law binding mass cover the final
targeted fits. Use the following sufficient certificate. Keep the fitted functions
fixed when taking each fresh-unit expectation, including the pooled reductions and
fold-specific predictions. Use a common envelope for every fold or bound their
weighted average with actual fold weights. Write pα and hα for the **truth** with
the estimated factors projected to their implementation bounds, structural factors
unchanged. In the ordinary term put e = h−h0. The identity, suppressing t, is

    e(1−p0/b) = e p0(1/p−1/b) + e(1−p0/pα)
              + (hα−h0) p0(1/pα−1/p) + (h−hα) p0(1/pα−1/p).

Charge the first three terms in absolute value with weight w. The last is the
ordinary product of fitted errors around projected truth. Report and check it
separately under the rate and bias analysis. Projection does not imply convergence
to projected truth. Include targeting displacements and any data-dependent held
factors in the error analysis.

For the auxiliary risk terms, let g denote the arm probability, r_m the probability
of censoring after event check m, G(m) the retention through check m and G(0)=1.
Use m = 0,…,k−1 and S0(0)=1. The signed conditional means added to ordinary risk are

    A       − H_A (g0−g)
    R_m     + g0 G0(m) S0(m) H_R(m) (r0_m−r_m)
    L_t     − p0_t S0(t−1) H_L(t) (h0_t−h_t).

Omit held mechanism scores. The signs follow by negating the corrected survival
curve. For each line and time charge the larger of the absolute bounded conditional
mean and its absolute change from the raw evaluation described below, pointwise.
Sum and integrate all charges, ordinary and auxiliary, before applying the screen.
This conservative rule covers the entire actual auxiliary mean even if bounding
changes a reduction far from the original tail. It allows no cancellation between
scores. A raw comparison is an audit of score changes, never a substitute estimator.

* Rebuild the reductions on the same training rows. Compare bounded and raw initial
  cumulative indices for e_L, u and v. Recompute the binning, bandwidth selection
  and degeneracy branches. Recompute C_h and S(k), e_A with its own g denominator,
  e_R with the initial product at m+1, q and the b,d regressions. In H_L include
  both ends of the [.01,.99] q clip and **each** 1e−8 B,D product floor, with
  the treatment term indexed at zero. In H_A use 1/b_t. In H_R use the raw
  numerator p_m (p_0 = g at index zero) and denominator b_(m+1) b_t.
* Log the ordinary and auxiliary changes at a common state. To include alpha, also
  replay from pre-clip predictions holding the actual sequence of fluctuation
  coefficients and stopping iteration fixed, rebuilding the initial reductions
  without clipping and evaluating all updates and scores with raw denominators.
  Use this latter comparison in the charge. It does not predict the stopping time
  or bias of a refitted unbounded algorithm. A zero raw divisor, undefined ratio
  or missing pre-clip path needs a proved finite envelope or a hold. Keep the
  actual bounded state, including any max-iteration stop, in the direct charge.

The available probability-one rectangle for estimated treatment permits g = .0005
everywhere, h_1 = .8 and all later hazards .001, so C_1 > .996.
On |W1|, |W2| ≤ .5 (mass > .14), g0 > .38 and h0_1 < .53.
The first charge alone then exceeds .996 × .14 × .27 × .38 × (2000−100) for either arm.
Even σ_k² ≤ 1 + 5 × 100 / 4 per arm. This disproves clearance by that rectangle
at **every** visit. It says nothing about the probability of this particular fit.
No smaller joint neighborhood with the required probability is established here.

To lift the hold within X316, first derive simultaneous bounds under the actual L-S
sampling and splitting scheme. One route for the fitted logits is to bound the score
at truth and minimum loss curvature on a parameter ball for each training risk set,
including intercept, penalty and solver error. Verify an inward descent direction
on the boundary and account for small or constant cells. Allocate the .0001 across
all failures by a union bound, without assuming independent folds. For any other
fitting arm give its own proof. Then propagate these bounds through the pooled
smoothers, bandwidth ties, fluctuating states and stopping branches, or provide a
direct joint bound on those outputs. Integrate over **fresh** Gaussian W using
outward enclosures on boxes plus explicit integrable tail bounds, including inverse
products. A finite grid or a true-mechanism calculation alone cannot certify this.
The initial logit argument alone misses the pooled reductions, and no deterministic
small update follows from the stopping test. If any step remains open, document it
against each held coordinate and retain the hold. Do not fund a pilot to infer the
missing proof.

## Checks and record

Before clearance independently reproduce the inequalities with outward rounding.
Check signs and time indices against enumerated event/censoring histories. Retain
the active/inactive known-mechanism test. Mutate one bound, index, residual sign
and held factor at a time on finite laws that activate each change. Require the
audit to catch a missing tail, fold, stop branch, arm or visit-five comparison.
Reconcile the declared guard alias and its distinct stopping rule. The old hazard
LTMLE reference was paired, without its own primary gate. Preserve that distinction.
For every authorized fit report arm, horizon and time-specific raw and bounded
products, lower-tail mass, hits, denominator floors, score changes, stopping and
warning counts. The non-H1 diagnostic has its own design and cannot clear a hold.

For each label state law, exact sizes, studied configuration, measured visits,
guard coverage and limitations. A fixed floor can leave nonvanishing drift under
misspecification and first-order error even under correct pre-bound models. The
estimated visit-five measurements have no verified fitted bound. No general interval
guarantee follows. Preserve the users' responsibility to validate their nuisances.

Sources read at library `4332c5dfc772`, with the old target mapping also checked at
`2239d9229ed`. Under `src/cleverly/longitudinal/` see `drift.py:214–254,278–308,
363–369,405–449,521–601,653–678,775–814,876–894,1115–1156,1513–1527,1698`,
`_kernel.py:168–198`, `hazard.py:31–46` and `sequential.py:454–474,2012–2020`.
See `src/cleverly/_support_rows.py:8449–8515,9405,9493–9494`,
`tests/studies/survival_dr_tmle_law.py:1–33,56–99,123–153`,
`tests/studies/survival_dr_tmle.py:71–95,138–150,176–227`,
`tests/unit/test_survival_guard_support.py:573–655`,
`docs/technical-reference/dr-tmle/theorem.md:727–830` and
`docs/technical-reference/method-evidence/survival-dr-tmle.md:1–36`.
The calculations here use the shipped equations and L-S law. No new paper result
or asymptotic extension is invoked.
