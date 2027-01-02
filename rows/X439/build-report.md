# X439 · Policy and odds tilt

## Open questions

No decision on a threshold or support label is needed. X413 and X414 branch blobs
are absent from the lean clone. History confirms changes to longitudinal/estimator.py
and sequential.py on both, none to gformula.py. Recheck the join around
_SequentialEstimator._fit_draw, _draw_status, _parameter_status, _support_of and
Mechanism._cumulative_with_unbounded. Exact function overlap is unverified.

## Plan and scope

The plan and build use e42b16560. No intervening merge or count drift.
Earlier relevant changes include X137 (blockwise g-formula and memory accounting),
X166 (model diagnostics), X345 (constant nodes), X382 (positive-weight IPSI)
and X407 (declared tilts on fold policies). The last is upstream of this dispatch.
No change to a gate, floor, seed, law, label, caution or existing test.
The diagnostic copy clears tilt factors only after computing masks so the tilt
still retains every present treatment. The estimate and its curve use the original
simulation and score equations. No new deciding rows or variance terms under
cautions §§4–5. No study or screen.

## Change

Paths in this section start in src/cleverly/longitudinal.

- estimator.py:489,5319 calls ipsi.tilted_plans for each mixed plan after the draw's
  mechanism and modified policy numerators are fitted. ipsi.py:121,161 and
  regimen.py:813 attach the observed-history law. A tilt by itself still has no
  policy numerator. The attached plan also reaches node_ratios for dose policies.
- gformula.py:2646 treats the attached density as a policy for the diagnostic
  product. sequential.py:553 would otherwise skip its natural probability. The
  cumulative numerator multiplies observed q at the tilt by the other node's
  observed probability or whole continuous density ratio. A missing treatment
  contributes zero. Censoring remains in the denominator and masks.
- gformula.py:2087–2154 draws on simulated histories. _regimen_fit reads the
  product for the clever covariate and the saved diagnostics after computing
  the estimate and curve. Changing that product cannot repair a wrong simulation.
- docs/technical-reference/parametric-gformula.md:96 and
  docs/user-guide/longitudinal-estimators.md:574 explain the two histories.
  The release bullet is in evidence/build/handoff.md pending a merged PR link.
  No released version was edited. No new source module needs mapping.
  The new test imports no study and defaults to every interpreter.

## Route audit

Evidence in evidence/build/scope.txt, routes.py and routes.txt. Numbers for
the unchanged routes below refer to BASE. Both time orders were exercised.

| Route | Outcome |
| --- | --- |
| ParametricGFormula, stochastic policy | BASE failed bare at regimen.py:1183. Both orders now agree with exact integration. |
| Modified policy on a continuous dose | Runs. The shift ratio agrees with the standalone policy, including with final censoring. |
| LTMLE and sequential g-computation and IPW | Declared law runs. estimator.py:9343,15523 attach before recursion. Estimated tilt clearly refused because its mechanism term is missing. |
| SDR | estimator.py:14864 refuses either law before reading a numerator. |
| IPSI | Both laws run. ipsi.py:386,590 attach before recursion, :324 multiplies the non-tilt numerator separately. Modified policies refuse at estimator.py:15276. |
| Discrete survival | G-formula runs. LTMLE resolves declared tilts before hazard.py:2610 or hazard_backward.py:1429 where enabled. |
| Continuous-time survival | survival/longitudinal.py:583–597 rejects stochastic policies, modified policies and odds tilts. No sequential numerator. |
| Known dynamic rule and tilt | Runs without a stochastic policy numerator. |
| G-formula contrasts and fit plan | Both run. Planning counts models at estimator.py:11621 without simulating. |
| G-formula MSM, repeated splits | Both clearly refused. A working model needs another estimator. This fit is in sample. |
| Clusters, weights, censoring | Runs in both orders and policy types. Raw missing Y raises DataError directing the user to final censoring. No strata keyword on this interface. |
| Bootstrap, loaded result, refit, subset refuter | Three bootstrap draws, serialization, full refits and subset calls run. Saved summaries, estimates and statuses agree. |
| Retarget and replay | No fluctuation to retarget. Truncation replay refuses explicitly at estimator.py:17323 because the estimate divides by no mechanism. |

## Exact checks and mutations

tests/unit/test_gformula_policy_tilt.py:18–82 duplicates the cell law across W.
A has probability 1/3, L has probability 1/4 + A/2, B has probability (1+L)/3.
The conditional outcome mean is .1 + .2A + .2L + .3B. Cell frequencies give the
saturated natural fits. The tilt q=2g/(1+g) maps 1/3 to .5 and 2/3 to .8.
For each a,l,b multiply q1(a) P(l|a) q2(b|a,l) by the outcome mean and sum.
Linearity reduces this to the same expression at the three marginal means.

| First, second | E[A] | E[L] | E[B] | E[Y] |
| --- | ---: | ---: | ---: | ---: |
| Tilt, quarter | .5 | .5 | .25 | .375 |
| Quarter, tilt | .25 | .375 | .6125 | .40875 |

The 4 × 4 × 20 midpoint grid integrates each conditional draw exactly.
In-sample saturated LTMLE given the same natural probabilities agrees because
the cell residual sums vanish and its backward averages integrate the same law.
Estimated tilts refuse on LTMLE. Different model restrictions, cross-fitting or
finite random simulation need not reproduce the equality.

- test_policy_beside_tilt failed on BASE twice. mutations.py set the tilt
  numerator to one, reversed the declarations, then read the opposite time's
  propensity. Both orders caught each mutation. Unity broke 1440 and 720
  prefix entries, wrong time broke 600 and 300, and reversal moved the mean.
  Restoring each patch gave two passes at the end.
- test_shift_ratio_beside_tilt at :84 checks the non-identity shift against
  the same shift next to a half policy and the full product against q times
  the shift ratio. Both pass. The contrast triggered the existing simulation
  warning in each order. No existing test changed.

## Unchanged routes and registered cells

With PYTHONHASHSEED=0 and each checkout's own source roots, bits.py hashed
the raw estimate, curve, bounded and unbounded products, numerator, assignment,
simulation variance and clever covariates, plus the rendered estimates, status,
summary and captured warnings. Static, half policy, two tilts, early tilt and
late tilt matched in base.txt and build.txt. All five had influence_curve
status and no warnings. This compares selected output fields, not pickle bytes.

cells.py found no DynamicRegimen with a nested Incremental in g-formula study
sources. The listed helper calls also separate the policies from the broadcast
tilts in G1 and G5 and the width designs. Refuter tilts belong to IPSI. No
registered cell changes and no recorded-before entry is needed. This was
source inspection, with no study import by the counter and no study run.

## Status and warnings

On the same 720 rows, status.py found experimental with no row for all four
regimens. GLMs gave influence_curve, a flexible outcome learner gave
adaptive_baseline_plugin and estimated weights gave estimated_weight_plugin.
GLM and estimated-weight cases emitted no warnings. In the adaptive case
both mixed fits and the policy alone raised MonteCarloWarning. The tilt
alone stayed below the warning threshold. The existing simulation share
decides this warning per fit. No rule or threshold changed.

## Checks and limits

- The original shell ended when a history query was interrupted. The temporary
  directory disappeared. Both clones, the locked environment and plan were
  restored at the pinned revisions before editing. Import checks selected the
  corresponding source tree for each run.
- python -m tests.docs_impact --base e42b16560 --worktree --body-file handoff.md
  ended PASS with three unchanged page waivers. python -m tests.prose reported
  8 and 21 long sentences on the two pages. No new passage was flagged in
  the displayed findings. No full Sphinx build because the nox session installs
  the project and retrieves external inventories.
- CLEVERLY_TEST_TIER=static pytest -q -n 0 --dist loadgroup tests/unit ended
  2 failed, 12445 passed, 1 skipped in 365.84s. Both test_red_cell_ledger cases
  need continuous_time_longitudinal/longitudinal-rows.csv.gz absent by design.
- ruff check and ruff format --check excluded tests/canonical. All checks passed,
  3482 files already formatted. mypy found no issues in 418 source files.
- pytest -q tests/unit/test_gformula_policy_tilt.py ended 4 passed, 2 warnings.
- The search found 343 candidates. evidence/build/selection.txt names each file
  and marks 19 nearest. The static tier also covers reviewed-function scans.
  The study-design file exercises registered keys and was excluded.
- The 19-file run ended early at 213 passed, 9 warnings in 108.40s while
  testing learner retention. It reached the baseline memory guard, categorical
  IPSI declarations, mixed regression and g-formula rule support. Treat every
  later file in the ordered near list as unchecked unless named separately.
- Coverage is finite. The route probes exercised representative combinations,
  not every Cartesian product. They checked one subset refuter and a full
  refit, not every validation method. The continuous-time and targeted hazard
  boundaries were traced in code. No claim about empirical interval coverage.
- The focused pytest run on test_parametric_gformula, test_longitudinal_mixed_node_sites
  and test_longitudinal_memory_guard ended 323 passed, 15 warnings in 221.15s.
  No unexplained failure required a BASE rerun. No test was weakened.
