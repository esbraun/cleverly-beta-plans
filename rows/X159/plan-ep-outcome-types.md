# X159 study plan: the EP learner on the outcome types its studies did not draw

Rev 2, 2026-12-07. Owner: X159 (coordinator 09:57Z: plan it within X159, design review before
runners). Status: rev 1 reviewed (Opus medium: 1 blocker, 5 majors, 4 minors, all taken below);
rev 2 awaits the confirming review.

## 1. Why

X159-F1 (cleverly-tmle #1027) labels three EP compositions `experimental` because no registered
study drew their outcome type (`EP_MEASURED_OUTCOME` in `estimators/ep.py`):

| key `(scale, mode, target)` | measured on | unmeasured, now experimental |
| --- | --- | --- |
| difference, schedule, curve | continuous (`ep-cate`, hte3 laws) | **binary** |
| difference, fixed, projection | binary (`ep-cate` `ep_fixed_obs_4k`) | **continuous** |
| log ratio, schedule, curve | binary (`ep-crr`) | **nonnegative continuous**, `q_bounds=(0, u)` |

The tutorial `conditional-effects` fits the first on a purchase outcome. This plan measures all
three so each label can return to `supported` on evidence. It changes no existing study: a new
slug, `ep-outcome-types`, holds three groups of cells, and `EP_MEASURED_OUTCOME` becomes a set of
outcome types per key once it registers.

## 2. What the theory says, and what the cells must be able to see

The EP algorithm is the same code on both outcome types: the debiasing is a logistic regression
of the outcome scaled by `q_bounds` (binary needs none), and EPL Theorems 4 and 5 make no
distinction. What changes is the nuisance problem (a classifier's outcome regression on a binary
outcome; the scaled-outcome debiasing on a continuous one) and the noise level, which sets how
much the debiasing must add. The cells therefore copy each existing study's gates and controls
onto the new outcome type, so that a composition reads `supported` on the same claim the
measured one does:

- (A) and (C) carry `ep-cate`'s and `ep-crr`'s `oracle_comparison` family: at n = 4,000 the
  one-sided 99% upper bound of EP's mean log ISE ratio against the oracle DR-learner of EPL
  Theorem 5 below log 1.5, and its growth from 1,000 to 4,000 below log 1.25, with `ep-crr`'s
  `oracle_hessian` rule (more than 1% excluded replicates makes the group red).
- (B) carries `ep_fixed_obs_4k`'s `bias` family: each EP coefficient's 99% standardized-bias
  interval inside ±0.25, with the paired EP-minus-TMLE difference reported.
- Each gate needs a positive cell that separates EP from no debiasing, and a control that must
  fail, so a gate that passes is not vacuous. (A) and (C) use `ep-crr`'s rescue pair (a
  misspecified outcome learner: EP's log ratio against the oracle below log 1.5, the T-learner on
  the same learner above log 1.5; the offset learner's growth reported, not gated). (B) uses the
  same pair on the projection: EP with conditional-projection's `declared_error` learner (moved to
  the identity scale) inside ±0.25, the plug-in projection on that learner outside ±0.25. Each
  group also carries the 1/pi witness: the unit-weight mutation of the debiasing, which must be
  detected, as `ep-crr`'s `mutation_detected`.
- Every control's detection probability and every gate's pass probability is computed from the
  pilot before the run (section 4).
- Signal floor (review B1): a difference-scale law whose CATE variance is below the oracle's ISE
  cannot tell a debiased fit from a constant. The design test pins Var(CATE) / mean oracle ISE at
  n = 4,000 of at least 4 for every (A) law, and the same for the log CRR in (C).

## 3. Laws

- **(A) binary outcome, difference scale.** `ep-crr`'s laws read on the difference scale have
  almost no signal (CATE SD 0.02 to 0.05, Var(CATE) below the oracle ISE at n = 4,000; review B1),
  so (A) uses new laws that keep `ep-crr`'s W ~ U(-1, 1)^3, its propensities (moderate and limited
  overlap) and baseline shape, with a strong effect on the logit scale:
  logit mu(a, w) = -0.3 + 0.3(sum w + sum sin 4w) + a tau(w), with tau = 0.5 + 0.8 sum w (simple)
  and tau = 0.5 + 0.8(sum w + sum sin 4w) (complex); CATE SD about 0.15 and 0.20, Var(CATE) /
  oracle ISE about 4.5 to 5. If the pilot reads the ratio below 4, the multiplier on tau rises
  until it clears 4, before any run. One binary d = 20 law (a logistic link on `CATEHighDim`'s
  effect, 200 replicates, ungated as in `ep-cate`'s d = 20 reading) covers the curve claim's d = 20
  row; otherwise the limits table says d = 3 only. CATE known in closed form. Rescue: complex
  limited law with its own `OffsetOutcome` (truth plus 2{(sum w)^2 - 1} on the treated arm's
  logit); the review's rough check reads the offset T-learner at 1.30 (SD 0.17) at n = 4,000,
  pinned from the pilot.
- **(B) continuous outcome, fixed size with `model=`.** conditional-projection's observational
  law with its binary outcome replaced by a continuous one with the same conditional means plus
  truncated normal noise (SD 1, truncated at ±4, as `ep-cate`), `model=Linear(["W1", "W3"])`,
  `q_bounds=(-4, 5)` from the declared support, n = 4,000, its spline GLM learners (Gaussian
  family), and the `declared_error` rescue learner on the identity scale. The conditional means are
  unchanged and the noise symmetric, so the projection truth is conditional-projection's
  quadrature truth.
- **(C) nonnegative continuous outcome, log ratio.** `ep-crr`'s four laws (the log CRR has signal
  there: that is the scale `ep-crr` gates) with a nonnegative outcome on [0, 10] with a point mass
  at 0: Y = 10 B V, B ~ Bernoulli(0.8), V ~ Beta with mean mu(A, W) / 0.8 and precision 5 (mu
  capped so the mean stays inside (0, 1)), `q_bounds=(0, 10)`, so the `(0, u)` unscale is not the
  identity (review M1). The log CRR is unchanged and known. Rescue: `ep-crr`'s intercept-only
  rescue on this outcome.

## 4. Fits, learners, sizes and replicates

As in the study each group copies: `estimate("ep", sieve=Sieve.default(modifiers, size=k),
outcome_by_arm=True, n_folds=5)` at the declared schedule k(n) = 3 + floor(log2(n / 1000)),
n = 1,000 and 4,000 (and 2,000 ungated, 100 replicates); (A) with `ep-crr`'s classification
ensemble for mu and pi; (C) with the regression ensemble for mu, its predictions clipped at a
declared floor of 1e-3 (the log ratio cannot take 0) with the clipped share reported; (B) with
conditional-projection's spline GLM. Replicates per group are computed from a pilot on its own
seed stream (not copied from a sibling, guide/studies.md), as the smallest R in 300, 450, 600
(1,200 to 3,600 for (B)) at which the product of every gated cell's pass probability and every
control's detection probability in the group is at least 0.95; the design test computes each
group's product and states the whole-study product. Seeds: unique `SEED` and `RESAMPLING_SEED`
constants, `stream_seed("ep-outcome-types", group, law, phase)` with separate pilot, ISE-point and
run streams per law, fixed in the declaration.

Primary rows: the projection TMLE (`method="tmle"`, `model=Linear(["W1", "W3"])`) on (B)'s
continuous law at n = 4,000 on the study's own seed, as both siblings carry `obs_4k`.

## 5. Pass rule and what it licenses

Gated policy. A group adds its outcome type to the key's set in `EP_MEASURED_OUTCOME` only if
every gated cell in it, its controls and the mutation witness included, is green. A red control
makes its group uninformative, not a pass: the label stays `experimental` and the reason names the
control. A growth gate read from below (the n = 1,000 ratio already above the n = 4,000 one) reads
as `ep-cate` reads it. A red group's cells are published with this reading, fixed in the
declaration before the run. No threshold, law or control changes after the pilot, except the
tau multiplier of (A), which is set by the signal floor before any gated run.

## 6. Steps

1. Design review of this plan (Opus medium): laws, whether each control can show its failure,
   sizes and replicate counts, pass probability, that every check measures something.
2. Declaration `tests/studies/ep_outcome_types.py`, properties, design test pinning the laws and
   control detection probabilities; pilot on its own stream (cloud, short).
3. Runner brief (Sonnet medium, run-only; coordinator starts it), `n_jobs` and placement per
   `guide/studies.md` "Where a study runs".
4. Read, register, flip `EP_MEASURED_OUTCOME`, docs and the tutorial back to `supported` where the
   cells pass; one cleverly-tmle PR (`study moved: ep-outcome-types registered in #N`).
