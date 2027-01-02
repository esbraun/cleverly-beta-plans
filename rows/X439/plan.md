# X439 · Mixed policy and odds tilt
## 1. Scope
At e42b16560 reproduce evidence/policy.py. Restore an existing parametric
g-formula estimand. No new simulation law, inference term, deciding rows,
warning, status, support label, caution or reason code. Under cautions §§4–5
this is diagnostic plumbing. No screen or study. Keep all gates and floors.
## 2. Trace and anchors
Paths below are in longitudinal. Trace with rg 'with_tilts|cumulative_numerator|node_ratios'.
estimator.py:9343 resolves declared tilts before fitting LTMLE or the sequential
baselines. Estimated ones refuse. SDR:14864 refuses either. IPSI:386,590
in ipsi.py attaches each mechanism before recursion and cancels its own factor.
Discrete survival uses the estimator's resolution before its algorithm.
Continuous time survival/longitudinal.py:586 refuses a tilt.
ParametricGFormula retains the declaration to simulate on evolving histories
(gformula.py:2087–2154). Its diagnostic plan lacks the density at :2647,
then estimator.py:5328 also needs it for modified policies. regimen.py:1183
guards that read. sequential.py:553 skips uncancelled tilt denominators.
Check these routes, including refusals and secondary calls, in the report.
## 3. Repair in order
1. At the g-formula dispatch after mechanism and modified-policy fitting,
   attach only plans with both a policy and tilt via ipsi.tilted_plans
   (Plan.with_tilts). Keep the factors for simulation, the fresh mechanism
   on each refit, and the attached plan for node_ratios.
2. In diagnostic assembly treat attached nodes as policies like LTMLE
   (clear node_factors on a diagnostic copy). Include observed treatment
   in the product opposite q. Never replace an unavailable diagnostic with
   evidence of overlap. Keep tilt-only and no-tilt execution unchanged.
3. Trace other entry points and use existing structured refusals if an
   unsupported mixed request leaks a bare error. Do not widen other estimators.
## 4. Checks
On BASE first run the two-order regression. Enumerate a binary panel with
P(A)=1/3, P(L|A)=1/4+A/2, P(B|L)=(1+L)/3, and an outcome depending on
all three. Use exact cell frequencies and a Cartesian grid of midpoint
uniforms for the simulation. Fit saturated or cell-exact models. Compare
with the hand sum over A,L,B and LTMLE given those natural probabilities.
Use a non-natural stochastic policy and odds multiplier 2. LTMLE with an
estimated tilt must still refuse. Check numerator prefixes, denominators
and observed policy probabilities. Mutate the tilt density to unity, swap
the nodes and read a different time's mechanism. Revert each after failure.
Compare unchanged routes bytewise including warnings and statuses.
Probe missingness, censoring, strata, weights, clusters, repeats, survival,
modified continuous policies, dynamic rules, contrasts, MSM, planning,
bootstrap, persistence, retarget, replays and refutation where applicable.
## 5. Evidence
Count registered consumers from study definitions without drawing keys.
Record neighboring rows and tests, lint, types, static and memory checks.
## 6. Limits
No claim of equality for arbitrary fitted regressions or finite random draws.
No inference change. Stop on conflicts with the owner's rule.
## 7. Documentation
Describe the observed and simulated densities and limitations on the owning
page and in release notes. Check docs impact, prose, tiers and CI budget.
