# Source audit and efficiency recommendations

All line references are to HEAD 619ce112172e11698c4774d752b4f627cad3ffda. These are engineering
observations, not evidence of inferential validity at a new sample size.

Public functional aliases `ltmle`, `sdr`, `ipsi`, `gcomp`, `ipw`, `gformula`
(`estimator.py:10535–10695`) and `snmm` (`structural.py:2694`) construct the corresponding estimator
and forward the same column roles to `.fit`. They are covered by measured estimator primitives plus
inspected callers, not separately timed aliases. The auxiliary exported data/config/record classes
are not independent estimation algorithms.

| Component/route | Main non-row multipliers and retained arrays | Concrete recommendation |
| --- | --- | --- |
| LTMLE | `sequential.py:4514`/`:4924` backward pass per plan/horizon and outer-fold training recursion; node histories accumulate covariates. End-of-study is about R*F*T nuisance recursions, survival with every horizon can add sum(1..T)=T(T+1)/2 steps per plan/cause. Every stored SequentialStep retains row-sized predictions, residuals and masks. | Cache immutable observed history designs by node; create counterfactual blocks on demand, reuse buffers, and offer a documented compact-result retention mode after inference. Preserve cross-fit training/validation boundaries. Preflight N*T*R*H retention rather than only raw frame size. |
| SDR | Same shared histories and outer-fold recursions, plus unbounded transformed pseudo-outcome arrays (`sdr.py:266`). | Same exact caching/retention work as LTMLE; keep pseudo-outcome regression explicit and do not clip transformed outcomes as a speed fix. No special algorithm change indicated for fixed two-node, two-plan row scaling before measurements. |
| IPSI | Per incremental-odds plan and backward recursion; increasing deltas/targets raises row arrays and inference columns. | Reuse the observed treatment mechanism across deltas (inspect shared fit; already largely shared), release plan-specific intermediates once result is assembled, and report target count in memory preflight. |
| SequentialGComputation | In-sample parametric GLMs and stacked estimating equations; additional histories/regimens add fit/design work. `estimator.py:8925` explicitly refuses outer cross-fitting. | Preserve in-sample parametric inference; reuse per-node design construction and sufficient-score calculations. Do not present changing to this estimator as an equivalent LTMLE optimization. |
| SequentialIPW | No Q regression, in-sample parametric mechanism and stacked scores; cumulative products across T and output curves per regimen. `estimator.py:9291`. | Keep shared mechanism fit and cumulative products cached; avoid constructing Q/counterfactual designs on this route. No special change needed at fixed T/R if measured memory remains linear. |
| ParametricGFormula | `gformula.py:1942` chunks simulated history tables near 20m elements; two independent streams, default 10 mean draws and 10 derivative draws. `:2000` still retains (N,M_derivative,C_cells) `copy_values`, and reference copies remain for paired contrast variance (`:2391`). | Stream mean/variance/covariance sufficient statistics of paired derivative copies in matching deterministic chunks to remove full copy cube; preserve the two streams, common-random-number pairing and exact MC variance formula. This requires careful numerical-equivalence tests, not fewer draws. Expose peak working-set estimate for N*draws*cells. |
| StructuralNestedMean | Residualized blip features and treatment levels determine total parameter dimension D; stacked score matrix is N*D and Gram solve D²/D³. Static plan levels add influence curves. `structural.py:885` solves Gram against all per-row scores. | Solve the small Gram factorization once, apply it to row blocks, and avoid duplicate centered-score/curve arrays. Preflight N*D and D²; don't shrink blip basis silently. |
| SurvivalCTMLE | `collaborative.py:1030` builds candidate mechanism pools, then repeated candidate targeting and selection-fold scores, per plan/horizon. Added p raises search work above the fixed-p row trend. Default selection_folds=5; benchmark uses 3. n_folds defaults 1, unlike LTMLE. | Cache candidate mechanism predictions and fold splits, reuse base HazardInputs, release rejected candidate row arrays. Add operation counts (candidate fits, target solves) and a selection-work estimate before fitting. Existing dictionaries already cache some mechanism work; profile before duplicating caches. |
| SurvivalDRTMLE | `_kernel.py`: linear binning to401 grid points,21 candidate bandwidths, row sorting (`lexsort`) and rowwise LOO scores; no N² kernel matrix. `drift.py:494` builds O(N*T²) coefficient lists; reduction families have nested time loops and cache row vectors per arm/horizon. | Cache sorted index/bin interpolation where the exact index+mask is reused; batch LOO candidate scans without materializing N*bandwidth matrices; release reductions after horizon assembly. Add T/arm/horizon memory estimate. Changing401 bins or 21 bandwidths alters its smoothing algorithm and is not an exact optimization. |
| DoseResponseTMLE | `dose_response.py:643` creates coarse and doubled quadrature nodes, `:738` preflights node_count*N*8*(p+3) against4GiB, then retains counterfactual designs/predictions plus q_nodes/g_nodes and cell-specific weights. Density breaks grow with N^(1/3). | Tile quadrature prediction/integration, accumulate per-row integrals and score/Hessian terms, then discard node tiles; repeat exactly for doubled-resolution diagnostic. Preserve every node and kernel pair. Strengthen guard to include density expansion, retained predictions and targeting temporaries. Existing4GiB guard is useful and must remain. |
| Hazard LTMLE | Shared hazard fitting over node/cause/arm plus iterative per-horizon targeting (`hazard.py:1270`); fixed T can avoid separate backward Q recursion per horizon, but target solve iteration count can change with N. | Cache initial hazards and reuse per-horizon cumulative survival buffers; preflight N*T*arms*causes plus per-horizon retained arrays. A pooled-hazard option changes nuisance structure and needs explicit user choice. |
| Longitudinal MTP | Density per node or classifier-ratio alternative; counterfactual histories multiply policy pieces/branches and outcomes. Default bin count B=max(20,ceil(2N^(1/3))) and non-index learner dense design ~N*(B+1)/2*(p+B-1)*8 = O(N^(5/3)); existing affordability guards (`learners/density.py:122`,`:821`). | Use sparse bin indicators or learner-specific matrix-free fitting to preserve the same pooled-hazard design; batch counterfactual density predictions and account for all branches in preflight. A learner explicitly setting `bin_design="index"` omits indicators; bare sklearn HistGradientBoosting and the default ensemble do not automatically opt in. Fixed bins or classifier ratios are distinct nuisance choices, not exact engineering equivalents. |
| Regimen MSM | `msm.py:407` builds N*cells*terms design and N*cells weights, then stacks live cells at each backward node (`:664`). Extra terms enlarge the fluctuation Hessian. | Exploit repeated known designs and streamed cross-products without changing subject clustering/weights; preflight N*cells*terms and live-cell stacks. No special change needed for two terms/two plans if row ladder remains linear. |
| LearnedRegimen | Outer-fold backward policy learning, then evaluation; `learned.py:1141` stacks assignments and blips with shape folds*N*2. Current supported route is two nodes. | Release training-only policy predictions once fold rules and required inference terms are captured; store assignment codes compactly where exact; retain fold separation. Fewer policy-learning folds changes the learned target/evaluation procedure. |

The 10,000-draw simultaneous multiplier path already reuses a ~32MiB buffer (`inference/multiplier.py:337`),
so it does not allocate N*10,000 floats at once. It still processes that many multiplier contributions.
Keep draws and distribution unchanged for equivalent inference; fewer draws or a Gaussian multiplier are explicit
analysis options with different Monte Carlo/distribution semantics.

Default nuisance library is expensive independently of row-array overhead: 200 boosting iterations,
300 forest trees and a lasso candidate with 5-fold CV (`learners/library.py:55`). LTMLE default10 outer
folds*5 inner learner folds multiplies these candidates again. The framework's row trend under GLM/logistic
regression must not be applied to all library defaults.

## Existing compiled libraries before bespoke C++/Rust

| Location | Preferred existing-library/algorithm work | Native-code opportunity and limit |
| --- | --- | --- |
| `learners/density.py:618–659` dense indicator block/pooled expansion | Prototype `scipy.sparse.csr_matrix` for bin indicators and a compatible existing sklearn solver, preserving columns, regularization and weights; verify the package learner adapter does not densify. For GLM, matrix-free weighted cross-products are preferable to a giant dense table. The code supports explicit `learner.bin_design="index"`; a tree adapter could opt into it, but bare sklearn HistGradientBoosting has no such attribute and changing the design can change its fitted tree. | Only after sparse/matrix-free APIs are insufficient, a fused native iterator could generate hazard records directly into the solver. A Rust rewrite that still constructs dense N*B² bytes does not solve the allocation. |
| `estimators/dose_response.py:760–812` node matrices/weighted integrals | Batch `.predict` and density evaluation; NumPy dot/einsum and SciPy BLAS already run compiled kernels. Stream node contributions with existing arrays/BLAS. | A fused per-node integration kernel might reduce temporary arrays, but batching removes the main working-set problem without a new extension. Native integration cannot recover memory while all counterfactual designs are retained. |
| `longitudinal/_kernel.py:_bin`, `_loo_error`, `smooth` | `np.lexsort`, `np.convolve`, `np.interp`, `np.add.at` already use compiled loops. Evaluate `np.bincount` weighted accumulation after sorting and block candidate LOO scans; check tight numerical tolerance because addition order can move last bits. Existing401-grid convolution is small; FFT is unlikely to be the main win. | A fused C++/Rust LOO loop could reuse the bin weights/index and compute 21 losses with fewer N-sized temporaries. Profile first; preserve exact bin interpolation, leave-one-out self-removal and tie-breaking. It will not eliminate the T² reduction multiplier. |
| `longitudinal/structural.py:885–895` scores/Gram solve | NumPy solve is already LAPACK. For blocked application use `scipy.linalg.lu_factor` once plus `lu_solve`; choose Cholesky only after proving symmetry/positive definiteness for the actual Jacobian. BLAS row blocks can bound transient memory. | No clear case for rewriting the dense small solve. A fused score builder only helps if profiling shows array temporaries dominate. |
| `longitudinal/msm.py:407`,`:664` stacked live-cell designs | BLAS cross-products with streamed row/cell blocks and broadcast known constant designs; keep per-subject labels/weights. | Native loops may fuse score/Hessian accumulation after the design is streamed. They do not remove N*cells*terms retention by themselves. |
| `longitudinal/gformula.py:1989–2020` simulation and derivative copies | Existing vectorized NumPy/SciPy model prediction is compiled. Stream paired MC moments and deterministic row chunks first; retain the same RNG stream mapping. | Candidate native fusion is simulation traversal/outcome accumulation after profiling. Replacing NumPy's RNG changes seeded realizations and requires an explicit reproducibility decision; native code is not a reason to reduce MC draws. |
| LTMLE/SDR/IPSI/sequential baselines/learned policies | Existing sklearn GLM/logistic/forest/boosting fits and NumPy score operations are largely compiled. Profile history-frame construction, repeated model clones and retained arrays before writing kernels. Reuse designs and masks without changing fold boundaries. | No evidence yet that a blanket language rewrite would beat these compiled learners. C++/Rust can help only an identified Python hot loop or fuse allocation-heavy arithmetic after algorithmic reuse is addressed. |
| SurvivalCTMLE candidate selection and hazard targeting | Cache repeated candidate predictions; solve small scores with compiled NumPy/SciPy routines and batch existing predictor calls. | Candidate-count growth and inner/selection folds remain regardless of language. Native score fusion is secondary to avoiding redundant candidate fits and large retained states. |

Sparse representations and matrix-free score solvers can preserve the statistical model, but are implementation
projects that need numerical and scientific equivalence checks. Existing estimators differ in sparse-input
support; this assessment does not assume every sklearn-compatible learner accepts CSR matrices.

`density-allocation-projections.json` evaluates the source's equal-mass design formula, not an observed RSS.
For p=2/4 the whole-sample dense indicator design alone is 3.29/3.36 GiB at 100k, 20.37/20.67 GiB at 300k,
and 150.51/152.00 GiB at 1m. The index-only forms are 0.105/0.175, 0.453/0.754 and 2.246/3.744 GiB.
Cross-fit training subsets reduce these particular table sizes, while copies, retained predictions and
multiple node designs add working memory. The existing memory preflight consults available memory;
this assessment's 5 GiB subprocess ceiling can stop a configuration earlier.

Cold-start evidence: the import-only faulthandler dump in
`survival_drtmle-1000-1794676613840259937.stderr` catches `importlib.source_to_code` while
`cleverly/_summary/__init__.py` imports result-summary modules through `assessment.py` and the public
package initializer. This run fit in 0.451 seconds but took 26.347 seconds including startup. Source
bytecode writes are disabled throughout this assessment. Lazy loading heavy report/plot modules can
improve this workload without C++/Rust. A normal installed distribution with existing bytecode caches
may have different startup costs; no comparable cached-start measurement was made here.

Measured SurvivalCTMLE at 100k took 92.235 seconds and 2169.97 MiB RSS, despite two baseline columns,
two grid times and six path positions per arm/horizon. Concrete retained objects explain a useful
optimization target: `_Mechanisms` keeps `_g1`, `_g2`, and `_pairs` dictionaries (`collaborative.py:746`);
each pair retains both raw and bounded N*time*arm products (`:909`). More importantly, `path()` keeps
every trial `_Position` in its cache (`:1143`), whose state, hazard inputs and record carry row arrays,
including rejected candidate positions. `greedy_rule()` (`:956`) selects the first minimum on each
pass and restarts under a fixed rule. Keep scalar risk caches and only the current best/accepted states,
preserving every candidate score, tie order and restart. After selection, `:1930` can retain scalar
path diagnostics plus the selected position rather than every full path state. This targets memory
before adding native code; it does not shorten the statistical search. Bound mechanism-product caches
separately, balancing exact recomputation against memory.

The unmeasured SurvivalCTMLE 300k/1m rungs were stopped by projection, not observed failure: a linear
projection of excess RSS over a 240 MiB startup baseline gives roughly 6030 MiB at 300k and 19540 MiB
at 1m, beyond the 5120 MiB guard; time would also exceed the 120-second cap under a linear assumption
from the 100k operation. Candidate paths/iteration behavior can change, so these are budget projections,
not asserted actual memory or latency at those sizes.
