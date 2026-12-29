# Verdict — Revise before building

**1 blocker · 3 major · 0 minor · 4 rows with no finding**

| Row | Verdict |
|---|---|
| X363 | Major — The repeated-replay test can pass without exercising a component. |
| X365 | no finding — The current fallback already repairs the reported refusal. |
| X366 | no finding — A headline estimate and its interval can be invalid. Correctly removed. |
| X368 | no finding — All five writers need the repair. Keep outside the study-file allowance. |
| X373 | Major — The lock order is right, but the restoration proof misses thread-local pools. |
| X377 | no finding — The proposed cell enumeration matches the fitted mechanism. |
| X378 | Major — Another generated suffix escapes the proposed check. |
| X379 | Blocker — A failure-only retry can change an already successful fitted result. |

## Findings

### X379 — Blocker — Remove from Batch N

**Place.** `learners/parametric.py:162–205,277`, `learners/super_learner.py:554–609`, `inference/bootstrap.py:989–1013`.

**Reason.** Leaving the successful Newton path untouched protects a converged individual solve, down to its last bit. It does not protect a successful enclosing fit.

`SuperLearner._cross_validate` drops candidates that raise on a fold. The bootstrap drops failed replicates. Recovering a previously exhausted mechanism can therefore change a candidate set, predictions, a point estimate or an interval on a fit that already returns. The plan recognizes the resampling problem but leaves it to a finite comparison after admitting the row. The candidate-dropping path supplies an independent counterexample to that admission rule.

The private exception subtype also changes an observable failure diagnostic. The candidate failure text records `type(error).__name__`. Propagating the original new subtype after an unsuccessful retry would change that text even when the candidate still fails.

The proposed centring preserves the polynomial model mathematically. The existing singularity check and the proposed original-basis check are useful safeguards. Neither the small centred score nor the one separating example proves that complete and quasi separation remain refused throughout the recovery path.

**Smallest change.** Separate X379 for numerical review now. Retain the failure-only approach for that review. Add a candidate that fails on one validation fold while another candidate succeeds, and a successful parent with a previously failed resample. Force recovery in each and observe the enclosing result. Preserve the public failure type. Require complete and quasi separation controls through the actual retry, including zero-weight counterexamples and the original-basis conditioning check.

The ordinary mechanism, outcome and two EP solves remain necessary bitwise controls. Their agreement alone cannot establish result neutrality.

### X378 — Major — Check the expanded fold names

**Place.** `interventions/fitted.py:206–242`, `estimators/_tuned_policies.py:989–1007,1073–1085`, `estimators/tmle.py:3684–3719,9129–9155`, `interventions/policy.py:4580–4582`.

**Reason.** There are two naming stages. The plan covers the reported `, fold average` and `, stratum caps` suffixes. The expanded policies also receive ` [fold 1]`, ` [fold 2]` and so on.

A fitted policy named `x` beside an ordinary policy named `x [fold 1]` has distinct raw names and distinct reported names. Its expanded names collide. A fold-average tuned cap has the same problem. The fitted-policy preview does not construct those objects. The fit can discover the duplicate only after calling the policy or fitting the tuner.

There is a second gap in the proposed placement. `_check_policies` calls `refuse_tuned_compositions` only for data-dependent declarations. A stratum-alias check confined there misses ordinary policies named `x` and `x][S=0` in a baseline-stratified report containing `ey_policy[x][S=0]`.

**Smallest change.** Check the reported policy aliases on the common policy path, including ordinary declarations. Separately check the expanded names against the realized fold count before any tuner or fitted-policy call. Preserve the existing mass, composition and memory refusals, and avoid rejecting a suffix for a fold that does not exist.

Add both declaration orders for the expanded collision, for fitted policies and tuned maps, with zero-call spies in preview and fit. Add an ordinary-only stratum collision and a valid out-of-range fold suffix. Keep the proposed longitudinal and working-model tests.

### X373 — Major — Prove restoration on the threads that changed the pools

**Place.** `learners/_threads.py`, particularly `_before_fork`, `_acquire`, `_release` and `thread_limit`. See also `tests/unit/test_thread_limit.py:312–366`.

**Reason.** The proposed controller-lock-then-state-lock order agrees with `_before_fork`. Holding both through selection, application, root installation and stack insertion closes the stale-controller race. Deferring explicit refresh while the stack is occupied is necessary too.

The proposed restoration proof is incomplete. The module itself documents that OpenMP counts can be thread-local. On an out-of-order exit, `_release` reapplies the surviving limit on the departing thread. The last thread restores the first thread's root snapshot on its own thread. A shared fake pool can pass every proposed restoration assertion while the first thread retains a changed OpenMP count, or the second receives the wrong original count.

The stale, corrected and explicitly refreshed numerical runs establish a separate reason to remove X373. A count-dependent learner can change the fitted estimate.

**Smallest change.** Keep X373 separate. Retain the proposed atomic installation and two-controller race witness. Add a thread-local fake pool alongside a shared pool, initialize the entrants with different counts, keep both threads alive, and read each thread's own counts after its exit. Exercise exceptional and out-of-order exits. Distinguish any existing thread-local restoration defect from the late-discovery repair before claiming restoration.

### X363 — Major — Make the replay witness non-vacuous

**Place.** `inference/influence.py:5832–6037`, `longitudinal/estimator.py:15728–15770,15809–15819,15922–15939`, `tests/unit/test_longitudinal_truncation_refit.py:517–563`.

**Reason.** `median_estimates` constructs a new estimate without `components`. On two repeats, `_curve_estimates` labels that median. The individual `_refit_bound` results take `_replayed_history_labels` only on the single-repeat path. The fitted-replay equality check explicitly removes components before comparing.

Consequently, a loop over the two-repeat median's components can succeed without inspecting anything. A missing component pass can also escape the ordinary fitted-replay equality check. The existing 19-versus-27 witness checks the top-level sparse status and evidence, which already change correctly.

**Smallest change.** Require an actual two-component bounded contrast before testing the single-repeat replay in both directions. Compare its nested support records directly, including at the fitted bound and after save/load. For two repeats, explicitly inspect the retained draw copies and their restored records through `_own_estimates`. Assert the existing component-free median behavior separately. Do not manufacture median components to make a test possible.

Keep the proposed one-sparse-side witness and the parent-support mutation. The frequency bootstrap is a numerical control only.

## Checks supporting the other verdicts

- **X365.** `inference/results.py:629–651,1173,2214` already handles mixed withheld and shown inputs in both contrast builders. The existing regression at `test_cumulative_bound_omission.py:753–798` exercises both variance routes. Neither proposed change to `reads_refits` is needed. Explicit membership would be preferable to inventing a prior status if records were required, but would change the present diagnostic calculation. The proposed bypass mutation is the right replacement for the obsolete mutation. Preserve the out-of-range exception in `refit_withheld`.
- **X366.** `estimators/tmle.py:11448–11478` avoids solving a zero-mass fold but retains its record. The ordinary fold-report path still evaluates it, and `_average_over_folds` admits a present `NaN` value. At line 10368, `cv_evaluation=True` promotes that result. `influence/influence.py` is not involved in choosing the headline. `inference/influence.py:3576–3582,3675–3691` permits inference under `influence_curve`, so the experimental support label does not withhold the invalid interval. With evaluation off, the reported ATE uses the pooled estimate, while the side report remains defective. Baseline-stratified fold targeting already refuses. Choosing a different fold average requires a statistical decision.
- **X368.** The four named writers and the continuous-survival writer all serialize configurations containing an immutable set. The proposed shared encoder addresses all five. Separate checkpoint roots matter because `tests/studies/evidence/replication.py:282–296,618–635` does not include configuration generation in the checkpoint identity.
- **X377.** `longitudinal/sequential.py:1945–1948,3656–3674` supplies the unweighted risk set for cell construction. `validation/_learner_longitudinal.py:746–781` reconstructs those cells from the narrower positive-weight set. Both `node_ratio` and `validation/_weight_longitudinal.py:_mixed_members` consume that reader. The local repair reaches both while preserving the weighted moments. The categorical frequency bootstrap excludes mixed visits.

## What I could not check

This was a read-only source and targeted test-code review. I did not execute the probes, tests, mutations, concurrent schedules, serialization round trips or numerical comparisons. The numerical values and processor-dependent failures quoted in the plan therefore remain independently unverified. No repaired implementation was available to compare against the baseline.

I also could not establish whether the separate build authorization permits edits under `tests/studies`. The plan explicitly excludes them, so I assessed X368 under that restriction.