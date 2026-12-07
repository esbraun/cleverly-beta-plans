# X159 study plan: the EP learner on the outcome types its studies did not draw

Rev 1, 2026-12-07. Owner: X159 (coordinator 09:57Z: plan it within X159, design review before
runners). Status: draft, awaiting the Opus design review.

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
  Theorem 5 below log 1.5, and its growth from 1,000 to 4,000 below log 1.25.
- (B) carries `ep_fixed_obs_4k`'s `bias` family: each EP coefficient's 99% standardized-bias
  interval inside ±0.25, with the paired EP-minus-TMLE difference reported.
- Each group needs a control that must fail, so a gate that passes is not vacuous: (A) and (C)
  the rescue design (a misspecified outcome learner: EP within log 3 of the oracle, the T-learner
  on the same learner above log 3); (B) the plug-in (T-learner) projection with a declared wrong
  outcome regression, whose bias interval must lie outside ±0.25. Each control's detection
  probability is computed before the run from the pilot and must exceed 0.99.

## 3. Laws

- **(A) binary outcome, difference scale.** `ep-crr`'s four hte3 laws (`generate_data_RR.R` at
  `eac64673`: W ~ U(-1, 1)^3, binary Y, simple and complex CRR, moderate and limited overlap),
  read on the difference scale: CATE = mu(1, w) - mu(0, w), known in closed form. Using the same
  laws keeps one data-generating code path and a first-hand source already read for `ep-crr`.
  Rescue: the complex limited law with `ep-crr`'s `OffsetOutcome` (the truth, wrong on the treated
  arm's logit by 2{(sum w)^2 - 1}). The pilot must show the T-learner control above log 3 there;
  if it does not, the design review decides the offset scale before any run (the binary outcome's
  noise is fixed, unlike `ep-cate`'s rescue, which raised the noise SD).
- **(B) continuous outcome, fixed size with `model=`.** conditional-projection's observational
  law with its binary outcome replaced by a continuous one with the same conditional means plus
  truncated normal noise (SD 1, truncated at ±4, as `ep-cate`), `model=Linear(["W1", "W3"])`,
  `q_bounds` from the declared support, n = 4,000, its spline GLM learners (Gaussian family).
  The projection truth is computed as `ep_fixed`'s, by Monte Carlo over 1M draws.
- **(C) nonnegative continuous outcome, log ratio.** `ep-crr`'s four laws with Y given (A, W)
  Beta-distributed on [0, 1] with mean mu(A, W) and precision 5, `q_bounds=(0, 1)`: the log CRR
  is unchanged and known, the outcome is continuous with support from 0. Rescue as (A).

## 4. Fits, learners, sizes and replicates

As in the study each group copies: `estimate("ep", sieve=Sieve.default(modifiers, size=k),
outcome_by_arm=True, n_folds=5)` at the declared schedule k(n) = 3 + floor(log2(n / 1000)),
n = 1,000 and 4,000 (and 2,000 ungated, 100 replicates); (A) and (C) with `ep-crr`'s
classification ensemble for mu and pi ((C) with the regression ensemble for mu, which predicts a
continuous mean in [0, 1]); (B) with conditional-projection's spline GLM. Replicates per law come
from a pilot on its own seed stream by `ep-cate`'s sizing rule (smallest R in 300, 450, 600 at
which every gate and control reaches 0.90 pass or detection probability at the pilot's spreads);
(B) keeps 2,400. Seeds: `stream_seed("ep-outcome-types", ...)`, fixed in the declaration.

## 5. Pass rule and what it licenses

Gated policy. A group whose gates pass adds its outcome type to the key's set in
`EP_MEASURED_OUTCOME`; a red group leaves the label `experimental` and its cells are published
with the red-cell reading the declaration fixes before the run. No threshold, law or control
changes after the pilot.

## 6. Steps

1. Design review of this plan (Opus medium): laws, whether each control can show its failure,
   sizes and replicate counts, pass probability, that every check measures something.
2. Declaration `tests/studies/ep_outcome_types.py`, properties, design test pinning the laws and
   control detection probabilities; pilot on its own stream (cloud, short).
3. Runner brief (Sonnet medium, run-only; coordinator starts it), `n_jobs` and placement per
   `guide/studies.md` "Where a study runs".
4. Read, register, flip `EP_MEASURED_OUTCOME`, docs and the tutorial back to `supported` where the
   cells pass; one cleverly-tmle PR (`study moved: ep-outcome-types registered in #N`).
