# Cleverly at 100,000 to 1,000,000 rows

Assessment date: 2026-11-14. Source commit:
[`619ce112172e11698c4774d752b4f627cad3ffda`](https://github.com/esbraun/cleverly-tmle/tree/619ce112172e11698c4774d752b4f627cad3ffda).

## Overall assessment

**Cleverly has practical million-row paths, but it is not uniformly ready for a million rows.**
Point TMLE with explicit parametric learners, four covariates and three outer folds completed
at 1m subjects in 4.15 seconds of fit time, with about 741 MiB whole-process peak RSS. The
default nested learner stack is a very different workload: even its 1,000-row point ATE took
151.8 seconds. Those observations compare configurations, not an equivalent-estimator speedup.

The largest obstacles are avoidable allocations and repeated work: continuous-time survival's
subject-by-event-time tensors, dense binned-density expansion, default targeting-curve masks,
an unnecessary quadratic constant-cell scan for continuous modifiers, nested learner/search
fits, and full-refit assessment multipliers. Native C++ or Rust alone
will not solve them. First change storage and reuse, then use existing compiled NumPy,
SciPy or scikit-learn operations for identified loops; evaluate a new native kernel only
after profiling the remaining bottleneck.

Most plots are inexpensive after their input summaries exist. Add explicit display limits
for influence curves, rugs and very large interval collections; keep exact histogram and
summary calculations where they already scale. Refuters need a separately declared sampled
analysis mode if a sample cap is wanted, with a new baseline on the same sample and clearly
different interpretation. They should not silently compare a small-sample perturbation with
the full-data estimate.

## Evidence and scope

This assessment covers the shipped estimator families and their principal routes, every named
refutation operation, and all 14 exported plotting functions. Aliases share the assessment of
their underlying implementation. Result facades are checked against those implementations;
the inventory does not imply every combination of estimand, nuisance learner, missingness,
survey design and inference option was benchmarked.

The complete export snapshot is [public-exports.json](scaling-assessment-2026-11-14/public-exports.json).
The [exploratory protocol](scaling-assessment-2026-11-14/protocol.md) distinguishes completed
public calls, shared-primitive measurements, source analysis and refusals. These probes measure
performance; they do not establish bias, coverage, causal identification or inferential support.

The machine enforces a 4-core CPU quota and a 16-GiB memory limit. Its host-visible 5 processors
and roughly 17 GiB are not the available budget. Numerical libraries are restricted to one
thread per benchmark subprocess. The runs use deterministic synthetic inputs with explicit
learner and dimensional settings, and retain timeouts and setup failures. Timings are exploratory
observations, not latency service levels or replicated estimates with confidence intervals.

All raw measurements and scripts live in [the assessment directory](scaling-assessment-2026-11-14/).
No Cleverly implementation, test, registered study artifact or support label was changed.

## Estimators

Row count alone is not enough to size a fit. Use `n` for subjects, `p` for covariates, `F`
for outer folds, `T` for longitudinal nodes, `R` for regimens or policies, `H` for requested
horizons, `M` for distinct event times, and `q` for projection/working-model terms. At fixed
dimensions, most configured point and longitudinal routes work with row-linear arrays;
nuisance training, searches, repeated folds and target counts determine the multiplier.

### Completed configured row ladders

Times are fit-operation seconds, excluding imports and fixture creation; the last column
is whole-process peak RSS at 1m. These are small-dimension, explicit parametric-learner
configurations. Point TMLE uses four covariates and three folds. The longitudinal fixture
has two baseline covariates, two decisions, one intermediate covariate and two regimens;
targeted routes use three folds, while the parametric baselines use their required in-sample
form. Longitudinal simultaneous bands are disabled; point TMLE requests one ATE rather than
a multi-target band. G-formula retains its default 10 mean and 10 derivative simulation draws.

| Estimator | 100k seconds | 300k seconds | 1m seconds | 1m peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Point TMLE | 0.607 | 1.366 | 4.149 | 741.2 |
| LTMLE | 1.214 | 3.294 | 10.472 | 918.2 |
| SDR | 1.811 | 4.326 | 13.278 | 1,421.5 |
| IPSI | 2.248 | 5.890 | 19.179 | 1,684.4 |
| Sequential g-computation | 0.842 | 2.523 | 9.319 | 965.5 |
| Sequential IPW | 0.809 | 2.350 | 8.417 | 1,016.1 |
| Parametric g-formula | 2.438 | 6.319 | 24.673 | 1,190.8 |
| Structural nested mean | 0.899 | 2.895 | 9.890 | 702.3 |

Additional configured two-node routes completed the same ladder with simultaneous bands
disabled. Hazard and survival DR-TMLE report six risk/contrast targets, the learned route
reports one policy value, and the MSM has two terms. The MTP row explicitly fixes density
bins at 10; it does not measure the growing-bin route.

| Estimator route | 100k seconds | 300k seconds | 1m seconds | 1m peak MiB |
| --- | ---: | ---: | ---: | ---: |
| Hazard-targeted LTMLE | 2.407 | 5.888 | 21.937 | 1,763.8 |
| Survival DR-TMLE, fixed 401-bin smoother | 3.838 | 12.117 | 41.459 | 1,673.2 |
| Learned longitudinal policy | 2.372 | 3.484 | 12.386 | 1,018.2 |
| Regimen MSM | 1.619 | 4.041 | 12.708 | 1,144.6 |
| Continuous MTP, fixed 10 density bins | 4.100 | 14.765 | 65.961 | 1,712.0 |

Survival C-TMLE completed 100k at 92.235 seconds and 2,170 MiB with its configured short
history/candidate search. Its 300k and 1m cells were stopped by projected time/memory budgets,
not attempted and observed to fail. Fixed-bin MTP's observed runtime grew faster than a
simple linear forecast; the source's linear storage at fixed bins does not establish linear
fit time. The [longitudinal findings](scaling-assessment-2026-11-14/longitudinal/findings.md)
retain full dimensions, raw attempts and a small two/four/eight-time-point probe.

These completions support practical use of the specified low-dimensional paths at 1m.
They do not measure the default ensemble, long follow-up, large policy sets, wide adjustment
matrices or full-refit bootstrap. Detailed point and longitudinal tables retain every other
measured engine, bounded attempt and refusal, with the actual configuration.

Other point engines used the same four-covariate law with explicit cheap learners; the
DR/AdaptiveIPTW reduced learners and fixed two-term EP/conditional bases are specified in
the [point report](scaling-assessment-2026-11-14/estimators/report.md). Adaptive TMLE uses
its five-fold CV form and a trial/external-data fixture. Variable importance performs two
complete fits, treating A and a second generated binary candidate in turn and adjusting
for the other candidate plus the four covariates.

| Configured point workflow | 100k fit seconds | 1m outcome | 1m whole-process peak MiB |
| --- | ---: | --- | ---: |
| Greedy C-TMLE | 12.883 | not completed in 120.22-second process budget; fitting had begun | 2,358.9 polled |
| Guarded DR-TMLE | 3.488 | 36.150 seconds; 4 correction rounds, converged | 1,743.7 |
| Targeted AdaptiveIPTW | 0.716 | 6.913 seconds; 2 rounds, converged | 830.9 |
| Fixed Linear-sieve EP, interval-free | 0.531 | 6.588 seconds | 748.2 |
| Conditional TMLE, simultaneous band disabled | 5.032 | not completed in 90.03-second process budget; fitting had begun | 756.9 polled |
| Adaptive TMLE, cheap nuisances | 60.590 | not attempted within the assessment budget | — |
| Variable importance, two candidate fits | 1.480 | 15.822 seconds | 960.4 |

The C-TMLE and conditional-TMLE timeouts bound this assessment's process budgets; their
completion times remain unknown, and neither reached the 5-GiB RSS guard. They are not
evidence of an intrinsic memory failure or an impossible 1m fit. Adaptive TMLE's 300k
scheduler stop happened before imports/fitting and provides no operation timing. No numerical
fit-time projection is substituted for these missing completions.

### Findings for every estimator and principal route

This is the complete source-based component inventory. Measured calls and sizes are identified
separately in the evidence tables; sharing an engine is not a claim that every target or option
was timed.

| Estimator or route | Scaling finding | Recommended efficiency work |
| --- | --- | --- |
| `TMLE` / `tmle` / `TMLEMethod` point ATE | Fixed-arm, small-`p` arrays are row-linear; default nested ensembles are much more costly than explicit parametric learners. | Expose planned fit counts and separate training/prediction/targeting profiles; remove redundant arm-design copies. No new row algorithm is indicated for the measured small-`p` configured route. |
| ATT, ATC, counterfactual means, RR, OR, PAR, PAF, natural-course mean | Share point nuisance predictions; arms, strata and target stacks increase retained arrays. Complete-data natural-course means can be closed form. | Share compatible fitted nuisance state across supported targets and report arm/stratum counts. Do not extrapolate one ATE timing to every composition. |
| Controlled direct effect / intermediate-variable route | Adds counterfactual blocks for treatment arms and intermediate levels. | Batch prediction, reuse unchanged columns, and preflight the arm-by-level design size. |
| `CTMLE` / `CollaborativeTMLEMethod` | Greedy search can examine quadratically many candidate additions in `p`; ordered, discrete, lasso, learner, derivative and outcome-adaptive strategies have distinct multipliers. Selection folds sit inside other fitting work. | Cache fold-local invariant predictions/loss inputs; show candidate and fit counts. A smaller search or different strategy is an explicit analysis change. |
| `DRTMLE` / `DRTMLEMethod` | Foldwise reductions use leave-two-fold-out nuisance fits over `F*(F-1)/2` pairs, retained fold slabs and iterative reduced regressions. | Reduce slab copies and reuse state-independent arrays; expose pair fits and correction rounds. Preserve foldwise independence and guards. |
| `AdaptiveIPTW` / `AdaptiveIPTWMethod` | Targeted and one-step forms share mechanism/reduced-outcome work; arm and iteration counts multiply cost. | Cache design/scalar terms invariant across updates; retain each form's semantics. Changing reduced learners is a modeling choice. |
| Conditional TMLE / projection effect curves | The constant-cell check scans all row labels for each modifier pattern, giving `O(n*P)` work and quadratic cost when continuous patterns `P≈n`, even when `P>q` guarantees an empty result. Basis matrices, targeting and bands add their own work. | For the contrast route, return the existing empty-code result immediately when unique positive-weight patterns exceed terms, before the cell loop. Preserve saturated categorical cases; then reuse basis/cross-products and report solver/band dimensions. |
| `EPMethod` / `EPEstimator` | A fixed sieve is cheaper than the default sieve-size search with nested nuisance fitting. | Reuse nuisance predictions already shared across sizes, then cache exact common basis prefixes/cross-products. State fixed versus selected size clearly. |
| `AdaptiveTMLEMethod` / trial with external data | Multiple nuisance roles and cross-fitted working-model selection; hinge/pairwise dictionary width can grow as `p²`. | Hoist unchanged held-fold slices outside the 100-lambda loop; reuse dictionary transforms/Gram matrices and reduce repeated coefficient/KKT row scans. Profile these passes before replacing its L1 solver. |
| `variable_importance` | One full estimator fit per candidate variable; retains every fitted result. | Add streaming summary/explicit retention options and price candidate count. Different treatment roles do not generally permit nuisance reuse. |
| `LTMLE` / `ltmle` | Repeated backward recursion across folds, nodes and regimens; separate survival horizons can add triangular-in-`T` recursion. Retained steps hold row arrays. | Cache immutable observed history designs, construct counterfactual blocks on demand, release training-only state and preflight `n*T*R*H`. |
| `SDR` / `sdr` / `SDRMethod` | Shares longitudinal recursion and adds transformed pseudo-outcome arrays. | Apply history/retention improvements; preserve the unbounded pseudo-outcome regression rather than clipping it for convenience. |
| `IPSI` / `ipsi` / `IPSIMethod` | Incremental-odds policies add plan-specific recursions and influence columns; observed mechanisms are already substantially shared. | Release plan-specific intermediates and price the number of deltas/targets; avoid duplicating existing caches. |
| `SequentialGComputation` / `gcomp` / `GComputationMethod` | In-sample parametric regressions and stacked scores; explicitly refuses outer cross-fitting. | Reuse node designs and score sufficient statistics. Selecting this estimator instead of LTMLE changes the analysis. |
| `SequentialIPW` / `ipw` / `IPWMethod` | Mechanism fits and cumulative weights; no Q regression. | Preserve shared mechanism/product caches and avoid building unused Q/counterfactual designs. Fixed-node row storage is linear. |
| `ParametricGFormula` / `gformula` / `ParametricGFormulaMethod` | Already chunks simulation tables, but retains subject-by-derivative-draw-by-cell copies for paired Monte Carlo variance. | Stream paired means, variances and covariances with identical RNG streams and pairing; retain the requested draw counts. |
| `StructuralNestedMean` / `snmm` | Stacked scores are `n*q`; parameter matrices are `q²` and solves `q³`. | Factor the small Gram matrix once and apply it in row blocks; avoid duplicate centered scores/curves. |
| `SurvivalCTMLE` | Candidate mechanism searches and targeting across selection folds, plans and horizons; the path cache retains rejected candidate states with row arrays. | Keep scalar evaluated-risk records and only states required for accepted/best candidates, preserving ties/restarts; release rejected hazard/input arrays and report candidate/target-solve counts. |
| `SurvivalDRTMLE` | Uses a 401-bin smoother rather than an `n²` kernel matrix, but nested time/horizon reductions can retain `n*T²` terms. | Reuse matching sort/bin indices, batch leave-one-out bandwidth scans, and release completed horizon reductions. Keep bins and bandwidth selection unchanged. |
| `DoseResponseTMLE` | Retains coarse and refined quadrature designs/predictions. An existing 4-GiB affordability guard covers some, but not all, simultaneous arrays. | Tile exact quadrature prediction/integration and discard tiles; preserve every node and refinement check. Expand preflight to density and targeting buffers. |
| Hazard-targeted LTMLE | Hazard fitting and iterative target updates depend on arms, causes, nodes and horizons. | Reuse initial hazards/cumulative buffers and expose actual target iterations; budget all retained horizon arrays. |
| Longitudinal modified treatment policies | Density or classifier-ratio routes have different costs. A dense binned-density learner can use `O(n*B²)` bytes with `B≈2*n^(1/3)`; the smaller index-only representation requires an explicit compatible learner declaration. | Use compatible sparse/matrix-free exact designs and batched density predictions; preflight policy branches. Bare histogram boosting does not automatically opt into index-only design. Different learners, fixed bins or classifier ratios are explicit nuisance choices. |
| Regimen MSM | Stacked live-cell designs scale as subjects × cells × terms. | Stream weighted cross-products and reuse repeated fixed designs while retaining subject clustering and weights. |
| Learned/optimal rules and `LearnedRegimen` | Fold-specific policy training and evaluation; longitudinal assignments/blips can retain fold-by-subject arrays. | Release training-only predictions, store exact assignment codes compactly and preserve fold separation. Price policy count and training/evaluation fits. |
| `ContinuousSurvivalTMLE` and continuous-time risk/contrast/restricted-mean routes | Dense subject-by-distinct-time hazards are quadratic when `M` grows with `n`; this is a capacity blocker. | Factor initial hazards and design exact blocked targeting/evaluation; add allocation preflight immediately. A time grid coarsening is a different analysis, not an exact memory fix. |

The [point/continuous-survival evidence](scaling-assessment-2026-11-14/estimators/report.md)
and [longitudinal source audit](scaling-assessment-2026-11-14/longitudinal/source-audit.md)
provide source locators, configuration distinctions and implementation-level recommendations.

### Allocations that block routine million-row use

Continuous survival allocates initial cause hazards of shape `(2,J,n,M)` and censoring
hazards `(2,n,M)`, requiring **`16*(J+1)*n*M` bytes** together, before targeting workspaces
([`survival/engine.py:724`](https://github.com/esbraun/cleverly-tmle/blob/619ce112172e11698c4774d752b4f627cad3ffda/src/cleverly/survival/engine.py#L724)). The generated one-cause benchmark inputs have
59,980 distinct times at 100k subjects and 600,380 at 1m, implying **178.75 GiB** and
**17.47 TiB** for those two arrays alone. The large fits were not attempted. These are
source-derived bounds using the generated fixtures' actual time counts, not measured
allocations or observed out-of-memory events. Tied times can reduce `M`; reducing the number
of reported horizons does not remove all observed times before the last horizon.
Blocking can lower peak memory while leaving `O(n*M)` work in every targeting sweep.
Million-row feasibility therefore needs an exact algorithm/factorization design and a new
benchmark, not just a smaller buffer or a native rewrite.

The separate targeting-curve diagnostic has a similar avoidable representation problem.
Its default 2,000 half samples create full random-key, sort-index and mask matrices before
the later reduction chunks run ([`targeting_curves.py:417`](https://github.com/esbraun/cleverly-tmle/blob/619ce112172e11698c4774d752b4f627cad3ffda/src/cleverly/targeting_curves.py#L417)). At least `24*D*U` bytes
coexist for `D` draws and `U` independent evaluation units: 48 GB decimal at `U=1m`, or
24 GB when the usual facade evaluates on half of 1m iid subjects. Generate and process
exact draw batches, releasing key/index buffers between batches; preserve the RNG sequence,
half-sample membership and ranking/tie semantics. Rendering the resulting targeting plot
does not have this allocation.

The MTP/dose density learner can also exceed the machine before fitting. Under its
equal-mass-bin approximation, a dense, whole-sample, two-covariate design is about 3.29 GiB
at 100k, 20.37 GiB at 300k and 150.5 GiB at 1m. These
[allocation projections](scaling-assessment-2026-11-14/longitudinal/density-allocation-projections.json)
exclude copies and refer specifically to the dense indicator route. A much smaller index-only
representation exists, but requires `learner.bin_design == "index"`; bare scikit-learn
histogram boosting and the default SuperLearner do not set that declaration. Fold training
sizes are smaller than the whole sample. Keep existing affordability guards and pursue
sparse/matrix-free matching solvers; do not generalize this bound to every custom density learner.

Dose response also reached a real public preflight refusal at 100k with explicit cheap
learners and the default growing-bin rule: the combined 1,704 coarse/refined quadrature
nodes implied 8.9 GiB against its 4-GiB library guard. No fit-completion time exists for
that request. A separate explicitly fixed-10-bin configuration completed at 100k in
20.00 seconds with 1,511.7 MiB peak RSS, retaining 10,000 simultaneous draws. That is a
different nuisance configuration, not evidence that the refused request fits in memory.
At 300k and 1m, the growing-bin public requests likewise refused before fitting, with
2,448 nodes / 38.3 GiB and 3,600 nodes / 187.8 GiB respectively. Even the fixed-10-bin
request refused at 1m: 240 nodes implied 12.5 GiB. These are the library's quadrature-design
preflight estimates, distinct from the binned-density matrix formula above and from measured
resident memory. They show why simply exposing a smaller-bin option does not finish the
large-data engineering work.

## Refutation

A normal `refute()` request runs **60 complete refits**: 20 placebo fits, 20 noise-column
fits, and 20 fits on a 70% subset. With approximately linear learner cost this processes
about 54 full-data equivalents, but there are still 60 distinct fits and convergence may
change. Each inherits the estimator's nuisance learners, folds, repeated splits and targets.
The refutation repeat count sits outside all those costs.

All ten tests completed valid small public probes. Initial generated-outcome probes used
10 draws; follow-ups completed 400 draws for each generated-outcome test at 2k rows using
in-sample linear/logistic Gaussian-outcome fits, and
100 draws for each bootstrap test. These are configured performance probes, not calibration
studies or full-budget million-row measurements. The large ladder uses explicit logistic
nuisance learners, five outer folds, two covariates and seven reported parameters. Times below
exclude imports and the initial fitted result; RSS covers the whole child, not just refutation.

| Measured operation, seconds | 100k | 300k | 1m |
| --- | ---: | ---: | ---: |
| Placebo, 2 full refits | 0.948 | 3.827 | 9.064 |
| Random common cause, 2 full refits | 0.889 | 2.756 | 10.781 |
| Subset, 2 full refits at 70% of rows | 0.607 | 1.853 | 13.840 |
| Cumulative peak RSS for that three-test child, MiB | 269.2 | 406.3 | 920.5 |
| Default refutation repeat budget, 60 full refits | 28.068 | not run | not run |

The 28.068-second run uses the **default refuter test set and repeat budget with configured
logistic learners**, not the default SuperLearner stack. The 1m subset observation was slower
than placebo despite fewer rows, so no sample-fraction speed guarantee follows from this
single run. The linked report supplies an explicitly labelled repetition-linear projection
for a 1m default battery; it was not measured.

Cached-data diagnostics were much cheaper on the same small-`p` family. At 1m, nuisance
diagnostics took 5.986 seconds, covariate balance 0.318 seconds, and an eight-bound ordinary
TMLE truncation curve 12.876 seconds without full nuisance refits. The entire diagnostic
sequence peaked at 980.8 MiB. Its repeated cached `assess()` call took 0.000105 seconds;
that is a cache-hit timing after earlier diagnostics/validation, not a cold assessment cost.
A separate fresh 1m `assess()` call took 6.982 seconds, followed by a 0.000078-second cache
hit; that child's peak was about 764 MiB. At 1m, omitted-variable `benchmark()` took
6.305 seconds for one full short-model refit, and a four-cell simulated-confounding grid
took 14.335 seconds with three recorded refit calls plus the reused anchor. That last
probe recorded successful API completion but did not serialize cell-level fit health.

At 100k with missing outcomes, `tipping_gamma()` did not finish before the 60-second process
budget, after at least 50.616 seconds in that operation. A 10k continuous-outcome marginal-sensitivity
pilot took 9.376 seconds with Gamma `(1, 1.5, 2)` and default auxiliary quantile/tail learners.
The corresponding 100k probe did not finish within a 90.015-second process budget, after at
least 82.265 seconds in the operation. This is a runtime bound, not an out-of-memory event;
no profile attributes the delay specifically to the already-compiled HiGHS candidate.

| Refuter | Default work | Finding and recommended fix |
| --- | --- | --- |
| `placebo` | 20 full refits | Ordinary permutation is inexpensive compared with fitting. Banded-support placebo retains every replacement dataset before fitting; generate validated draws in two passes from recorded seeds to bound memory without changing the draw law. |
| `random_common_cause` | 20 full refits; 40 with `seed_spread=True` | A new noise column requires new fits. Reuse immutable input storage, preserve paired seeds/folds, and display the extra baseline-fit count before enabling seed spread. |
| `subset` | 20 refits on 70% of subjects | Retains all subset index arrays, about 112 MB decimal at 1m iid subjects under defaults. Generate indices from replayable seeds after validation rather than retaining every array. |
| `negative_control_outcome` | One control-outcome refit | No repeated-fit multiplier to remove. Reuse original covariate storage and show the control learner/family, which can differ from the original fit. |
| `future_treatment` | One point-TMLE fit on an eligible longitudinal risk set | Its history and replacement outcome learner determine cost. Build the history once, show any resolved default learner, and retain the declared risk set. |
| `dummy_outcome` | 400 full refits, opt-in | Generation already streams and retains scalar records. Add restartable draw checkpoints and a fit-count budget; do not silently reduce the calibrated draw count. |
| `simulated_outcome` | 400 full refits, opt-in | Cache only process components invariant across draws; preserve the generated law and exact reference. Use the same checkpoint/progress work as dummy outcome. |
| `plasmode` | 400 full refits plus resampling-law preparation, opt-in | The point route already freezes its fitted law once. Retain streaming draws, checkpoint by seed, and avoid repeatedly copying unchanged encodings. |
| `bootstrap_stability` | 100 bootstrap refits, opt-in | Already stores seed descriptors and generates one sample at a time. Add progress/checkpoints and array reuse; preserve cluster-occurrence relabeling and folds. |
| `bootstrap_measurement_error` | 100 bootstrap/perturbation refits, opt-in | Shares the streaming bootstrap engine. Cache column locations and immutable inputs while preserving the perturbation law and inclusion rule. |

These are ten distinct named tests. Their source locations, eligibility differences, all
validation and sensitivity exports, and curve-specific assessment methods are recorded in
[the complete assessment inventory](scaling-assessment-2026-11-14/refuters/inventory.md).
Continuous-time survival, longitudinal, structural and policy refuters inherit their producing
estimator's costs; a point-treatment timing does not establish their runtime. Refusals are
recorded as refusals.

Several adjacent operations deserve separate budgeting. Ordinary truncation curves retarget
cached nuisances, whereas guarded DR-TMLE refits reduced regressions at every bound. A
continuous-outcome marginal-sensitivity request can fit quantile and tail learners repeatedly
across Gamma, folds, arms and sides, including a HiGHS linear program. `tipping_gamma()` can
perform approximately 1,024 nonzero retargets before root refinement under its default unit
direction. A 20-by-20 omitted-variable contour, in contrast, operates on cached elements and
does not perform 400 full fits. The inventory gives a recommendation for every such operation.

## Plots

All 14 public plotting functions completed a smoke call and a real Agg canvas draw. The
[measurement table](scaling-assessment-2026-11-14/plots/measurements.md) separates fixture
creation, summary preparation, figure construction, drawing, PNG saving and SVG saving.
Small summary plots do not grow with the original subject count once their inputs exist.
Large-data costs mostly enter through diagnostic preparation, retained subject arrays or the
number of vertices sent to Matplotlib.

The 100k/300k conditional-effect plotting fixtures include the default 10,000-draw Mammen
simultaneous band, while the separate conditional-estimator probe explicitly disables it. Their
fit times therefore answer different questions. Bounded multiplier buffers prevent a huge
allocation but do not remove the work of processing every subject in every requested draw;
the already-fitted plot's draw time must not be used as the cost of producing that analysis.
The 1m weights fixture and the attempted 1m conditional-TMLE fixture explicitly disable
simultaneous bands. The conditional-TMLE attempt hit a 180-second **combined-process** timeout
before buffered stage results were emitted, so it supplies no completed renderer timing and
does not identify which stage consumed the time. A separately labelled genuine EP effect-curve fixture
completed at 1m. These configurations cannot supply a fit-growth ratio against the lower-rung
band-enabled TMLE fixtures. A subsequent matched 100k profile identified both band-generation
cost and a separate quadratic constant-cell check, discussed below; it does not provide a
captured stack or completed stage timing for the original 1m timeout.

| Measured construction / Agg draw, seconds | 100k | 300k | 1m |
| --- | ---: | ---: | ---: |
| Influence, stored subject-level curve | 0.078 / 0.098 | 0.130 / 0.096 | 0.357 / 0.168 |
| Point overlap | 0.131 / 0.102 | 0.271 / 0.101 | 0.996 / 0.136 |
| Longitudinal weights, two times/two regimens | 0.324 / 0.158 | 0.302 / 0.152 | 0.649 / 0.185 |
| Point covariate balance | 0.184 / 0.068 | 0.251 / 0.062 | 0.436 / 0.109 |
| Cold fitted-result calibration | 0.377 / 0.148 | 0.999 / 0.129 | 3.757 / 0.149 |
| Forest from a point result | 0.068 / 0.099 | 0.066 / 0.063 | 0.102 / 0.099 |
| Conditional-TMLE effect curve | 0.776 / 0.203 | 0.858 / 0.162 | combined-process timeout; no stage timing |
| EP effect curve, separate interval-free configuration | not run | not run | 0.259 / 0.151 |

These figures exclude fit/setup time and saving; construction includes any cold summary
preparation. A prepared 1m nuisance report reduced calibration construction to 0.039 seconds
plus 0.181 seconds of draw time, after 3.572 seconds of separately recorded report preparation.
The largest successful plot-child peak was 1,096.9 MiB including its fitted input. Thirteen
1m plot attempts produced twelve completed calls and the one combined-process timeout.
The conditional-effect rug still produced roughly 3.3 MiB of SVG despite a roughly 30–40 KiB
PNG, illustrating why display/export limits can help even when canvas drawing is fast.

| Plot | Row scaling and recommendation |
| --- | --- |
| `forest` | Small per-estimate artists; no row-scaling fix for prepared estimates. Avoid generating a full result summary solely for its question label; paginate long target lists. |
| `curve` | Most routes read stored estimates. Conditional-effect plots scan modifier ranges, predict a 101-point grid and retain a rug capped at 20,000 ticks. Add `max_rug_points` or density display; preserve every reported horizon/target. |
| `sensitivity` | Draws the prepared sensitivity grid without refitting. Reuse prepared frames; no subject-row sampling needed. Budget sensitivity production separately. |
| `confounding` | Draws a prepared grid/slice. Choose panels or explicit display resolution for large grids; reuse the sensitivity result. No subject-row fix is needed in the renderer. |
| `overlap` | Already uses exact 40-bin weighted histograms. Reuse counts across normalization and drawing; optionally accumulate exact bins in row chunks. Sampling would usually be unnecessary. |
| `targeting` | Draws prepared fraction/area summaries. No subject-row fix in the renderer; its default half-sample producer has a separate severe allocation problem. |
| `weights` | Longitudinal extraction allocates approximately `25*n*T` bytes per retained regimen before quantile temporaries. Compute exact per-node summaries without materializing all NodeWeights matrices; preflight nodes and regimens. |
| `balance` | The result route scans covariates; a prepared balance report is small. Reuse that report, group display ranking once instead of repeated scans, and paginate all flagged covariates rather than dropping failures. |
| `zipper` | Depends on saved replications, not subjects. Add an explicit `max_intervals` display option for huge studies while computing coverage from every interval. |
| `calibration` | Prepared bins are cheap; a cold fitted-result call can first construct a full nuisance report with sorting and calibration regressions. Share that report or provide exact bin-only preparation; vectorize weighted-AUC tie reductions. |
| `learners` | Prepared learner weights/risks are small; a result call may prepare the same nuisance report. Reuse it and select roles/nodes when many are present. |
| `repeats` | Uses saved split-level estimates. No row-scaling fix; display all declared splits for the chosen target. Lowering split count changes estimation. |
| `bootstrap` | Uses saved bootstrap draws and bounded histograms. No subject-row fix; preserve the inference draw count and separate refitting from rendering. |
| `influence` | Sorts exact squared contributions and draws `n+1` vertices, or one per cluster. Share grouping/order/moments and add `max_points` after exact diagnostic calculation to bound display/export work. |

`notes`, `style` and `PALETTE` are utilities with no subject-scaling work. The
[full plot inventory](scaling-assessment-2026-11-14/plots/inventory.md) maps result facades,
distinguishes prepared-input from cold-result routes, and lists explicit unsupported
compositions. Its 25-family-by-10-plot source matrix was inspected, not executed as a full
benchmark matrix. Plotting notes retain the fit's inference/support qualifications.

## Recommended efficiency work

The ranking distinguishes changes that preserve the declared analysis from explicit options
that change its fitting or inferential budget.

### Sample limits should say what they limit

Add explicit limits where they save work, with `None` preserving the full-data operation.
A display limit changes what is drawn; a diagnostic sample changes the computation and can
change its reference distribution. Keep these as separate API concepts rather than a global
flag that silently samples every result.

| Proposed option | Where it belongs | Work saved | Required meaning and safeguards |
| --- | --- | --- | --- |
| `max_points=` | `influence` cumulative line | Matplotlib vertices and vector-export size after exact ordering | Compute full-data ranks, moments, top-share annotations and endpoints first; reduce only the displayed monotone line, ideally by screen-resolution bins. Record the display reduction. It does not save the initial sort. |
| `max_rug_points=` and `random_state=` | Conditional-effect `curve` | Rug artists and export size | Replace the fixed stride cap with an explicit display choice; offer density bins or seeded sampling. Keep predicted curve, intervals and full-data summaries unchanged. |
| `max_intervals=` | `zipper` with many saved replications | Interval artists and vector-export size | Label the displayed subset and selection rule; calculate and print coverage from every saved replication. Selecting only failures can be useful if stated. |
| `sample_limit=`, `sampling=`, `random_state=` | Optional approximate diagnostics and refutation entry points | Input processing and expensive refits | Sample independent units or whole clusters, preserve each selected subject's complete trajectory, and report original and effective counts, inclusion rule, seed and weighting semantics. For refuters, refit a paired baseline on the same fixed sample before perturbations. The result describes this sampled analysis; do not retain the full-data calibrated verdict without evidence for the sampling design. |
| `max_memory_bytes=` / preflight budget | Targeting-curve production, continuous-time survival, long weight diagnostics | Prevents infeasible allocations; supports chunk-size choice | Predict allocation from subjects, distinct times, half samples and other dimensions before starting. Fail informatively or run an exact bounded-memory implementation. A memory budget must not silently lower sample size or inferential repetitions. |

Histograms, overlap, binned calibration and bootstrap plots already reduce the data to small
exact summaries. Prefer chunked exact aggregation there; adding subject sampling would usually
discard information without solving a rendering problem. A `sample_limit` on a refuter must
not be implemented merely by slicing retained results: the original fit, its influence curve
and its resampling reference would then refer to different analyses. Bootstrap and subset
refuters especially need a declared outer-sample reference rather than inheriting their
full-data interpretation. Defaults should preserve the current analysis.

### Prefer existing compiled routines before new native code

NumPy sorting, quantiles, histograms and matrix operations already execute in compiled code;
scikit-learn learners and SciPy solvers also contain compiled kernels. Rewriting their callers
in C++ or Rust does not remove repeated fits or dense subject-by-time storage. First remove
redundant work and change storage/access patterns while preserving the analysis, then profile
the remaining kernel on the 100k and 1m fixtures.

For Python loops that remain measurable, prefer an existing NumPy/SciPy grouped reduction,
vectorized cumulative operation or compiled solver with matching numerical semantics. A
bespoke C++/Rust kernel is justified only after those alternatives fail a representative
profile and an equivalence check; it should accelerate a small stable operation with a
documented memory bound. Keep the estimator's statistical logic and refusal checks visible
in Python. Native code cannot make an intrinsically quadratic allocation fit into memory.

| Priority and component | Existing-library or architectural action first | When native code might help |
| --- | --- | --- |
| First: survival, density, targeting-curve memory | Factor or stream exact arrays, use compatible sparse/matrix-free designs, and batch NumPy half-sample generation before allocation. | Only a later fused streaming kernel; the current dense representation remains infeasible in any language. |
| High: conditional-TMLE constant-cell checks | Before scanning cells, return no coefficient codes when a contrast has more unique positive-weight modifier patterns than model terms. The current contrast branch skips an existing early exit and eventually returns that same empty result after quadratic work. | No native extension is needed for this branch correction. Keep the saturated-cell status calculation and its guards unchanged. |
| High: Cox event counts | Replace the Python scan of all subjects for each unique event time with `np.unique(time[events], return_counts=True)`, preserving sorted event times and Breslow counts. This removes a separate `O(n*M_event)` counting path at `survival/cox.py:84`. | No bespoke extension is indicated for this counting operation. |
| High: nuisance-report AUC and top-weight summaries | Use matching public scikit-learn weighted AUC or NumPy sorted tie-group reductions; share exact top-weight sorting or use exact partition. Verify weights, ties and degenerate cases. | Consider fusion only if a profile still identifies a meaningful multi-pass cost. |
| High for wide inputs: duplicate covariates | Use fixed-size `hashlib` fingerprints with exact byte verification, avoiding retained full-column byte keys. | Existing compiled hashing is sufficient; keep collision and signed-zero semantics. |
| Targeted: adaptive-TMLE working-model selection | First hoist unchanged held-fold slices out of the 100-lambda loop and remove repeated row scans using verified sufficient statistics. Then evaluate scikit-learn compiled coordinate descent/`lasso_path` on the identical residualized/scaled objective; preserve lambda path, unpenalized terms, strict KKT checks and support polishing. | A small kernel only if profiling isolates solver cost and existing solvers cannot meet the objective/tolerance contract. No speedup is measured here. |
| Targeted: collaborative-TMLE penalized logistic path | Investigate an existing compiled glmnet-style solver through a verified adapter before rewriting Python coordinate sweeps. Match weighted binary/symmetric multinomial loss, path/CV choices, separation and `1e-10` KKT requirements. | A bespoke kernel is a fallback after dependency and numerical-compatibility evaluation, not a presumed drop-in improvement. |
| Lower: exact density integration, drift smoothing, score accumulation | Batch predictor calls and use NumPy/SciPy BLAS/reductions already present. Profile repeated allocations and leave-one-out scans. HiGHS quantile regression already runs in compiled C++. | Fusion may help a demonstrated hot loop; it does not remove search, LP or refit complexity. |

The [native-speedup audit](scaling-assessment-2026-11-14/native-speedups.md) gives exact
source locators and acceptance conditions. These are implementation candidates from source
inspection, not benchmarked replacements or claims that a new native dependency is required.

The [matched 100k conditional-curve profile](scaling-assessment-2026-11-14/estimators/profile-plot_conditional-100000.txt)
took 16.317 seconds across study construction, estimation and curve conversion. Bands used
10.154 seconds; `_coefficients_on_constant_cells` used 5.685 seconds, including 100,000
calls to its nested `constant` function. Each forms `rows[label == pattern]`, scanning the
full label vector. The contrast branch continues before the existing too-many-cells exit
([`tmle.py:7056`](https://github.com/esbraun/cleverly-tmle/blob/619ce112172e11698c4774d752b4f627cad3ffda/src/cleverly/estimators/tmle.py#L7056)).
For a contrast with more patterns than terms, the function's final logic and documented
contract already return no constant-cell codes. Check that condition before the loop;
retain the existing calculation when patterns can saturate the model. Targeting itself
converged in one iteration in this profile. This establishes an avoidable quadratic path;
its contribution to the interrupted 1m calls remains a source-supported explanation, not
a measured 1m stage breakdown. No fix was applied to the source.

The [100k adaptive-TMLE fit profile](scaling-assessment-2026-11-14/estimators/profile-atmle-100000.txt)
supports that ordering. Its profiled total was 62.496 seconds: 3,024 `coefficients` calls
accounted for 36.148 seconds of cumulative time, 3,024 KKT calls for 7.965 seconds, and
`select_working_model` for 6.794 seconds of self time. The custom `_lasso` routine took only
2.052 seconds cumulative, about 3% of the profiled fit. Reusing exact unpenalized QR
projections/cross-products and hoisting held-fold slices are better initial targets than
rewriting that solver. These are baseline profile measurements, separate from the ordinary
latency table; no optimized implementation was timed.

One library-first candidate also has a bounded numerical witness. At 1m weighted observations,
the existing Python-loop AUC took 1.161 seconds versus 0.472 seconds for public scikit-learn
AUC on unique predictions; tied predictions took 0.366 versus 0.298 seconds. Values agreed
within `1e-12` (largest reported difference about `2.6e-14`). These are single same-process
kernel observations with different call ordering between the fixtures, not an end-to-end
diagnostic speedup or a substitute for preserving absent-class and zero-weight guards.
The raw comparison is `auc_compare` in the plotting results. It supports trying an existing
compiled library before writing a new native AUC implementation.

### Shared costs that the row count hides

The default nuisance library contains 200-iteration histogram boosting, a 300-tree random
forest, and a cross-validated L1 model (`learners/library.py:32-103`). The default outer
cross-fitting has 10 folds and learner selection has 5 folds (`methods.py:598-599`). Each
ordinary three-candidate SuperLearner fits its candidates across the inner folds and then
fits each retained candidate on its full training set (`learners/super_learner.py:340-411`).
With all candidates retained, that is 18 top-level candidate fits per nuisance and outer fold,
or 180 per nuisance across 10 outer folds, before the L1 candidate's own internal CV. Repeats,
longitudinal nodes, candidate searches and refuters multiply that cost. A linear-learner probe
therefore establishes a useful configured path, not the performance of this default stack.
For a binary ATE with two nuisance roles, the nominal count is 360 candidate fits, including
120 forests with 300 trees each. A fit-budget preview should expose these nested counts
before a user starts 60, 100 or 400 full refits.

Standalone 100k classification probes of the actual default candidates took 0.782 seconds
for the 200-iteration histogram booster and 3.274 seconds for the five-fold/eight-penalty
logistic-CV pipeline. The 300-tree random forest did not finish within a 60.040-second
process budget after fitting began. These isolate one candidate fit on the benchmark law;
they are not full SuperLearner timings or estimates of the entire default workflow. Choosing
only the faster learner changes nuisance fitting and must be explicit.

Covariate validation has an avoidable memory multiplier. Duplicate detection stores the full
byte string of every distinct column as a dictionary key (`data/validate.py:632-641`), adding
approximately `8*n*p` bytes for a float64 adjustment matrix with `p` distinct columns. The
return also selects `matrix[:, keep]`, copying the retained matrix (`data/validate.py:652`).
Use fixed-size content hashes with exact equality checks on hash collisions, preserving the
current byte-level duplicate semantics, and avoid the all-columns-retained selection copy
where ownership permits. This recommendation comes from source inspection; a speedup has not
been measured.

Several useful optimizations already exist. Simultaneous-band generation sizes its scratch
buffer by bytes and expands multipliers in place; the Gaussian option already samples from
the small target covariance matrix (`inference/multiplier.py`). Serialization already streams
through gzip and cloudpickle (`estimators/serialize.py:7-16`). These should not be proposed as
new fixes. Switching Mammen multipliers to Gaussian, reducing inferential draws, changing folds
or changing nuisance learners are explicit analysis choices, with corresponding evidence
requirements, rather than exact engineering replacements.

## Reviewing proposed optimizations

Use the [scaling and optimization review procedure](scaling-assessment-2026-11-14/review-procedure.md)
before implementing these recommendations. It requires independent design review, matched
baseline/candidate measurements, semantic witnesses, practical improvement and nonregression
limits, and a verdict for each component. An assessed bottleneck is not yet an accepted
optimization. The procedure includes sample/display controls, library-first decisions,
an evidence-packet template and rollback/follow-up requirements under the existing project process.

## Reproducibility and limits

The [environment record](scaling-assessment-2026-11-14/environment.json) pins Python,
dependency versions, CPU model, CPU quota, memory limit and thread settings. The source clone
is `/workspace/cleverly-tmle`, the plans clone is `/workspace/cleverly-beta-plans`, and the
external Python environment is `/workspace/scaling-venv`. The harnesses currently encode
this layout; use it when reproducing the recorded commands. Dependencies were installed
with `uv sync --locked --extra all` into the external environment, with pytest and psutil
added for harness tooling. No generated bytecode was written into the source checkout.

```bash
uv venv /workspace/scaling-venv --python 3.13.5
UV_PROJECT_ENVIRONMENT=/workspace/scaling-venv uv sync --locked --extra all --project /workspace/cleverly-tmle
uv pip install --python /workspace/scaling-venv/bin/python pytest==9.2.0 psutil==7.2.2
```

Each family directory contains its runner, public-call fixture, raw output and interpretation:

- [Point estimators and continuous survival](scaling-assessment-2026-11-14/estimators/report.md)
  use `run_bounded.py --case point_tmle --n 100000 --seconds 120`.
- [Longitudinal, survival, structural and dose routes](scaling-assessment-2026-11-14/longitudinal/README.md)
  use `run_bounded.py --case long_tmle --n 100000 --seconds 120`.
- [Refutation and assessment](scaling-assessment-2026-11-14/refuters/report.md)
  use `run_probe.py diagnostics 100000 --timeout 90`.
- [Plotting](scaling-assessment-2026-11-14/plots/report.md)
  uses `run.py influence:100000`; its measurement table separates construction, drawing and export.

Run each script with `/workspace/scaling-venv/bin/python` and its full path in the linked
directory. Run expensive cases sequentially on this machine. The raw records carry the
actual timeout and memory guard for each attempt: estimator runners use a polled RSS guard,
plotting uses a 4-GiB RSS guard, and refuter probes use a 5-GiB **virtual-address-space**
limit. These are different protections and are not interchangeable measurements.

Operation timers exclude import and fixture construction where the family report says so.
RSS is a whole-process peak, including imports, the producing fit and earlier operations;
it is not additional memory attributable to one assessment or plot. Polling can miss brief
peaks. Single-run timings have no estimated uncertainty. Initial tiny smokes sometimes
overlapped; larger cases used the shared heavy-run coordination. Early 10-second smoke
timeouts could expire during cold source compilation/import before fitting, and corrected
harness refusals remain recorded as separate attempts. Neither is evidence of an estimator
scaling defect. A timeout without an operation-start marker bounds process time only.

The finite synthetic fixtures cover modest covariate, node, regimen, cause and target counts,
ordinary overlap, and the stated nuisance configurations. They do not certify arbitrary
learners, wide/high-cardinality adjustment sets, weak overlap, many clusters/targets, repeated
splits, every survival law, or distributed execution. Allocation formulas and source-only
recommendations are labelled separately from completed calls. No Cleverly optimization was
implemented. The isolated AUC comparison does not measure an optimized full pipeline.
