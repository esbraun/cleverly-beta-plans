# X445 | Stopped at the nonlinear check
Rev 1, 2027-01-02

BASE a2dc501abef8f87f34d7620c4644ff532b283faa. No build. Both proposed rules fail a requested check.
Keep the fitted paths and the omission sentence pending an owner decision.
My choice for a revised scope is combined replay for the local linear allowance only.
Disclose the linearization limit and direct risk ratios to ratio(), including when users want log limits.

## Reproduction and frequency

Run evidence/plan/probes/*.py separately from the library checkout with its tests and src importable,
Python 3.13, locked dev extras and one BLAS thread. The exploration stream is [1844529071,j+1,i,19].
See tests/studies/mar_hidden.py:146-200 (j here indexes laws 0,1,2,6), and
tests/unit/test_policy_ratio_interval.py:1973-1997 for the binary law and logistic_regression fits.
All have n=2000. Counts reuse pilot draws. They are neither registered nor independent confirmation.

On law 2 draw 0 one of the treated W=1 rows responds. The ATE and hand difference have SE .245363.
Changing -1 to -.99 gives -.103986, SE .014294, interval [-.140731,-.067241].
The mean gives .080741, SE .007034, [.062660,.098821]. Both lose the addition and carry
the short-interval sentence under experimental. PositivityWarning and OutcomeTailWarning were
recorded across fit and calls. Among 120 per law the mean loses it 0,92,119,100 times respectively.
Every interval prints. No population prevalence follows. Retain the scope's S1 for the missing
term on main, ordinary defect priority under guide/cautions.md section 4 on this marked BASE.

## Why the shortcuts fail

Locators below use src/cleverly/inference unless specified. results.py:1898-1952 handles
one level and opposite pairs. At _hidden.py:1453-1593 the fixed-arm difference uses
w = within-fold normalized weight divided by fold count K. Combine surface curves as
sum_j g_j D_ji/(K n_fold), sum inside each unit then take the Euclidean norm s.
For arm a use h_ji = policy chance there, mass w_i |sum_j g_j h_ji| and
L_ji = w_i g_j h_ji / bounded_chance_i. Sum L_ji times residuals across inputs on
positive-weight observed active followers, sum within unit, square and sum to get C_a.
Scan whole-tie prefixes by absolute summed L, mass/raw chance, and both prediction orders.
Use _qualifying_cuts (:458-505), counting distinct responding units. For each eligible prefix
take the opposite risk q or 1-q, or both endpoints if empty (:296-345). Replace fitted values
on that prefix with this risk under each policy, clip fold means to [0,1], average fold changes
and take the absolute signed combination d. For z the normal critical value the replay adds

    sum_a max(0, max_cuts{(q sum mass/z)^2, (d/z)^2 + I_empty 2ds/z} - C_a).

This follows by expanding ((d+zs)^2-(zs)^2)/z^2. For disjoint static arms it gives
the difference formula at (1,-1). For the exploratory natural component use natural chance
in mass, own-arm indicator in substitution and w_i g_j/response in L. Compare
_hidden.py:1077-1266 for observed_variance, which has its own PAR and fraction branches.
_cluster_bound at :399 is the identity. Cluster sums precede squares (:1269-1279).
influence.py:3085-3090 takes the larger of the legacy addition and gross less node variance.
Keep the fitted single-level special case including range-logit and the separate empty radius
(_hidden.py:1572-1592), and fitted PAR and ratio rules.

The triangle inequality on gross norms cannot bound this expression from net additions.
Even before credit, the other arm can have zero addition and nonzero noise. For d=.1,
s=.099 instead of zero, the empty term grows from .00260318 to .01270540.
Subtracting credit also destroys subadditivity. In abstract units let signed movement be
g1-g2 and one credited total g1+g2. Both positive-part differences of squares on the axes
are zero, but at (1,-1) the result is 4. This is algebra, not a fitted example.
The actual small12 draw 0 mean needs .0000302933 after credit against .0000181065
from the marginal formula. Its arm 1 maximum .0000466029 pays .0000163096 once.
Equal weights and singleton units already refute a universal bound. Repeating identical
records across splits preserves the failure. Neither diagonal inflation nor cross terms
can encode every gradient. Here A(1,1)=4 A(.5,.5)=.0001211732 and A(1,-1)=.0001211297.
Their sum exceeds twice the sum of axis additions .0001448523, violating the parallelogram
identity. Keep results.py:849-881 and document the limit. multiplier.py:1542-1564,1834
standardizes curves before additions and uses reported errors for widths.

## Feasibility and the stop

The oracle replaces each candidate risk with the known conditional Q on its rows,
dropping the worst-case mass floor while keeping cuts, noise, credit and interval machinery.
It too linearizes the function. On small12 draw 0 it needs .0000246245 for the mean.
On 400 paired draws mean hits are 336,368,382,376 in order BASE, triangle, replay, oracle.
Exact 95% Monte Carlo intervals are [.8003,.8745], [.8889,.9446], [.9298,.9731],
[.9120,.9612]. Replay gains 14 over triangle with no losses. Mean widths are
.02042,.02408,.02670,.02561. Replay costs 4.3% over oracle. Ordinary law 0 gives 77/80
for all four and width .02626. These pilots distinguish large failures, not calibration
within a few points. No confirmatory coverage claim follows.

Hardest three inputs from attack.py and log.py:

1. Law 2 draw 2 has 0/504 responses in the focal cell. Risks .412550 and .156999 give
   log RR .966119. Truth log(.03/.155)=-1.642228. The actual change is -2.608347,
   the tangent change -.914549. Triangle lower limit -1.204703 and replay -.265342
   both miss. Fitted log limits [-2.185822,4.118060] cover. In 80 draws the hits are
   47,59,48,47 and fitted 79. Replay's exact 95% interval [.48438,.70799] is far
   below fitted [.93231,.99968] despite mean widths 32.0035 vs 7.43119. A smooth
   function plus M times the squared distance to the fitted vector has identical
   value and gradient there and arbitrarily different movement elsewhere. No gradient
   alone recovers that movement. ratio() uses moved links and gradients
   (results.py:3008-3016, _hidden.py:1563-1569). The tangent oracle fails too.
2. Small12 draw 0, every thirteenth weight zero, clusters of four, (1,-.99):
   addition .00010824256 vs .00011474215 iid, stable after serialization, reversal
   and scaling weights by 37. Unweighted widths at (1,-.99) and (1,-1) are .060424
   and .060551. At (1,.01) and (1,0) they are .048133 and .046858 with the latter
   using fitted range inference. Three splits change the mean's deciding variance
   from draw 3 to 2, .0000293454 to .0000598034 before leverage. Two average the
   middle two, .0000293460 to .0000597058. Add within draw before taking the median
   of variance plus squared displacement (influence.py:6549-6557,6889-6899,
   estimators/base.py:169-212,1353-1384 under src/cleverly).
3. Split controls by parity on small12 draw 0. Slopes (1,-.5,-.5) give triangle
   width .054264 vs replay .060872. Split treated instead on law 2 draw 0 and
   average those two separate levels. Width falls from 2.072894 to .905076.
   These are deterministic relabelings for stress checks only.

## Decision and limits

The narrowed option would keep the point and interval and repair the tangent only.
Alternatively require finite moves of the actual function, which needs an owner decision
about domains, extra callback evaluations and undefined slopes. Do not infer the function
from its gradient. No new option or caution. Until decided, leave BASE intact.

The point fit already saves surfaces, unit IDs and policy records (estimators/tmle.py:12782-12806,
13771-13810,13904-13916,14519-14520 under src/cleverly). The example serializes to 59736 bytes.
Replay needs no extra saved arrays. One-step targeting and DRTMLE both produced records.
Longitudinal and survival callers of smooth_contrast have no such point surfaces.
Preserve the omission reason on unsupported routes. On X413 b00451381a results.py:1154-1178
and influence.py:3380-3389 distinguish _missing_drop from policy loss. A complete MAR payment
would clear only the corresponding _DROPPED_REASON in _inherited_flag and reset _missing_drop,
without creating hidden-variance cautions or erasing policy reasons.

Pilot CPU 46.94+9.41+8.29 seconds (.018 hours). No study launched. Stop at step 5
precedes the committed-row audit, confirmation design and plan. No rerun verdict.
No full checks of refits, constant outcomes, band delivery, transformed callbacks or
merged cautions. No external source used. The scripts are numerical probes, not production
implementations. In particular they assume the binary laws, finite positive raw chances
and no additional node supplement in the comparison. No test of a new interval has shipped.
