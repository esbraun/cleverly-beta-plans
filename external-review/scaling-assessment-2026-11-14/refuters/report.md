# Refuters and assessment: measured evidence

Source commit `619ce112172e11698c4774d752b4f627cad3ffda`. The source checkout
was not edited. [Inventory](inventory.md) covers all ten refuters, exported
validation/sensitivity functions, facade operations and curve assessment methods;
it gives per-operation recommendations and explicitly marks source-only coverage.

The executable harness is [probe.py](probe.py), with fresh-process bounds in
[run_probe.py](run_probe.py). Raw operation records are `CASE-N.jsonl`, stderr is
retained separately, and [runs.jsonl](runs.jsonl) records every attempt, timeout,
address-space cap and process wall time. No failed attempt was overwritten by a
corrected attempt. Initial smoke attempts carry separate suffixes.

Python3.13.5 uses the parent's locked external environment `/workspace/scaling-venv`;
see `../environment.json`. All BLAS/OpenMP thread variables are1,
`PYTHONDONTWRITEBYTECODE=1`, and imports use the inspected source tree. Each
child has a5GiB **virtual-address-space** limit, not an RSS limit, and a recorded
wall timeout. Peak RSS is `getrusage(RUSAGE_SELF).ru_maxrss/1024` MiB, cumulative
for the whole child including import, fixture and all preceding operations.
It is **not** operation-incremental memory. Operation time excludes imports and
fixture. Process wall time includes both. Timings are one exploratory observation
per case/rung, without uncertainty intervals.

Fixture law (seed4715): two independent standard-normal covariates;
`A~Bernoulli(expit(.3W0-.2W1))`;
`Y~Bernoulli(expit(-.5+.4A+.3W0))`. Explicit sklearn logistic regressions
(`C=1`, max_iter200) are used for Q and g,5 outer folds,1 split repeat,
simultaneous bands disabled, all7 default reported parameters. These are
deliberately cheap explicit learners, not the production default learner library.
The fitted treatment bound uses `g_bounds="auto"`: mean/ATE lower bound
`5/(sqrt(n)*log(n))`, and fixed0.025 for ATT/ATC, as `utils/bounds.py:123`
specifies. The truncation grid includes the fitted pair and7 canned pairs,
giving8 distinct evaluated pairs in these fixtures.
Each full point fit invoked10 logistic learner fits. Continuous adjuncts use
`Y=.4A+.3W0+N(0,1)`, LinearRegression Q, logistic g, and no cross-fitting because
the law is unbounded. Missingness uses
`Delta~Bernoulli(expit(.7+.15A+.2W1))` and sets unobserved Y to NaN.
Counting learner subclasses forward to unchanged sklearn `.fit` computations.
Their class names can change evidence-registry fingerprints; these probes do
not interpretL0/L1 output as a claim about the support of an unwrapped learner.
No new inferential support is asserted from a successful performance call.

## Completed diagnostic ladder

All entries below are successful public calls on the same configuration.
Each diagnostics child calls free functions in the listed order, so later
omitted-variable functions can reuse internally cached elements. `validate()`
occurs next; the listed `assess()` therefore benefits from a preceding validation
call. `assess_cached` is a subsequent identical call. This table is not evidence
for a cold combined `assess()` latency.

| Operation, seconds |100k|300k|1m|
|---|---:|---:|---:|
| Baseline fixture fit (10 logistic fits) |0.683|2.474|8.064|
| score_check |0.0034|0.0050|0.0089|
| nuisance_diagnostics |0.344|2.166|5.986|
| positivity_report |0.069|0.217|1.446|
| covariate_balance |0.026|0.098|0.318|
| evalue |0.00049|0.00112|0.00113|
| sensitivity_elements |0.0066|0.0232|0.1090|
| omitted_variable_bounds |0.0098|0.0291|0.1689|
| robustness_value |0.0134|0.0508|0.1233|
| contour_data (20x20 scalar grid) |0.0079|0.0403|0.1372|
| marginal_sensitivity_bounds (binary, Gamma1/1.5/2) |0.0454|0.2880|0.7439|
| truncation_curve (8 bounds;56 output rows) |1.549|4.782|12.876|
| validate |0.461|2.171|5.314|
| assess (after validation) |0.041|0.215|0.557|
| repeated cached assess |0.000059|0.000095|0.000105|
| Whole-child cumulative peak RSS, MiB |291.4|457.3|980.8|
| Whole-child wall time, seconds |12.96|19.17|42.50|

These operations invoked zero complete refits and zero **CountLogistic** learner
fits. Nuisance diagnostics still solve their own calibration regressions on
stored predictions; zero counted nuisance-learner fits does not make that O(1).
The ordinary truncation curve retargeted cached nuisance predictions; guarded
DR-TMLE and continuous-survival exceptions are documented in the inventory.

The large point-data diagnostics fit within1GiB here, including the producing
result. This is evidence only for two covariates/two arms/one repeat and the
reported target count. More repeats, arms, histories, targets and retained
cross-fitting artifacts multiply work and storage.

## Individual refuter validity probes

All ten named tests completed a valid public call; these are performance/API
probes, not calibration readings. Generated-outcome probes deliberately used10
draws and printedL1. Bootstrap measurement error retained the default empirical
rule and used its minimum40 draws. No draw failures occurred in these smokes.

| Test | Rows, fixture | Requested/completed draws | Operation seconds | Complete fits counted |
|---|---|---:|---:|---:|
| placebo |2000, two-node LTMLE |2/2|part of0.246s three-test battery|2 |
| random_common_cause |2000, two-node LTMLE |2/2|part of0.246s battery|2 |
| subset |2000, two-node LTMLE |2/2|part of0.246s battery|2 |
| negative_control_outcome |2000, binary point |1/1|0.0484|1 |
| future_treatment |2000, two-node LTMLE |1/1|0.2146|1 new point TMLE |
| dummy_outcome |2000, Gaussian CausalStudy ATE |10/10|0.0961|10 |
| simulated_outcome |2000, Gaussian CausalStudy ATE |10/10|0.1047|10 |
| plasmode |2000, Gaussian CausalStudy ATE |10/10|0.1055|10 |
| bootstrap_stability |2000, binary point |10/10|0.4077|10 |
| bootstrap_measurement_error |2000, binary point |40/40|1.6650|40 |

The LTMLE has2 nuisance folds,2 treatment nodes, one baseline covariate and
`Y1,L2` in the second-node history,3 reported regimen parameters. Each
LTMLE baseline/refit made8 logistic and4 linear learner fits. Its Markov
placebo/noise/subset battery made6 full LTMLE refits (48 logistic,24 linear).
The future-treatment control isL2 plus fresh independent Gaussian noise;
the call constructs one point TMLE via `.fit`, so the `.refit` counter is0 but
the actual complete-fit count is1 (2 logistic +2 linear learner fits).

Gaussian generated-outcome fits use retained CausalStudy ATE identification
metadata, LinearRegression Q, logistic g, no cross-fitting, one target.
Each generated draw made one linear Q and one logistic g fit; those timings
must not be compared directly with the5-fold binary production configuration.
Binary negative control is an independent Bernoulli outcome conditional onW0;
measurement error perturbsW0 with the default relative Gaussian law.

Raw validity records: `controls-2000.jsonl`, `bootstrap-2000.jsonl`,
`measurement-2000.jsonl`, `continuous_generated_all-2000.jsonl`, and
`future-2000.jsonl`. In addition, each default point test has an individually
timed100k/300k/1m reduced-draw ladder, reported below.

## Reduced and default refutation costs

The individually timed reduced probes use **2 complete refits per test** and
print descriptiveL0. Each entry records20 logistic learner fits and2 successful
draws, with no failed draws. This reduced budget tests scaling; it is not the
default20-draw statistical reading.

| Operation, seconds (2 refits) |100k|300k|1m|
|---|---:|---:|---:|
| placebo |0.948|3.827|9.064|
| random_common_cause |0.889|2.756|10.781|
| subset (.7n rows per draw) |0.607|1.853|13.840|
| Sum of3 operation times |2.444|8.437|33.685|
| Cumulative child peak RSS, MiB |269.2|406.3|920.5|
| Whole-child wall time, seconds |8.69|19.54|44.20|

The actual default `refute(result)` request at100k completed in**28.068s**
operation time:60 full estimator refits,600 logistic learner fits,20 successful
draws for each of the3 tests, no failed draws,267.98MiB cumulative peak RSS.
The whole child took33.85s including imports and the baseline fit. It retained
the public default test set and repeat count, using the same explicit learners
and5-fold fit configuration as the reduced ladder. It does not measure the
default Super Learner nuisance library.

At1m, multiplying the measured2-draw per-test times by10 gives about337s
for the60-refit default battery, **a projection, not an observed run**. This
uses repetition-linear time at the measured1m rung, not row-linear forecasting;
it omits changes from20 retained subset index draws, different perturbations,
convergence and other repeat-dependent preparation. The2-draw samples are too
small for a stable latency estimate. The .7n subset was slower than full-n
placebo at1m in this observation, so even row-size accounting must not be
presented as a measured speedup.

Default opt-in repetition budgets were also measured on small fixtures, without
changing the earlier reduced-budget probes or rerunning them for a different
verdict:

| Test | Rows/configuration | Default successful full refits | Operation seconds | Learner fits |
|---|---|---:|---:|---:|
| bootstrap_stability |2000, binary point5-fold |100|5.002|1000 logistic |
| bootstrap_measurement_error |2000, binary point5-fold |100|5.235|1000 logistic |
| dummy_outcome |2000, Gaussian in sample |400|3.989|400 logistic +400 linear |
| simulated_outcome |2000, Gaussian in sample |400|4.440|400 logistic +400 linear |
| plasmode |2000, Gaussian in sample |400|5.059|400 logistic +400 linear |

Every requested draw succeeded. The Gaussian400-draw reports printedL2 and
`passed=True` on this one synthetic fixture; this is not a calibration study.
Bootstrap reports remained descriptive. Their low latencies are specific to
2000 rows and the explicit one-Q/one-g Gaussian learners; they are not default
nuisance-library timings or forecasts for100k/1m. Peak child RSS was196.90MiB
for the bootstrap pair and199.59MiB for the generated-outcome trio. Raw files
are `bootstrap_default-2000.jsonl` and
`continuous_generated_default-2000.jsonl`.

## Targeting mask and sensitivity adjuncts

The private `_masks` primitive, called by the public targeting-curve route,
completed the **default2000 draws** atU10000 in0.581s, producing a
`(2000,10000)` float64 mask (160000000 bytes). Every draw selected exactly5000
units. Whole-child peak RSS was647.82MiB; source-derived simultaneous
key/order/mask payload is480000000 bytes. The public targeting curve itself
was not benchmarked. This witness supports the allocation analysis, not an
end-to-end targeting-curve latency claim. LargeU allocations were guarded by
source analysis and not attempted.

Continuous-outcome `marginal_sensitivity_bounds` at10000 rows completed its
defaultGamma1/1.5/2 grid in9.376s, whole-child peak206.33MiB. The Gaussian
baseline fit was in sample; marginal sensitivity internally constructs5 folds
for its quantile/tail fits. Source loops imply160 auxiliary candidate fits
(40 linear quantile,80 histogram booster,40 linear tail) for two arms/two
sides/two nontrivialGamma. The existing CountLogistic/CountLinear counters do
not count these internally constructed candidates on this first pilot; the
zero complete-refit counter must not be read as zero auxiliary learning.

At100k rows the **same default continuous marginal-bound grid did not finish**.
It ran for82.265s before its90.015s whole-child budget expired; whole-child
peak RSS was322.18MiB. This was a time guard, not an observed memory failure.
The benchmark did not isolate which quantile/tail candidate dominated, so it
does not establish that HiGHS alone caused the timeout. The160 auxiliary fit
count describes a completed grid's source loops; it is not a count of fits
completed before interruption. No300k/1m continuous marginal-bound escalation
was attempted after this timeout. Those sizes are unmeasured, not failures.

On100k rows with missing outcomes, the11-point default missingness tilt
completed in3.368s with zero complete nuisance refits. Subsequent
`tipping_gamma` did not complete: it ran for at least50.616s before the
60.016s whole-child timeout terminated it. Its operation-start checkpoint and
the successful tilt result are retained. This is a timeout/lower-bound reading,
not a completed tipping result. Peak RSS at the preceding completed tilt was
281.35MiB; the child's final peak during the interrupted tipping operation was
not captured by that version of the wrapper.

The plots team's shared [weighted-AUC comparison](../plots/results.jsonl)
(`case="auc_compare"`) measured the same diagnostic primitive at1m with
nonuniform weights. The current Python tie loop took1.161s on mostly unique
predictions; existing sklearn `roc_auc_score(sample_weight=...)` took0.472s.
With rounded ties they took0.366/0.298s respectively. Values agreed within
1e-12, including small weighted-tie/zero-weight controls; both returnedNaN
for a zero-total-weight class. These are single exploratory primitive timings
with stated within-process ordering, not end-to-end nuisance-diagnostic
speedups. This supports trying the existing sklearn/NumPy path before a bespoke
native extension. No duplicate AUC benchmark was run by this agent.

Additional public1m calls used fresh baseline fixtures:

| Operation | Operation seconds | Full additional refit calls | Counted logistic fits | Whole-child peak MiB |
|---|---:|---:|---:|---:|
| cold `assess()` |6.982|0|0|764.27 |
| immediate cached `assess()` |0.000078|0|0|764.27 |
| omitted-variable `benchmark`, dropW0 |6.305|1|10|930.66 |
| `simulated_confounding`,2x2 grid |14.335|3|30|783.56 |

The cold assessment adds the producing fit's8.352s fixture cost and imports
outside its6.982s operation timer. It is the standalone combined assessment
measurement; the earlier0.557s row benefited from prior validation. The
benchmark keeps7 reported point parameters and drops one logical covariate
group. The simulated surface uses an identified CausalStudy ATE with one
reported target, row-level latent cause, strengths `(0,.1)` on each axis,
original anchor reused and3 nonanchor refit calls. The timing log retained the
surface type and fit-call counts rather than individual cell values/failures;
its successful API return does not independently certify every cell's estimate.
These fixtures differ
in target count, so their times are not a controlled estimator speed comparison.

## Attempt provenance and interpretation

- `diagnostics-2000-smoke-overlap`: the initial harness imported TMLE from the
  top-level package; this is not a public top-level export. The process failed
  before any fixture. The corrected import uses `cleverly.estimators.TMLE`.
- `diagnostics-2000-smoke2-overlap`: corrected2000-row smoke passed. It overlapped
  another family's heavy work and is used only to validate API setup.
- `refute_small-2000-smoke-overlap`: the10s process budget expired before it
  emitted a fixture record, under overlap. It provides no operation runtime or
  successful refutation evidence; isolated corrected attempts are recorded
  separately.

The100k/300k/1m diagnostic runs held the global heavy-run token; no other benchmark
family was active. API/syntax-only inspection and report writing can coexist.

## Priority engineering findings

1. Targeting-curve half-sampling allocates whole `D*U` key/order/mask matrices
   **before** the chunked reduction. AtD2000, at least24DU bytes coexist:
   4.8/14.4/48GB decimal for independent evaluationU100k/300k/1m. The curve
   facade splits data in half first, leaving2.4/7.2/24GB at originaln100k/300k/1m.
   Stream exact masks/draws in batches; subsequent chunking does not fix this
   initial allocation. See inventory for source proof and dimensional limits.
2. Default refutation is60 complete estimator refits; optional generated
   outcomes are400 each and bootstrap checks100 each. Exact immutable-data
   sharing, checkpoints and bounded parallelism help, but native code does not
   remove these inferential work multipliers.
3. `tipping_gamma` uses about1025 distinct default gamma evaluations, mostly
   cached-nuisance retargets. Cache gamma-invariant pieces before considering a
   search replacement that could miss nonmonotone nearest-root behavior.
4. Prefer existing compiled paths: sklearn weighted AUC or vectorized NumPy tie
   reductions, shared/partitioned exact top-weight summaries, and SciPy HiGHS
   profiling for continuous marginal bounds. HiGHS is already compiled;
   rewriting a solver in Rust/C++ would not resolve its statistical multiplier.

An optional sample limit for refuters should be an explicit sampled-analysis
mode with a new baseline on the same selected rows, recorded seed/strata/whole
clusters, actual independent-unit counts and uncertainty. It must not print a
full-data verdict after comparing smaller-sample perturbations with the original
full-data baseline. Exact1m summaries already completed in this fixture, so
array/caching improvements should precede approximating tail diagnostics.
