# X314. Guarded DR-TMLE with missing data
Rev 4, 2026-12-27

**Keep the safety checks in X314.** The [fourth review](independent-plan-review-4.md)
found 105 new refusals in 160 attempts. Removing the checks would again
let an impossible bounded equation feed a refit. Repair the numerical
stop and the [outcome tolerance](legacy-safety.md) together. Limit work
to that repair and independent availability verification before further
fixtures. Record displacement and keep the overshoot and likelihood vetoes.
Measure their effects and review them again before extension or release.

Proposed remedy for [B1](route-audit.md). Static analysis at library
`066b8519f64`. Paths below start in `src/cleverly/` unless indicated.
The [hold](row.md) applies. No new composition, free tilt, count warning,
theorem or conditional coverage claim.

## Eligibility and exact witnesses

Use `estimators/composite.py:96–169` and the preflight in
`estimators/drtmle.py:1858–1961`. Keep the restrictions on missing
treatment, declarations, weights, projections, evaluation and cross-fitting.
Composite admits partial guards. The randomized construction needs both
guards and its own five regressions. Empty guard follows ordinary targeting.

For both audit witnesses explicitly set `cross_fit=False` (pooled targeting
alone leaves the default cross-fit on), two ordinary means, relative
tolerance $10^{-10}$, iterative logistic outcome, no targeting weights,
no strata, unit observation weights and default DR order. Use 512 rows per
arm, a dummy baseline, both guards, univariate reductions, bounds
$(.25,.75)$ and nuisance floor $.25$. Fix primary predictions at $.5$
and use intercept means for the signed reductions and empirical rates for
the reduced probabilities. Set three quarters of the observed outcomes in
each arm to one and mask the rest of the sample outside the observed sets.

* With 32 observed per arm and estimated treatment, the composite entry is
  $.25$, floor $.0625$, initial $qr=.25$. The prime keeps this reduction.
  The first arm column equals one. Its all-row mean score cannot exceed
  $1/32-1/16=-1/32$.
* With 64 observed per arm and declared $.5$ treatment, the first joint
  outcome step keeps $e=.25$ for the observation fit. Its column equals
  one. The conditional score is at most $1/8-1/4=-1/8$, the reported
  full-sample score at most $-1/16$.
* Isolate treatment with 128 upper and 896 lower rows, half observed in
  each arm, observed means $.75$ and $.5$ respectively and the same
  declaration. Observation is solved at entry. The upper treatment column
  equals $.5$ and its mean score is at most $.5(1/8-1/4)=-1/16$.

These inequalities use the incoming reductions even though the outcome
step can reach each observed mean. Assert those prior successes and the
actual design on entry to the failing solve. They prove infeasibility
for these fixtures only. A solver failure label alone cannot do so.

## Keep the two transactions distinct

Use $I_a=1(A=a)$, outcome indicator $D$, treatment recording indicator $T$,
scaled outcome $Y$, regression $q_a$ and actual targeting weights $w$.
Validate raw probabilities, declarations and required predictions before
forming the initial reductions and on every refit. Require finite probabilities
in $[0,1]$, positive finite effective divisors, finite reciprocals, designs,
products, scores, scales and objectives. Preserve stricter checks. Record
raw values separately from effective ranges, changed mass and contacts.
Do not check unused placeholders as required predictions.

**Composite.** Use $C_a=TD I_a$, masking unrecorded codes before comparison.
Multiply the bounded conditional treatment probability by the bounded
observation factors present, in the existing order. Use the product bounds
$(l b^k,u)$ for treatment limits $(l,u)$, observation floor $b$ and $k$
factors. Keep the existing binary treatment-factor convention even for
asymmetric limits. Track the product before and after its own bounding
since a complemented factor need not itself be in $[l,u]$.
Tilt each product column independently, including at two arms. No
factorization of a tilted product or normalization across arms.
See `estimators/composite.py:171–279,342–384`.

With effective product $p_a$, keep the standard outcome term
$C_a(Y-q_a)/p_a$, the Q-guard score $(qr_a/p_a)(C_a-p_a)$ over **all**
rows, and the g-guard term $C_a B_a(Y-q_a)$, with
$B_a=gr2_a/gr1_a$ or $1/p_a-1/gr1_a$ using bounded $gr1$.
Subtract the enabled corrections in the curve. Keep the observed-arm
residual fit, signed all-row target and index vintages
(`estimators/reduced.py:977–1033`). Without Q the product stays fixed.
Stage the prime, each full round in either order, every frozen closing
mechanism step and the closing outcome solve separately
(`estimators/targeting.py:2280–2321,2366–2574,3613–3648,3748–3827`).
Rebuild each moving denominator before further use and preserve the
stall, closing and final rulers.

**Randomized missing outcome.** Preserve the ordered round at
`estimators/targeting.py:2906–3079,3210–3374`. Write $g_a,m_a$ for
bounded treatment and response probabilities. A declaration supplies
the initial treatment array and bypasses its learner. Randomization alone
still estimates it. Both routes tilt treatment. Preserve declaration
provenance, validation and row selection on refit.

1. Solve the stacked outcome with columns $I_a/(g_am_a)$ and
   $I_a[r_a/(\gamma_a\gamma_m)+r_m/\gamma_m]$ on observed outcomes,
   with the existing gamma bounds. Keep the pre-round $e$.
2. For each arm solve against $D$ with weight $w I_a$, including **missed**
   outcomes, and column $e_a/(g_am_a)$, bounds
   $(b,\operatorname{nextafter}(1,0))$. Apply the selected coefficient
   to all required rows of that arm's prediction column, including other
   treatment arms, using their own offsets and designs.
3. Solve treatment with $w$ over all rows and bounds $(l,u)$. Here alone
   the two-arm tilt is shared, against $I_1$ with columns
   $(-e_0/g_0,e_1/g_1)$, lower probability by subtraction. Above two,
   solve separately against $I_a$ with $+e_a/g_a$.
4. Refit all five. Keep the **raw** joint prediction as the index for
   $e$ on complete arm rows. On $q_a$ fit $I_a,(I_a-g_a)/g_a$ over
   all rows and $D,(D-m_a)/(g_am_a)$ within arm
   (`estimators/reduced.py:377–449`). Restate all four scores with
   their full-sample divisors, scales and declared rule. Preserve the
   relative or rule-based loop exit and distinct final tests at
   `estimators/targeting.py:3070–3207`. No prime, stall or closing.

Independently reconstruct the standard term and all three subtractions
before centering, including the observed mask on the outcome correction,
the arm mask alone on observation and no such mask on treatment
(`inference/influence.py:5283–5331`). Keep joint arm covariance. Even
with known treatment, observation error can enter linearly under a wrong
outcome model (`estimators/drtmle.py:665–681`). Keep that limitation.

## Acceptance before consumption

Keep explicit route dispatch. At the audit base the missing loop preceded
the transaction and the composite passed a null policy, disabling checks
in `estimators/_treatment_transaction.py:115–175`. Separate transaction
eligibility from complete treatment policy. Apply [outcome checks](legacy-safety.md)
before pricing, splitting or consuming each outcome solve.

For each independent mechanism and stratum use the indicated binary
response $Z$, fixed columns $H$ and positive solve weights $v$. Keep the
bounded equation and logit guard of `fluctuation/mechanism.py:153–160,737–870`.
The offset source is the current composite carrier, bounded $m$ or
current **raw** treatment carrier respectively. Distinguish the guarded
offset from the effective incoming denominator $p$. Record both. Re-form
$s$ by the same guarded tilt and clipping with the returned coefficient.
Keep observation's legitimate upper limit. Do not apply the complete-data
numerical exclusion zone to it.

* Use the [fixed-design checks](targeting-repair.md#full-design-and-coefficient-convention)
  for this bounded score. Resolve exact dependencies **before** Newton,
  solve on the independent scaled basis and map back in original units.
  Otherwise constant $e$ columns in a randomized binary fit can produce
  a singular Hessian despite a one-dimensional estimable tilt. Preserve
  the bounded search order and per-search budgets with the single
  refinement below. Qualify every candidate for return on the
  mapped prediction with the certified original gradient bound
  $\|H^\top\operatorname{diag}(v)(Z-s)\|_\infty\le\tau\min(n,\sum v)$,
  full-span correction and strict signed margins. Repeat on return,
  including assembled scores. Exact zero design or zero mass takes zero
  coefficients and no information. Keep support restrictions. A returned
  failure flag, nonconvergence or unresolved check ends the attempt.
* Compare actual Bernoulli log likelihood at $s$ against $p$ using
  $v$, per fit and stratum, with the compensated $128\epsilon$ slack
  and actual-logit identity in [acceptance](targeting-repair.md#search-and-acceptance).
  For observation entry $p=1$ use its exact log contribution zero for
  $D=1$, refuse a positive-weight $D=0$ there and check the gain directly
  without subtracting infinite log odds. No pooling gains to rescue a
  loss. No separate Bernoulli optimization or ascent requirement for
  $g_am_a$ in the five-regression construction.
* Veto an individual clipped proposal with $|H\epsilon|>\log 3$ on any
  required row, including off-arm observation predictions. Record bound
  contact and the pre-clip linear predictor separately. The score can miss large increments
  on flat tails. Apply the [entry-group rule](targeting-repair.md#cumulative-gate-and-transaction)
  independently to each moving effective probability. Freeze groups
  before targeting using its own entry ranks, weights and strata. Use its
  actual lower limit for the floor group, $lb$ for a five-regression
  product (use $1-u$ in place of $l$ for a complemented lower arm).
  Check composite $p_a$ over the population. Check randomized $g_a,m_a$
  and $g_am_a$ over the population and additionally $m_a,g_am_a$ within
  arm, including missing outcomes. Use $w$ on each indicated population.
  Compare weighted mass against entry after **each** component, at commit
  and final readout. Record exact high and low flags outside $[1/3,3]$. Two twofold increases
  multiply to four, while reciprocal changes can hide a factor failure.
  Displacement cannot distinguish correction of a wrong product
  from damage. Keep invalid statistics fatal.

Stop at the first failed component before another arm, refit or closing.
Rollback the whole staged transaction, including regression vintages,
scores, objectives, counters and trace. Keep last safe diagnostics and
the rejected proposal separate. Use `drtmle_targeting_unsafe` and
`TargetingSafetyError` (`estimators/_treatment_failure.py:18–78`) with
explicit route, component (outcome, composite mechanism, observation,
treatment or joint product), equation, arm, stratum, stage, draw, original
reason and check values. No public point or uncertainty from an abort,
including dependent contrasts, bands, repeats, resampling and replay.
Keep prior restrictions and all reasons. Apply the same checks per sweep
setting with its own entry, respecting the original reduction bounds
versus active five-regression refit bounds at `estimators/drtmle.py:1506–1556`.
Never retitle a terminal outer cap as an inner failure.

## Continue bounded recovery until the mapped check passes

At `68579f9b8f07` in `fluctuation/`, `_missing_step.py:145–193` already
supplies a coefficient qualifier. `mechanism.py:782–884` checks free,
clipped and hybrid endpoints and requests recovery on a missed root.
But `_bounded_root.py:347–438` applies the qualifier only **after** the
search. A zero vector can pass the scaled and original mean tests, end
the search and fail the mapped check. For example, in MAR draw 0 the
mean score was only $5.6\times10^{-11}$. A small column moment need
not imply a small projection of the residual onto the design span.

1. Keep the existing free, hybrid and recovery attempts unchanged.
   Preserve any verified assembled root passing its qualifier, including
   disconnected solutions. Only when the final qualifier rejects an
   otherwise verified assembly, run one further recovery from zero with
   the stricter stopping rule below. Use one block containing all active
   columns of this solve, with the union of their positive-weight rows.
   Keep the original normalization, offsets, clipping and full-array
   verification. Even for disconnected supports the qualifier needs
   the entire coefficient. Testing it against unsolved blocks at zero
   can prevent the first block from ever finishing. Never combine
   different equations, independent arms or strata.
2. In this pass reset the coefficient buffer. In `check_block` map
   the trial back through the recovery scales
   exactly once. Require both `verified(candidate, columns)` and
   `qualify(candidate)` on that same vector. The latter maps through
   `TreatmentDesign` and certifies the original gradient, maximum
   full-span correction and strictly positive signed margins at the
   actual clipped predictions. Use this predicate at **every** success
   in `_solve`, including entry, adjacent coefficients and plateau
   probes. Set the plateau success flag only on a jointly verified
   probe. A failed certificate leaves the search open. Continue the
   existing tight directional solve or multivariate updates, restarts
   and polish within their budgets. Keep the directional tolerance,
   score tolerance and failure rules. No second relaxed solve.
3. Retain final verification and qualification of the assembled vector,
   endpoint checks and the independent mapped, gain, movement and score
   checks above. A flat tail, numerical stall or exhausted budget can
   still leave no certified return. Refuse and preserve the diagnosis
   without asserting infeasibility. Keep rank-zero and zero-mass handling.

## Availability before more fixtures

Require independent diagnostic comparison with `e8935ffeb594` on
identical draws and folds using [route_probe.py](route_probe.py), 40
draws per route, keys 0 through 39. Check `mar`, `multimar`,
`comp:binary_observational_mar` and `comp:binary_mar_outcome_and_treatment`
separately. Pin both library commits, use fresh output files and pair
by scenario and key. Require exactly one complete record per expected
key on each side and **zero new refusals** on each route. The reference
returned all 40 in each. A different success cannot offset a loss.
Tabulate departures by component and reason, exits and convergence
separately. Trace any loss and repair here before proceeding. Passing
this diagnostic gives neither study evidence nor launch clearance.

## Required controls and evidence

* After availability passes, pin the MAR draw 0 early stop and a
  disconnected two-column solve with both blocks needing movement.
  Check a small mean but failing correction at entry, continued search,
  independently recomputed final certificate and retained rejection
  on exhaustion. Include an already qualified disconnected solution
  returned unchanged, an uncertified plateau probe, a strict-margin
  failure and unchanged recovery without a qualifier. Joint search can
  alter the path for disconnected designs. Check both block scores and
  mapped predictions against independent scalar roots with unique solutions.

* In addition to the three impossible scores, use equal groups, $H=1$,
  lower limit $L$, entry $(L,.5)$ and event rates $(L,.375)$.
  $\epsilon=\log(.6)$ gives a clipped, improving root $(L,.375)$.
  Use $L=.0625$ for composite and $.25$ for response and treatment.
  At rates $(L/2,.5)$ the root $(L,.5-L/2)$ instead has negative gain.
  The first probability stays pinned and the second leaves the empirical
  rate. With original rates and column value 3 in the pinned group,
  only the overshoot check should veto. Test displacement flags across rounds
  at $.125\to.25\to.5$, in reverse, and with both factors moving from
  $.25$ to $.5$ in one round. The last case flags only on the product.
  Include off-arm-only failures, exact limits, unequal weights, strata
  and zero mass.
* Force a zero-score failure at each boundary including a later arm and
  closing. Assert rollback and no downstream calls. Check actual masks
  with a retained unrecorded code, both observation factors, asymmetric
  limits, a raw index differing from its denominator, redundant and
  tiny independent columns, declared versus learned treatment, all
  supported guards and nonzero correction terms at two and three arms.
  Include round trips, bootstrap, both truncation axes, diagnostics,
  refusal precedence and successful comparisons to the solver base.
* **Provisional stands for B1**, subject to [the rerun rule](../../guide/studies.md#when-a-study-reruns).
  Under `tests/studies/` include `composite-missing-drtmle` and the guarded
  pair in `composite-tmle-targets` (`canonical_composite_drtmle.py:235–269`,
  `_composite_targets_law.py:244–268`), `mar-drtmle`, `multi-arm-mar-drtmle`
  (their canonical adapters at lines 132–162 and 175–212), law M of
  `drtmle-one-wrong` (`drtmle_one_wrong.py:447–464`), both missing
  diagnostics in `small-sample-wald` (`small_sample_wald.py:364–367,494–497`)
  and the MAR DR member of `default-simultaneous-bands`
  (`default_band_properties.py:202`). Other paths unaffected by B1
  alone. Reconcile on the shipping diff.
* The witnesses establish no failure rate on those laws. Check especially
  constant wrong observation predictions alongside declared treatment
  (`mar_drtmle_properties.py:71–110,183–208`), shrinking drift columns,
  near-dependence and arm-specific losses. Extend [paired attribution](probe-design.md)
  through B1, including controls, original failure caps and worst-case
  clauses, coverage, efficiency, correction necessity, pairing and bands.
  A defect entering a binding reading, comparable effect by theory or
  projected miss invalidates affected evidence. Preserve attempted keys,
  report availability and losses separately and remove withheld claims.
  Resolve material availability losses here before release. No selection
  of surviving draws, threshold tuning or automatic rerun.
