# Point-estimator and continuous-survival scaling evidence

Source: `cleverly-tmle` commit `619ce112172e11698c4774d752b4f627cad3ffda` (2026-11-14).
Environment versions/hardware are pinned in [`../environment.json`](../environment.json): Python 3.13.5, NumPy 2.5.4, SciPy 1.18.1, sklearn 1.9.1; 16 GiB cgroup memory and four CPU quota, all timed fits use one worker/native thread.
No source changes. Read root `AGENTS.md` and `CLAUDE.md`. Harness and measurements live here;
longitudinal, dose-response, structural nested mean, MSM and learned-policy assessment belongs
in the sibling `longitudinal/` directory. These are exploratory single repetitions, not an
inferential validation study.

## Reproduction and measurement

Use `/workspace/scaling-venv/bin/python run_bounded.py --case <case> --n <n> --seconds 120`.
The runner creates a fresh Python subprocess per case; it checks `/proc/<pid>/status` every
50ms, kills the process group above 5,120 MiB RSS or its wall deadline, and stores raw stdout,
stderr and a JSONL result. Single-thread BLAS/OpenMP and `PYTHONDONTWRITEBYTECODE=1` are set in
the child. Peak resource RSS is the child-reported Linux `ru_maxrss`, divided by 1,024 to MiB;
polled RSS can miss a brief peak and a killed child has no final resource measurement. The
budget includes imports and fixture construction; operation timing excludes both. The runner
has no operation-start marker for a timeout, so a timeout is a whole-process lower bound,
not an exact lower bound on fit time. There are no child processes in the selected single-job
learner configurations. Other-family timing overlap is recorded explicitly.

Point fixture: seed 20261114, four independent normal covariates, binary treatment with
probability expit(0.2 W1 − 0.2 W2), binary outcome with probability
expit(−0.4 + 0.5 A + 0.3 W1 − 0.2 W2). It has ordinary overlap and no missingness or clusters.
The cheap configuration uses a binomial `cleverly.learners.GLM` outcome regression and
`sklearn.LogisticRegression(max_iter=1000)` treatment model, three outer folds, one repeat,
and one ATE. DRTMLE additionally gets explicit linear reduced-outcome and residual regressions
and a logistic reduced-treatment model. AdaptiveIPTW uses a linear outcome-side reduced model.
Those are deliberately selected parametric benchmarks, **not the default algorithm's runtime**.

The ATMLE fixture adds independently sampled trial membership S~Bernoulli(0.4) to the
point law; it has no trial/external outcome bias or source covariate shift. It exercises the
working dictionary and selection machinery but is not a difficult biased-external-data stress
case. Variable importance adds a second binary candidate B with probability expit(0.2 W2),
and fits both A and B as candidate treatments while adjusting for the other candidate.
Continuous survival uses the same treatment draw, one baseline covariate W1, event time
Exponential(rate=exp(−1+0.3 W1−0.4 A)), and independent censoring
Exponential(rate=0.15); observed time is their minimum and event code indicates which won.
Horizons are 1 and 2. These simple small-p laws assess scaling, not general scientific coverage.

The untouched default ATE uses ten outer folds and five learner folds. The default library
contains HistGradientBoosting (200 iterations), RandomForest (300 trees), and standardized
L1 LogisticRegressionCV (5 internal folds, 8 Cs) for each binary nuisance. At the basic
candidate-library level two nuisances × ten outer folds × (five inner fits + one final fit)
× three candidates = 360 candidate-fit calls, including 120 forests / 36,000 trees. The
penalized candidate's own tuning has another nested CV layer. This count excludes additional
refits/fallbacks, and is specific to this two-role binary fixture.

## Component inventory and recommendations

| Public method / engine | Evidence and dominant dimensions | Concrete recommendation |
| --- | --- | --- |
| `TMLE`, `tmle`, `TMLEMethod` point ATE | Public calls measured below; fixed-arm/fixed-p designs primarily retain O(nK) predictions and perform fold-specific model fits. Default nested ensemble costs dominate the selected cheap route. | No special row-algorithm change needed for small-p parametric ATE; document/report planned fits and learner cost before expensive default fits. Add profiling of training, prediction, targeting and retained cache separately. |
| Point ATT, ATC, counterfactual means, RR/OR, PAR/PAF, natural-course mean | Shared TMLE nuisance and targeting primitive inspected; not each separately timed. They reuse arm predictions. Multiple arms K, strata S, multiple queries and retained counterfactual designs increase memory/time. Natural-course complete-data mean can be closed form. | Reuse a compatible common nuisance fit when the public target allows it; avoid redundant arm-design copies and expose target counts; no universal ATE timing claim for all variants. |
| Missing outcome/treatment, known mechanisms, arm-specific outcomes | Source-only variants of point TMLE: coarsening adds observation nuisances and companion designs; per-arm outcome fitting adds one learner per arm. Declared known mechanisms avoid fitting those mechanisms. None is represented by the complete-data ATE timing. | Budget additional nuisance roles and retained companion arrays; reuse compatible masks/designs, and use a known-mechanism declaration only when scientifically justified. |
| Controlled direct effect / intermediate-variable route | Source-only: additional intermediate levels and outcome prediction designs in `_nuisance.py`; distinct supported route. | Estimate cost using arm × intermediate-level prediction blocks; batch prediction and share unchanged design columns without changing the target. |
| `CTMLE`, `CollaborativeTMLEMethod` | Public cheap greedy calls measured at 1k/100k and time-bounded at 1m; all six other strategies measured at 1k. Strategies `greedy`, `ordered`, `discrete`, `lasso`, `learners`, `derivative`, `oat` have distinct search costs. Default selector has five selection folds and two selection-inner folds, beyond outer nuisance folds. Greedy can examine O(p²) candidate additions; ordered follows O(p); declared candidate/lambda/library sizes are additional multipliers. | Profile/cache fold-local common outcome predictions and repeated targeted-loss ingredients; report candidate count and search fits. Choosing a different strategy or narrowing a candidate set changes the analysis and must be explicit. |
| `DRTMLE`, `DRTMLEMethod` | Public cheap guarded foldwise call measured. Default foldwise slabs in `_nuisance.py:2980` retain K copies of arm/observed/propensity arrays and refit leave-two-fold-out primary nuisances over K(K−1)/2 pairs. `targeting.py` allows 50 outer correction rounds by default, with reduced regressions refit as the state changes. Fixed K avoids n² row storage, but K² model work is substantial. | Preserve foldwise independence: reduce redundant array copies and reuse only state-independent artifacts. Do not advertise `guard=()` or pooled reductions as equivalent speedups; they change the estimator/construction. Expose correction rounds, pair-fit counts and slab bytes in diagnostics. |
| `AdaptiveIPTW`, `AdaptiveIPTWMethod` targeted / one-step | Public targeted cheap call measured through 1m and one-step form at 1k; source confirms both forms, shared propensity and reduced-outcome fitting. Each arm and targeting round adds work. | Cache scalar/design terms that do not change across weight updates; preserve both form semantics. Explicit parametric reduced learners can be economical but require their own modeling justification. |
| Conditional TMLE / `ConditionalContrast(model=...)` / `EffectCurveResult` | Public two-term Linear projection measured at 100k and time-bounded at 1m with cheap nuisances and simultaneous bands explicitly disabled. The profiled constant-cell check adds O(nP) work over P modifier patterns, making continuous-modifier projections quadratic until its early-return bug is fixed. Basis dimension q controls dense designs O(nq), weighted regression O(nq²), and matrix solves. | Batch or share basis/design construction and accumulate cross-products in blocks; retain the same exact projection. Report q and requested bands; absence of bands here is a deliberately narrower benchmark. |
| `EPMethod`, `EPEstimator` | Public fixed Linear sieve measured through 1m; default CV-selected sieve with cheap nuisances measured at 1k. This is the interval-free EP estimator. Default `model=None` searches additive cosine/indicator sieve sizes 1–6 by CV; `_cross_validate` at `ep.py:1181` refits nuisance fits inside each outer training fold and evaluates each size. The fixed-sieve timing does not cover that default search. | Show whether size is fixed or selected and report nested nuisance-fit count. Reuse nested nuisances across sizes as already done; cache common basis prefixes/cross-products where exact. A fixed sieve or different final learner changes the fitted analysis. |
| `AdaptiveTMLEMethod`, `AdaptiveTMLEResult` / trial-with-external-data route | Public default CV-form with cheap nuisance learners measured at 1k/100k, pooled form at 1k. Default outer folds=5 rather than point TMLE's10. Source `atmle.py` and `_working_basis.py`: several source/treatment/outcome nuisances, cross-fitted lasso selection and bias/effect working models. Default dictionary has continuous linear terms, five hinge knots and pairwise products, so q grows O(p²). | Report nuisance roles, working dictionary width and fold-wise selection cost. Reuse dictionary transforms and Gram computations when numerically identical; block dense transforms for large n. Switching pooled/CV form or changing working dictionary changes the analysis and target projection. |
| `variable_importance` | Source `variable_importance.py:391–454`: prepares one CausalData per candidate, then performs one full estimator fit per candidate and retains every fit. Other candidate variables enter each adjustment set by default. | Budget C full fits and O(C × retained-fit-size) memory; offer streaming summaries / explicit cache retention controls. Do not share fitted nuisances across different candidate-treatment roles without a derivation. |
| `ContinuousSurvivalTMLE` / `TimeToEvent(grid='continuous')` | Small public call measured below; 100k/1m distinct-time runs guarded by source-derived allocation. Grid includes every distinct observed follow-up time at/before the last requested horizon (`engine.py:692`). Dense arrays scale with n × M × causes; targeting iterations add the same multiplier. | Highest-priority redesign: keep Cox initial hazards factorized, compute targeting/evaluation in subject blocks, and retain only necessary subject×target summaries. This needs a design preserving the global update and its score checks. Add a cgroup-aware preflight for actual n, M, J and simultaneous live arrays now. |
| Continuous survival cause-specific risk/contrasts, restricted mean and lost-time summaries | Same dense grid primitive inspected; restricted-horizon weights add target rows without removing dense n×M hazards. More causes J and target rows Q increase arrays/metric work. | Report n,M,J,Q and initial projected bytes before fitting. Coarsening distinct event times/downsampling changes the modeled analysis; a tied-time example only describes a different input law, not an exact remedy for distinct times. |

## Continuous-time safety bound

For J causes, the initial `dlam` allocation has shape `(2,J,n,M)` and `dgam` has
`(2,n,M)` (`survival/engine.py:724–725`): together **16 (J+1) n M bytes** of float64,
before survival, retention, products, targeting directions, boolean event/at-risk arrays and
model-selection temporaries. For one cause and M=50,000, n=100,000 these two arrays alone
need 149.0 GiB; at n=1,000,000 and M=500,000 they need 14.55 TiB. These are illustrative
arithmetic bounds, not measured allocations. The actual M depends on observed follow-up and
the last target. `survival/_targeting.py:240` allocates another `(2,J,n,M)` direction, and its
documented step cost is O(JnM). Merely retaining fewer reported horizons does not remove the
event grid before the last horizon.

Default continuous survival nuisances differ from point-TMLE defaults: three Cox hazard models
(treatment, main terms, interactions), selected with inner CV, and a propensity selector.
The quadratic dense subject×event-time representation is an engine constraint even with these
parametric nuisances. The current Cox `_risk_sets` also repeatedly scans all subjects per distinct event time to count deaths; that is a second O(n × event-times) cost, multiplied by model selection/refits, independently of dense targeting storage. Compiled NumPy grouping can remove that counting algorithm before any native rewrite.

## Measurements

Operation seconds and child peak RSS below exclude fixture/import time from the timer but
include their retained memory in peak RSS. All are single-thread, single-worker runs.

| Public call / selected configuration | 1k: seconds / MiB | 100k: seconds / MiB | 300k: seconds / MiB | 1m: seconds / MiB |
| --- | ---: | ---: | ---: | ---: |
| Point TMLE, GLM/logistic, 3 folds, ATE | 0.121 /197.6 | 0.607 /246.8 | 1.366 /355.4 | 4.149 /741.2 |
| Greedy CTMLE, same cheap primary models, default selector folds | 1.335 /198.9 | 12.883 /413.8 | not measured | 120s timeout /2358.9 sampled |
| Guarded DRTMLE, 3 folds, explicit cheap reduced learners | 1.566 /200.6 | 3.488 /354.1 | not measured | 36.150 /1743.7 |
| AdaptiveIPTW targeted, linear reduced outcome/logistic treatment | 0.424 /199.6 | 0.716 /259.1 | not measured | 6.913 /830.9 |
| EP, fixed two-term Linear sieve, GLM/logistic, 3 folds | 0.172 /199.4 | 0.531 /249.1 | not measured | 6.588 /748.2 |
| Conditional TMLE, two-term Linear basis, **no simultaneous bands** | 0.116 /198.2 | 5.032 /253.7 | not measured | 90s timeout /756.9 sampled |
| ATMLE, CV form, default working dictionary, cheap nuisances, 3 folds | 2.508 /199.8 | 60.590 /686.3 | budget stop; no fit | not attempted (budget) |
| Variable importance, 2 binary candidates, 2 full cheap fits | 0.183 /198.4 | 1.480 /271.3 | not measured | 15.822 /960.4 |
| Continuous survival, default Cox/propensity libraries, 3 outer/3 inner folds, 2 horizons | 0.862 /296.6 | allocation guard | not attempted | allocation guard |
| Point ATE, **unchanged default learner/fold configuration** | 151.827 /202.2 | not measured | not attempted | not attempted |

The two timeout entries are whole-process deadlines (90.03s and 120.22s observed), including
imports/setup. Both emitted an operation-start marker before the guard fired, but no exact
operation duration or final resource RSS is available. Their memory figures are the highest
polled RSS, not a completed fit's final `ru_maxrss`. The no-band conditional 1m case only
called `.estimate()`, so its timeout occurred before any curve conversion. The separate plots
fixture also timed out at 1m without bands, but has a different DGP/configuration. A source
inspection of `.effect_curve(grid=None)` finds no simulation: covariance/array assembly,
projection prediction and study-fingerprint registration are linear in rows for fixed basis.
The final staged profile below identifies an O(nP) constant-cell status check and band-fill work; neither curve conversion nor Newton iteration was dominant at 100k. Exact 1m execution-stage attribution remains unmeasured.

DRTMLE 1m recorded four correction rounds, converged; AdaptiveIPTW 1m recorded two rounds,
converged. EP 1m completed with the fixed Linear member (size 1 in the basis's convention,
two terms including the intercept). ATMLE 300k was a scheduler budget stop before scientific
imports, fixture generation or fitting; its temporary defer flag was removed afterward and
is not required by the reproduction harness. It is not a failed fit or a measured timeout.
ATMLE 1m was not attempted: its measured 100k cost 60.6s already justified leaving a long
extrapolation outside the remaining execution budget. No completed 300k or 1m runtime is claimed.

The default 1k pilot overlapped small estimator smoke calls during its final approximately
40 seconds; it is an observed exploratory wall time, not a stable latency baseline. The
cheap 1k smoke calls except the first TMLE shared that overlap. The reported large calls
ran sequentially with the heavy-run token. The ATMLE 1k child's operation and resource
measurements were recovered from completed raw output after its wrapper was stopped during
a token transfer; no whole-process wall measurement is claimed for that case. Convergence
regimes can change across row counts; ratios are not promised scaling laws.

The continuous-time synthetic fixture at 100k had **M=59,980** unique observed times up to
horizon 2: the initial two-array lower bound was **178.75 GiB**. At 1m, **M=600,380** gave
**17.47 TiB**. Only fixture generation and arithmetic were executed at these large sizes;
there was no estimator call, attempted large allocation, timeout or observed OOM. The 1k
fit used M=599 and returned eight reported risks/contrasts/ratios over two arms and two
horizons, not the generic metadata's initial one-target label.

`results.jsonl` is the detailed measurement source, with raw stdout/stderr linked by basename.
The `configuration_audit` field clarifies early generic metadata labels: AdaptiveIPTW actually
used LinearRegression on its outcome side; DRTMLE used the three explicit reduced learners
named above; ATMLE reported one parameter; continuous survival used one cause, two arms,
two horizons and three inner folds. The raw child output is preserved. These are metadata
annotations of inspected harness configuration, not reruns.

## Existing compiled libraries before C++/Rust

A broad native rewrite is not supported by this evidence. The default forests, histogram
boosting and penalized logistic models already run their intensive kernels in scikit-learn's
compiled code; NumPy matrix products, cumulative sums, SciPy `expit`, Cholesky and least-squares
solves are compiled as well. A Python wrapper cannot eliminate the statistical work of ten
outer folds, inner ensemble CV, and candidate CV. Start by measuring the fit counts and time
spent inside each existing learner. Optional existing libraries with different training
algorithms can be exposed as user-selected nuisance learners, with the modeling and
reproducibility implications stated; they are not automatically equivalent default fits.

| Location | Library-first candidate and acceptance boundary | Priority |
| --- | --- | --- |
| `estimators/atmle.py::select_working_model` (about lines 608–615), `_RLoss.coefficients`, `_RLoss.kkt` | First hoist `basis[held]`, `multiplier[held]`, `response[held]` out of the per-penalty loop: boolean indexing currently copies the same held matrix/vectors for each of 100 penalties. This preserves their exact values. Then profile repeated n×q coefficient/KKT row passes; consider cached sufficient statistics and batched BLAS with explicit tests for numerical KKT/tie behavior. | Allocation/pass reduction before a new solver or language. Source-derived opportunity, no measured speedup claimed. |
| `estimators/atmle.py::_RLoss.solve`, `_feature_sign`, `_coordinate_descent` (about lines 278–465) | Evaluate scikit-learn `lasso_path` / compiled coordinate descent with precomputed Gram and warm starts on the **same residualized, scaled R-loss**. Preserve lambda grid, Frisch–Waugh unpenalized columns, coefficient scaling and strict KKT checks; keep exact support polishing if needed. The existing implementation has Python per-feature sweeps (up to 100,000 fallback sweeps), so this is a plausible compiled-library gain. Consider Celer/skglm only if the existing dependency cannot satisfy the objective/tolerances. Benchmark pathological near-collinear dictionaries before replacing the solver. | Low priority in the measured ATMLE profile: the actual solver took about 3%; no replacement speedup claimed. |
| `survival/cox.py::_risk_sets` (lines78–85) | Existing death counts scan every subject separately for each distinct event time: `count_nonzero(events & (time == t))`. Use NumPy `unique(time[events], return_counts=True)` to get the same ordered distinct times and tie counts with a compiled sort/group operation. This changes O(n × event-times) counting work to sorting/grouping. | Immediate algorithmic/library fix; particularly important because Cox selection repeats it many times. No C++/Rust required. |
| `survival/cox.py::_loglik_parts` (lines94–112) | The Cox solver already uses NumPy reductions and SciPy `cho_factor`/`cho_solve`. Its risk second moments form an n×p×p temporary. Block/reduce sufficient statistics and validate tie handling, penalty and convergence against the current solver; an existing survival library can be compared only after matching those conventions. | Memory fix before native code. Does not fix dense n×event-time targeting. |
| `learners/_l1_logistic.py` coordinate sweeps / CTMLE lasso and derivative paths | Evaluate a maintained compiled glmnet adapter before a custom extension: the current module explicitly implements that objective. Preserve weighted scaling, unpenalized intercept, symmetric ungrouped multinomial penalty, decreasing lambda grid including zero, warm starts, held-out risks/ties, separation and strict KKT acceptance. No compatible binding was verified here, and generic sklearn SAGA is not an exact drop-in. | Potential native-kernel candidate if profiling identifies this path and existing bindings cannot meet the contract; not implicated by the greedy CTMLE measurement alone. |
| `learners/glm.py::_active_columns` (about lines592–616) | The ordered weighted Gram–Schmidt loop calls compiled dot products but traverses features in Python. An existing SciPy QR/rank routine may help larger-p designs only if it preserves **ordered alias selection** and its tolerance; generic pivoting changes which coefficients are kept. | Low for the measured small-p fixture; profile first. |
| `fluctuation/iterative.py` / `mechanism.py` | Newton/bracketing loops already call compiled linear algebra, `expit` and SciPy `brentq`/`optimize.root`. Reuse unchanged design/cross-product inputs and avoid full-array temporaries before considering a native kernel. A replacement optimizer must preserve offsets, weights, score stopping and boundary diagnostics. | Allocation/caching first; no evidence for a language rewrite. |
| `survival/engine.py:724–795` and `survival/_targeting.py:240` | Factorized initial hazards and blocked exact evaluation are needed. C++/Rust would still need the same 32nM-byte initial two-array lower bound for one cause if the representation were unchanged. | Architectural highest priority. |

A custom compiled kernel becomes justified only after a profile isolates a substantial Python
loop or unavoidable repeated passes that existing libraries cannot implement with the same
objective and numerical contract. It should be benchmarked against the library-based route,
not against an intentionally inefficient Python reference.

Existing coarse-grained parallelism is already available through `Runtime.n_jobs` and
`utils.parallel.map_parallel` (joblib), independently of native thread limits. After budgeting
peak memory per concurrent fold, a bounded worker count can use more CPUs without changing
which folds/candidates the analysis requests. This assessment fixes one worker and one native
thread to compare row scaling; it does not measure production latency from parallel execution.
Avoid nested worker/thread oversubscription and do not estimate parallel gains from these
single-run serial timings.

Under the 5-GiB benchmark guard, even the two initial one-cause float arrays alone require
M≤1,677 at 100k subjects and M≤167 at 1m; the true feasible grid is smaller because later arrays
coexist. These are arithmetic necessary conditions, not sufficient operating limits. No
language/compiler choice changes them without changing the representation.

Unmeasured point variants remain source-analysis evidence: bivariate DRTMLE reductions,
pooled reduced cross-fitting, alternate guard/update orders; TMLE linear versus logistic
fluctuation, one-step targeting versus iterative targeting, fold-specific versus pooled
targeting; coarsening and controlled-direct-effect routes; more than two treatment arms,
clusters, baseline strata and full-refit bootstrap. Their fit/allocation multipliers are
identified above; the successful ATE rows do not certify their 1m runtime. Default point-TMLE
nuisances at 100k/1m are also not benchmarked to completion. Fold count, learner choice, band
request and working model are part of the analysis configuration, not interchangeable
engineering switches.

Default-cost coverage is deliberately limited. The untouched default is measured end-to-end
only for point ATE at 1k. The CTMLE, DRTMLE, AdaptiveIPTW, EP and ATMLE completion rows use the
explicit cheap models; they are not evidence that these engines' default ensemble routes
finish at those sizes. CTMLE adds collaborative selection to default outcome learning;
guarded DRTMLE adds leave-two-fold-out primary fits and repeated reduced fits; AdaptiveIPTW
fits propensity and reduced-outcome roles; default EP adds nested nuisance refits for sieve
selection; ATMLE adds source/outcome/treatment roles and working-model selection. Each
`None` learner slot resolves to a default SuperLearner unless that route supplies a parametric
fallback. Consequently the primary ATE default pilot cannot be multiplied blindly into a
runtime forecast for these different fitting graphs. Inspect counts and run a small pilot of
the actual requested method before scheduling a large default job.

## Final variant coverage

These additional public calls completed at 1k with the explicit cheap primaries above. They
exercise distinct algorithms, not interchangeable settings. Their large-n behavior remains
source analysis unless the main table has a corresponding large call.

| Call | Specific configuration | Operation seconds | Child peak MiB |
| --- | --- | ---: | ---: |
| CTMLE ordered | Default logistic preorder, 3 outer folds, default 5 selection /2 selection-inner folds | 0.676 | 199.1 |
| CTMLE discrete | Three candidate sets: empty, W1, W1–W4 | 0.382 | 199.3 |
| CTMLE lasso | Built-in weighted L1 path, penalties 0.1 and 0.01 | 0.272 | 198.0 |
| CTMLE learners | One explicit sklearn LogisticRegression candidate | 0.350 | 199.6 |
| CTMLE derivative | Built-in weighted L1 mechanism/partner at penalties 0.1 and 0.01 | 0.126 | 197.6 |
| CTMLE outcome adaptive | Default per-arm outcome-prediction design | 0.183 | 198.6 |
| AdaptiveIPTW one-step form | Explicit linear reduced outcome and logistic treatment models | 0.241 | 200.2 |
| EP default sieve selection | model=None; cosine sizes 1–6 by CV; cheap nuisances; W1 uniform(-1,1) with declared domain(-1,1), other W normal | 0.351 | 198.5 |
| ATMLE pooled form | 3-fold cheap nuisances, default working dictionary | 0.546 | 201.8 |

The EP CV fixture resamples treatment/outcome under the stated point law after replacing W1
with a uniform modifier; it is separate from the normal-W1 fixed-Linear benchmark. The chosen
sieve member was size 1. The pooled ATMLE fit converged in one pass. These calls establish
public execution at the smoke size, not default-library or million-row latency.

## Profiled producer costs and exact engineering recommendations

[`profile-atmle-100000.txt`](profile-atmle-100000.txt) profiles only the ATMLE fit; imports,
fixture construction and method configuration are excluded. It recorded 62.496s profiler
total (62.507s operation clock), and confirmed all loaded BLAS/OpenMP thread pools used1
thread. This is a diagnostic repetition, excluded from the latency table.

| ATMLE function | Calls | Cumulative seconds | Implication |
| --- | ---: | ---: | --- |
| `_RLoss.coefficients` (`atmle.py:249`) | 3024 | 36.148 | About58% of profiled time: repeatedly slices n×q columns, recomputes full-row fitted residuals and projects onto unpenalized QR columns. Cache small projection products instead of repeating row passes. |
| `_RLoss.kkt` (`atmle.py:258`) | 3024 | 7.965 | About13%: repeated full-row gradients. Evaluate cached Gram/linear products, retaining a raw-gradient check and the same strict acceptance contract. |
| `select_working_model` (`atmle.py:573`) | 6 | 56.529 total /6.794 self | Hoist held matrices/vectors before the 100-penalty loop; consider batched BLAS or sufficient-statistic scoring with numerical/tie checks. |
| `_lasso` (`atmle.py:319`) | 3024 | 2.052 | Only about 3% in the actual custom small-q solver on this fixture. A native solver replacement alone does not address the dominant measured cost. |

Caching QR projections/cross-products preserves the mathematical objective but reorders
floating-point arithmetic; acceptance work must cover near-collinear dictionaries, strict
KKT thresholds, lambda-selection ties, unpenalized columns and selected supports. No such
optimization was implemented here and no speedup is claimed. Hoisting identical held slices
is a simpler first step. The compiled-lasso candidate remains useful for other profiles,
particularly wider dictionaries, but is lower priority for this measured case.

[`profile-plot_conditional-100000.txt`](profile-plot_conditional-100000.txt) uses the exact
original plotting fixture: seed 721, W1/W2 uniform(-1,1), A~Bernoulli(0.5),
Y~Bernoulli(0.25+0.05 W2+A(0.15+0.05 W1)), two sklearn LogisticRegression(max_iter=1000)
nuisances, cross_fit=False, Linear(W1), and default simultaneous=True /10,000 Mammen draws.
The staged diagnostic measured construction/identification 0.097s, estimate 16.190s,
`.effect_curve(grid=None)` conversion0.029s. Targeting converged in one iteration.

The profile attributes10.154s to coefficient simultaneous bands (9.247s filling Mammen
multipliers) and5.685s to `_coefficients_on_constant_cells` (`tmle.py:7056`), with 100,000
calls to its nested `constant` helper taking 5.397s. The latter is a separate quadratic
algorithm even when bands are disabled:

1. `np.unique(signature[rows], axis=0, return_index=True, return_inverse=True)` finds P
   positive-weight modifier patterns.
2. For every pattern, `constant` does `members = rows[label == pattern]` (`:7118`), scanning
   n labels again: O(nP). Continuous modifiers give P approximately n.
3. The contrast branch appends its cell/flag then executes `continue`; it bypasses the
   `len(cells) > terms` early return used by the MSM branch.
4. After all P scans, a nonsaturated projection with P>q returns an empty set anyway.

For a contrast, **returning `frozenset()` immediately when the number of unique positive
patterns exceeds the basis term count** preserves the current documented result and removes
these needless scans. The `np.unique` grouping remains, but the n-by-pattern loop disappears
for continuous modifiers. Preserve the P==q saturated case: its constant-outcome cell flags
and inverse-design coefficient dependencies must still be evaluated, including positive/
qualifying masks, both contrasted arms and rank-deficient designs. Tests for that boundary
would be necessary in a later implementation; this assessment changes no code.

This is the strongest explanation supported by the profile/source for costly no-band
conditional projections. At100k it is directly measured. The precise point of the 1m timeout
was not sampled, so its exact execution stage is not claimed from the smaller profile.
Compiling the existing O(nP) loop is inferior to the early-return/grouping fix. The same
source inspection confirms that curve conversion is not responsible for the 100k producer
cost, and that Newton iteration count was not responsible on that profiled fixture.

The multiplier code is already byte-bounded and uses compiled NumPy RNG/copy/reductions.
It still performs O(B n q) resampling work. Do not reduce draws or silently substitute a
Gaussian/Rademacher law as an equivalent fix. Existing Gaussian covariance simulation is an
explicit different-law option, not a feature to implement again. Profile residual multiplier
cost after exact row-algorithm fixes before considering a fused custom native kernel.

## Standalone default-learner diagnostics

These are single treatment-model candidate fits, not complete SuperLearner/TMLE fits and
not replacements claimed equivalent to the ensemble. All use n=100,000, four normal
covariates, seed 20261114 and treatment class counts 49,896 /50,104.

| Actual default classification candidate | Configuration | Observation |
| --- | --- | --- |
| HistGradientBoostingClassifier | 200 iterations, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20, early_stopping=False | Completed 0.782s operation, 205.6MiB child peak |
| Pipeline(StandardScaler, LogisticRegressionCV) | L1/SAGA, 8 Cs logspaced 1e-3 to 100, 5 CV folds, neg_log_loss, max_iter=2000 | Completed 3.274s operation, 212.9MiB child peak |
| RandomForestClassifier | 300 trees, min_samples_leaf=10, n_jobs=1; other pinned sklearn defaults | Whole-process timeout 60.04s after fitting began; highest polled RSS 348.5MiB; no completed fit time or final peak |

The forest candidate already uses sklearn native tree building. The default ensemble still
requests repeated forests at different training sizes; multiply operation counts, not this
standalone wall observation, when explaining the workload. Fewer candidates/trees or using
only the faster histogram learner changes nuisance fitting and the analysis configuration.
