# Review procedure for scaling and optimization

Use this procedure when turning a finding in the [scaling assessment](../scaling-assessment-2026-11-14.md)
into an optimization proposal. It supplements the [exploratory protocol](protocol.md),
[project process](../../guide/process.md) and [study rules](../../guide/studies.md);
those remain authoritative for implementation, scientific evidence and publication.
Keep the original benchmark records immutable. New comparisons get their own dated evidence
directory and pinned baseline/candidate revisions.

An **assessed bottleneck** has a supported cost diagnosis. An **accepted optimization** also
has reviewed semantic preservation or a declared analysis change, demonstrated practical
benefit, and acceptable regressions on its stated workload. The first does not imply the second.

## Review the plan before implementation

The owner supplies a comparison plan. An independent reviewer checks the design and requests
corrections before implementation or acceptance runs. Record a verdict for each component;
one favorable kernel result cannot approve an entire estimator, refuter or plotting family.
Label the review stage. A plan-review READY permits implementing the reviewed proposal;
it does not accept an optimization claim before implementation evidence exists.

The plan must specify:

- Public entry point, supported configurations, baseline revision and diagnosed bottleneck,
  with a source locator and a profile, completed call or justified allocation bound.
- Proposed algorithm/storage change, expected time and memory dimensions, and what remains
  expensive. Chunking subject-by-time arrays may reduce memory while retaining quadratic work.
- Whether the proposal preserves the analysis, changes only display, or changes the fitted
  analysis/inference. Different learners, bins, folds, draws, time grids and sampled refits
  belong in separate comparisons; they are not equivalent-implementation speedups.
- Existing NumPy/SciPy/scikit-learn or other maintained library alternatives, current caches
  and compiled paths, and why a new dependency or custom native kernel is needed, if proposed.
- Fixtures, dimensions, paired repetitions, measurement boundaries, budgets, numerical
  tolerances, practical improvement threshold and permitted regressions, fixed before runs.
- Meaningful equivalence witnesses, affected scientific studies, implementation/review owner,
  and the rollback or fallback route if a required cell regresses.

Use a separate pilot to estimate noise and choose the repetition budget. Do not select a
threshold after seeing candidate acceptance results. A revised plan records the reason and
retains the earlier attempts; it must not discard an inconvenient configuration or failure.

## Compare like with like and stress the relevant dimensions

Use 100k, 300k and 1m subjects where safe, plus a declared small-data control such as 1k or
10k. Baseline and candidate use identical data, learners, folds, seeds, target definitions,
inference settings, thread limits and dependency versions. Isolate an unavoidable dependency
change as a separate comparison. Record actual subjects, independent units and person-time rows.

Vary the dimensions implicated by the change, not every possible combination:

| Component | Required stress dimensions to consider |
| --- | --- |
| Point/conditional estimators | Covariates, arms, modifier patterns versus terms, folds, repeated splits, candidate paths and dictionary width |
| Longitudinal/survival/dose routes | Nodes, regimens, causes, horizons, distinct event times, density bins, quadrature nodes and simulation draws |
| Refutation and sensitivity | Full-fit count, default versus explicitly reduced draw budgets, sensitivity-grid size, missingness, cluster sizes and sample mode |
| Plots and reports | Cold versus prepared/cached input, subjects/clusters, panels, target count, saved draws, displayed vertices and export format |

Include ordinary overlap and selected difficult cases that can activate guards, convergence
fallbacks or influential tails. Keep these cases fixed across implementations. Record every
cell as completed, refused, timed out, memory-guarded, source-bound only or not attempted.
Budget stops are censored observations: completion time/capacity remains unknown, not a speedup
or proof of intrinsic failure/OOM. They can fail a declared execution-budget acceptance limit.
Retain the observed bound and guard type.
If the baseline is unsafe, retain its source bound/guard and measure the candidate safely;
this can establish new capacity, but cannot supply a measured runtime ratio for that cell.

## Measure the public workflow, then locate its cost

Use fresh bounded subprocesses with flushed start/end records for import, fixture creation,
fitting, target/band construction, report preparation, plot construction, `canvas.draw()`
and export as applicable. Preserve partial records and termination reasons. A process timeout
without a stage marker cannot be assigned to fitting or rendering.

Record CPU quota/model, available memory, software versions, concurrency and thread settings.
Declare wall and memory budgets before execution. Identify RSS polling, virtual-address-space
limits and cgroup limits separately, including sampling interval and process-tree coverage.
Report whole-process high-water RSS; label stage RSS as absolute or incremental and explain
its measurement. Include worker memory when parallelism is part of the proposal.

Measure cold and warm/cache-hit workflows separately. Do not present cached assessment or
prepared-plot latency as the cost of producing its input. Profile in separate diagnostic
runs: profiled timings are not the unprofiled latency comparison, and cumulative profile
times are not an additive partition. A microkernel improvement must be checked through the
full public call, including conversion, copying, setup and output retention.

Use repeated matched baseline/candidate runs, with randomized or alternating execution order
and a predeclared count sufficient to resolve the practical threshold. Report paired time
and memory differences/ratios, dispersion and the declared uncertainty summary; do not select
the fastest run. If uncertainty cannot distinguish improvement from noise, the speed claim
needs revision or remains unaccepted. Report all retries and failures.

Before acceptance runs, name the primary benefit and its minimum useful size, plus limits for
other metrics and small-data behavior. For example, a memory-focused change might require a
specified peak-RSS reduction while bounding added fit time; a display change might target
export size while preserving diagnostics. Choose numerical limits for the actual use case,
with absolute floors where tiny timings make relative changes misleading. A speed gain does
not excuse a violated memory, numerical, failure-rate or small-data nonregression limit.

Keep noisy absolute wall-clock thresholds out of ordinary shared CI. Use meaningful semantic
tests and deterministic work/allocation guards there; run timing comparisons on controlled
benchmark infrastructure. Neither a green CI job nor a fast isolated kernel proves scaling.

## Review semantics and the discovered failure modes

For an equivalent implementation, compare public results and relevant intermediate quantities:
nuisance predictions, scores/influence curves, covariance/intervals, selection decisions,
convergence, support/refusal status and retained replay behavior. Set tolerances by numerical
contract; matching one point estimate is insufficient. Check near decision thresholds and
ties explicitly. Explain any changed RNG consumption or summation order.

For an intended scientific correction, do not require agreement with a known-wrong baseline.
Check the corrected result against an independent reference or discriminating derivation/witness
through the existing fix/study process. Scientific acceptance and performance acceptance remain
separate; the equivalence gate applies only to a claimed result-preserving optimization.

| Review question | Required witness or acceptance condition |
| --- | --- |
| Does the conditional-cell shortcut preserve its decision? | Exercise positive-weight pattern counts `P <= q` and `P > q`, saturated categorical cells, constant and varying arm outcomes, zero weights and missing outcomes. Count patterns on the same eligible rows. |
| Do hashing or grouped reductions change equality/ties? | Force hash collisions, duplicated/distinct columns and signed zeros; check weighted AUC ties, zero weights and one effective class. Preserve first-column and tie conventions. |
| Does blocked survival/dose computation preserve the analysis? | Keep every required time/quadrature node, tied-event counts, censoring/cause terms, weights and score stops. Check several causes/targets and integration refinements; demonstrate both peak memory and remaining compute cost. |
| Are half samples and repeated draws still the same experiment? | Preserve whole clusters/trajectories, draw counts, paired masks across scores and within-draw ranking. Check chunk boundaries and random-key ties; state whether same-seed draws or only distributional equivalence is promised. |
| Is a solver/cache replacement numerically equivalent? | Use near-collinear designs, separation, weighted objectives, rare/constant outcomes, KKT and convergence boundaries, selection ties and nonzero scores. Verify cache keys/invalidation across changed data, folds, targets and settings. |
| Does a sample cap describe the right reference? | Fit the baseline on the same sampled independent units as its perturbations; record seed, inclusion/stratification, weights, actual counts and uncertainty. Preserve whole clusters and histories. Do not inherit a full-data calibrated verdict without evidence. |
| Does a display cap alter only the display? | Full-data estimates, bands, moments, tail warnings, top-share/coverage labels and exact summary counts remain unchanged. Record displayed/original counts, selection rule and export behavior; preserve uncapped defaults where promised. |
| Does an apparent fast path merely avoid required work? | Confirm folds, learners, candidate paths, bands, draw counts and target grids against the baseline. Inspect result health and failure states, not just successful API return or an empty plot. |

Use a nonzero or deliberate-mutation witness where an exact-law check could hide the changed
term. Review scientific impact under the project's existing rules: regenerate registered
studies whose results a behavior change can move. Do not regenerate studies merely because
code was refactored. A new sampled-analysis option or changed inferential law needs its own
support/evidence decision; a performance comparison cannot grant inferential support.

For a library/native replacement, also review objective/weight/offset conventions, numerical
failure behavior, supported platforms, dependency maintenance, array-conversion overhead,
thread control and reproducibility. Compare maintained library alternatives first. Approve
bespoke C++/Rust only with a remaining measured bottleneck, a concrete reason existing tools
cannot meet the contract, and an owner for bindings, builds and future equivalence checks.

## Acceptance packet and reviewer verdict

Attach the packet below to the owning implementation review under the normal project process.
Keep baseline/candidate commands, scripts, environment, raw stage records, failures and file
hashes together. Link the reviewed plan, numerical witnesses and relevant study results.

```text
Component / public entry point / owner:
Baseline revision / candidate revision / evidence directory:
Claim: assessed bottleneck | proposed optimization | optimization acceptance
Mode: equivalent implementation | display-only | changed analysis/inference
Scope: n ladder, dimensions, learners/folds/seeds, defaults and exclusions
Plan/design review: reviewer, verdict, resolved findings
Measurement: stage boundaries, paired count/order, uncertainty method, guard types
Acceptance limits: primary practical gain, memory/time/small-n/failure nonregressions
Results: every cell/status, paired comparisons, public-call effect versus kernel effect
Semantics: witnesses/tolerances, selections/statuses/RNG, study-impact decision
Library/native decision: alternatives, numerical contract, maintenance owner
Verdict per component: READY | REVISE | BLOCKED; evidence and unresolved items
Rollback / follow-up owner, trigger and next checkpoint:
```

For implementation acceptance, **READY** means the scoped claim meets semantic and performance limits, required
evidence is complete, and the normal implementation/study reviews permit proceeding.
**REVISE** names fixable code, design or evidence gaps and the cells to recheck.
**BLOCKED** names a missing derivation, dependency, resource or unresolved correctness issue;
it is not an accepted optimization with an undocumented exception.

Before merge, the reviewer confirms that raw evidence is reproducible, no failures were
silently removed, thresholds stayed declared, and every exception has an owner. Preserve a
known baseline and an isolated revert path; an opt-in fallback must be explicit. After merge,
check the affected public workflow and normal CI. On a semantic or declared performance
regression, stop the broader claim and revert or correct the change under the owning process.
Track unmeasured dimensions and future profiles separately. Acceptance applies only to the
listed configurations; it never means every Cleverly workflow is certified at one million rows.
