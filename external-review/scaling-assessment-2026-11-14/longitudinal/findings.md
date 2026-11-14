# Longitudinal, structural and dose-response findings

All ten assigned estimator classes have a valid small public-call smoke. Seven core estimators and five further estimator/route configurations completed the 100k/300k/1m ladder. The table reports operation wall time and peak whole-process RSS. Source commit is `619ce112172e11698c4774d752b4f627cad3ffda`; all source and registered evidence are unchanged.

| Public estimator / route | 100k subjects | 300k subjects | 1m subjects |
| --- | --- | --- | --- |
| LTMLE | 1.214 s / 302 MiB | 3.294 s / 441 MiB | 10.472 s / 918 MiB |
| SDR | 1.811 s / 352 MiB | 4.326 s / 597 MiB | 13.278 s / 1422 MiB |
| IPSI | 2.248 s / 377 MiB | 5.890 s / 667 MiB | 19.179 s / 1684 MiB |
| SequentialGComputation | 0.842 s / 301 MiB | 2.523 s / 448 MiB | 9.319 s / 965 MiB |
| SequentialIPW | 0.809 s / 304 MiB | 2.350 s / 470 MiB | 8.417 s / 1016 MiB |
| ParametricGFormula | 2.438 s / 427 MiB | 6.319 s / 578 MiB | 24.673 s / 1191 MiB |
| StructuralNestedMean | 0.899 s / 277 MiB | 2.895 s / 374 MiB | 9.890 s / 702 MiB |
| SurvivalCTMLE | 92.235 s / 2170 MiB | projected budget stop | projected budget stop |
| SurvivalDRTMLE | 3.838 s / 373 MiB | 12.117 s / 655 MiB | 41.459 s / 1673 MiB |
| DoseResponseTMLE, growing bins | allocation refusal before fit | allocation refusal before fit | allocation refusal before fit |
| DoseResponseTMLE, fixed 10 bins | 19.999 s / 1512 MiB | not measured | allocation refusal before fit |
| LTMLE hazard route | 2.407 s / 381 MiB | 5.888 s / 690 MiB | 21.937 s / 1764 MiB |
| LTMLE learned policy | 2.372 s / 311 MiB | 3.484 s / 465 MiB | 12.386 s / 1018 MiB |
| LTMLE regimen MSM | 1.619 s / 322 MiB | 4.041 s / 502 MiB | 12.708 s / 1145 MiB |
| LTMLE continuous MTP, fixed 10 bins | 4.100 s / 408 MiB | 14.765 s / 678 MiB | 65.961 s / 1712 MiB |

The full configuration and retained harness corrections are in [README.md](README.md); every raw attempt is in [results.jsonl](results.jsonl), with stdout/stderr alongside it. [measurements.md](measurements.md) also includes process startup time and small smokes. These are single exploratory observations, not replicated latency estimates or inferential calibration evidence.

These timings use explicit GLM/logistic/linear learners, short two-node histories and two plans, with three outer folds except the mandatory in-sample parametric baselines. Simultaneous inference is disabled on the longitudinal/structural engines. DoseResponseTMLE retains its default 10,000 multiplier draws and quadrature resolution; its fixed-10-bin pilot is a different nuisance configuration. Full default longitudinal nuisance libraries were inspected, not benchmarked at large N. No result here establishes the speed of every learner or of unmodified defaults.

SurvivalCTMLE completed 100k in 92.235 seconds at 2169.97 MiB. The 300k/1m entries are unmeasured budget stops: a linear projection of the excess over a 240 MiB startup baseline gives roughly 6030/19540 MiB, beyond the 5120 MiB ceiling; linear time also exceeds 120 seconds. Candidate paths and allocation lifetimes can change, so these are budget projections rather than measured failures.

DoseResponseTMLE with growing bins refuses this three-dose curve before nuisance fitting. Its coarse-plus-refined rules have 1704/2448/3600 nodes at 100k/300k/1m; the existing guard estimates 8.9/38.3/187.8 GiB against a 4 GiB limit. Refusal is successful protection, not a completed fit or an observed out-of-memory event. The separate fixed-bin pilot preserves dose points, bandwidth and quadrature resolution, but changes the fitted density. Its 1m call also refused (240 nodes, estimated 12.5 GiB); its 300k diagnostic rung was not run. The primary growing-bin class is covered separately at every ladder size.

The largest exact engineering priorities are quadrature tiling/integration for dose response and bounded trial-state retention in SurvivalCTMLE. The latter stores rejected trial `_Position` objects with row-sized hazard state/input arrays, mechanism-product caches, and whole accepted paths. Preserve all candidate scores, tie order, restarts and selection folds while changing retention. The growing-bin continuous MTP route also needs sparse or matrix-free pooled hazard designs: source allocation analysis reaches about 150–152 GiB at 1m for dense non-index designs with 2–4 covariates. The fixed-10-bin MTP timing does not test that growing default.

For fixed small histories and targets, the measured core engines need no special algorithm change to reach one million rows in this environment. Compact result retention, reused history designs and streamed GFormula derivative-copy moments can reduce working memory as targets, time points or draws grow. Per-component recommendations and precise source locations, including aliases, are in [source-audit.md](source-audit.md).

Existing NumPy/SciPy/BLAS and sklearn kernels already perform most numeric work in compiled code. Prefer streaming, sparse compatible designs and existing factorization routines before bespoke C++/Rust. Custom native fusion is a candidate for the drift smoother's repeated row scans or allocation-heavy score assembly only after profiling; it cannot fix retained dense designs of size N times bins squared. No native speedup was measured. Streaming removes storage pressure but still evaluates every quadrature node, so it does not establish acceptable default-dose runtime with complex learners.

Fixed-bin MTP took 4.100/14.765/65.961 seconds at 100k/300k/1m. This grows faster than a simple linear timing forecast across the observed range; solver iteration and cache behavior were not profiled. The source shape remains linear in N when bins and histories are fixed. Do not infer a fitted complexity exponent or future latency from these single runs.

Source bytecode writes stay disabled. A 15-second faulthandler import trace caught `importlib.source_to_code` during eager summary imports; a small SurvivalDRTMLE fit took 0.451 seconds while its whole process took 26.347 seconds. Retained 10/30-second startup timeouts do not imply slow fitting. Future cached or lazy-import startup can differ.

## Small time-grid dimension probe

At 1000 subjects, the hazard route reports every horizon; the target count and expanded person-time size change with the grid. These are separate analyses, not speedups for the same target.

| Grid times | Targets | Expanded person-time rows | Operation seconds | RSS MiB |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 6 | 1843 | 0.137 | 231.4 |
| 4 | 12 | 3084 | 0.212 | 232.4 |
| 8 | 24 | 4440 | 0.401 | 234.4 |
