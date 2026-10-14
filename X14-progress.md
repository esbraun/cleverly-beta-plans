# X14 progress (cloud session njvfas)

Work branch `claude/project-thread-njvfas` in both repos. Plan: `X14-plan.md` rev 2 with the
screen's S-mono steps 5-6. X4 is not merged, so the SDR isotonic hook and the S-sdr cell wait
for it (the plan's own ordering).

## Implementation (cleverly-tmle)

| commit | content |
| --- | --- |
| earlier commits | parts (a), (b), (c): `longitudinal/hazard.py`, the API, refusals H1-H11, replay, nuisance rows, statuses, exact-law tests and mutation controls |
| 87d4a574 | empty hazard cells held at exactly zero; isotonic tests |
| 61686e52 | W1 witnesses (`tests/unit/test_survival_monotone.py`) |
| (e2e) | `tests/e2e/test_hazard_survival.py`: the study path with three arms, two causes, a policy, weights, clusters, two folds |
| (RMST) | `TestHazardRmst` in `tests/unit/test_contrast_conveniences.py` |
| 95c27a16 | study H `point-survival-hazard` declared (survtmle `method="hazard"`) |
| fdc7df70 | study C `point-survival-curve` declared (tmle3 `tmle_survival`, new image) |
| 3470ce38 | study X `point-survival-curve-crossfit` declared (no comparator) |

No study is registered in `tests/studies/evidence/registry.py` yet. Registration lands with the
committed artifacts, because the method-evidence gate reads them.

## New rule found during implementation: empty hazard cells

A cell (node k, arm a, cause j) is *empty* when it has followers at risk with positive weight
and none of them has a cause-j event.  Its maximum-likelihood hazard is 0, a logit of minus
infinity, and every finite logistic fluctuation leaves it there.  Clipping it to the logit
bounds instead made the one-step walk stall on seed 36 (n = 400): the walk could not move a
cell it was also holding at the clip.  The fit now holds an empty cell at exactly 0, and any
target that reads one gets `constant_node_plugin` (the X13 rule, one sentence added to its
reason).  Witness and mutation control: `tests/unit/test_hazard_empty_cells.py`.

## Full hazard cells (implementation review F1)

A cell is *full* when its followers at risk all have an event.  Its maximum-likelihood all-cause
hazard is 1, and clipping it stalled both algorithms (the review's probe).  The fit now holds the
all-cause hazard at exactly 1 (`HazardState.full`), every ratio over the survival is zero where
the survival is zero, and a target that reads the cell gets `constant_node_plugin`.  Witness and
mutation control: `tests/unit/test_hazard_full_cells.py` (n = 400, seed 1, every arm-1 follower
fails at node 2).  Both algorithms converge on it.

## Implementation review remediation (`X14-impl-review.md`)

| finding | resolution |
| --- | --- |
| F1 full cell stalls | held at one; new rule above |
| F2 runner `transform_data` | `as.data.frame(data)` |
| F3 runner field names | reads `updater$step_number` and `updater$epsilons`; `stop()` listing `names(updater)` if either is NULL; the record line is checked to be one string |
| F4 isotonic cell never binds | declared on the merits, not for study time: the binding share is about Phi(-sqrt(m)), m the expected observed events at the later node, so a projection binds often only where a node has almost no events and Westling Theorem 2 does not apply (`_x14_iso_binding.py`/`.log`: arm-1 node-2 hazard 0.02 binds 13.6% at n = 2,000 with 1.3 expected events). The cell checks that the projection leaves a regular curve's inference unchanged |
| F5 W1 degenerate | declared in the test docstring |
| F6 secant Newton step | declared as deviation 8; `test_the_maximum_likelihood_fallback_alone_repairs_a_wrong_hazard` forces the fallback on both exact laws |
| F7, F8 | documented in the isotonic section of the technical reference |
| F9 | M14 now spies on the coefficients of each step (positive control on the shipped walk, failure on the moving metric); M15's test-written mutation dropped, its softmax test kept as a positive control |
| F10 | the sufficient condition is now "one value-independent order shared by every horizon"; the unsupported claim is gone |
| F11 | the hold's override and the stratum floor are documented |
| F12 | recorded below |
| F13 | `RegimenFit.hazard` typed; the fast-tier cost and recomputation left as they are |

## Study design review (Opus high, before queueing; `X14-design-review.md`)

Remediated at cleverly-tmle df4aec8d:

| finding | resolution |
| --- | --- |
| B1 eleven 1,600-replicate calibration cells pass a correct estimator with probability about 0.8 | 4,800 replications each (pass about 1.00 in the review's simulation) |
| B2 survtmle at tol = 1/sqrt(n) never fluctuates on these laws | the runner passes tol = 1/n and maxIter = 100 |
| S1 saturated hazards fitted in sample have a zero initial score, so targeting does nothing | one-cause positive cells fit `AdditiveLogistic` (unpenalized, one indicator per level, correct and not saturated); two-cause cells keep the saturated hazard, the only correct choice there |
| S2 clustered IID control power about 0.98 | 4,800 replications |
| N1 control-limit units | relabelled in both design tests |
| N2 the untargeted necessity control cannot fail | declared in the H module docstring |

Budget re-measured (`_x14_budget_r2.log`, CPU-h with the 1.25 factor): H 3.33, C 19.06, X 12.82.

## Queue item 8 (R smokes)

C at df4aec8d passes: solved in all 42 fits, `maxit_bound` never reached, no printed errors,
3 to 29 nonzero steps, epsilon travel 0.003 to 0.049, IC-to-summary SE gap at most 4.4e-6.
H stopped: survtmle's `method = "hazard"` names its influence columns `D.j<j>.z<z>`.  Fixed at
cleverly-tmle 7c25b9ae, with a sign check; (a) is requeued.

## Process items (F12)

- Linear-remainder check: `PLAN-SCREEN-LINEAR-REMAINDER.md` found no exposure for X14, and the
  review's verified table agrees.
- Plan 2.3's inference-status kinds: replaced by the reading that IC intervals of a longitudinal
  fit carry no runtime licence; only the bootstrap kind is `None` for hazard and isotonic fits.
- Implementation started before X4 merged (against plan section 0), by the coordinator's
  assignment.  The SDR isotonic hook and the S-sdr cell wait for X4.
- Studies H, C and X must be registered, with committed artifacts, before the cleverly-tmle PR
  merges.

## Deviations from the plan

1. **S-mono cells are not declared.** The deterministic rule (plan 3.5, steps 2-4) has no
   feasible kappa.  `_x14_smono_rule.py` and `_x14_smono_kappa.py` compute the limit ICs:
   p(kappa) = 0.275 at kappa = 0.00518, where arm 1 has 0.37 expected observed events at node 3.
   The 15-event floor needs kappa >= 0.209, where p is about 1e-4.  Step 4 says report before
   the declaration and never redesign the law, so the S-mono calibration, isotonic and band
   cells are dropped.  The user chose to drop them on the decision card (2026-10-14).  Empirically, an iterated-mean curve with the
   declared GLM learners never decreases when node 3 has events; a decrease needs an empty node
   and penalized logistic learners.
2. **W1's per-horizon decrease is floating point only.** With empty cells held, the
   per-horizon hazard curve of the W1 witness decreases by a rounding error, not by more than
   1e-6.  The test asserts `< 0.0` and its docstring says so.
3. **Study X has a primary.** The plan says "properties only"; the module mirrors
   `point-treatment-survival-crossfit`, whose harness needs a primary: one-step five-fold fits of
   the survival scenario at visits 1, 3 and 5, 1,600 replicates, no comparator.
4. **Study C's comparator image pins glmnet 5.0.** The cloud cannot reach CRAN.  The sha256
   `f0b23da6...d2a0` is the one conda-forge's `r-glmnet` recipe records for the CRAN tarball.
   The Dockerfile checks it.
5. **Study C's runner is unexercised.** The cloud has no R and no Docker.  The A2 smoke (queue
   item 8) is the first run.  Points the smoke must confirm: `Lrnr_stratified` on `t` fits one
   glm per visit; `fitted$initial_psi` is the five initial survivals; `updater$steps` and
   `updater$epsilons` exist; the per-unit IC matches `fit$summary`'s SE; `maxit = 100` times
   `delta_epsilon = 0.01` covers the epsilon travel (plan 3.4).  A failed point is fixed in the
   runner before the declared run.
6. **S3 regimens.** The rule is `DynamicRegimen("rule", (d,), rule_kind="known")` with
   `d(W) = 1{W1 = 1}`, and the policy is `(1/4, 1/4 + W1/4, 1/2 - W1/4)` over the three arms.
   Exact bounds: 0.85084 (rule vs arm 0 at visit 3) and 0.76628 (policy).
7. **The M-node isotonic cell** is `risk_regimen[always @ t=2]` on `tests/discrete_law_survival.py`
   with cell-mean learners (truth 0.7578, bound 1.7352).  Its binding share is a diagnostic
   family, `isotonic_projection`, which states no verdict.
8. **Part (a)'s update is a finite-difference Newton step on the scores**, not Moore and van der
   Laan's (2009) eq. 13 maximum-likelihood step.  The MLE step is the fallback when the Newton
   step does not reduce the scores, and a fallback-only test shows it alone solves the exact laws.
9. **Full hazard cells are held at one** (section above), the mirror of the empty-cell rule.
10. **The `tmle3` runner was fixed before its first run** (F2, F3), so queue item 8 runs at the new
   head.

## Red-cell policy (declared before any run; in the module docstrings)

| red cell | owner |
| --- | --- |
| a band cell | `band-finite-sample` only if the shortfall-reading diagnostic reproduces; else `X14-finite-sample` |
| a clustered cell | `F28` |
| a paired row whose reading names a declared comparator convention | `X14-comparator-conventions` |
| any other red cell | `X14-finite-sample` |

No re-run uses more replicates, wider margins or a new law.

## Budget (replacement rule: measured time x declared replicates x 1.25)

Python, measured in the cloud on one core (`_x14_budget.log`):

| study | measured CPU-h | x 1.25 | plan estimate | within 1.5x |
| --- | ---: | ---: | ---: | --- |
| H | 1.85 | 2.32 | about 4 | yes |
| C | 4.57 | 5.71 | about 11 | yes |
| X | 6.89 | 8.61 | about 8 | yes |

Six fits per fit set at unpublished streams (replicates 10,000 to 10,005), `process_time` with
one BLAS thread, plus six primary replicates per study.  Study C's figure leaves out the
dropped S-mono cells.

R: measured by the queue item 8 smoke.

## Controls

`_x14_h_limits.py` and `.log`: both-wrong standardized bias 1.377 (iterative) and 1.379 (one
step), Monte Carlo SE 0.146; mechanism-correct targeted 0.068; plug-in 5.774.  Both clear the
margin at their replicate counts (design tests).
