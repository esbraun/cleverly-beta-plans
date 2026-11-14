# Refutation, validation and sensitivity scaling inventory

Source: cleverly-tmle `619ce112172e11698c4774d752b4f627cad3ffda` (2026-11-14).
Source was read only. All paths below are relative to its `src/cleverly/`.
This is an exploratory engineering assessment, not calibration evidence or a claim that
an assessment is licensed on every estimator composition. Family-specific refusal
rules remain authoritative.

Evidence codes: **M** successful public call measured on the described fixture;
**S** source analysis only; **P** measured primitive with inspected caller. The
code **T** denotes a public call interrupted by its time budget, not a success. The
companion report/raw JSONL identifies the tested sizes and any failed attempts.
Symbols: n rows/independent subjects; F outer nuisance folds; R estimator split
repeats; B perturbation draws; A treatment arms; T longitudinal nodes; K targets;
d covariates; U independent evaluation units; D half-sample draws.
One full refit preserves the producing estimator's learners, folds, repeats and
targets. Thus a repeat count is a multiplier on the entire estimator, not just its
targeting step. The measured explicit binary learner configuration has F=5,R=1,
two covariates and 10 logistic learner fits per full refit (5 Q and 5 g).
Nested Super Learner selection introduces further inner fits. These runs do not
measure the default nuisance library.

## Every refute test

Entry points: `validation/refute.py:5086`, `_KNOWN_TESTS:824`. The default request is
placebo + random_common_cause + subset. Defaults at lines 174–194 are 20/20/20,
100 for bootstrap assessments, and 400 for each generated-outcome assessment.
Do not lower these budgets or change folds as an allegedly equivalent optimization.

| Test | Evidence; work and retained memory | Recommendation |
|---|---|---|
| `placebo` | M (explicit reduced budget and default where reported). B=20 complete nuisance-and-target refits on n rows; treatment permutation/draw is O(n). Longitudinal Markov draws add node/state work; continuous-neighbour routes sort (O(T n log n)). A banded-support fit first retains **all B replacement data sets** (`_band_placebo_sets:4837`, call at 5340), so memory can approach B copies of data plus one full fit. | Keep exact refits and draw law. Stream validated band draws using recorded seeds/two-pass preflight rather than retaining B whole datasets; share immutable original arrays in replacement containers. Expose budget/full-fit count before execution. |
| `random_common_cause` | M. B=20 full refits with one additional noise column (or one per node with `noise_nodes=True`). `seed_spread=True` adds B unchanged-data refits: 40 instead of20 for this test (`refute.py:5549–5588`). | Avoid repeated copying of unchanged data, preserve paired original-fit seed/folds. Keep seed-spread work explicit and price it as additional full fits. |
| `subset` | M. B=20 fits on about .7n rows by default. Before any fit, stores B index arrays (`refute.py:5599`), about B*.7n*8 bytes for iid int64 indices (112MB decimal at1m,B20), plus sampled data and fit. | Preserve preflight and sample semantics; use recorded seeds/two-pass index generation to bound index memory, and share/copy arrays only as required. Do not call a reduced subset fraction an engineering-equivalent fix. |
| `negative_control_outcome` | M at2000 rows. One full control-outcome refit, not B refits. May switch the outcome learner/family to fit that control (`refute.py:5629`). | No special repeat change needed. Reuse immutable inputs; show the actual control learner and family because its cost can differ from the original fit. |
| `future_treatment` | M at2000 rows on a two-node LTMLE. One newly constructed **point TMLE**, fit on units at risk at the selected longitudinal treatment node, with declared history and max(1, original F) folds (`refute.py:4678`). May resolve a default regression library if the original outcome learner is classifier-only and the control is continuous. | Retain declared history/at-risk population; warn about/price the replacement nuisance learner before execution and avoid unnecessary history-frame copies. |
| `dummy_outcome` | M at2000 rows,B10 (descriptiveL1) and actual defaultB400 on an identified Gaussian ATE. Opt-in B=400 full generated-outcome refits; requires a registered process, exact target and eligible family. A budget<10 refuses; below400 has a different descriptive reading. `_generated_outcome_test:4017`, `_run_empirical_refits:3356` stream individual replacements and retain scalar records. | Existing sequential generation has suitable O(one fit) row memory. Add restartable per-draw checkpoints/progress and budget estimates, keeping all400 inferential draws when requested. |
| `simulated_outcome` | M at2000 rows,B10 (descriptiveL1) and actual defaultB400 on an identified Gaussian ATE. Opt-in B=400 full fits; adjustment-dependent process computation adds O(nd) and target-reference work. Replacements are streamed; results/failures O(BK). | As dummy outcome; cache process components that are identical across draws and preserve exact generated law/target. |
| `plasmode` | M at2000 rows,B10 (descriptiveL1) and actual defaultB400 on an identified Gaussian ATE. Opt-in B=400 full fits, plus fitted conditional resampling law, resampling W/cluster patterns and supplied outcome process (`refute.py:4050`). Longitudinal support has further fitted mechanisms. | Retain streaming draws and scalar records; cache the frozen plasmode law once as current point route does. Checkpoint by seed. Do not replace with oracle or held-W law without an explicit different analysis. |
| `bootstrap_stability` | M at2000 rows,B10 and actual defaultB100. Opt-in B=100 complete bootstrap refits with original-fold membership/seed handling. `_bootstrap_design` retains seed descriptors, **not B*n index arrays** (`inference/bootstrap.py:103–144,703`); samples are generated one at a time by `_run_empirical_refits`. | No B*n bootstrap-index fix needed on this route. Add checkpoints/progress and immutable-array reuse; keep cluster-occurrence relabeling and original folds. A lower B changes descriptive precision. |
| `bootstrap_measurement_error` | M at2000 rows,B40 (minimum of unchanged default empirical rule) and actual defaultB100. Opt-in B=100 bootstrap refits plus declared variable perturbations and control reading. Shares streamed bootstrap design and empirical refit engine (`refute.py:3865`). Minimum-budget inclusion rule can refuse before fits. | Reuse exact streaming design; cache encodings/column locations and immutable unperturbed arrays, retaining perturbation law, inclusion rule and draw budget. |

For default ordinary point refutation, expected full work is 20 fits at n +20 at n
with d+1 covariates +20 at .7n, or about54 n-sized fits if fit cost were exactly
linear. This last equivalence is only a rough operation-size accounting: learner
training and convergence need not scale linearly. All60 are **actual full refits**.
Longitudinal/hazard/MTP, structural and continuous-survival facades replay their
own estimators or apply explicit eligibility refusals. Multiply by their nuisance,
time-grid, regime/dose and targeting costs; point timings are not timings of those
families. See `validation/longitudinal.py`, `_structural_refute.py`,
`_continuous_survival_refute.py`, `_markov_placebo.py` and `_band_placebo.py`.

## Public validation and facade operations

| Operation(s) | Evidence; cost | Recommendation |
|---|---|---|
| `score_check` / `diagnostics.score_equations` | M; scans stored score/targeting state across R,K,A (typically O(n R K), plus any score recomputation); no nuisance refits. `validation/score.py:589`. | No special algorithm change needed for small K; avoid repeated reconstruction, cache by tolerance as facade does. |
| `nuisance_diagnostics` / `diagnostics.nuisance_models` | M; no nuisance refit, but it **fits calibration regressions** on stored predictions. Weighted AUC sorts each model's n predictions and walks tie blocks in Python (`validation/nuisance.py:1309`); calibration designs have n*(F+1) cells (`1341`). More arms/nodes/models/repeats multiply work. | Vectorize exact weighted-AUC tie-block accumulation; reuse sorted values/calibration sufficient statistics across summaries. Keep folds and cluster sandwich unchanged. Label this as cached-prediction diagnostics, not O(1). |
| `correction_check` / `diagnostics.corrections` | S; DR-TMLE-only array arithmetic over every repeat, reduction and arm (`validation/drtmle.py:587`), with stored reduced regressions; no refits. | No special change for small A,R. Reuse shared masks/residual arrays and retain all-draw checking. |
| `diagnostics.influence` | S; `inference/sparse.py:344` reads stored influence curves per estimate, cluster sums/quantiles/concentrations. Linear or sorting cost in n per estimate, not a fit. | Compute repeated cluster grouping/order once; share concentration primitives and cache the small report. |
| `validate()` | M; runs only supported cheap/cache checks and caches result (`assessment.py:4782`). | Keep cheap-only contract. Share primitive summaries among support, score and influence operations rather than rescanning identical arrays. |
| `assess()`, diagnostics/sensitivity `run_all` | M for ordinary binary default; dispatch/capability checks plus eligible default cheap operations. Refits/retargets require explicit opt-in; user-supplied arguments alter selected work (`assessment.py:4805`). Cached repeat measured separately. | Expose estimated included work from capabilities. Cache operations once under normalized arguments; preserve unsupported/refused entries. Do not assume the entire opt-in battery is cheap. |
| `assessment_capabilities`, facade `capability/capabilities` | S; metadata/signature/rule checks mostly independent of n, though eligibility can inspect arrays or fitted support declarations. | No special change needed; avoid eagerly triggering costly support/policy computations merely to show metadata. |
| `CoverageStudy.run/run_replication` | S; default100 independent full estimator fits, n_jobs=1. Per-fit data and result released after scalar `ReplicationRecord`s are made; checkpoints available (`validation/simulation.py:756,850,958`). Work scales in100*n and estimator internals; jobs multiply simultaneous fit memory. | Use existing deterministic checkpoints; expose fit/memory budget and bounded worker count. Never reduce replications as an equivalent inference optimization. |
| `StructuralNestedMeanResult.check_model` | S; `longitudinal/structural.py:2356` defaultn_splits5 on cross-fitted results reuses the original structural fit, then adds4 structural refits and5 nonparametric LTMLE fits: **9 complete additional fits**. In-sample mode adds1 LTMLE fit and ignoresn_splits. Retains5 difference-curve arrays of shape(n,K_contrasts), then covariance/Satterthwaite routines make centered/stacked copies (`1155,1180,2466`); returned `StructuralModelCheck.ltmle` also keeps the entire first nonparametric fit. Continuous static-dose nodes refuse because no regular nonparametric comparator exists. | Expose the9-fit default budget; share exact fold partitions and immutable data. Stream per-row split sums/squares and per-split cross-products to avoid repeated full(n_splits,n,K) temporary stacks, while retaining the specified between-split covariance and small-df reference. An explicit compact-result option could omit the retained LTMLE artifact while preserving the test numbers, but must state the lost replay detail. Do not silently reduce splits or substitute a point-only comparison. |
| `summarize_replications`, result `summary/to_frame/to_dict` and scalar containers | S; O(number of scalar replication/target records), generally independent of original n. `DirectoryCheckpoint` performs one small JSON file per replication. | No special row-scaling change needed; avoid rendering huge record-level tables by default. Plot methods belong to the plotting inventory. |

## Every exported sensitivity function

| Operation(s) | Evidence; cost and dimensions | Recommendation |
|---|---|---|
| `positivity_report` / `diagnostics.support` | M point route; cached predictions, quantiles and repeated top-weight sorts over n per arm/target/repeat. Longitudinal/regime/shift/continuous families have distinct support reports. | Reuse exact sort/order per weight profile. `top_weight_share` currently fully sorts twice for1%/5% (`data/weighting.py:655`); one shared order or exact partition eliminates duplicate O(n log n) work. Preserve exact weights and score masks. |
| `covariate_balance` | M; O(ndA) weighted moments over observed and inverse-probability weighted groups, no nuisance refits (`sensitivity/balance.py:335`). Sequential treatment refuses. | No special change needed for small d,A; chunk covariate moments for wide d and avoid column copies. |
| `truncation_curve` | M point route; default7 canned bounds plus the fitted pair, deduplicated; full reported target set. Ordinary TMLE/unguarded routes retarget cached nuisances once per bound per R. Guarded DR-TMLE refits reduced regressions at every bound; derivative C-TMLE reruns derivative update (`positivity.py:1399,1559`). | Cache immutable shared nuisance state, stream bound results, avoid copying full data per bound. Price guarded/derivative exceptions separately. Selecting estimands or bounds explicitly changes the requested report, so never silently narrow them. |
| continuous-survival `truncation_curve` | S; default5 floors. Re-estimates initial hazards once, verifies exact replay, then reruns targeting at other floors. Keeps **extra (2,J,n,M) hazards + (2,n,M) product**, beyond fit peak (`survival/diagnostics.py:395`). | Bound memory using actual J,n,M before running. Reuse stored initial hazard artifact or chunk replay/targeting exactly; do not silently coarsen the event grid. |
| `evalue`, `evalue_from_rr` | M `evalue`; scalar RR transformation is O(1). Continuous standardized outcome/stratum routes may scan n for weighted SD (`evalue.py:896`); no fit. | No special change needed; cache weighted scale when many aliases use it. Keep baseline-risk/scale semantics. |
| `sensitivity_elements` | M ordinary point; representer/residual moment and influence calculations O(n R A/K). Consistent-mechanism opt-in on selecting C-TMLE can add F treatment-learner fits per R (`omitted_variable.py:1132`). | Reuse cached draw elements and exact masks; expose and cache full-mechanism refits separately. Higher-dimensional stacked second-order corrections can depend quadratically/cubically on parameter-layout size, not only n. |
| `omitted_variable_bounds`, `robustness_value` | M; reuse/cache elements, then scalar root searches/median combinations over R; interval influence variance scans n. `omitted_variable.py:2769,3555`. | Cache moments/variance cross-products for repeated sensitivity strengths, keeping reference distribution and all R draws. No special row-scaling change needed for one bound. |
| `contour_data` | M; element construction once then default20*20 scalar grid cells, each median over R (`omitted_variable.py:3689`). **Not400 full fits**. | Vectorize scalar grid/median arithmetic if needed; no special n-scaling change needed once elements cached. |
| `benchmark` | M at1m; one full short-model refit dropping the explicitly supplied covariate group, plus full/short moment extraction (`omitted_variable.py:3426`). One group is one fit, not one fit per named column. | Reuse full-model elements, retain exact short fit. Cache by dropped group/seed/configuration and expose full-fit cost. |
| `marginal_sensitivity_bounds` | M binary100k/300k/1m and continuous10k; T continuous100k (82.265s before termination); defaultGamma=(1,1.5,2), R repeats, wanted arm-side combinations. Binary route array arithmetic, no quantile/tail fits. Continuous Gamma>1 fits **2 quantile +2 tail candidates** per F, arm and side; two-arm continuous-outcome ATE with2 nontrivialGamma yields160 candidate fits atF5,R1. Quantile default includes `QuantileRegressor(alpha=0,solver='highs')` and shallow boosted quantile; tails linear+boosted (`marginal.py:581,698,1003,1212`). Gamma1 needs no such fit. Selecting C-TMLE additionally refits full mechanism in each `_draw_sides` call. | Cache identical full-mechanism refits across Gamma, share complementary quantile work where exact, and profile LP candidate. Make learner cost visible. Alternative quantile learner is an explicit analysis choice with different support reading; never silently replace the default candidate or downsample it. |
| `missingness_tilt` | M at100k; default11Gamma, retargets cached predictions over nonzeroGamma, R and selected tiltable targets (`missingness.py:459,664`). Requires missing outcomes and eligible fit. | Reuse immutable tilt/targeting state and cached zeroGamma estimates; stream rows. Do not recompute original nuisance fits. |
| `tipping_gamma` | T at100k (50.616s before termination); baseline +dense probe grid:257 search points plus1025 transition points per distinct nonzero absolute arm multiplier, deduplicated, then Brent roots (`missingness.py:1188,1278`). Default unit direction gives1025 unique probes on[-8,8], about1024 nonzero retargets, with further root evaluations. All expensive despite zero nuisance refits. | Precompute exact gamma-invariant pieces/low-dimensional sufficient statistics; cache evaluatedGamma and target-only results. An adaptive bracketing replacement must demonstrate the same nearest-root semantics, including nonmonotone arm-specific directions, before claiming equivalent results. |
| `simulated_confounding` | M API completion at1m on a2x2 grid (cell-level health was not serialized); explicit Cartesian strength grid, no implicit default grid. One anchor may reuse original, nonanchor cells refit after declared treatment/outcome perturbations; more treatment components/intermediate axes multiply cells (`simulated_confounding.py:1722`). Optional observed-covariate calibration adds regressions. | Preflight product of axis sizes/full-fit count; stream deterministic cells/checkpoints and reuse immutable arrays/anchor. Do not silently thin the grid. |

## Curve-specific assessment surface

Family evidence boundaries: ordinary binary point TMLE has measured summaries,
refutation/default-repeat and row ladders; identified Gaussian point ATE has
generated-outcome probes; two-node LTMLE has measured Markov placebo/noise/subset
and future-treatment calls at2000 rows. CTMLE, DR-TMLE, IPTW, EP, learned-rule,
fixed-regime/shift/incremental, structural, adaptive-trial, hazard and continuous
survival **assessment compositions are source-only**, except where a named
shared primitive's evidence is explicitly stated. Their producing estimators
have separate benchmark inventories. Eligible adapters replay the stored family
estimator, so measured point timings cannot establish their assessment runtime.

Source `_curve_assessment.py`; producing fit must be retained. These are S unless raw
evidence explicitly records otherwise. Support/nuisance/scores delegate to the producing
fit (EP score uses its debiasing feature scores), inheriting its row cost and cache.

| Operation | Cost | Recommendation |
|---|---|---|
| `calibration` | DefaultF_outer=5 full refits on .8n, predicts held-out curves, then bins/calibrates (`455`). Each full refit still has its own inner nuisance cross-fitting. | Share the exact outer predictions with `risk_comparison` when folds/config match; do not remove outer or inner folds. |
| `risk_comparison` | Same5 full outer refits, plus per-fold least-squares comparator regressions (basis dimension b adds O(nb²+b³)) (`509`). | Cache shared predictions/design and solve exact comparators from sufficient cross-products when numerically appropriate. |
| `stability` | Default5 full-n refits and n*5 prediction matrix; Cosine/BSpline adds1 alternative-basis full fit (`569`). | Accumulate per-row mean/variance online exactly within numerical tolerance instead of retaining every prediction, and expose optional alternative fit. Preserve all5 seeds. |
| `modifier_stability` | (p_modifiers+1)*5 outer full fits (`645`), plus predictions/risks. | Cache the full-model outer predictions and unchanged nuisance fits where mathematically identical, preserve each distinct modifier-omission model. Show the multiplier before running. |
| `targeting_curve` | Two half-data full fits (training curve +evaluation ATE), then defaultD=2000 half-samples (`680`). The downstream mask allocator is a high-priority memory defect at largeU, below. | Stream exact half-sample draws before mask allocation, retaining fold/train/eval and ranking/tie semantics. Report D and U separately from original n. |

### Targeting-curve mask allocation (source-derived guard)

`targeting_curves.py:417–426` allocates `keys(D,U)` float64, full
`argsort(keys,axis=1)` int64, then `mask(D,U)` float64. `chosen` is a sliced
view, so its full argsort backing allocation remains live while mask is allocated.
At least24*D*U bytes coexist, excluding sort workspaces and the fitted result.
For defaultD2000 this is4.8GB decimal atU100k,14.4GB atU300k,
48GB atU1m. The curve facade's split=.5 halvesU on iid rows:
2.4/7.2/24GB for original n100k/300k/1m. A cluster analysis depends on **U**,
not n for this allocation. Later `half_sample_draws(chunk=...)` chunks reductions
only after this entire mask matrix exists; it cannot fix the initial allocation.
No unsafe target-scale allocation was attempted. Exact draw-batched mask generation
can preserve the RNG order and each draw's ranking and reduce retained memory to
O(chunk*U); it must also release keys/order before processing each batch.

## Explicit sample limits and compiled implementations

An optional `max_samples`/`sample_limit` can be useful for a deliberately approximate
refutation workflow, but it changes the fit assessed. It must never silently cap the
rows of the current public `refute(result)` call while printing its existing
full-data reference/verdict. A separate explicit sampled mode should:

1. Select rows once under a recorded seed and declared strata, or sample **whole
   independent clusters** under a cluster design. Report requested cap, actual row
   count, number of independent units, sampling probabilities and any design weights.
   A whole-cluster sample may exceed a row cap and must say so.
2. Fit a **new baseline on those same sampled rows**, preserving nuisance learners,
   folds, targeting and perturbation budgets. Run each perturbation relative to that
   sampled baseline; retain the original full-data estimate separately. Comparing
   sampled refits to the original n-row baseline would mix sampling movement into the
   refutation statistic and invalidate a purported paired-noise reading.
3. Label results as assessment of the sampled analysis, with uncertainty based on
   its actual independent-unit count. Do not inherit a full-n verdict or promise
   the same fitted estimate/target population after data-dependent selection. Any
   population/transport weighting choice needs its own declared semantics.
4. Keep fewer draws, altered folds and alternative nuisance learners as separate
   explicit controls. They are analysis/precision choices, not exact speedups.

For summary-only diagnostics, an explicit sample can approximate AUC, balance or
tail summaries, but full-data exact scans were already feasible at1m in this small
fixture. Exact streaming moments/quantiles or shared sorting should come first;
tail/positivity diagnostics must not silently hide rare extreme units. Rendering
limits and their semantics belong to the plots assessment.

Use existing compiled libraries before bespoke C++/Rust:

| Hot path | Existing implementation and first action |
|---|---|
| Weighted AUC Python tie-block loop (`nuisance.py:1309`) | Replace/compare against `sklearn.metrics.roc_auc_score(..., sample_weight=...)`, already available, or exact vectorized NumPy stable-sort +tie starts +`reduceat` +cumulative sums. Test weighted ties, zero weights and one-class refusal semantics. A native extension is premature. |
| Repeated top1%/5% full sorts (`data/weighting.py:655`) | One NumPy order shared by both thresholds, or NumPy `partition` for exact top-k sums; preserve ceil/tie counting. Sorting and partition already execute natively. |
| Targeting half-sample allocator | Batch draws first. NumPy RNG, `argpartition`/`argsort` and array reductions are compiled; `argpartition` can select exactly half, but preserve tie/RNG semantics and validate reproducibility. Rust cannot compensate for allocating the fullD*U matrices. |
| Continuous marginal quantile candidate | `QuantileRegressor(solver='highs')` already calls SciPy's compiled HiGHS LP solver. Inspect solver scaling/threads/sparse formulation and reuse mathematically identical subproblems; do not suggest rewriting the solver in C++. A different quantile learner is an explicit analysis choice and changes the support reading. |
| Calibration/Newton, targeting and sensitivity arithmetic | NumPy/SciPy linear algebra already calls compiled BLAS/LAPACK; vectorize/cache repeated residuals/designs and profile first. Bespoke kernels are justified only by a measured residual hotspot after array-copy and algorithm fixes. |
| Full nuisance refits | Reuse existing efficient sklearn/histogram-boosting/native learner backends when explicitly chosen; any learner substitution changes the finite-sample fitted procedure. Exact checkpointing, immutable data sharing and bounded parallelism preserve the requested procedure. |

The highest-value exact fix is mask streaming, followed by avoiding repeated
whole-data sorts/copies and sharing immutable assessment primitives. Native code
does not remove the60/100/400 full-estimator multipliers.
An optional bounded per-draw process pool could reduce wall time while preserving
the requested fits. Precompute deterministic draw seeds/folds and any frozen rule,
retain the same output/failure order, and enforce an estimated per-fit memory
budget. Use one parallel layer: when draws run in parallel, inner learner/BLAS
parallelism must remain bounded. This is a proposed engineering change, not a
measured speedup or an instruction to launch all cores irrespective of memory.

Constants, dataclasses and exported process/noise/rule declarations construct small
objects; their expensive `draw/sample` work is included in the owning operation.
Result `plot()` methods and completed rendering are assessed in the separate plots
inventory. No arbitrary custom learner/callback can have a universal complexity bound.
