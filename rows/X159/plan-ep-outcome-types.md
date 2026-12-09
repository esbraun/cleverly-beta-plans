# X159 study plan: the EP learner on the outcome types its studies did not draw

Rev 4.1, 2026-12-07. Owner: X159 (coordinator 09:57Z: plan it within X159, design review before
runners). Rev 1 to rev 4: design review (Opus medium) in three rounds, rev 4's confirming review
clean. Rev 4.1 records the pilot (study-build thread, cleverly-tmle `claude/project-thread-gp0j9w`):
**group (C) is not run** (its complex laws read EP 0.45 and 0.27 above the oracle at 4,000 rows,
assurance 0.004 and 0.54 at R = 600, no R up to 1,200 fixes it, and the T-learner reads 0.03 and
-0.13; its label stays `experimental` and its diagnosis is the row's fix item). (A) and (B) run.
The pilot-set values are listed at the end of section 5. Next: re-review of the declaration and
brief, then runners.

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
slug, `ep-outcome-types`, holds three groups of cells ((C) not run, rev 4.1), and `EP_MEASURED_OUTCOME` becomes a set of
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
  the same learner above log 1.5 at n = 4,000, reported at 1,000; the offset learner's growth reported, not gated). (B) uses the
  same pair on the projection: EP with conditional-projection's `declared_error` learner (moved to
  the identity scale) inside ±0.25, the plug-in projection on that learner outside ±0.25. Each
  group also carries the 1/pi witness: the unit-weight mutation of the debiasing, which must be
  detected, as `ep-crr`'s `mutation_detected`.
- Every control's detection probability and every gate's pass probability is computed from the
  pilot before the run (section 4).
- Signal floor (review B1): a difference-scale law whose CATE variance is below the oracle's ISE
  cannot tell a debiased fit from a constant. The design test pins Var(CATE) / mean oracle ISE at
  n = 4,000 of at least 4 for every d = 3 law of (A), and the same for the log CRR in (C). At
  d = 20 the floor is tied to `ep-cate`'s own d = 20 laws, which read about 0.5 in the same check
  (a floor of 4 is a d = 3 number and is not reachable at d = 20 without a near-deterministic
  outcome): the binary d = 20 law must read at least 0.5, the level of the continuous claim it
  extends.

## 3. Laws

- **(A) binary outcome, difference scale.** `ep-crr`'s laws read on the difference scale have
  almost no signal (CATE SD 0.02 to 0.05, Var(CATE) below the oracle ISE at n = 4,000; review B1),
  so (A) uses new laws that keep `ep-crr`'s W ~ U(-1, 1)^3, its propensities (moderate and limited
  overlap) and baseline shape, with a strong effect on the logit scale:
  logit mu(a, w) = -0.3 + 0.3(sum w + sum sin 4w) + a tau(w), with tau = 0.5 + 0.8 sum w (simple)
  and tau = 0.5 + 0.8(sum w + sum sin 4w) (complex); CATE SD about 0.15 and 0.20, Var(CATE) /
  oracle ISE about 4.5 to 5. If the pilot reads the ratio below 4, the multiplier on tau rises
  until it clears 4, before any run. Two binary d = 20 laws, mirroring `ep-cate`'s `d20_simple` and `d20_complex` (limited
  overlap, 1,000 and 4,000), are gated as `ep-cate` gates its d = 20
  rows (positive role at n = 4,000 and in the growth rows): logit mu(a, w) = -0.3 + 0.3 sum_j w_j /
  sqrt(20) + a m (tau(w) - 1), with tau the matching `CATEHighDim` effect (simple or complex) centred and m = 4 (the
  review reads the ratio at 1.2 to 1.5 there, above the d = 20 floor of 0.5; the pilot pins each
  law, and raises its m before any run if it reads below 0.5); each counts in (A)'s family
  product. CATE known in closed form. Rescue: complex
  limited law with its own `OffsetOutcome` (truth plus 2{(sum w)^2 - 1} on the treated arm's
  logit), gated at log 1.5 as `ep-crr`. The review's rough check on this law at n = 4,000: offset
  T-learner 1.30 (SD 0.17), a DR fit on the offset learner 0.15 (SD 0.14), the unit-weight
  mutation 0.75 (SD 0.18), so the rescue pair and the 1/pi witness can show their failures at
  4,000 (the T-learner control and the witness are gated at 4,000 only, as `ep-crr`; at 1,000
  the witness reads 0.31). All pinned from the pilot.
- **(B) continuous outcome, fixed size with `model=`.** conditional-projection's observational
  law with its binary outcome replaced by a continuous one with the same conditional means plus
  truncated normal noise (SD 1, truncated at ±4, as `ep-cate`), `model=Linear(["W1", "W3"])`,
  `q_bounds=(-4, 5)` from the declared support, n = 4,000, its spline GLM learners (Gaussian
  family). The conditional means are unchanged and the noise symmetric, so the projection truth is
  conditional-projection's quadrature truth. Rescue learner: the truth plus an identity-scale
  error e(a, W) = 0.25 x `declared_error("missing", W, a)`, that is 0.2 W3 + 0.15 sin(pi W3) on
  arm 1 and -0.15 W3 on arm 0. It moves the CATE by 0.35 W3 + 0.15 sin(pi W3), so the plug-in's W3
  coefficient by 0.35 + 0.15 E[W3 sin(pi W3)] / E[W3^2] = 0.35 + 0.45 / pi, about 0.49, and leaves
  W1 and the intercept unmoved (W3 is independent of W1 and the error has mean 0). The pilot pins
  the plug-in's W3 standardized bias outside ±0.25 (only W3 is a must-fail cell: the intercept
  and W1 are unmoved) and EP's inside it on every coefficient, with both in the family product
  (the review's 1,000-replicate check: plug-in W3 bias 0.49, 8.7 SDs; a DR stand-in within 0.02).
  (B)'s 1/pi witness is read on the intercept: the 300-replicate pilot reads the unit-weight
  mutation at standardized -0.02 on W3, because the rescue error is almost linear in W3, which
  the basis spans, so arm-wise debiasing without the weight still removes it there, and at -0.44
  (SE 0.06) on the intercept, outside ±0.25 by more than the 99% half-width at R = 1,200 (0.074).
  The declaration names the intercept as the witness coefficient (not the largest of several,
  which would choose it from the pilot); if EP's rescue reads red in the pilot, the multiplier falls (not below 0.1, where the
  displacement is still about 0.2 and the plug-in still fails) before any run.
- **(C) nonnegative continuous outcome, log ratio.** `ep-crr`'s laws read 0.5 to 2.3 against the
  signal floor of 4 (review N1), so (C) declares its own: W and pi as `ep-crr` (moderate and
  limited), logit mu0(w) = -2.5 + 0.3(sum w + sum sin 4w), log CRR = 0.35(-1 + sum w) (simple) and
  0.35(-1 + sum w + sum sin 4w) (complex), mu1 = mu0 e^{log CRR}. Y = 10 B V, B ~ Bernoulli(0.95),
  V ~ Beta with mean mu(A, W) / 0.95 (at most 0.75 on all four laws, so no cap binds) and precision
  20; `q_bounds=(0, 10)`, so the `(0, u)` unscale is not the identity (review M1), and the point
  mass at 0 is the realistic nonnegative case. E[Y | A, W] = 10 mu, so the log CRR is known. The
  review's check reads Var(log CRR) / oracle ISE at n = 4,000 at 7.3 and 5.0 (simple) and 17.9 and
  10.8 (complex). Rescues: an offset rescue on the logit scale of the treated arm's mean,
  0.95 expit(logit(mu1 / 0.95) + c{(sum w)^2 - 1}) (a regressor version of `OffsetOutcome`, which
  stays inside the bound; a log-scale offset passes it at c = 0.2), predicting on the scale
  `q_bounds` gives the regressor ([0, 1], not 10 mu), with c = 0.3 pinned by the pilot. The
  review's real EP fits read at n = 4,000: EP 0.22 (SD 0.16), T-learner 1.02 (0.27), unit-weight
  mutation 1.73 (0.35); at c = 0.5 EP itself fails. The T-learner control and the witness are
  gated at n = 4,000 only and reported at 1,000 (the T-learner reads -0.12 there), as `ep-crr`
  gates them. The design test pins a c = 0 sanity check: EP with the true regression reads within
  ±log 1.5 of the oracle (pilot -0.21, SD 0.16 at 30 replicates: the plug-in of the true
  regression carries no pseudo-outcome noise, so it sits below the oracle's ISE; a broken rescue
  fit reads far above). The unit-weight 1/pi witness is computed on this cell
  (the intercept-only cell does not see the weight: `ep-crr`'s probe read the mutated fit at -0.16
  against a margin of 0.405); `ep-crr`'s intercept-only rescue is kept as a second rescue.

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
every gated cell in it, its controls included, is green. The 1/pi mutation witnesses are
design-time detection probabilities from the pilot, as `ep-crr`'s `mutation_detected`: each must
reach the family product, or the group is declared uninformative before the run. A red control
makes its group uninformative, not a pass: the label stays `experimental` and the reason names the
control. A growth gate read from below (the n = 1,000 ratio already above the n = 4,000 one) reads
as `ep-cate` reads it. A red group's cells are published with this reading, fixed in the
declaration before the run. No threshold, law or control changes after the pilot, except the
tau multiplier of (A)'s d = 3 laws, the scale of (C)'s log CRR, the offset c of (C)'s
rescue and the error multiplier of (B)'s rescue, each set from the pilot by the rule above before
any gated run.

Set or changed after the pilot (rev 4.1), each before any gated run:

- (A)'s tau multiplier 1.2 (the rule above: 1.0 read simple-limited at 3.7 against 4).
- (B)'s R = 2,400, from the declared candidates, because the pilot read the EP intercept at -0.128
  SD (an independent 1,200-draw probe reads -0.0001, so it is pilot noise). The number the
  declaration quotes for (B) is a pass probability at the pilot point, not an assurance averaged
  over the pilot's uncertainty.
- (B)'s 1/pi witness: the reviewed text put it on W3, where the pilot read the mutation at -0.02.
  It is now the family event, any gated EP rescue coefficient outside ±0.25 under the mutation
  (the intercept carries it: -0.46 SD at the pilot, about -0.33 net of the baseline noise).
- (C)'s c = 0 sanity band ±log 1.5 (pilot -0.21): a recorded reading only, since (C) is not run.

(C)'s diagnosis (cleverly-tmle `claude/project-thread-gp0j9w` 28029e7e, 1,020 fits, complex laws,
30 draws per cell). It finds no EP code defect, so (C) stays `experimental` because C2 is not met:

- The debiasing solves its scores exactly: before it, 1.5e-3 to 4.4e-3, after it, 2e-18.
- With the true regression, EP reads at or below the oracle (-0.04 to -0.16).
- With the true g, EP reads the same as with the estimated g.
- So the excess is the outcome regression's alone. The ensemble's mu error falls only about as
  n^-0.18 (0.28, 0.21, 0.17 at 1k, 4k, 16k), and the excess grows with n: 0.21, 0.46, 0.87
  moderate and 0.21, 0.30, 0.59 limited.
- A remainder of the log contrast that is second order in the mu errors does not vanish at that
  rate.
- A floor of 1e-2 and a larger sieve (k + 4) each cut the excess by a third to a half, but
  neither stops its growth.
- The T-learner falls behind by 16k too.

The reason the label gives is the regression ensemble's rate on these laws, not the EP
construction. Reopening (C) needs a faster outcome learner on nonnegative outcomes, or laws whose
regression the ensemble learns at the rate C2 asks.

## 6. Steps

1. Design review of this plan (Opus medium): laws, whether each control can show its failure,
   sizes and replicate counts, pass probability, that every check measures something.
2. Declaration `tests/studies/ep_outcome_types.py`, properties, design test pinning the laws and
   control detection probabilities; pilot on its own stream (cloud, short).
3. Runner brief (Sonnet medium, run-only; coordinator starts it), `n_jobs` and placement per
   `guide/studies.md` "Where a study runs".
4. Read, register, flip `EP_MEASURED_OUTCOME`, docs and the tutorial back to `supported` where the
   cells pass; one cleverly-tmle PR (`study moved: ep-outcome-types registered in #N`).
