# Large-data scaling assessment: exploratory protocol

Date: 2026-11-14. Scope: the public estimators, refuters and plotting operations of
`cleverly-tmle`, assessed for 100,000 through 1,000,000 independent subjects. The source
checkout is read-only for this assessment. This is a performance review, not a registered
calibration study or evidence for new inferential support.

## Evidence and boundaries

Inventory the public exports and result facades before claiming complete coverage. For each
component record one of: measured public call; measured shared primitive plus inspected caller;
source analysis only; unsupported/refused for the chosen input. A refusal or failed benchmark
is not a successful runtime. Report defaults separately from deliberately cheap learner paths.

Pin the source commit, Python and relevant dependency versions, CPU and memory limits, thread
settings, random seed, data dimensions, learner, fold count, repeated-fit count, target count,
time points, doses, clusters and output dimensions. Include benchmark scripts and raw results.
The row count means subjects for wide data; report expanded person-time rows separately.

Use deterministic synthetic, nondegenerate inputs appropriate to each component, with a small
covariate count and an explicit data-generating law. A simple learner run measures framework
overhead and that learner configuration; it does not establish the speed of every supported
nuisance learner. Inspect the documented default route even when its cost prevents a full run.

## Execution

1. Smoke the public call at a small size to resolve signature and data-shape errors. Retain
   material failures with their diagnosis. A corrected harness run is a new recorded attempt.
2. Use the planned ladder 100,000, 300,000 and 1,000,000 subjects where feasible. Smaller
   diagnostic sizes are allowed to expose an unsafe allocation or pathological algorithm.
3. Run each timed case in a fresh bounded subprocess. Set `OMP_NUM_THREADS`,
   `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
   `NUMEXPR_NUM_THREADS` to 1. Record wall time and peak resident memory, including units and
   whether they cover the whole subprocess or just the operation. Separate import and fixture
   setup from operation timing where possible.
4. Coordinate heavy jobs globally within the cgroup's 4-core CPU quota and 16-GiB memory
   limit (host-visible values are 5 processors and roughly 17 GiB); run cases
   sequentially within a family. Record concurrency when timings overlap. Do not infer stable
   latency differences between noisy runs from different overlap conditions.
5. Set a time and memory budget before each expensive ladder. Record the actual limits. Stop
   escalation when source-derived allocation or the previous rung predicts an unsafe run.
   Report timeout as a lower bound and a memory guard as an unmeasured case, never an observed
   completion or measured out-of-memory event.
6. Time plots through `canvas.draw()` or an equivalent completed render using a noninteractive
   backend. Distinguish time to construct a plotting object from render time and serialization.
   Close figures between cases. Report point counts and any aggregation or subsampling.
7. For refuters, record the repeat count and actual full-fit count. Measure a small explicit
   count if the default is expensive, then expose the default multiplier. Separate nuisance
   refits, target-only refits, cached computations and result rendering.

## Reading results

Single repetitions are exploratory observations. Do not invent confidence intervals or claim
precise speedups from them. Report an observed growth ratio only for like-for-like settings;
use operation counts and allocations to explain it. Label every projection with its source
rung, scaling assumption and omitted costs. Where a new allocation, learner behavior or
convergence regime intervenes, give a bound or an explicit unknown instead of a linear forecast.

Evaluate both row scaling and the other relevant dimensions: covariates, bins, folds, repeats,
time points, regimens/targets, clusters and bootstrap draws. A linear-in-rows algorithm can
still be unusable with a large multiplier or several simultaneously retained arrays.

Each inventory entry must end with a concrete recommendation, including “no special change
needed at this dimension” when justified. Distinguish exact engineering changes from options
that alter the analysis or target. Never recommend silent downsampling, weaker inference,
changed folds, fewer inferential draws, or approximate nuisance fits as equivalent results.
Recommend explicit opt-in approximations with stated semantics only when relevant.

## Deliverables

- `../scaling-assessment-2026-11-14.md`: outcome, evidence limits, complete per-component
  inventory, bottlenecks, practical 100k/1m guidance and prioritized efficiency work.
- This directory: executable probes, raw measurements, environment record and supporting
  inventory/audit notes. Temporary logs and environments may remain outside the repository.

No estimator implementation, tests, registered study artifacts, roadmap entries or support
labels are changed by this assessment. Follow-up implementation belongs to the project's
normal triage, review and study process.
