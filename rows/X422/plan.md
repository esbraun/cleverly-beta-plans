# X422 — Document the outcome origin in AdaptiveIPTW
Rev 2, 2027-01-01

## 0. Sources read

Library d03e08fc926fbccc60215741d5f009a46d741ba5. Below, I means
src/cleverly/estimators/iptw.py, T means src/cleverly/estimators/tmle.py,
A means docs/technical-reference/adaptive-iptw.md. Plans 5e6a6b5afc7f33dd0170eb52f72b71cf4a1a9e6c.
Scope, evidence/shift.py, plan-report.md and decision.md give the original
witness and retry. independent-plan-review.md supersedes the original decision. Only X415 merged since rev 1, adding the battery and guidance. The cited implementation and study anchors are unchanged.
Use A:65–119,140–157,177–192,323–359 and docs/references.md:2896–2919
only for the repository account. WP302, the journal text and the external
implementation were unavailable. No firsthand attribution or parity claim.

## 1. Scope

S3. Ship the exact note in §7. Retain the targeted estimator and all current
values, intervals, warnings and refusals. No new refusal text, caller option,
default, label or caution. X415 gets the reason in §8. No estimator repair.

## 2. Rule and theory

For each arm use its existing indicator J, target Y, weights normalised to
mean one and bounded probability g. Let P denote the target law and N the
normalised weighted empirical average. Under consistency, conditional
exchangeability and positivity, ψ=Pμ with μ=E[Y|J=1,W]. For missingness
the corresponding observed event also needs the stated MAR assumptions.
The ATE subtracts the two ψ. Translating both potential outcomes by c
leaves that difference fixed.

Preserve I:755–768,793–828,1613–1614,1651–1693 exactly. Regress on g
among followers, solve along h=q/g, refit and check |N h(J−g)|/N|h|
per block with the existing denominator floor. Report N JY/g at the last
iterate. T:2459–2460 stays at 20 and 1e-10. Even with a translation-equivariant
regression, q+c changes h to h+c/g. A zero q score does not set N J/g=1.
Even holding g fixed, the ATE would move by c times the difference of the
two estimated masses. Re-tilting also changes g. No direction or global bound
on the move follows from a finite sweep.

The source as described in A:116 uses one logistic fluctuation. For a frozen
direction h the score solved is N h(J−g), leaving N(q/g−h)(J−g) if evaluated
with final q/g. BASE instead iterates. The separate one_step subtracts the
initial score, so translation cancels algebraically for an equivariant arm
regression. Do not conflate these three operations or promise equivariance
for arbitrary learners. Joint calibration stays excluded: row.md limits the second turn to centring.

Write F=q+J(Y−q)/g, p=P(J=1|W). Then
P F−ψ=P[(p−g)(μ−q)/g] by conditional expectation. BASE equals N F plus
its final score. Centring by observed weighted mean m gives m+N J(Y−m)/g,
exactly N F plus N(q−m)(J−g)/g with q restored to original units. This
identity is samplewise even for random m. No new uncertainty term is
discarded by the identity. A negligible score still has to be shown.

At a limit q0=E[μ|p], expand the drift into P[(p−g)(μ−q0)/p] plus
terms bounded under positivity and bounded μ−q0 by a constant times
||p−g||² + ||p−g|| ||q−q0|| (L2), by subtracting 1/p and Cauchy–Schwarz.
The linear term vanishes under H1 (μ=q0) or H2 (g a function of p), by
conditioning. With a declared p the in-sample tilt stays a function of p
within each block for a fixed fitted rule. With folds the repository's path
regularity caveat remains. If drift, score and empirical replacement
(N−P)(F−F0) are little-o in probability of 1/sqrt(n), subtract ψ and apply
the independent-unit CLT to F0. This gives root-n with curve F0−ψ,
multiplied by the normalised weight or summed by cluster as appropriate.
This is conditional for either loop and requires the residual check above
for a frozen fluctuation. Fixed tolerance alone is no asymptotic guarantee.

The population equation is doubly robust for p or full μ, not generally for
a correct reduced q with wrong g. Neither loop establishes doubly robust
inference. The full curve μ−ψ+J(Y−μ)/p pairs with a score by conditioning
to give the derivative of the W average plus the conditional outcome
derivative, with zero treatment component. At g=p the reduced curve adds
(1−J/p)(q0−μ), conditionally orthogonal to that full curve. Excess variance
for one unweighted mean is P[(1−p)(q0−μ)²/p]. Efficiency therefore holds
under H1 given the expansion, with no general improvement from centring.
Keep I:1128–1165, including estimated_mechanism_plugin for estimated keys
and the complete ey_obs exception. No broader theory is needed for a note.

## 2a. Early challenge

1. Can it work? The previous frozen true reduced regression on the scope law
used v=W1−W2/2 and a+0.8v+0.8+0.16v², since W1 and W2 have conditional
means 0.8v and −0.4v and Var(W2|v)=0.8. With identical bounds and 20
rounds the +7 gap fell from 0.01888 to below 1e-14, enough for 1e-7.
That checked translation only. The earlier score miss at 20 was not a veto.
See §5 for the reviewed comparison.

2. Routes. All numerics untouched. References to tests below are under
tests/unit/test_adaptive_iptw_*.py, with suffix and line. They describe
existing coverage, not a claim to have run the suite.

- Direct and study entry (study.py:9802–9803 under src/cleverly), declared
  and estimated, both forms, ratios and range guards I:1882–1922, covered
  by api:88,107,444, exact:162,679 and probes/public.py.
- Deterministic regimes use followers. Stochastic keys use density times Y,
  so a shift adds a row-dependent density times c, not c per key. Composite
  treatment and response, natural course, and policy sums I:1472–1564,
  1770–1845,2060–2098 stay unchanged. See regimes:246,434,490,808.
- Strata use separate score blocks. Weights enter scores and means, clusters
  sum curves. See regimes:506,536 and exact:468. On probes/routes.py, +7
  changed a clustered ATE by −0.00252646. Reversing rows and replacing
  removal of 30 rows by zero weights each moved less than 5e-15.
- Folds tilt the training slabs and production designs together (I:830,
  1586–1594,1671–1687). Repeat aggregation T:7068 and retarget from
  cached nuisances I:1713–1734 are untouched (repeats:213,315,330,
  truncation:230). Three folds and three repeats gave −0.00976068.
  Refit checks remain at repeats:789. Bootstrap is refused by R10,
  I:239–246,409–412, refusals:255, before T:12940 can run.
- Empty training classes retain the refusal I:885–905. One-value cells
  I:2015–2037 retained constant_arm_cell_plugin despite a +0.01445936
  point move. Unsolved scores retain I:1867–1879. All 12 route probe
  results round-tripped with identical ATE (api:321, I:2453–2475).
  The mapped 4Y gap was below 2e-15 on that draw.

3. Hardest inputs, in addition to the public translation in §7.

- CN draw 25. BASE took 4 rounds. Centring stalled at 1.861e-10, no bound
  hits, last 20 updates exactly zero. Absolute score 9.433e-13 divided
  by scale 0.005069 explains it. The inner Newton check accepts 1e-12
  (src/cleverly/fluctuation/iterative.py:1719–1731, mechanism.py:471,652
  in the same folder). Diagnostic inner 1e-14 alone solved in 5 rounds
  at 2.203e-12 relative and moved the point only 2.16e-11. This is a real
  warning difference, not evidence of material bias. No solver edit.
- Declared n=600, probabilities 0.164–0.894, outcome 1+0.002Y. BASE solved
  in 6 with ATE 0.00228066. Subtracting its mean gave 0.00226633 and
  ConvergenceWarning at 1000 in the public API. The ATE needs no add-back.
- Declared n=200, o=2, follow-up draw 170. Squared errors 0.58901 vs
  1.91214 with 9 vs 6 final bound hits. The follow-up RMSE slightly
  favours centring overall. A large paired loss does not decide the row.

4. Recheck the note if the public witness fails or the tilt changes.

## 3. Code

No library code or public interface changes. Keep all solver defaults, stored
curves, diagnostics and existing method selections. Do not implement the
prototype. Edit only the invariance battery and documentation, including the Next release note.

## 4. Tests

Replay probes/public.py at BASE and before merging. Require both unscaled
origin fits to solve and agree with §7 within 0.0001 per displayed value.
A mutation that subtracts the sample mean before both arm fits would erase
the gap. Keep the independent first-step, nonzero fixed-point and sign
controls in exact:90,102,315. No changed term, new wording test or new
snapshot. Check the rendered section and link to it from X415's reason.

## 5. Studies and decision

The independent comparison supersedes the earlier decision rule. With scaled
directions and a cap of 200 rounds, 12 designs used 500 fresh pairs each
(250 at n = 5,000). Neither method consistently wins on error. With weak
overlap and estimated probabilities, centring increases bias. At n = 200
RMSE falls from .413 to .395 while bias rises from .139 to .191. At
n = 1,000 RMSE rises from .214 to .225 and bias from .044 to .070.
Centring takes more rounds. With good overlap at n = 200, 31 versus 161
declared and 13 versus 104 estimated fits passed 20 rounds out of 500.
Coverage differed by at most .02 in these comparisons.

The ordinary failures came from the inner absolute tolerance of 1e-12
against a relative outer criterion. Scaling eliminated all four centred
misses in 160 CN draws. Weak-overlap misses remained for both methods.
X429 owns the solver. Joint calibration showed no consistent error gain
either. Keep the shipped values and document the choice of origin.
See independent-plan-review.md and independent-review/{pairs,inner_tolerance,joint}.py.

No new comparison or simulation. Counts below are historical.

Committed rows at tests/studies/evidence/registry.py:1198–1201, counted
from tests/canonical by probes/count.py. Columns are library summary,
properties, equivalence and agreement rows. These overlap, not distinct fits.

    adaptive_iptw                          3 123  0  0
    adaptive_iptw_pairing                 94   0 94 94
    adaptive_iptw_regime_missing_crossfit  3   6  0  0
    adaptive_iptw_repeats                  3  29  0  0

A change only to targeting would expose 78 of 103 library summary rows,
130 of 158 property rows excluding explicit one_step and untargeted labels,
and 69 of 94 pairs in each comparison table. These are candidate rows by
name, not measured movements. Shared diagnostics can also read targeting.
Lean checkout lacks replicate files for counting individual changed draws.
This plan moves zero rows. Under docs/development/method-benchmarking.md:680–699
neither fix nor invalidation applies. No recorded-before entry, study, new
comparator, calibration gate, red-cell disposition or rerun. Budget 0 hours.

## 6. Plots and assessment

All plots, assessment, validation, refutation and sensitivity operations
unchanged because no computed or saved field or refusal changes. No new
class, method, engine, target, estimand, support value, KINDS or matrix entry.

## 7. Docs

Insert after A:98 before contrasts. Link here from docs/development/releases.md.

> **Changing the zero of a continuous outcome.** Adding a constant to every outcome
> leaves the causal ATE unchanged but can move the targeted estimate and its interval.
> Even if each arm's reduced prediction increases by 7 when you add 7, the tilt
> direction changes from $Q_r/g$ to $Q_r/g + 7/g$. Solving that score does not
> force each arm's inverse weights to sum to the same total.
>
> In one simulated sample of 600 people with declared treatment probabilities and a
> true ATE of 1, adding 7 moved the estimate from 1.1533 (95% interval 0.8333 to
> 1.4718) to 1.1434 (0.8170 to 1.4663). Both fits converged. In simulations with
> declared probabilities, the change was typically about 0.05 standard errors and
> reached about a third of a standard error in small samples. The estimate can also
> move with fitted treatment probabilities.
>
> Choose and report the outcome origin before fitting and keep it fixed when
> comparing results. If the ATE estimate must stay the same when you add a constant,
> use `form="one_step"`. This works provided each arm's reduced regression shifts
> its predictions by the same constant.

No X422 entry in docs/roadmap.md at BASE. No roadmap edit.

## 8. Order and dependencies

In tests/unit/test_estimator_invariances.py:77,307,358,1091 replace only
the targeted iptw Y mark and its drift signature with a reason in OMISSIONS.
Use SWZUA. Explain the single Q_r/g score and link A#the-estimator.
Keep the targeted 4Y control at tol=1e-12 and max_iter=1000 and require
the same battery's shift to pass for form="one_step". Switching that case
to targeted must fail. Check the rendered note and run the battery,
AdaptiveIPTW tests, static tier and docs checks. No new study.

X385 (2f0ed822f) owns one-value checks. X396 (b825d47a0) is already in
BASE, including I:2072 policy records. Its old plan is absent at this pin.
X413 (be5b42774) reads convergence and contrast information, I:2293,2306,
rows/X413/mapping.md:35,51. Preserve not_solved and thin_data/few_rows
routing. Origin dependence alone triggers neither. No new label work.

## 9. Open questions

None. Retain S3. The observation concerns finite samples.
